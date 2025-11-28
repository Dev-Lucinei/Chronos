"""
Direct resolution strategy.
"""

from typing import Tuple, Optional
from datetime import datetime
from ..models import ConversationContext, Entity, EntityType
from .base import ContextResolutionStrategy


class DirectResolutionStrategy(ContextResolutionStrategy):
    """
    Resolve referências diretas (esse código, esta implementação, etc.).
    """

    def resolve(
        self, phrase: str, entity_type: str, context: ConversationContext
    ) -> Tuple[Optional[str], Optional[Entity], float]:
        current_focus = self._get_current_focus(context)

        if current_focus:
            if entity_type == "FILE" and current_focus.type == EntityType.FILE:
                return current_focus.name, current_focus, 0.9
            elif entity_type == "CODE" and current_focus.type in [
                EntityType.FILE,
                EntityType.PROJECT,
            ]:
                return f"código do {current_focus.name}", current_focus, 0.8

        return None, None, 0.0

    def _get_current_focus(self, context: ConversationContext) -> Optional[Entity]:
        """Helper para determinar o foco atual (duplicado para evitar dependência circular)."""
        if not context.current_entities:
            return None

        recent_entities = [
            e
            for e in context.current_entities
            if e.relevance_score >= 0.7
            and (datetime.now() - e.last_mentioned).total_seconds() < 300
        ]

        if recent_entities:
            return max(recent_entities, key=lambda e: e.last_mentioned)

        return max(context.current_entities, key=lambda e: e.relevance_score)

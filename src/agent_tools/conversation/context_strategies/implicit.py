"""
Implicit resolution strategy.
"""

from typing import Tuple, Optional
from datetime import datetime
from ..models import ConversationContext, Entity, EntityType
from .base import ContextResolutionStrategy

class ImplicitResolutionStrategy(ContextResolutionStrategy):
    """
    Resolve referências implícitas (também, além disso, etc.).
    """
    
    def resolve(self, phrase: str, entity_type: str, context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        current_focus = self._get_current_focus(context)
        
        if phrase.lower() in ['também', 'além disso']:
            if current_focus:
                return f"também {current_focus.name}", current_focus, 0.6
        
        elif 'qualidade' in phrase.lower():
            # Inferir que se refere ao projeto/arquivo em foco
            if current_focus and current_focus.type in [EntityType.FILE, EntityType.PROJECT]:
                return f"qualidade do {current_focus.name}", current_focus, 0.8
        
        return None, None, 0.0

    def _get_current_focus(self, context: ConversationContext) -> Optional[Entity]:
        """Helper para determinar o foco atual (copiado de ContextResolver para evitar dependência circular)."""
        if not context.current_entities:
            return None
        
        # Encontrar entidade mais recentemente mencionada com alta relevância
        recent_entities = [
            e for e in context.current_entities
            if e.relevance_score >= 0.7 and
            (datetime.now() - e.last_mentioned).total_seconds() < 300  # 5 minutos
        ]
        
        if recent_entities:
            return max(recent_entities, key=lambda e: e.last_mentioned)
        
        # Fallback: entidade com maior relevância geral
        return max(context.current_entities, key=lambda e: e.relevance_score)

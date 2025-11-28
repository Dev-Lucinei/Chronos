"""
Temporal resolution strategy.
"""

from typing import Tuple, Optional
import re
from ..models import ConversationContext, Entity, EntityType
from .base import ContextResolutionStrategy


class TemporalResolutionStrategy(ContextResolutionStrategy):
    """
    Resolve referências temporais (anterior, último, etc.).
    """

    def resolve(
        self, phrase: str, entity_type: str, context: ConversationContext
    ) -> Tuple[Optional[str], Optional[Entity], float]:
        if not context.recent_history:
            return None, None, 0.0

        # Procurar na ordem reversa (mais recente primeiro)
        for entry in reversed(context.recent_history[-10:]):  # Últimas 10 entradas
            if entity_type == "FILE":
                # Procurar menção de arquivo
                entities = [e for e in entry.entities if e.type == EntityType.FILE]
                if entities:
                    most_recent = max(entities, key=lambda e: e.last_mentioned)
                    return most_recent.name, most_recent, 0.8

            elif entity_type == "COMMAND":
                # Procurar comando executado
                if "executando" in entry.content.lower():
                    # Extrair nome do comando
                    match = re.search(
                        r"executando.*?ferramenta\s+['\"]([^'\"]+)['\"]",
                        entry.content,
                        re.IGNORECASE,
                    )
                    if match:
                        command_name = match.group(1)
                        return command_name, None, 0.9

            elif entity_type == "RESULT":
                # Procurar resultado de análise
                if any(
                    word in entry.content.lower() for word in ["análise", "resultado", "relatório"]
                ):
                    return "análise anterior", None, 0.7

        return None, None, 0.0

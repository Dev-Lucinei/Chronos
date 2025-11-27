"""
Demonstrative resolution strategy.
"""

from typing import Tuple, Optional
from datetime import datetime
from ..models import ConversationContext, Entity, EntityType
from .base import ContextResolutionStrategy

class DemonstrativeResolutionStrategy(ContextResolutionStrategy):
    """
    Resolve referências demonstrativas (esse, aquele, etc.).
    """
    
    def resolve(self, phrase: str, entity_type: str, context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        try:
            target_type = EntityType(entity_type.lower())
        except ValueError:
            return None, None, 0.0
        
        # Encontrar entidade mais recente do tipo
        relevant_entities = [
            e for e in context.current_entities
            if e.type == target_type
        ]
        
        if not relevant_entities:
            return None, None, 0.0
        
        # Ordenar por última menção
        relevant_entities.sort(key=lambda e: e.last_mentioned, reverse=True)
        most_recent = relevant_entities[0]
        
        # Calcular confiança baseada em recência
        time_diff = (datetime.now() - most_recent.last_mentioned).total_seconds()
        confidence = max(0.3, 1.0 - (time_diff / 3600))  # Decai em 1 hora
        
        return most_recent.name, most_recent, confidence

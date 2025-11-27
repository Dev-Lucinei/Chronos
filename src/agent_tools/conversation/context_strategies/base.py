"""
Base class for context resolution strategies.
"""

from abc import ABC, abstractmethod
from typing import Tuple, Optional
from ..models import ConversationContext, Entity

class ContextResolutionStrategy(ABC):
    """
    Estratégia base para resolução de referências contextuais.
    """
    
    @abstractmethod
    def resolve(self, phrase: str, entity_type: str, context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """
        Resolve uma referência baseada no contexto.
        
        Args:
            phrase: A frase original (ex: "esse arquivo")
            entity_type: O tipo de entidade esperada (ex: "FILE")
            context: O contexto da conversa
            
        Returns:
            Tuple contendo:
            - Frase resolvida (ou None se não resolver)
            - Entidade resolvida (ou None)
            - Score de confiança (0.0 a 1.0)
        """
        pass

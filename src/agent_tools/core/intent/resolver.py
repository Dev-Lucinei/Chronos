"""
Intent Resolution Service.

Serviço responsável por identificar a intenção do usuário offline
usando um conjunto de estratégias.
"""

from typing import Dict, Any, List, Optional, Callable
import logging
from .strategies import (
    IntentStrategy,
    DecomposeTasksStrategy,
    ExecuteSafelyStrategy,
    ValidateImplementationStrategy,
    ChatStrategy,
    SimpleIntentStrategy
)

logger = logging.getLogger(__name__)

class IntentResolutionService:
    """
    Serviço para resolução de intenção offline.
    Utiliza o padrão Strategy para determinar a intenção baseada no input.
    """
    
    def __init__(self, file_loader: Callable[[str], Optional[str]] = None):
        self.strategies: List[IntentStrategy] = []
        self.file_loader = file_loader
        self._register_default_strategies()
        logger.info("IntentResolutionService inicializado")

    def _register_default_strategies(self):
        """Registra as estratégias padrão."""
        
        # Estratégias complexas
        self.register(ValidateImplementationStrategy(self.file_loader))
        self.register(DecomposeTasksStrategy(self.file_loader))
        self.register(ExecuteSafelyStrategy(self.file_loader))
        
        # Estratégias simples (mapeamento direto)
        simple_strategies = {
            'generate_spec': ['spec', 'requisito', 'especifica'],
            'propose_design': ['design', 'arquitetura', 'estrutura'],
            'analyze_impact': ['impacto', 'análise', 'impact'],
            'auto_correct': ['corrig', 'fix', 'erro'],
            'analyze_quality': ['qualidade', 'quality', 'analis'],
            'create_plan': ['plano', 'plan', 'criar'],
            'generate_docs': ['doc', 'documentação'],
            'run_methodology': ['metodologia', 'ciclo', 'completo'],
            'explain_code': ['explica', 'entender', 'o que faz'],
            'refactor_code': ['refator', 'melhorar'],
            'find_bugs': ['bug', 'erro', 'problema']
        }
        
        for name, keywords in simple_strategies.items():
            self.register(SimpleIntentStrategy(name, keywords, self.file_loader))
            
        # Chat strategy (fallback explícito)
        self.register(ChatStrategy(self.file_loader))

    def register(self, strategy: IntentStrategy):
        """Registra uma nova estratégia."""
        self.strategies.append(strategy)

    def resolve(self, user_input: str) -> Dict[str, Any]:
        """
        Resolve a intenção do usuário iterando pelas estratégias.
        
        Args:
            user_input: Texto de entrada do usuário.
            
        Returns:
            Dict com 'intent' e 'parameters'.
        """
        for strategy in self.strategies:
            if strategy.matches(user_input):
                logger.info(f"Intenção identificada offline: {strategy.intent_name}")
                return {
                    "intent": strategy.intent_name,
                    "parameters": strategy.extract_parameters(user_input)
                }
        
        # Fallback padrão
        return {"intent": "chat", "parameters": {"message": user_input}}

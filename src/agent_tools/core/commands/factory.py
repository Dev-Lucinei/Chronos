"""
Factory for creating and registering command handlers.

Este módulo fornece uma fábrica para instanciar todos os handlers
e registrá-los no CommandRegistry.
"""

from .optimization_commands import (
    OptimizationStatsHandler,
    CacheStatsHandler,
    ClearCacheHandler,
    OptimizationReportHandler,
    TestOptimizationHandler,
    ResetMetricsHandler,
    OptimizationHelpHandler
)

from .conversation_commands import (
    ConversationHistoryHandler,
    ClearConversationHandler,
    ConversationSummaryHandler,
    TrackedEntitiesHandler,
    ConversationStatsHandler
)

from .methodology_commands import (
    SpecHelpHandler,
    ImpactHelpHandler,
    MethodologyHelpHandler,
    MethodologyCommandsHelpHandler
)

from . import CommandRegistry


def create_command_registry(view, data_volume_manager=None, conversation_manager=None, session_id=None):
    """
    Cria e configura um CommandRegistry com todos os handlers padrão.
    
    Args:
        view: Interface de visualização (ConsoleView)
        data_volume_manager: Gerenciador de otimização (opcional)
        conversation_manager: Gerenciador conversacional (opcional)
        session_id: ID da sessão atual (opcional)
    
    Returns:
        CommandRegistry: Registry configurado e pronto para uso
    """
    registry = CommandRegistry()
    
    # Preparar dependências comuns
    optimization_deps = {'data_volume_manager': data_volume_manager}
    conversation_deps = {
        'conversation_manager': conversation_manager,
        'session_id': session_id
    }
    
    # Registrar handlers de otimização
    registry.register(OptimizationStatsHandler(view, **optimization_deps))
    registry.register(CacheStatsHandler(view, **optimization_deps))
    registry.register(ClearCacheHandler(view, **optimization_deps))
    registry.register(OptimizationReportHandler(view, **optimization_deps))
    registry.register(TestOptimizationHandler(view, **optimization_deps))
    registry.register(ResetMetricsHandler(view, **optimization_deps))
    registry.register(OptimizationHelpHandler(view))
    
    # Registrar handlers conversacionais
    registry.register(ConversationHistoryHandler(view, **conversation_deps))
    registry.register(ClearConversationHandler(view, **conversation_deps))
    registry.register(ConversationSummaryHandler(view, **conversation_deps))
    registry.register(TrackedEntitiesHandler(view, **conversation_deps))
    registry.register(ConversationStatsHandler(view, **conversation_deps))
    
    # Registrar handlers de metodologia
    registry.register(SpecHelpHandler(view))
    registry.register(ImpactHelpHandler(view))
    registry.register(MethodologyHelpHandler(view))
    registry.register(MethodologyCommandsHelpHandler(view))
    
    return registry

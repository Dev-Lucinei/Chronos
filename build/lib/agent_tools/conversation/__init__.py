"""
Sistema de histórico e memória conversacional para o agent-tools-toolkit.

Este módulo implementa capacidades avançadas de gerenciamento de contexto conversacional,
incluindo resolução de referências, sumarização inteligente e tracking de entidades.
"""

from .models import (
    # Enums
    EntityType,
    ResolutionType,
    
    # Modelos principais
    Entity,
    HistoryEntry,
    Resolution,
    ResolvedText,
    ConversationContext,
    HistorySummary,
    OptimizationPlan,
    ConversationConfig,
    OptimizationResult,
    
    # Tipos auxiliares
    ConversationSession,
    EntityMap,
    HistorySegment
)

from .conversation_manager import ConversationManager
from .history_manager import HistoryManager
from .context_resolver import ContextResolver, ReferenceTracker, EntityExtractor

__all__ = [
    # Enums
    'EntityType',
    'ResolutionType',
    
    # Modelos principais
    'Entity',
    'HistoryEntry', 
    'Resolution',
    'ResolvedText',
    'ConversationContext',
    'HistorySummary',
    'OptimizationPlan',
    'ConversationConfig',
    'OptimizationResult',
    
    # Classes principais
    'ConversationManager',
    'HistoryManager',
    'ContextResolver',
    'ReferenceTracker',
    'EntityExtractor',
    
    # Tipos auxiliares
    'ConversationSession',
    'EntityMap',
    'HistorySegment'
]

__version__ = '1.0.0'
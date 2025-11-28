"""
Sistema de Otimização para Grandes Volumes de Dados.

Este módulo contém o sistema completo de otimização que detecta automaticamente
grandes volumes de dados e aplica estratégias apropriadas:

- DataVolumeManager: Coordenador central
- CacheManager: Sistema de cache híbrido
- ResourceMonitor: Monitoramento de recursos
- ProcessingStrategies: Estratégias de processamento
- OptimizationModels: Modelos de dados
- OptimizationConfig: Configurações
"""

from .manager import DataVolumeManager
from .cache import CacheManager
from .resource_monitor import ResourceMonitor
from .processing_strategies import ProcessingStrategy
from .models import (
    OptimizationConfig,
    DataContext,
    VolumeAnalysis,
    ProcessingResult,
    CacheEntry,
    PerformanceMetrics,
)
from .config import load_optimization_config

__all__ = [
    "DataVolumeManager",
    "CacheManager",
    "ResourceMonitor",
    "ProcessingStrategy",
    "OptimizationConfig",
    "DataContext",
    "VolumeAnalysis",
    "ProcessingResult",
    "CacheEntry",
    "PerformanceMetrics",
    "load_optimization_config",
]

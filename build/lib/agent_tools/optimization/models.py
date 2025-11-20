"""
Modelos de dados para o sistema de otimização de grandes volumes.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
import hashlib


class VolumeCategory(Enum):
    """Categorias de volume de dados baseadas em tamanho."""
    SMALL = "small"      # < 10k chars
    MEDIUM = "medium"    # 10k-50k chars  
    LARGE = "large"      # 50k-200k chars
    XLARGE = "xlarge"    # > 200k chars


class ProcessingType(Enum):
    """Tipos de estratégias de processamento disponíveis."""
    DIRECT = "direct"           # Processamento direto sem otimizações
    BATCH = "batch"             # Processamento em lotes
    STREAM = "stream"           # Processamento em stream
    SUMMARY = "summary"         # Sumarização inteligente
    HYBRID = "hybrid"           # Combinação de estratégias


class CacheStrategy(Enum):
    """Estratégias de cache disponíveis."""
    NONE = "none"               # Sem cache
    MEMORY = "memory"           # Cache em memória
    DISK = "disk"               # Cache em disco
    HYBRID = "hybrid"           # Cache híbrido (memória + disco)


@dataclass
class OptimizationConfig:
    """Configurações centralizadas para todas as otimizações."""
    
    # Limites de volume (em caracteres)
    small_volume_threshold: int = 10_000
    medium_volume_threshold: int = 50_000
    large_volume_threshold: int = 200_000
    
    # Configurações de lote
    default_batch_size: int = 10
    max_batch_size: int = 50
    min_batch_size: int = 2
    
    # Rate limiting
    api_calls_per_minute: int = 60
    api_calls_per_hour: int = 1000
    delay_between_calls: float = 1.0  # segundos
    
    # Cache
    cache_enabled: bool = True
    cache_ttl_hours: int = 24
    cache_max_size_mb: int = 100
    cache_directory: str = ".optimization_cache"
    
    # Streaming
    stream_chunk_size: int = 8192
    stream_overlap_size: int = 512
    
    # Sumarização
    summary_compression_ratio: float = 0.3
    preserve_code_blocks: bool = True
    preserve_imports: bool = True
    preserve_functions: bool = True
    
    # Performance
    max_concurrent_operations: int = 3
    operation_timeout_minutes: int = 10
    
    # Logging
    enable_performance_logging: bool = True
    log_cache_operations: bool = False


@dataclass
class DataContext:
    """Contexto de dados para análise de volume."""
    files: List[Path]
    total_size: int
    file_types: Dict[str, int]  # extensão -> contagem
    estimated_tokens: int
    processing_hints: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_cache_key(self) -> str:
        """Gera chave de cache baseada no conteúdo dos arquivos."""
        content_hash = hashlib.md5()
        
        # Hash baseado em caminhos e timestamps dos arquivos
        for file_path in sorted(self.files):
            if file_path.exists():
                stat = file_path.stat()
                content_hash.update(f"{file_path}:{stat.st_mtime}:{stat.st_size}".encode())
        
        return content_hash.hexdigest()


@dataclass
class ResourceRequirements:
    """Requisitos de recursos estimados para processamento."""
    estimated_memory_mb: int
    estimated_api_calls: int
    estimated_duration_minutes: int
    requires_streaming: bool = False
    requires_batching: bool = False
    requires_summarization: bool = False


@dataclass
class VolumeAnalysis:
    """Resultado da análise de volume de dados."""
    volume_category: VolumeCategory
    recommended_strategy: ProcessingType
    estimated_processing_time: int  # minutos
    resource_requirements: ResourceRequirements
    confidence_score: float  # 0.0 - 1.0
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    
    def should_use_cache(self) -> bool:
        """Determina se o resultado deve ser cacheado."""
        return (
            self.volume_category in [VolumeCategory.LARGE, VolumeCategory.XLARGE] and
            self.confidence_score > 0.7
        )


@dataclass
class BatchConfig:
    """Configuração para processamento em lotes."""
    batch_size: int
    overlap_size: int = 0
    parallel_processing: bool = False
    max_concurrent_batches: int = 3
    preserve_order: bool = True


@dataclass
class StreamConfig:
    """Configuração para processamento em stream."""
    chunk_size: int
    overlap_size: int
    buffer_size: int = 1024 * 1024  # 1MB
    preserve_context: bool = True


@dataclass
class SummaryConfig:
    """Configuração para sumarização."""
    compression_ratio: float
    preserve_code_blocks: bool = True
    preserve_imports: bool = True
    preserve_functions: bool = True
    preserve_classes: bool = True
    max_summary_length: int = 10000


@dataclass
class OptimizationPlan:
    """Plano de otimização selecionado para execução."""
    strategy: ProcessingType
    batch_config: Optional[BatchConfig] = None
    stream_config: Optional[StreamConfig] = None
    summary_config: Optional[SummaryConfig] = None
    cache_strategy: CacheStrategy = CacheStrategy.MEMORY
    estimated_duration: timedelta = field(default_factory=lambda: timedelta(minutes=5))
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_config_for_strategy(self) -> Optional[Union[BatchConfig, StreamConfig, SummaryConfig]]:
        """Retorna a configuração apropriada para a estratégia selecionada."""
        if self.strategy == ProcessingType.BATCH:
            return self.batch_config
        elif self.strategy == ProcessingType.STREAM:
            return self.stream_config
        elif self.strategy == ProcessingType.SUMMARY:
            return self.summary_config
        return None


@dataclass
class ProcessingResult:
    """Resultado do processamento otimizado."""
    processed_content: str
    original_size: int
    processed_size: int
    compression_ratio: float
    processing_time: float  # segundos
    strategy_used: ProcessingType
    cache_hit: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def size_reduction_percent(self) -> float:
        """Calcula a porcentagem de redução de tamanho."""
        if self.original_size == 0:
            return 0.0
        return ((self.original_size - self.processed_size) / self.original_size) * 100


@dataclass
class CacheEntry:
    """Entrada de cache com metadados."""
    key: str
    content: str
    size: int
    created_at: datetime
    last_accessed: datetime
    access_count: int = 0
    ttl_hours: int = 24
    
    def is_expired(self) -> bool:
        """Verifica se a entrada de cache expirou."""
        expiry_time = self.created_at + timedelta(hours=self.ttl_hours)
        return datetime.now() > expiry_time
    
    def touch(self) -> None:
        """Atualiza timestamp de último acesso."""
        self.last_accessed = datetime.now()
        self.access_count += 1


@dataclass
class PerformanceMetrics:
    """Métricas de performance do sistema de otimização."""
    total_operations: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    total_processing_time: float = 0.0  # segundos
    total_data_processed: int = 0  # bytes
    average_compression_ratio: float = 0.0
    api_calls_made: int = 0
    errors_encountered: int = 0
    
    @property
    def cache_hit_rate(self) -> float:
        """Calcula taxa de acerto do cache."""
        total_requests = self.cache_hits + self.cache_misses
        if total_requests == 0:
            return 0.0
        return (self.cache_hits / total_requests) * 100
    
    @property
    def average_processing_speed(self) -> float:
        """Calcula velocidade média de processamento em bytes/segundo."""
        if self.total_processing_time == 0:
            return 0.0
        return self.total_data_processed / self.total_processing_time


@dataclass
class CacheStats:
    """Estatísticas do sistema de cache."""
    total_entries: int = 0
    total_size_mb: float = 0.0
    hit_rate: float = 0.0
    expired_entries: int = 0
    memory_usage_mb: float = 0.0
    disk_usage_mb: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte estatísticas para dicionário."""
        return {
            "total_entries": self.total_entries,
            "total_size_mb": round(self.total_size_mb, 2),
            "hit_rate": round(self.hit_rate, 2),
            "expired_entries": self.expired_entries,
            "memory_usage_mb": round(self.memory_usage_mb, 2),
            "disk_usage_mb": round(self.disk_usage_mb, 2)
        }


@dataclass
class ResourceUsage:
    """Uso atual de recursos do sistema."""
    memory_usage_mb: float
    cpu_usage_percent: float
    active_operations: int
    api_calls_remaining: int
    cache_size_mb: float
    timestamp: datetime = field(default_factory=datetime.now)
    
    def is_resource_constrained(self, config: OptimizationConfig) -> bool:
        """Verifica se o sistema está com recursos limitados."""
        return (
            self.memory_usage_mb > 500 or  # Mais de 500MB de RAM
            self.cpu_usage_percent > 80 or  # Mais de 80% CPU
            self.active_operations >= config.max_concurrent_operations or
            self.api_calls_remaining < 10  # Menos de 10 chamadas restantes
        )

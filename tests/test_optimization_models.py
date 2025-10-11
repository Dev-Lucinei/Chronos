"""
Testes para os modelos de dados de otimização.
"""

from datetime import datetime, timedelta

from agent_tools.optimization_models import (
    OptimizationConfig, DataContext, VolumeCategory, ProcessingType,
    VolumeAnalysis, ResourceRequirements,
    ProcessingResult, CacheEntry, PerformanceMetrics
)


class TestOptimizationConfig:
    """Testes para OptimizationConfig."""

    def test_default_values(self):
        """Testa se os valores padrão estão corretos."""
        config = OptimizationConfig()

        assert config.small_volume_threshold == 10_000
        assert config.medium_volume_threshold == 50_000
        assert config.large_volume_threshold == 200_000
        assert config.default_batch_size == 10
        assert config.cache_enabled is True
        assert config.cache_ttl_hours == 24

    def test_custom_values(self):
        """Testa configuração com valores customizados."""
        config = OptimizationConfig(
            small_volume_threshold=5000,
            cache_enabled=False,
            default_batch_size=20
        )

        assert config.small_volume_threshold == 5000
        assert config.cache_enabled is False
        assert config.default_batch_size == 20


class TestDataContext:
    """Testes para DataContext."""
    
    def test_creation(self, temp_dir):
        """Testa criação de DataContext."""
        test_file = temp_dir / "test.py"
        test_file.write_text("print('hello')")
        
        context = DataContext(
            files=[test_file],
            total_size=100,
            file_types={'.py': 1},
            estimated_tokens=25
        )
        
        assert len(context.files) == 1
        assert context.total_size == 100
        assert context.file_types['.py'] == 1
        assert context.estimated_tokens == 25
        assert isinstance(context.created_at, datetime)
    
    def test_cache_key_generation(self, temp_dir):
        """Testa geração de chave de cache."""
        test_file = temp_dir / "test.py"
        test_file.write_text("print('hello')")
        
        context = DataContext(
            files=[test_file],
            total_size=100,
            file_types={'.py': 1},
            estimated_tokens=25
        )
        
        cache_key = context.get_cache_key()
        assert isinstance(cache_key, str)
        assert len(cache_key) == 32  # MD5 hash length
        
        # Mesmo contexto deve gerar mesma chave
        cache_key2 = context.get_cache_key()
        assert cache_key == cache_key2
    
    def test_cache_key_different_files(self, temp_dir):
        """Testa que arquivos diferentes geram chaves diferentes."""
        file1 = temp_dir / "test1.py"
        file1.write_text("print('hello')")
        
        file2 = temp_dir / "test2.py"
        file2.write_text("print('world')")
        
        context1 = DataContext(files=[file1], total_size=100, file_types={'.py': 1}, estimated_tokens=25)
        context2 = DataContext(files=[file2], total_size=100, file_types={'.py': 1}, estimated_tokens=25)
        
        assert context1.get_cache_key() != context2.get_cache_key()


class TestVolumeAnalysis:
    """Testes para VolumeAnalysis."""
    
    def test_creation(self):
        """Testa criação de VolumeAnalysis."""
        requirements = ResourceRequirements(
            estimated_memory_mb=100,
            estimated_api_calls=5,
            estimated_duration_minutes=10
        )
        
        analysis = VolumeAnalysis(
            volume_category=VolumeCategory.MEDIUM,
            recommended_strategy=ProcessingType.BATCH,
            estimated_processing_time=5,
            resource_requirements=requirements,
            confidence_score=0.8
        )
        
        assert analysis.volume_category == VolumeCategory.MEDIUM
        assert analysis.recommended_strategy == ProcessingType.BATCH
        assert analysis.estimated_processing_time == 5
        assert analysis.confidence_score == 0.8
        assert isinstance(analysis.analysis_timestamp, datetime)
    
    def test_should_use_cache(self):
        """Testa lógica de decisão de cache."""
        requirements = ResourceRequirements(
            estimated_memory_mb=100,
            estimated_api_calls=5,
            estimated_duration_minutes=10
        )
        
        # Deve usar cache para volumes grandes com alta confiança
        analysis_cache = VolumeAnalysis(
            volume_category=VolumeCategory.LARGE,
            recommended_strategy=ProcessingType.BATCH,
            estimated_processing_time=5,
            resource_requirements=requirements,
            confidence_score=0.8
        )
        assert analysis_cache.should_use_cache() is True
        
        # Não deve usar cache para volumes pequenos
        analysis_no_cache = VolumeAnalysis(
            volume_category=VolumeCategory.SMALL,
            recommended_strategy=ProcessingType.DIRECT,
            estimated_processing_time=1,
            resource_requirements=requirements,
            confidence_score=0.9
        )
        assert analysis_no_cache.should_use_cache() is False
        
        # Não deve usar cache com baixa confiança
        analysis_low_confidence = VolumeAnalysis(
            volume_category=VolumeCategory.LARGE,
            recommended_strategy=ProcessingType.BATCH,
            estimated_processing_time=5,
            resource_requirements=requirements,
            confidence_score=0.5
        )
        assert analysis_low_confidence.should_use_cache() is False


class TestProcessingResult:
    """Testes para ProcessingResult."""
    
    def test_creation(self):
        """Testa criação de ProcessingResult."""
        result = ProcessingResult(
            processed_content="Processed content",
            original_size=1000,
            processed_size=600,
            compression_ratio=0.6,
            processing_time=2.5,
            strategy_used=ProcessingType.SUMMARY
        )
        
        assert result.processed_content == "Processed content"
        assert result.original_size == 1000
        assert result.processed_size == 600
        assert result.compression_ratio == 0.6
        assert result.processing_time == 2.5
        assert result.strategy_used == ProcessingType.SUMMARY
        assert isinstance(result.created_at, datetime)
    
    def test_size_reduction_percent(self):
        """Testa cálculo de porcentagem de redução."""
        result = ProcessingResult(
            processed_content="content",
            original_size=1000,
            processed_size=600,
            compression_ratio=0.6,
            processing_time=1.0,
            strategy_used=ProcessingType.SUMMARY
        )
        
        assert result.size_reduction_percent == 40.0  # (1000-600)/1000 * 100
        
        # Teste com tamanho original zero
        result_zero = ProcessingResult(
            processed_content="content",
            original_size=0,
            processed_size=100,
            compression_ratio=0.0,
            processing_time=1.0,
            strategy_used=ProcessingType.DIRECT
        )
        
        assert result_zero.size_reduction_percent == 0.0


class TestCacheEntry:
    """Testes para CacheEntry."""
    
    def test_creation(self):
        """Testa criação de CacheEntry."""
        now = datetime.now()
        entry = CacheEntry(
            key="test_key",
            content="test content",
            size=100,
            created_at=now,
            last_accessed=now,
            ttl_hours=24
        )
        
        assert entry.key == "test_key"
        assert entry.content == "test content"
        assert entry.size == 100
        assert entry.created_at == now
        assert entry.last_accessed == now
        assert entry.ttl_hours == 24
        assert entry.access_count == 0
    
    def test_is_expired(self):
        """Testa verificação de expiração."""
        # Entrada não expirada
        recent_time = datetime.now() - timedelta(hours=1)
        entry_fresh = CacheEntry(
            key="fresh",
            content="content",
            size=100,
            created_at=recent_time,
            last_accessed=recent_time,
            ttl_hours=24
        )
        assert entry_fresh.is_expired() is False
        
        # Entrada expirada
        old_time = datetime.now() - timedelta(hours=25)
        entry_expired = CacheEntry(
            key="expired",
            content="content",
            size=100,
            created_at=old_time,
            last_accessed=old_time,
            ttl_hours=24
        )
        assert entry_expired.is_expired() is True
    
    def test_touch(self):
        """Testa atualização de acesso."""
        entry = CacheEntry(
            key="test",
            content="content",
            size=100,
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            ttl_hours=24
        )
        
        original_access_time = entry.last_accessed
        original_count = entry.access_count
        
        entry.touch()
        
        assert entry.last_accessed > original_access_time
        assert entry.access_count == original_count + 1


class TestPerformanceMetrics:
    """Testes para PerformanceMetrics."""
    
    def test_cache_hit_rate(self):
        """Testa cálculo de taxa de acerto do cache."""
        metrics = PerformanceMetrics(
            cache_hits=7,
            cache_misses=3
        )
        
        assert metrics.cache_hit_rate == 70.0  # 7/(7+3) * 100
        
        # Teste sem requisições
        empty_metrics = PerformanceMetrics()
        assert empty_metrics.cache_hit_rate == 0.0
    
    def test_average_processing_speed(self):
        """Testa cálculo de velocidade média de processamento."""
        metrics = PerformanceMetrics(
            total_processing_time=10.0,  # 10 segundos
            total_data_processed=1000     # 1000 bytes
        )
        
        assert metrics.average_processing_speed == 100.0  # 1000/10 bytes/segundo
        
        # Teste sem tempo de processamento
        no_time_metrics = PerformanceMetrics(total_data_processed=1000)
        assert no_time_metrics.average_processing_speed == 0.0
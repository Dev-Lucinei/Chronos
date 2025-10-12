"""
Testes para o CacheManager do sistema de otimização.
"""

import pytest
import tempfile
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from agent_tools.cache_manager import CacheManager
from agent_tools.optimization_models import (
    OptimizationConfig, ProcessingResult, DataContext, ProcessingType
)


@pytest.fixture
def temp_cache_dir():
    """Cria diretório temporário para testes de cache."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def config(temp_cache_dir):
    """Configuração de teste com cache habilitado."""
    return OptimizationConfig(
        cache_enabled=True,
        cache_directory=temp_cache_dir,
        cache_ttl_hours=1,
        cache_max_size_mb=10
    )


@pytest.fixture
def cache_manager(config):
    """Instância do CacheManager para testes."""
    return CacheManager(config)


@pytest.fixture
def sample_result():
    """Resultado de processamento de exemplo."""
    return ProcessingResult(
        processed_content="conteúdo processado",
        original_size=1000,
        processed_size=500,
        compression_ratio=0.5,
        processing_time=2.5,
        strategy_used=ProcessingType.SUMMARY,
        cache_hit=False
    )


@pytest.fixture
def sample_data_context():
    """Contexto de dados de exemplo."""
    return DataContext(
        files=[Path("test1.py"), Path("test2.py")],
        total_size=2000,
        file_types={"py": 2},
        estimated_tokens=500
    )


class TestCacheManager:
    """Testes para a classe CacheManager."""
    
    def test_cache_disabled(self, temp_cache_dir):
        """Testa comportamento quando cache está desabilitado."""
        config = OptimizationConfig(cache_enabled=False)
        cache_manager = CacheManager(config)
        
        result = ProcessingResult(
            processed_content="test",
            original_size=100,
            processed_size=50,
            compression_ratio=0.5,
            processing_time=1.0,
            strategy_used=ProcessingType.DIRECT
        )
        
        # Armazenar não deve fazer nada
        cache_manager.store_result("test_key", result)
        
        # Recuperar deve retornar None
        cached = cache_manager.get_cached_result("test_key")
        assert cached is None
    
    def test_memory_cache_store_and_retrieve(self, cache_manager, sample_result):
        """Testa armazenamento e recuperação do cache em memória."""
        cache_key = "test_memory_key"
        
        # Armazenar resultado
        cache_manager.store_result(cache_key, sample_result)
        
        # Recuperar resultado
        cached_result = cache_manager.get_cached_result(cache_key)
        
        assert cached_result is not None
        assert cached_result.processed_content == sample_result.processed_content
        assert cached_result.original_size == sample_result.original_size
        assert cached_result.strategy_used == sample_result.strategy_used
    
    def test_disk_cache_store_and_retrieve(self, cache_manager, sample_result):
        """Testa armazenamento e recuperação do cache em disco."""
        cache_key = "test_disk_key"
        
        # Armazenar resultado
        cache_manager.store_result(cache_key, sample_result)
        
        # Limpar cache em memória para forçar leitura do disco
        cache_manager._memory_cache.clear()
        
        # Recuperar resultado (deve vir do disco)
        cached_result = cache_manager.get_cached_result(cache_key)
        
        assert cached_result is not None
        assert cached_result.processed_content == sample_result.processed_content
        assert cached_result.original_size == sample_result.original_size
    
    def test_cache_key_generation(self, cache_manager, sample_data_context):
        """Testa geração de chaves de cache."""
        cache_key = cache_manager.generate_cache_key(sample_data_context)
        
        assert isinstance(cache_key, str)
        assert len(cache_key) == 32  # MD5 hash length
        
        # Mesmo contexto deve gerar mesma chave
        cache_key2 = cache_manager.generate_cache_key(sample_data_context)
        assert cache_key == cache_key2
    
    def test_content_hash_generation(self, cache_manager):
        """Testa geração de hash de conteúdo."""
        content = "conteúdo de teste"
        hash1 = cache_manager.generate_content_hash(content)
        hash2 = cache_manager.generate_content_hash(content)
        
        assert hash1 == hash2
        assert len(hash1) == 32  # MD5 hash length
        
        # Conteúdo diferente deve gerar hash diferente
        hash3 = cache_manager.generate_content_hash("conteúdo diferente")
        assert hash1 != hash3
    
    def test_cache_expiration(self, temp_cache_dir, sample_result):
        """Testa expiração de entradas de cache."""
        # Configurar TTL muito baixo
        config = OptimizationConfig(
            cache_enabled=True,
            cache_directory=temp_cache_dir,
            cache_ttl_hours=0.001  # ~3.6 segundos
        )
        cache_manager = CacheManager(config)
        
        cache_key = "test_expiration_key"
        cache_manager.store_result(cache_key, sample_result)
        
        # Deve estar disponível imediatamente
        cached = cache_manager.get_cached_result(cache_key)
        assert cached is not None
        
        # Simular expiração modificando timestamp
        if cache_key in cache_manager._memory_cache:
            entry = cache_manager._memory_cache[cache_key]
            entry.created_at = datetime.now() - timedelta(hours=1)
        
        # Agora deve estar expirado
        cached = cache_manager.get_cached_result(cache_key)
        assert cached is None
    
    def test_cache_invalidation(self, cache_manager, sample_result):
        """Testa invalidação de cache."""
        # Armazenar múltiplas entradas
        keys = ["key1", "key2", "test_key3"]
        for key in keys:
            cache_manager.store_result(key, sample_result)
        
        # Verificar que estão armazenadas
        for key in keys:
            assert cache_manager.get_cached_result(key) is not None
        
        # Invalidar todas
        invalidated = cache_manager.invalidate_cache("*")
        assert invalidated == len(keys)
        
        # Verificar que foram removidas
        for key in keys:
            assert cache_manager.get_cached_result(key) is None
    
    def test_cache_invalidation_pattern(self, cache_manager, sample_result):
        """Testa invalidação com padrão específico."""
        # Armazenar entradas com diferentes prefixos
        keys = ["test_1", "test_2", "other_1", "other_2"]
        for key in keys:
            cache_manager.store_result(key, sample_result)
        
        # Invalidar apenas entradas que começam com "test_"
        invalidated = cache_manager.invalidate_cache("test_*")
        assert invalidated == 2
        
        # Verificar que apenas as corretas foram removidas
        assert cache_manager.get_cached_result("test_1") is None
        assert cache_manager.get_cached_result("test_2") is None
        assert cache_manager.get_cached_result("other_1") is not None
        assert cache_manager.get_cached_result("other_2") is not None
    
    def test_cache_stats(self, cache_manager, sample_result):
        """Testa coleta de estatísticas do cache."""
        # Cache vazio inicialmente
        stats = cache_manager.get_cache_stats()
        assert stats.total_entries == 0
        assert stats.memory_usage_mb == 0.0
        
        # Adicionar algumas entradas
        for i in range(3):
            cache_manager.store_result(f"key_{i}", sample_result)
        
        # Verificar estatísticas atualizadas
        stats = cache_manager.get_cache_stats()
        assert stats.total_entries >= 3  # Pode ter entradas em disco também
        assert stats.memory_usage_mb > 0.0
    
    def test_cleanup_expired_entries(self, cache_manager, sample_result):
        """Testa limpeza de entradas expiradas."""
        cache_key = "test_cleanup_key"
        cache_manager.store_result(cache_key, sample_result)
        
        # Simular expiração
        if cache_key in cache_manager._memory_cache:
            entry = cache_manager._memory_cache[cache_key]
            entry.created_at = datetime.now() - timedelta(hours=25)  # Mais que TTL padrão
        
        # Executar limpeza
        removed = cache_manager.cleanup_expired_entries()
        assert removed >= 1
        
        # Verificar que entrada foi removida
        assert cache_manager.get_cached_result(cache_key) is None
    
    def test_memory_limit_enforcement(self, temp_cache_dir, sample_result):
        """Testa aplicação de limites de memória."""
        # Configurar limite muito baixo
        config = OptimizationConfig(
            cache_enabled=True,
            cache_directory=temp_cache_dir,
            cache_max_size_mb=0.001  # 1KB
        )
        cache_manager = CacheManager(config)
        
        # Adicionar muitas entradas para exceder limite
        for i in range(10):
            cache_manager.store_result(f"key_{i}", sample_result)
        
        # Verificar que nem todas as entradas estão em memória
        memory_entries = len(cache_manager._memory_cache)
        assert memory_entries < 10  # Algumas devem ter sido removidas
    
    def test_cache_promotion_from_disk_to_memory(self, cache_manager, sample_result):
        """Testa promoção de cache do disco para memória."""
        cache_key = "test_promotion_key"
        
        # Armazenar resultado
        cache_manager.store_result(cache_key, sample_result)
        
        # Limpar cache em memória
        cache_manager._memory_cache.clear()
        
        # Recuperar (deve vir do disco e ser promovido para memória)
        cached_result = cache_manager.get_cached_result(cache_key)
        assert cached_result is not None
        
        # Verificar que foi promovido para memória
        assert cache_key in cache_manager._memory_cache


if __name__ == "__main__":
    pytest.main([__file__])
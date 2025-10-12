"""
Testes para o gerenciador de cache.
"""

import pytest
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch, MagicMock

from agent_tools.cache_manager import CacheManager
from agent_tools.optimization_models import OptimizationConfig, CacheEntry


class TestCacheManager:
    """Testes para CacheManager."""
    
    @pytest.fixture
    def cache_manager(self, temp_dir):
        """Fixture que cria um CacheManager para testes."""
        config = OptimizationConfig(
            cache_directory=str(temp_dir / "test_cache"),
            cache_enabled=True,
            cache_ttl_hours=1,
            cache_max_size_mb=10
        )
        return CacheManager(config)
    
    def test_initialization(self, cache_manager, temp_dir):
        """Testa inicialização do CacheManager."""
        assert cache_manager.config.cache_enabled is True
        assert cache_manager.cache_dir.exists()
        assert len(cache_manager._memory_cache) == 0
    
    def test_store_and_get_result(self, cache_manager):
        """Testa armazenamento e recuperação de resultado."""
        cache_key = "test_key"
        test_data = "Test cached data"
        
        # Armazenar
        cache_manager.store_result(cache_key, test_data)
        
        # Recuperar
        cached_result = cache_manager.get_cached_result(cache_key)
        
        assert cached_result == test_data
    
    def test_cache_miss(self, cache_manager):
        """Testa cache miss."""
        result = cache_manager.get_cached_result("nonexistent_key")
        assert result is None
    
    def test_cache_expiration(self, cache_manager):
        """Testa expiração de cache."""
        cache_key = "expiring_key"
        test_data = "Expiring data"
        
        # Criar entrada com TTL muito baixo manualmente
        from agent_tools.optimization_models import CacheEntry
        from datetime import datetime, timedelta
        
        expired_entry = CacheEntry(
            key=cache_key,
            content=test_data,
            size=len(test_data),
            created_at=datetime.now() - timedelta(hours=25),  # Criado há 25 horas
            last_accessed=datetime.now() - timedelta(hours=25),
            ttl_hours=24  # TTL de 24 horas, então está expirado
        )
        
        # Adicionar diretamente ao cache em memória
        cache_manager._memory_cache[cache_key] = expired_entry
        
        # Deve retornar None pois está expirado
        result = cache_manager.get_cached_result(cache_key)
        assert result is None
    
    def test_generate_cache_key(self, cache_manager):
        """Testa geração de chave de cache."""
        content1 = "Hello World"
        content2 = "Hello World"
        content3 = "Different content"
        
        key1 = cache_manager.generate_cache_key(content1)
        key2 = cache_manager.generate_cache_key(content2)
        key3 = cache_manager.generate_cache_key(content3)
        
        # Mesmo conteúdo deve gerar mesma chave
        assert key1 == key2
        # Conteúdo diferente deve gerar chave diferente
        assert key1 != key3
        # Chaves devem ser strings MD5 (32 caracteres)
        assert len(key1) == 32
        assert isinstance(key1, str)
    
    def test_generate_cache_key_with_context(self, cache_manager):
        """Testa geração de chave com contexto."""
        content = "Same content"
        context1 = {"param": "value1"}
        context2 = {"param": "value2"}
        
        key1 = cache_manager.generate_cache_key(content, context1)
        key2 = cache_manager.generate_cache_key(content, context2)
        
        # Mesmo conteúdo com contexto diferente deve gerar chaves diferentes
        assert key1 != key2
    
    def test_invalidate_cache_all(self, cache_manager):
        """Testa invalidação completa do cache."""
        # Armazenar alguns itens
        cache_manager.store_result("key1", "data1")
        cache_manager.store_result("key2", "data2")
        cache_manager.store_result("key3", "data3")
        
        # Invalidar tudo
        removed_count = cache_manager.invalidate_cache()
        
        assert removed_count == 3
        assert cache_manager.get_cached_result("key1") is None
        assert cache_manager.get_cached_result("key2") is None
        assert cache_manager.get_cached_result("key3") is None
    
    def test_invalidate_cache_pattern(self, cache_manager):
        """Testa invalidação por padrão."""
        # Armazenar alguns itens
        cache_manager.store_result("user_123", "user data")
        cache_manager.store_result("user_456", "user data")
        cache_manager.store_result("project_789", "project data")
        
        # Invalidar apenas itens com "user"
        removed_count = cache_manager.invalidate_cache("user")
        
        assert removed_count == 2
        assert cache_manager.get_cached_result("user_123") is None
        assert cache_manager.get_cached_result("user_456") is None
        assert cache_manager.get_cached_result("project_789") == "project data"
    
    def test_get_cache_stats(self, cache_manager):
        """Testa obtenção de estatísticas do cache."""
        # Cache vazio
        stats = cache_manager.get_cache_stats()
        assert stats.total_entries == 0
        assert stats.hit_rate == 0.0
        
        # Adicionar alguns itens
        cache_manager.store_result("key1", "data1")
        cache_manager.store_result("key2", "data2")
        
        # Fazer algumas consultas
        cache_manager.get_cached_result("key1")  # hit
        cache_manager.get_cached_result("key1")  # hit
        cache_manager.get_cached_result("key3")  # miss
        
        stats = cache_manager.get_cache_stats()
        assert stats.total_entries == 2
        assert abs(stats.hit_rate - 66.67) < 0.1  # 2 hits de 3 tentativas
    
    def test_cleanup_expired(self, cache_manager):
        """Testa limpeza de entradas expiradas."""
        from agent_tools.optimization_models import CacheEntry
        from datetime import datetime, timedelta
        
        # Adicionar entrada expirada manualmente
        expired_entry = CacheEntry(
            key="expired_key",
            content="expired_data",
            size=12,
            created_at=datetime.now() - timedelta(hours=25),
            last_accessed=datetime.now() - timedelta(hours=25),
            ttl_hours=24
        )
        cache_manager._memory_cache["expired_key"] = expired_entry
        
        # Adicionar entrada válida
        cache_manager.store_result("valid_key", "data", ttl=24)
        
        # Executar limpeza
        removed_count = cache_manager.cleanup_expired()
        
        assert removed_count == 1
        assert cache_manager.get_cached_result("expired_key") is None
        assert cache_manager.get_cached_result("valid_key") == "data"
    
    def test_optimize_cache(self, cache_manager):
        """Testa otimização do cache."""
        # Configurar limite baixo para forçar otimização
        cache_manager.config.cache_max_size_mb = 0.001  # 1KB
        
        # Adicionar muitos itens para exceder o limite
        for i in range(10):
            large_data = "x" * 1000  # 1KB cada
            cache_manager.store_result(f"key_{i}", large_data)
        
        # Otimizar cache
        cache_manager.optimize_cache()
        
        # Verificar que alguns itens foram removidos
        stats = cache_manager.get_cache_stats()
        assert stats.total_entries < 10
    
    def test_disk_persistence(self, cache_manager):
        """Testa persistência em disco."""
        cache_key = "persistent_key"
        test_data = "Persistent data"
        
        # Armazenar
        cache_manager.store_result(cache_key, test_data)
        
        # Verificar que arquivo foi criado no disco
        cache_file = cache_manager.cache_dir / f"{cache_key}.cache"
        assert cache_file.exists()
        
        # Limpar cache em memória
        cache_manager._memory_cache.clear()
        
        # Deve ainda conseguir recuperar do disco
        result = cache_manager.get_cached_result(cache_key)
        assert result == test_data
    
    def test_cache_disabled(self, temp_dir):
        """Testa comportamento com cache desabilitado."""
        config = OptimizationConfig(
            cache_directory=str(temp_dir / "disabled_cache"),
            cache_enabled=False
        )
        cache_manager = CacheManager(config)
        
        # Tentar armazenar (deve ser ignorado)
        cache_manager.store_result("key", "data")
        
        # Não deve encontrar nada
        result = cache_manager.get_cached_result("key")
        assert result is None
    
    def test_serialization_json(self, cache_manager):
        """Testa serialização de dados JSON."""
        test_data = {"key": "value", "number": 42, "list": [1, 2, 3]}
        cache_key = "json_key"
        
        cache_manager.store_result(cache_key, test_data)
        result = cache_manager.get_cached_result(cache_key)
        
        assert result == test_data
    
    def test_serialization_string(self, cache_manager):
        """Testa serialização de strings simples."""
        test_data = "Simple string data"
        cache_key = "string_key"
        
        cache_manager.store_result(cache_key, test_data)
        result = cache_manager.get_cached_result(cache_key)
        
        assert result == test_data
    
    def test_serialization_complex_object(self, cache_manager):
        """Testa serialização de objetos complexos via pickle."""
        # Usar um objeto mais simples que pode ser serializado
        test_data = {"complex": True, "nested": {"value": "test_value"}}
        cache_key = "object_key"
        
        cache_manager.store_result(cache_key, test_data)
        result = cache_manager.get_cached_result(cache_key)
        
        assert isinstance(result, dict)
        assert result["nested"]["value"] == "test_value"
    
    def test_cache_entry_touch(self, cache_manager):
        """Testa atualização de acesso de entrada."""
        cache_key = "touch_key"
        test_data = "Touch test data"
        
        # Armazenar
        cache_manager.store_result(cache_key, test_data)
        
        # Acessar múltiplas vezes
        cache_manager.get_cached_result(cache_key)
        cache_manager.get_cached_result(cache_key)
        cache_manager.get_cached_result(cache_key)
        
        # Verificar que contador de acesso foi atualizado
        entry = cache_manager._memory_cache[cache_key]
        assert entry.access_count == 3
    
    @patch('agent_tools.cache_manager.logging')
    def test_error_handling(self, mock_logging, cache_manager):
        """Testa tratamento de erros."""
        # Primeiro armazenar um item válido
        cache_manager.store_result("valid_key", "valid_data")
        
        # Simular erro na deserialização modificando o conteúdo para ser inválido
        entry = cache_manager._memory_cache["valid_key"]
        entry.content = "invalid_pickle_data_gASV"  # Conteúdo inválido que parece pickle
        
        # Deve retornar o conteúdo como string quando falha a deserialização
        result = cache_manager.get_cached_result("valid_key")
        assert result == "invalid_pickle_data_gASV"
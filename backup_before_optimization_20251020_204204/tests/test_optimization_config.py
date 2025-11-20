"""
Testes para o gerenciamento de configuração de otimização.
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, mock_open

from agent_tools.optimization.config import (
    load_optimization_config, save_optimization_config, 
    validate_config, get_default_config, merge_configs
)
from agent_tools.optimization.models import OptimizationConfig


class TestLoadOptimizationConfig:
    """Testes para carregamento de configuração."""
    
    def test_load_default_config(self):
        """Testa carregamento da configuração padrão quando arquivo não existe."""
        with patch('builtins.open', side_effect=FileNotFoundError):
            config = load_optimization_config("nonexistent.json")
            
            assert isinstance(config, OptimizationConfig)
            assert config.small_volume_threshold == 10_000
            assert config.cache_enabled is True
    
    def test_load_valid_config(self):
        """Testa carregamento de configuração válida."""
        config_data = {
            "volume_thresholds": {
                "small": 5000,
                "medium": 25000,
                "large": 100000
            },
            "cache": {
                "enabled": False,
                "ttl_hours": 12
            },
            "batch_processing": {
                "default_size": 15
            }
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(config_data))):
            config = load_optimization_config("test.json")
            
            assert config.small_volume_threshold == 5000
            assert config.medium_volume_threshold == 25000
            assert config.large_volume_threshold == 100000
            assert config.cache_enabled is False
            assert config.cache_ttl_hours == 12
            assert config.default_batch_size == 15
    
    def test_load_invalid_json(self):
        """Testa comportamento com JSON inválido."""
        with patch('builtins.open', mock_open(read_data="invalid json")):
            config = load_optimization_config("invalid.json")
            
            # Deve retornar configuração padrão
            assert isinstance(config, OptimizationConfig)
            assert config.small_volume_threshold == 10_000
    
    def test_load_partial_config(self):
        """Testa carregamento de configuração parcial."""
        partial_config = {
            "volume_thresholds": {
                "small": 8000
            }
        }
        
        with patch('builtins.open', mock_open(read_data=json.dumps(partial_config))):
            config = load_optimization_config("partial.json")
            
            # Valores especificados devem ser usados
            assert config.small_volume_threshold == 8000
            # Valores não especificados devem usar padrão
            assert config.medium_volume_threshold == 50_000
            assert config.cache_enabled is True


class TestSaveOptimizationConfig:
    """Testes para salvamento de configuração."""
    
    def test_save_config_success(self, temp_dir):
        """Testa salvamento bem-sucedido de configuração."""
        config = OptimizationConfig(
            small_volume_threshold=5000,
            cache_enabled=False,
            default_batch_size=20
        )
        
        config_path = temp_dir / "test_config.json"
        result = save_optimization_config(config, str(config_path))
        
        assert result is True
        assert config_path.exists()
        
        # Verificar conteúdo salvo
        with open(config_path, 'r') as f:
            saved_data = json.load(f)
        
        assert saved_data["volume_thresholds"]["small"] == 5000
        assert saved_data["cache"]["enabled"] is False
        assert saved_data["batch_processing"]["default_size"] == 20
    
    def test_save_config_failure(self):
        """Testa falha no salvamento."""
        config = OptimizationConfig()
        
        with patch('builtins.open', side_effect=PermissionError):
            result = save_optimization_config(config, "/invalid/path.json")
            assert result is False


class TestValidateConfig:
    """Testes para validação de configuração."""
    
    def test_valid_config(self):
        """Testa validação de configuração válida."""
        config = OptimizationConfig()
        is_valid, errors = validate_config(config)
        
        assert is_valid is True
        assert len(errors) == 0
    
    def test_invalid_volume_thresholds(self):
        """Testa validação com limites de volume inválidos."""
        config = OptimizationConfig(
            small_volume_threshold=100000,  # Maior que medium
            medium_volume_threshold=50000,
            large_volume_threshold=25000    # Menor que medium
        )
        
        is_valid, errors = validate_config(config)
        
        assert is_valid is False
        assert len(errors) >= 2
        assert any("small_volume_threshold deve ser menor" in error for error in errors)
        assert any("medium_volume_threshold deve ser menor" in error for error in errors)
    
    def test_invalid_batch_sizes(self):
        """Testa validação com tamanhos de lote inválidos."""
        config = OptimizationConfig(
            min_batch_size=20,
            default_batch_size=10,  # Menor que min
            max_batch_size=5        # Menor que default
        )
        
        is_valid, errors = validate_config(config)
        
        assert is_valid is False
        assert any("min_batch_size não pode ser maior" in error for error in errors)
        assert any("default_batch_size não pode ser maior" in error for error in errors)
    
    def test_invalid_rate_limiting(self):
        """Testa validação com rate limiting inválido."""
        config = OptimizationConfig(
            api_calls_per_minute=0,
            api_calls_per_hour=-10
        )
        
        is_valid, errors = validate_config(config)
        
        assert is_valid is False
        assert any("api_calls_per_minute deve ser positivo" in error for error in errors)
        assert any("api_calls_per_hour deve ser positivo" in error for error in errors)
    
    def test_invalid_cache_config(self):
        """Testa validação com configuração de cache inválida."""
        config = OptimizationConfig(
            cache_ttl_hours=0,
            cache_max_size_mb=-50
        )
        
        is_valid, errors = validate_config(config)
        
        assert is_valid is False
        assert any("cache_ttl_hours deve ser positivo" in error for error in errors)
        assert any("cache_max_size_mb deve ser positivo" in error for error in errors)
    
    def test_invalid_compression_ratio(self):
        """Testa validação com ratio de compressão inválido."""
        config = OptimizationConfig(
            summary_compression_ratio=1.5  # Deve estar entre 0.0 e 1.0
        )
        
        is_valid, errors = validate_config(config)
        
        assert is_valid is False
        assert any("summary_compression_ratio deve estar entre 0.0 e 1.0" in error for error in errors)


class TestGetDefaultConfig:
    """Testes para obtenção de configuração padrão."""
    
    def test_get_default_config(self):
        """Testa obtenção de configuração padrão."""
        config = get_default_config()
        
        assert isinstance(config, OptimizationConfig)
        assert config.small_volume_threshold == 10_000
        assert config.medium_volume_threshold == 50_000
        assert config.large_volume_threshold == 200_000
        assert config.cache_enabled is True


class TestMergeConfigs:
    """Testes para mesclagem de configurações."""
    
    def test_merge_configs(self):
        """Testa mesclagem de configurações."""
        base_config = OptimizationConfig(
            small_volume_threshold=10000,
            cache_enabled=True,
            default_batch_size=10
        )
        
        override_config = {
            "volume_thresholds": {
                "small": 5000
            },
            "cache": {
                "enabled": False
            }
        }
        
        merged_config = merge_configs(base_config, override_config)
        
        # Valores sobrescritos
        assert merged_config.small_volume_threshold == 5000
        assert merged_config.cache_enabled is False
        
        # Valores não sobrescritos mantidos
        assert merged_config.default_batch_size == 10
        assert merged_config.medium_volume_threshold == 50_000  # Padrão
    
    def test_merge_nested_configs(self):
        """Testa mesclagem de configurações aninhadas."""
        base_config = OptimizationConfig()
        
        override_config = {
            "batch_processing": {
                "default_size": 25,
                "max_size": 100
            }
        }
        
        merged_config = merge_configs(base_config, override_config)
        
        assert merged_config.default_batch_size == 25
        assert merged_config.max_batch_size == 100
        # Outros valores de batch_processing devem manter padrão
        assert merged_config.min_batch_size == 2  # Valor padrão
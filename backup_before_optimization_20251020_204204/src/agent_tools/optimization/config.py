"""
Carregamento e gerenciamento de configurações de otimização.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
import logging

from .models import OptimizationConfig, CacheStrategy, ProcessingType


def load_optimization_config(config_path: Optional[str] = None) -> OptimizationConfig:
    """
    Carrega configurações de otimização do arquivo JSON.
    
    Args:
        config_path: Caminho para o arquivo de configuração. Se None, usa o padrão.
        
    Returns:
        OptimizationConfig: Configurações carregadas ou padrão em caso de erro.
    """
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'optimization_config.json')
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
        
        return _create_config_from_dict(config_data)
        
    except FileNotFoundError:
        logging.warning(f"Arquivo de configuração não encontrado: {config_path}. Usando configurações padrão.")
        return OptimizationConfig()
    except json.JSONDecodeError as e:
        logging.error(f"Erro ao parsear arquivo de configuração: {e}. Usando configurações padrão.")
        return OptimizationConfig()
    except Exception as e:
        logging.error(f"Erro inesperado ao carregar configurações: {e}. Usando configurações padrão.")
        return OptimizationConfig()


def _create_config_from_dict(config_data: Dict[str, Any]) -> OptimizationConfig:
    """
    Cria OptimizationConfig a partir de dicionário de configurações.
    
    Args:
        config_data: Dicionário com dados de configuração.
        
    Returns:
        OptimizationConfig: Configurações criadas.
    """
    # Extrair configurações com valores padrão
    volume_thresholds = config_data.get('volume_thresholds', {})
    batch_processing = config_data.get('batch_processing', {})
    rate_limiting = config_data.get('rate_limiting', {})
    cache = config_data.get('cache', {})
    streaming = config_data.get('streaming', {})
    summarization = config_data.get('summarization', {})
    performance = config_data.get('performance', {})
    
    return OptimizationConfig(
        # Limites de volume
        small_volume_threshold=volume_thresholds.get('small', 10_000),
        medium_volume_threshold=volume_thresholds.get('medium', 50_000),
        large_volume_threshold=volume_thresholds.get('large', 200_000),
        
        # Configurações de lote
        default_batch_size=batch_processing.get('default_size', 10),
        max_batch_size=batch_processing.get('max_size', 50),
        min_batch_size=batch_processing.get('min_size', 2),
        
        # Rate limiting
        api_calls_per_minute=rate_limiting.get('calls_per_minute', 60),
        api_calls_per_hour=rate_limiting.get('calls_per_hour', 1000),
        delay_between_calls=rate_limiting.get('delay_between_calls', 1.0),
        
        # Cache
        cache_enabled=cache.get('enabled', True),
        cache_ttl_hours=cache.get('ttl_hours', 24),
        cache_max_size_mb=cache.get('max_size_mb', 100),
        cache_directory=cache.get('directory', '.optimization_cache'),
        
        # Streaming
        stream_chunk_size=streaming.get('chunk_size', 8192),
        stream_overlap_size=streaming.get('overlap_size', 512),
        
        # Sumarização
        summary_compression_ratio=summarization.get('compression_ratio', 0.3),
        preserve_code_blocks=summarization.get('preserve_code_blocks', True),
        preserve_imports=summarization.get('preserve_imports', True),
        preserve_functions=summarization.get('preserve_functions', True),
        
        # Performance
        max_concurrent_operations=performance.get('max_concurrent_operations', 3),
        operation_timeout_minutes=performance.get('operation_timeout_minutes', 10),
        enable_performance_logging=performance.get('enable_performance_logging', True),
        log_cache_operations=performance.get('log_cache_operations', False)
    )


def save_optimization_config(config: OptimizationConfig, config_path: Optional[str] = None) -> bool:
    """
    Salva configurações de otimização em arquivo JSON.
    
    Args:
        config: Configurações para salvar.
        config_path: Caminho para o arquivo. Se None, usa o padrão.
        
    Returns:
        bool: True se salvou com sucesso, False caso contrário.
    """
    if config_path is None:
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'optimization_config.json')
    
    try:
        config_dict = {
            "volume_thresholds": {
                "small": config.small_volume_threshold,
                "medium": config.medium_volume_threshold,
                "large": config.large_volume_threshold
            },
            "batch_processing": {
                "default_size": config.default_batch_size,
                "max_size": config.max_batch_size,
                "min_size": config.min_batch_size
            },
            "rate_limiting": {
                "calls_per_minute": config.api_calls_per_minute,
                "calls_per_hour": config.api_calls_per_hour,
                "delay_between_calls": config.delay_between_calls
            },
            "cache": {
                "enabled": config.cache_enabled,
                "ttl_hours": config.cache_ttl_hours,
                "max_size_mb": config.cache_max_size_mb,
                "directory": config.cache_directory
            },
            "streaming": {
                "chunk_size": config.stream_chunk_size,
                "overlap_size": config.stream_overlap_size
            },
            "summarization": {
                "compression_ratio": config.summary_compression_ratio,
                "preserve_code_blocks": config.preserve_code_blocks,
                "preserve_imports": config.preserve_imports,
                "preserve_functions": config.preserve_functions
            },
            "performance": {
                "max_concurrent_operations": config.max_concurrent_operations,
                "operation_timeout_minutes": config.operation_timeout_minutes,
                "enable_performance_logging": config.enable_performance_logging,
                "log_cache_operations": config.log_cache_operations
            }
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)
        
        logging.info(f"Configurações de otimização salvas em: {config_path}")
        return True
        
    except Exception as e:
        logging.error(f"Erro ao salvar configurações: {e}")
        return False


def validate_config(config: OptimizationConfig) -> tuple[bool, list[str]]:
    """
    Valida configurações de otimização.
    
    Args:
        config: Configurações para validar.
        
    Returns:
        tuple: (is_valid, list_of_errors)
    """
    errors = []
    
    # Validar limites de volume
    if config.small_volume_threshold >= config.medium_volume_threshold:
        errors.append("small_volume_threshold deve ser menor que medium_volume_threshold")
    
    if config.medium_volume_threshold >= config.large_volume_threshold:
        errors.append("medium_volume_threshold deve ser menor que large_volume_threshold")
    
    # Validar configurações de lote
    if config.min_batch_size > config.default_batch_size:
        errors.append("min_batch_size não pode ser maior que default_batch_size")
    
    if config.default_batch_size > config.max_batch_size:
        errors.append("default_batch_size não pode ser maior que max_batch_size")
    
    # Validar rate limiting
    if config.api_calls_per_minute <= 0:
        errors.append("api_calls_per_minute deve ser positivo")
    
    if config.api_calls_per_hour <= 0:
        errors.append("api_calls_per_hour deve ser positivo")
    
    # Validar cache
    if config.cache_ttl_hours <= 0:
        errors.append("cache_ttl_hours deve ser positivo")
    
    if config.cache_max_size_mb <= 0:
        errors.append("cache_max_size_mb deve ser positivo")
    
    # Validar sumarização
    if not (0.0 < config.summary_compression_ratio < 1.0):
        errors.append("summary_compression_ratio deve estar entre 0.0 e 1.0")
    
    # Validar performance
    if config.max_concurrent_operations <= 0:
        errors.append("max_concurrent_operations deve ser positivo")
    
    if config.operation_timeout_minutes <= 0:
        errors.append("operation_timeout_minutes deve ser positivo")
    
    return len(errors) == 0, errors


def get_default_config() -> OptimizationConfig:
    """
    Retorna configuração padrão.
    
    Returns:
        OptimizationConfig: Configuração com valores padrão.
    """
    return OptimizationConfig()


def merge_configs(base_config: OptimizationConfig, override_config: Dict[str, Any]) -> OptimizationConfig:
    """
    Mescla configuração base com overrides.
    
    Args:
        base_config: Configuração base.
        override_config: Dicionário com valores para sobrescrever.
        
    Returns:
        OptimizationConfig: Configuração mesclada.
    """
    # Converter configuração base para dict
    base_dict = {
        "volume_thresholds": {
            "small": base_config.small_volume_threshold,
            "medium": base_config.medium_volume_threshold,
            "large": base_config.large_volume_threshold
        },
        "batch_processing": {
            "default_size": base_config.default_batch_size,
            "max_size": base_config.max_batch_size,
            "min_size": base_config.min_batch_size
        },
        "rate_limiting": {
            "calls_per_minute": base_config.api_calls_per_minute,
            "calls_per_hour": base_config.api_calls_per_hour,
            "delay_between_calls": base_config.delay_between_calls
        },
        "cache": {
            "enabled": base_config.cache_enabled,
            "ttl_hours": base_config.cache_ttl_hours,
            "max_size_mb": base_config.cache_max_size_mb,
            "directory": base_config.cache_directory
        }
    }
    
    # Aplicar overrides
    _deep_update(base_dict, override_config)
    
    return _create_config_from_dict(base_dict)


def _deep_update(base_dict: Dict[str, Any], update_dict: Dict[str, Any]) -> None:
    """
    Atualiza dicionário base com valores do dicionário de atualização recursivamente.
    
    Args:
        base_dict: Dicionário base para atualizar.
        update_dict: Dicionário com atualizações.
    """
    for key, value in update_dict.items():
        if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
            _deep_update(base_dict[key], value)
        else:
            base_dict[key] = value

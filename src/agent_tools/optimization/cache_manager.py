"""
Gerenciador de cache para otimização de processamento de grandes volumes.
Implementa cache em memória e disco com chaves baseadas em hash de conteúdo.
"""

import hashlib
import json
import pickle
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional, Any, List
import threading
from dataclasses import asdict

from .models import (
    CacheEntry, CacheStats, CacheStrategy, OptimizationConfig,
    ProcessingResult, DataContext
)


class CacheManager:
    """
    Gerenciador de cache com suporte a memória e disco.
    Implementa chaves baseadas em hash MD5 do conteúdo dos arquivos.
    """
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self._memory_cache: Dict[str, CacheEntry] = {}
        self._cache_lock = threading.RLock()
        self._cache_dir = Path(config.cache_directory)
        
        # Criar diretório de cache se não existir
        if config.cache_enabled:
            self._cache_dir.mkdir(exist_ok=True)
    
    def get_cached_result(self, cache_key: str) -> Optional[ProcessingResult]:
        """
        Recupera resultado do cache usando a chave fornecida.
        
        Args:
            cache_key: Chave de cache (geralmente hash MD5)
            
        Returns:
            ProcessingResult se encontrado e válido, None caso contrário
        """
        if not self.config.cache_enabled:
            return None
            
        with self._cache_lock:
            # Tentar cache em memória primeiro
            memory_result = self._get_from_memory_cache(cache_key)
            if memory_result:
                return memory_result
            
            # Tentar cache em disco
            disk_result = self._get_from_disk_cache(cache_key)
            if disk_result:
                # Promover para cache em memória
                self._store_in_memory_cache(cache_key, disk_result)
                return disk_result
                
        return None
    
    def store_result(self, cache_key: str, result: ProcessingResult, ttl_hours: Optional[int] = None) -> None:
        """
        Armazena resultado no cache.
        
        Args:
            cache_key: Chave de cache
            result: Resultado do processamento para armazenar
            ttl_hours: TTL personalizado em horas (usa config padrão se None)
        """
        if not self.config.cache_enabled:
            return
            
        ttl = ttl_hours or self.config.cache_ttl_hours
        
        with self._cache_lock:
            # Armazenar em memória
            self._store_in_memory_cache(cache_key, result, ttl)
            
            # Armazenar em disco se configurado
            if self.config.cache_directory:
                self._store_in_disk_cache(cache_key, result, ttl)
    
    def invalidate_cache(self, pattern: str = "*") -> int:
        """
        Invalida entradas de cache que correspondem ao padrão.
        
        Args:
            pattern: Padrão para correspondência (suporta * como wildcard)
            
        Returns:
            Número de entradas invalidadas
        """
        if not self.config.cache_enabled:
            return 0
            
        invalidated_count = 0
        
        with self._cache_lock:
            # Invalidar cache em memória
            if pattern == "*":
                invalidated_count += len(self._memory_cache)
                self._memory_cache.clear()
            else:
                keys_to_remove = [
                    key for key in self._memory_cache.keys()
                    if self._matches_pattern(key, pattern)
                ]
                for key in keys_to_remove:
                    del self._memory_cache[key]
                    invalidated_count += 1
            
            # Invalidar cache em disco
            if self._cache_dir.exists():
                for cache_file in self._cache_dir.glob("*.cache"):
                    if pattern == "*" or self._matches_pattern(cache_file.stem, pattern):
                        try:
                            cache_file.unlink()
                            invalidated_count += 1
                        except OSError:
                            pass  # Ignorar erros de remoção
        
        return invalidated_count
    
    def get_cache_stats(self) -> CacheStats:
        """
        Retorna estatísticas atuais do cache.
        
        Returns:
            CacheStats com informações sobre uso do cache
        """
        with self._cache_lock:
            memory_size = sum(
                len(entry.content.encode('utf-8')) 
                for entry in self._memory_cache.values()
            ) / (1024 * 1024)  # MB
            
            disk_size = 0.0
            disk_entries = 0
            expired_entries = 0
            
            if self._cache_dir.exists():
                for cache_file in self._cache_dir.glob("*.cache"):
                    try:
                        disk_size += cache_file.stat().st_size / (1024 * 1024)  # MB
                        disk_entries += 1
                        
                        # Verificar se está expirado
                        with open(cache_file, 'rb') as f:
                            entry_data = pickle.load(f)
                            if entry_data.get('expires_at'):
                                expires_at = datetime.fromisoformat(entry_data['expires_at'])
                                if datetime.now() > expires_at:
                                    expired_entries += 1
                    except (OSError, pickle.PickleError, KeyError):
                        pass
            
            return CacheStats(
                total_entries=len(self._memory_cache) + disk_entries,
                total_size_mb=memory_size + disk_size,
                hit_rate=0.0,  # Será calculado pelo sistema de métricas
                expired_entries=expired_entries,
                memory_usage_mb=memory_size,
                disk_usage_mb=disk_size
            )
    
    def cleanup_expired_entries(self) -> int:
        """
        Remove entradas de cache expiradas.
        
        Returns:
            Número de entradas removidas
        """
        if not self.config.cache_enabled:
            return 0
            
        removed_count = 0
        
        with self._cache_lock:
            # Limpar cache em memória
            expired_keys = [
                key for key, entry in self._memory_cache.items()
                if entry.is_expired()
            ]
            for key in expired_keys:
                del self._memory_cache[key]
                removed_count += 1
            
            # Limpar cache em disco
            if self._cache_dir.exists():
                for cache_file in self._cache_dir.glob("*.cache"):
                    try:
                        with open(cache_file, 'rb') as f:
                            entry_data = pickle.load(f)
                            if entry_data.get('expires_at'):
                                expires_at = datetime.fromisoformat(entry_data['expires_at'])
                                if datetime.now() > expires_at:
                                    cache_file.unlink()
                                    removed_count += 1
                    except (OSError, pickle.PickleError, KeyError):
                        # Remover arquivos corrompidos
                        try:
                            cache_file.unlink()
                            removed_count += 1
                        except OSError:
                            pass
        
        return removed_count
    
    def generate_cache_key(self, data_context: DataContext) -> str:
        """
        Gera chave de cache baseada no contexto de dados.
        Usa hash MD5 dos caminhos, timestamps e tamanhos dos arquivos.
        
        Args:
            data_context: Contexto com informações dos arquivos
            
        Returns:
            String com hash MD5 para usar como chave de cache
        """
        return data_context.get_cache_key()
    
    def generate_content_hash(self, content: str) -> str:
        """
        Gera hash MD5 do conteúdo fornecido.
        
        Args:
            content: Conteúdo para gerar hash
            
        Returns:
            Hash MD5 do conteúdo
        """
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def _get_from_memory_cache(self, cache_key: str) -> Optional[ProcessingResult]:
        """Recupera resultado do cache em memória."""
        entry = self._memory_cache.get(cache_key)
        if not entry:
            return None
            
        if entry.is_expired():
            del self._memory_cache[cache_key]
            return None
        
        entry.touch()  # Atualizar timestamp de acesso
        
        # Converter conteúdo JSON de volta para ProcessingResult
        try:
            result_data = json.loads(entry.content)
            return ProcessingResult(**result_data)
        except (json.JSONDecodeError, TypeError):
            # Remover entrada corrompida
            del self._memory_cache[cache_key]
            return None
    
    def _get_from_disk_cache(self, cache_key: str) -> Optional[ProcessingResult]:
        """Recupera resultado do cache em disco."""
        cache_file = self._cache_dir / f"{cache_key}.cache"
        
        if not cache_file.exists():
            return None
        
        try:
            with open(cache_file, 'rb') as f:
                entry_data = pickle.load(f)
            
            # Verificar expiração
            if entry_data.get('expires_at'):
                expires_at = datetime.fromisoformat(entry_data['expires_at'])
                if datetime.now() > expires_at:
                    cache_file.unlink()
                    return None
            
            # Converter de volta para ProcessingResult
            result_data = entry_data.get('result')
            if result_data:
                return ProcessingResult(**result_data)
                
        except (OSError, pickle.PickleError, KeyError, TypeError):
            # Remover arquivo corrompido
            try:
                cache_file.unlink()
            except OSError:
                pass
        
        return None
    
    def _store_in_memory_cache(self, cache_key: str, result: ProcessingResult, ttl_hours: int = None) -> None:
        """Armazena resultado no cache em memória."""
        ttl = ttl_hours or self.config.cache_ttl_hours
        
        # Converter ProcessingResult para JSON
        result_json = json.dumps(asdict(result), default=str)
        
        entry = CacheEntry(
            key=cache_key,
            content=result_json,
            size=len(result_json),
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            ttl_hours=ttl
        )
        
        self._memory_cache[cache_key] = entry
        
        # Limpar cache se exceder limite de tamanho
        self._enforce_memory_limits()
    
    def _store_in_disk_cache(self, cache_key: str, result: ProcessingResult, ttl_hours: int = None) -> None:
        """Armazena resultado no cache em disco."""
        ttl = ttl_hours or self.config.cache_ttl_hours
        cache_file = self._cache_dir / f"{cache_key}.cache"
        
        entry_data = {
            'key': cache_key,
            'result': asdict(result),
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=ttl)).isoformat()
        }
        
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(entry_data, f)
        except OSError:
            pass  # Ignorar erros de escrita em disco
    
    def _enforce_memory_limits(self) -> None:
        """Aplica limites de tamanho do cache em memória."""
        current_size = sum(entry.size for entry in self._memory_cache.values()) / (1024 * 1024)  # MB
        
        if current_size > self.config.cache_max_size_mb:
            # Remover entradas mais antigas primeiro (LRU)
            sorted_entries = sorted(
                self._memory_cache.items(),
                key=lambda x: x[1].last_accessed
            )
            
            # Remover até ficar abaixo do limite
            target_size = self.config.cache_max_size_mb * 0.8  # 80% do limite
            for key, entry in sorted_entries:
                del self._memory_cache[key]
                current_size -= entry.size / (1024 * 1024)
                if current_size <= target_size:
                    break
    
    def _matches_pattern(self, text: str, pattern: str) -> bool:
        """Verifica se texto corresponde ao padrão (suporte básico a wildcards)."""
        if pattern == "*":
            return True
        
        # Suporte básico a wildcard no final
        if pattern.endswith("*"):
            return text.startswith(pattern[:-1])
        
        return text == pattern

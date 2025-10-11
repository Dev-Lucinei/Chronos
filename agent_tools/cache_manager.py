"""
Gerenciador de cache para otimização de performance com suporte a memória e disco.
"""

import os
import json
import pickle
import hashlib
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional, Any, List, Tuple
import logging

from .optimization_models import (
    OptimizationConfig, CacheEntry, CacheStats, CacheStrategy
)


class CacheManager:
    """Gerenciador de cache com suporte a memória e disco."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.cache_dir = Path(config.cache_directory)
        self.cache_dir.mkdir(exist_ok=True)
        
        # Cache em memória
        self._memory_cache: Dict[str, CacheEntry] = {}
        self._cache_lock = threading.RLock()
        
        # Estatísticas
        self._stats = CacheStats()
        self._hits = 0
        self._misses = 0
        
        # Inicializar cache
        self._load_disk_cache_index()
        
        logging.info(f"CacheManager inicializado com diretório: {self.cache_dir}")
    
    def get_cached_result(self, cache_key: str) -> Optional[Any]:
        """
        Recupera resultado do cache.
        
        Args:
            cache_key: Chave do cache.
            
        Returns:
            Optional[Any]: Resultado cacheado ou None se não encontrado.
        """
        with self._cache_lock:
            # Tentar cache em memória primeiro
            if cache_key in self._memory_cache:
                entry = self._memory_cache[cache_key]
                
                if entry.is_expired():
                    self._remove_from_memory(cache_key)
                    self._misses += 1
                    return None
                
                entry.touch()
                self._hits += 1
                
                if self.config.log_cache_operations:
                    logging.debug(f"Cache hit (memória): {cache_key}")
                
                return self._deserialize_content(entry.content)
            
            # Tentar cache em disco
            disk_result = self._get_from_disk(cache_key)
            if disk_result is not None:
                # Promover para cache em memória se houver espaço
                self._promote_to_memory(cache_key, disk_result)
                self._hits += 1
                
                if self.config.log_cache_operations:
                    logging.debug(f"Cache hit (disco): {cache_key}")
                
                return disk_result
            
            self._misses += 1
            return None
    
    def store_result(self, cache_key: str, result: Any, ttl: int = None) -> None:
        """
        Armazena resultado no cache.
        
        Args:
            cache_key: Chave do cache.
            result: Resultado para armazenar.
            ttl: Time-to-live em horas. Se None, usa configuração padrão.
        """
        if not self.config.cache_enabled:
            return
        
        ttl_hours = ttl or self.config.cache_ttl_hours
        serialized_content = self._serialize_content(result)
        
        entry = CacheEntry(
            key=cache_key,
            content=serialized_content,
            size=len(serialized_content),
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            ttl_hours=ttl_hours
        )
        
        with self._cache_lock:
            # Armazenar em memória
            self._store_in_memory(cache_key, entry)
            
            # Armazenar em disco para persistência
            self._store_on_disk(cache_key, entry)
            
            if self.config.log_cache_operations:
                logging.debug(f"Cache store: {cache_key} ({entry.size} bytes)")
    
    def invalidate_cache(self, pattern: str = None) -> int:
        """
        Invalida entradas do cache.
        
        Args:
            pattern: Padrão para filtrar chaves. Se None, limpa todo o cache.
            
        Returns:
            int: Número de entradas removidas.
        """
        removed_count = 0
        
        with self._cache_lock:
            if pattern is None:
                # Limpar todo o cache
                removed_count = len(self._memory_cache)
                self._memory_cache.clear()
                self._clear_disk_cache()
            else:
                # Remover entradas que correspondem ao padrão
                keys_to_remove = [
                    key for key in self._memory_cache.keys()
                    if pattern in key
                ]
                
                for key in keys_to_remove:
                    self._remove_from_memory(key)
                    self._remove_from_disk(key)
                    removed_count += 1
        
        logging.info(f"Cache invalidado: {removed_count} entradas removidas")
        return removed_count
    
    def get_cache_stats(self) -> CacheStats:
        """
        Retorna estatísticas do cache.
        
        Returns:
            CacheStats: Estatísticas atuais do cache.
        """
        with self._cache_lock:
            total_requests = self._hits + self._misses
            hit_rate = (self._hits / total_requests * 100) if total_requests > 0 else 0.0
            
            memory_size_mb = sum(entry.size for entry in self._memory_cache.values()) / (1024 * 1024)
            disk_size_mb = self._calculate_disk_cache_size()
            
            expired_count = sum(1 for entry in self._memory_cache.values() if entry.is_expired())
            
            return CacheStats(
                total_entries=len(self._memory_cache),
                total_size_mb=memory_size_mb + disk_size_mb,
                hit_rate=hit_rate,
                expired_entries=expired_count,
                memory_usage_mb=memory_size_mb,
                disk_usage_mb=disk_size_mb
            )
    
    def cleanup_expired(self) -> int:
        """
        Remove entradas expiradas do cache.
        
        Returns:
            int: Número de entradas removidas.
        """
        removed_count = 0
        
        with self._cache_lock:
            expired_keys = [
                key for key, entry in self._memory_cache.items()
                if entry.is_expired()
            ]
            
            for key in expired_keys:
                self._remove_from_memory(key)
                self._remove_from_disk(key)
                removed_count += 1
        
        if removed_count > 0:
            logging.info(f"Limpeza de cache: {removed_count} entradas expiradas removidas")
        
        return removed_count
    
    def optimize_cache(self) -> None:
        """Otimiza o cache removendo entradas menos usadas se necessário."""
        with self._cache_lock:
            current_size_mb = sum(entry.size for entry in self._memory_cache.values()) / (1024 * 1024)
            
            if current_size_mb <= self.config.cache_max_size_mb:
                return
            
            # Ordenar por frequência de acesso (menos acessadas primeiro)
            entries_by_usage = sorted(
                self._memory_cache.items(),
                key=lambda x: (x[1].access_count, x[1].last_accessed)
            )
            
            removed_count = 0
            target_size_mb = self.config.cache_max_size_mb * 0.8  # Reduzir para 80% do limite
            
            for key, entry in entries_by_usage:
                if current_size_mb <= target_size_mb:
                    break
                
                current_size_mb -= entry.size / (1024 * 1024)
                self._remove_from_memory(key)
                removed_count += 1
            
            logging.info(f"Cache otimizado: {removed_count} entradas menos usadas removidas")
    
    def generate_cache_key(self, content: str, context: Dict[str, Any] = None) -> str:
        """
        Gera chave de cache baseada no conteúdo e contexto.
        
        Args:
            content: Conteúdo para gerar hash.
            context: Contexto adicional para incluir na chave.
            
        Returns:
            str: Chave de cache gerada.
        """
        hasher = hashlib.md5()
        hasher.update(content.encode('utf-8'))
        
        if context:
            # Incluir contexto na chave para diferenciação
            context_str = json.dumps(context, sort_keys=True)
            hasher.update(context_str.encode('utf-8'))
        
        return hasher.hexdigest()
    
    def _store_in_memory(self, key: str, entry: CacheEntry) -> None:
        """Armazena entrada no cache em memória."""
        self._memory_cache[key] = entry
        
        # Verificar se precisa otimizar
        if len(self._memory_cache) % 10 == 0:  # A cada 10 entradas
            self.optimize_cache()
    
    def _remove_from_memory(self, key: str) -> None:
        """Remove entrada do cache em memória."""
        if key in self._memory_cache:
            del self._memory_cache[key]
    
    def _store_on_disk(self, key: str, entry: CacheEntry) -> None:
        """Armazena entrada no cache em disco."""
        try:
            cache_file = self.cache_dir / f"{key}.cache"
            
            cache_data = {
                'content': entry.content,
                'created_at': entry.created_at.isoformat(),
                'last_accessed': entry.last_accessed.isoformat(),
                'access_count': entry.access_count,
                'ttl_hours': entry.ttl_hours
            }
            
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f)
                
        except Exception as e:
            logging.warning(f"Erro ao armazenar cache em disco para {key}: {e}")
    
    def _get_from_disk(self, key: str) -> Optional[Any]:
        """Recupera entrada do cache em disco."""
        try:
            cache_file = self.cache_dir / f"{key}.cache"
            
            if not cache_file.exists():
                return None
            
            with open(cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Verificar se expirou
            created_at = datetime.fromisoformat(cache_data['created_at'])
            ttl_hours = cache_data['ttl_hours']
            
            if datetime.now() > created_at + timedelta(hours=ttl_hours):
                self._remove_from_disk(key)
                return None
            
            return self._deserialize_content(cache_data['content'])
            
        except Exception as e:
            logging.warning(f"Erro ao recuperar cache do disco para {key}: {e}")
            return None
    
    def _remove_from_disk(self, key: str) -> None:
        """Remove entrada do cache em disco."""
        try:
            cache_file = self.cache_dir / f"{key}.cache"
            if cache_file.exists():
                cache_file.unlink()
        except Exception as e:
            logging.warning(f"Erro ao remover cache do disco para {key}: {e}")
    
    def _promote_to_memory(self, key: str, result: Any) -> None:
        """Promove resultado do disco para memória."""
        serialized_content = self._serialize_content(result)
        
        entry = CacheEntry(
            key=key,
            content=serialized_content,
            size=len(serialized_content),
            created_at=datetime.now(),
            last_accessed=datetime.now(),
            ttl_hours=self.config.cache_ttl_hours
        )
        
        self._store_in_memory(key, entry)
    
    def _serialize_content(self, content: Any) -> str:
        """Serializa conteúdo para armazenamento."""
        if isinstance(content, str):
            return content
        
        try:
            return json.dumps(content, ensure_ascii=False)
        except (TypeError, ValueError):
            # Fallback para pickle se JSON não funcionar
            import base64
            pickled = pickle.dumps(content)
            return base64.b64encode(pickled).decode('ascii')
    
    def _deserialize_content(self, content: str) -> Any:
        """Deserializa conteúdo do armazenamento."""
        # Tentar JSON primeiro
        try:
            return json.loads(content)
        except (json.JSONDecodeError, TypeError):
            pass
        
        # Se não for JSON válido, pode ser string simples
        if not content.startswith('gASV'):  # Não é pickle base64
            return content
        
        # Tentar deserializar pickle
        try:
            import base64
            pickled = base64.b64decode(content.encode('ascii'))
            return pickle.loads(pickled)
        except Exception:
            return content  # Retornar como string se tudo falhar
    
    def _load_disk_cache_index(self) -> None:
        """Carrega índice do cache em disco."""
        try:
            for cache_file in self.cache_dir.glob("*.cache"):
                key = cache_file.stem
                
                # Verificar se ainda é válido
                result = self._get_from_disk(key)
                if result is not None:
                    # Não carregar tudo na memória, apenas manter referência
                    pass
                    
        except Exception as e:
            logging.warning(f"Erro ao carregar índice do cache: {e}")
    
    def _clear_disk_cache(self) -> None:
        """Limpa todo o cache em disco."""
        try:
            for cache_file in self.cache_dir.glob("*.cache"):
                cache_file.unlink()
        except Exception as e:
            logging.warning(f"Erro ao limpar cache em disco: {e}")
    
    def _calculate_disk_cache_size(self) -> float:
        """Calcula tamanho do cache em disco em MB."""
        try:
            total_size = sum(
                cache_file.stat().st_size
                for cache_file in self.cache_dir.glob("*.cache")
            )
            return total_size / (1024 * 1024)
        except Exception:
            return 0.0
"""
Gerenciador de cache para as chamadas da API Gemini.
Armazena respostas baseadas no hash do prompt e modelo para economizar cota e tempo.
"""

import sqlite3
import hashlib
import json
import time
from pathlib import Path
from typing import Optional
import logging

CACHE_DIR = Path(".agent_tools/cache")
CACHE_DB = CACHE_DIR / "gemini_cache.db"


class CacheManager:
    """
    Gerencia o cache de respostas da API usando SQLite.
    """

    def __init__(self, ttl_seconds: int = 86400):  # Default 24h TTL
        self.ttl_seconds = ttl_seconds
        self._init_db()

    def _init_db(self):
        """Inicializa o banco de dados e cria a tabela se não existir."""
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(CACHE_DB) as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS responses (
                        hash TEXT PRIMARY KEY,
                        prompt TEXT,
                        model TEXT,
                        response TEXT,
                        timestamp REAL
                    )
                """
                )
                # Limpeza automática de itens expirados na inicialização
                expiration_threshold = time.time() - self.ttl_seconds
                conn.execute("DELETE FROM responses WHERE timestamp < ?", (expiration_threshold,))
        except Exception as e:
            logging.warning(f"Falha ao inicializar cache: {e}")

    def _generate_hash(self, prompt: str, model: str) -> str:
        """Gera um hash único para o prompt e modelo."""
        content = f"{model}:{prompt}"
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def get(self, prompt: str, model: str) -> Optional[str]:
        """Recupera uma resposta do cache se válida."""
        try:
            key_hash = self._generate_hash(prompt, model)
            with sqlite3.connect(CACHE_DB) as conn:
                cursor = conn.execute(
                    "SELECT response, timestamp FROM responses WHERE hash = ?", (key_hash,)
                )
                row = cursor.fetchone()

                if row:
                    response, timestamp = row
                    if time.time() - timestamp < self.ttl_seconds:
                        logging.debug("Cache hit!")
                        return response
                    else:
                        logging.debug("Cache expired.")
                        # Opcional: remover expirado agora ou deixar para limpeza periódica
                        return None
        except Exception as e:
            logging.warning(f"Erro ao ler cache: {e}")
            return None
        return None

    def set(self, prompt: str, model: str, response: str):
        """Salva uma resposta no cache."""
        try:
            key_hash = self._generate_hash(prompt, model)
            with sqlite3.connect(CACHE_DB) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO responses (hash, prompt, model, response, timestamp) VALUES (?, ?, ?, ?, ?)",
                    (key_hash, prompt, model, response, time.time()),
                )
        except Exception as e:
            logging.warning(f"Erro ao salvar no cache: {e}")


# Instância global
cache = CacheManager()

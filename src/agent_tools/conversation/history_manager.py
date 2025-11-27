"""
Gerenciador de histórico conversacional com otimização automática.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import json
from pathlib import Path

from .models import (
    HistoryEntry, ConversationContext, ConversationConfig,
    OptimizationPlan, OptimizationResult, HistorySummary,
    Entity, EntityType
)
from .summary_factory import SummaryEntryFactory
from .relevance_strategy import RelevanceStrategy, DefaultRelevanceStrategy
from .history_optimizer import HistoryOptimizationService


class HistoryManager:
    """
    Gerencia o armazenamento e otimização do histórico de conversas.
    
    Funcionalidades:
    - Armazenamento em memória de entradas de histórico
    - Otimização automática quando limites são atingidos (delegado)
    - Busca de contexto relevante baseado em consultas (delegado)
    - Preservação de informações importantes durante otimização
    """
    
    def __init__(self, config: ConversationConfig):
        self.config = config
        self.sessions: Dict[str, ConversationContext] = {}
        self.logger = logging.getLogger(__name__)
        
        # Serviços delegados
        self.summary_factory = SummaryEntryFactory()
        self.relevance_strategy: RelevanceStrategy = DefaultRelevanceStrategy()
        self.optimization_service = HistoryOptimizationService(config, self.summary_factory)
        
        # Cache para otimização de buscas
        self._search_cache: Dict[str, List[HistoryEntry]] = {}
        self._cache_ttl = timedelta(minutes=5)
        self._last_cache_clear = datetime.now()
        
        self.logger.info(f"HistoryManager inicializado com limites: "
                        f"max_entries={config.max_history_entries}, "
                        f"token_limit={config.token_limit}")
    
    def get_or_create_session(self, session_id: str) -> ConversationContext:
        """Obtém ou cria uma nova sessão de conversa."""
        if session_id not in self.sessions:
            self.sessions[session_id] = ConversationContext(
                session_id=session_id,
                created_at=datetime.now()
            )
            self.logger.debug(f"Nova sessão criada: {session_id}")
        
        return self.sessions[session_id]
    
    def add_entry(self, entry: HistoryEntry, session_id: str) -> None:
        """
        Adiciona uma entrada ao histórico da sessão.
        
        Args:
            entry: Entrada a ser adicionada
            session_id: ID da sessão
        """
        context = self.get_or_create_session(session_id)
        
        # Calcular importância da entrada
        entry.calculate_importance(context)
        
        # Adicionar ao contexto
        context.add_entry(entry)
        
        # Limpar cache de busca
        self._invalidate_search_cache()
        
        # Verificar se precisa otimizar
        if self.optimization_service.should_optimize(context):
            self.logger.info(f"Iniciando otimização automática para sessão {session_id}")
            self.optimize_history(session_id)
        
        self.logger.debug(f"Entrada adicionada à sessão {session_id}: "
                         f"tokens={entry.tokens_estimated}, "
                         f"importance={entry.importance_score:.2f}")
    
    def get_recent_history(self, session_id: str, limit: int = None) -> List[HistoryEntry]:
        """
        Retorna histórico recente da sessão.
        
        Args:
            session_id: ID da sessão
            limit: Número máximo de entradas (None = usar configuração)
            
        Returns:
            Lista de entradas do histórico
        """
        if session_id not in self.sessions:
            return []
        
        context = self.sessions[session_id]
        if limit is None:
            limit = self.config.preserve_recent_count
        
        return context.recent_history[-limit:] if limit > 0 else context.recent_history
    
    def get_relevant_context(self, query: str, session_id: str, limit: int = 5) -> List[HistoryEntry]:
        """
        Busca contexto relevante baseado em uma consulta.
        
        Args:
            query: Texto da consulta
            session_id: ID da sessão
            limit: Número máximo de entradas relevantes
            
        Returns:
            Lista de entradas relevantes ordenadas por relevância
        """
        # Verificar cache
        cache_key = f"{session_id}:{query}:{limit}"
        if self._is_cache_valid() and cache_key in self._search_cache:
            return self._search_cache[cache_key]
        
        if session_id not in self.sessions:
            return []
        
        context = self.sessions[session_id]
        
        # Calcular relevância de cada entrada usando estratégia
        scored_entries = []
        for entry in context.recent_history:
            relevance_score = self.relevance_strategy.calculate_relevance(entry, query)
            if relevance_score > 0.1:  # Threshold mínimo
                scored_entries.append((entry, relevance_score))
        
        # Ordenar por relevância e retornar top N
        scored_entries.sort(key=lambda x: x[1], reverse=True)
        relevant_entries = [entry for entry, _ in scored_entries[:limit]]
        
        # Cachear resultado
        self._search_cache[cache_key] = relevant_entries
        
        return relevant_entries
    
    def optimize_history(self, session_id: str) -> OptimizationResult:
        """
        Otimiza o histórico de uma sessão aplicando sumarização inteligente.
        
        Args:
            session_id: ID da sessão a otimizar
            
        Returns:
            Resultado da otimização
        """
        if session_id not in self.sessions:
            return OptimizationResult(0, 0, 0, 0, 0, 0, 0.0, "no_session")
        
        context = self.sessions[session_id]
        
        # Delegar para o serviço de otimização
        result = self.optimization_service.optimize_history(context)
        
        # Limpar cache após otimização
        self._invalidate_search_cache()
        
        return result
    
    def clear_session(self, session_id: str) -> bool:
        """
        Limpa completamente uma sessão.
        
        Args:
            session_id: ID da sessão a limpar
            
        Returns:
            True se a sessão foi limpa, False se não existia
        """
        if session_id in self.sessions:
            del self.sessions[session_id]
            self._invalidate_search_cache()
            self.logger.info(f"Sessão {session_id} limpa")
            return True
        return False
    
    def get_session_summary(self, session_id: str) -> str:
        """
        Gera resumo de uma sessão.
        
        Args:
            session_id: ID da sessão
            
        Returns:
            Resumo textual da sessão
        """
        if session_id not in self.sessions:
            return "Sessão não encontrada"
        
        context = self.sessions[session_id]
        return context.get_context_summary()
    
    def get_all_sessions(self) -> List[str]:
        """Retorna lista de IDs de todas as sessões ativas."""
        return list(self.sessions.keys())
    
    def cleanup_old_sessions(self, max_age_hours: int = 24) -> int:
        """
        Remove sessões antigas baseado na idade.
        
        Args:
            max_age_hours: Idade máxima em horas
            
        Returns:
            Número de sessões removidas
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        old_sessions = []
        
        for session_id, context in self.sessions.items():
            if context.last_activity < cutoff_time:
                old_sessions.append(session_id)
        
        for session_id in old_sessions:
            del self.sessions[session_id]
        
        if old_sessions:
            self.logger.info(f"Removidas {len(old_sessions)} sessões antigas")
        
        return len(old_sessions)
    
    def _is_cache_valid(self) -> bool:
        """Verifica se o cache de busca ainda é válido."""
        return datetime.now() - self._last_cache_clear < self._cache_ttl
    
    def _invalidate_search_cache(self) -> None:
        """Invalida o cache de busca."""
        self._search_cache.clear()
        self._last_cache_clear = datetime.now()
    
    def get_statistics(self) -> Dict[str, any]:
        """Retorna estatísticas do gerenciador de histórico."""
        total_sessions = len(self.sessions)
        total_entries = sum(len(ctx.recent_history) for ctx in self.sessions.values())
        total_tokens = sum(ctx.estimate_total_tokens() for ctx in self.sessions.values())
        
        active_sessions = sum(
            1 for ctx in self.sessions.values()
            if (datetime.now() - ctx.last_activity).total_seconds() < 3600
        )
        
        return {
            'total_sessions': total_sessions,
            'active_sessions': active_sessions,
            'total_entries': total_entries,
            'total_tokens': total_tokens,
            'cache_size': len(self._search_cache),
            'config': self.config.to_dict()
        }
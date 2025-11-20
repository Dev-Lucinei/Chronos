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


class HistoryManager:
    """
    Gerencia o armazenamento e otimização do histórico de conversas.
    
    Funcionalidades:
    - Armazenamento em memória de entradas de histórico
    - Otimização automática quando limites são atingidos
    - Busca de contexto relevante baseado em consultas
    - Preservação de informações importantes durante otimização
    """
    
    def __init__(self, config: ConversationConfig):
        self.config = config
        self.sessions: Dict[str, ConversationContext] = {}
        self.logger = logging.getLogger(__name__)
        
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
        if self._should_optimize(context):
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
        query_lower = query.lower()
        
        # Calcular relevância de cada entrada
        scored_entries = []
        for entry in context.recent_history:
            relevance_score = self._calculate_entry_relevance(entry, query_lower)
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
        start_time = datetime.now()
        
        if session_id not in self.sessions:
            return OptimizationResult(0, 0, 0, 0, 0, 0, 0.0, "no_session")
        
        context = self.sessions[session_id]
        
        # Métricas antes da otimização
        entries_before = len(context.recent_history)
        tokens_before = context.estimate_total_tokens()
        
        # Criar plano de otimização
        plan = self._create_optimization_plan(context)
        
        # Aplicar otimização
        optimized_entries, summaries_created = self._apply_optimization_plan(context, plan)
        
        # Atualizar contexto
        context.recent_history = optimized_entries
        
        # Métricas após otimização
        entries_after = len(context.recent_history)
        tokens_after = context.estimate_total_tokens()
        entities_preserved = len(context.current_entities)
        
        # Calcular tempo de execução
        optimization_time = (datetime.now() - start_time).total_seconds()
        
        # Criar resultado
        result = OptimizationResult(
            entries_before=entries_before,
            entries_after=entries_after,
            tokens_before=tokens_before,
            tokens_after=tokens_after,
            summaries_created=summaries_created,
            entities_preserved=entities_preserved,
            optimization_time=optimization_time,
            strategy_used=plan.compression_strategy
        )
        
        self.logger.info(f"Otimização concluída para {session_id}: {result.get_summary()}")
        
        # Limpar cache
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
    
    def _should_optimize(self, context: ConversationContext) -> bool:
        """Determina se o histórico precisa ser otimizado."""
        if not self.config.auto_optimize_history:
            return False
        
        # Verificar limite de entradas
        if len(context.recent_history) >= self.config.max_history_entries:
            return True
        
        # Verificar limite de tokens
        if context.estimate_total_tokens() >= self.config.token_limit:
            return True
        
        # Verificar número de interações
        if context.total_interactions >= self.config.summarize_after_interactions:
            return True
        
        return False
    
    def _create_optimization_plan(self, context: ConversationContext) -> OptimizationPlan:
        """Cria plano de otimização baseado no estado atual."""
        current_tokens = context.estimate_total_tokens()
        target_tokens = int(self.config.token_limit * 0.7)  # 70% do limite
        
        # Determinar estratégia baseada na pressão de tokens
        if current_tokens > self.config.token_limit * 1.5:
            strategy = "aggressive"
            keep_recent = max(5, self.config.preserve_recent_count // 2)
        elif current_tokens > self.config.token_limit:
            strategy = "intelligent"
            keep_recent = self.config.preserve_recent_count
        else:
            strategy = "conservative"
            keep_recent = min(20, self.config.preserve_recent_count * 2)
        
        return OptimizationPlan(
            keep_recent=keep_recent,
            summarize_older=True,
            preserve_entities=True,
            target_token_count=target_tokens,
            compression_strategy=strategy
        )
    
    def _apply_optimization_plan(self, context: ConversationContext, 
                                plan: OptimizationPlan) -> Tuple[List[HistoryEntry], int]:
        """
        Aplica o plano de otimização ao contexto.
        
        Returns:
            Tupla com (entradas_otimizadas, número_de_resumos_criados)
        """
        entries = context.recent_history
        
        if len(entries) <= plan.keep_recent:
            return entries, 0
        
        # Separar entradas recentes das antigas
        recent_entries = entries[-plan.keep_recent:]
        older_entries = entries[:-plan.keep_recent]
        
        # Preservar entradas importantes das antigas
        preserved_entries = []
        entries_to_summarize = []
        
        for entry in older_entries:
            if plan.should_preserve_entry(entry):
                preserved_entries.append(entry)
            else:
                entries_to_summarize.append(entry)
        
        summaries_created = 0
        
        # Criar resumo das entradas antigas se necessário
        if entries_to_summarize and plan.summarize_older:
            summary_entry = self._create_summary_entry(entries_to_summarize, context.session_id)
            preserved_entries.insert(0, summary_entry)  # Adicionar no início
            summaries_created = 1
        
        # Combinar entradas preservadas + recentes
        optimized_entries = preserved_entries + recent_entries
        
        return optimized_entries, summaries_created
    
    def _create_summary_entry(self, entries: List[HistoryEntry], session_id: str) -> HistoryEntry:
        """Cria uma entrada de resumo para um conjunto de entradas."""
        if not entries:
            return HistoryEntry(content="[Resumo vazio]", session_id=session_id)
        
        # Extrair informações importantes
        important_points = []
        entities_mentioned = set()
        tools_used = set()
        
        for entry in entries:
            # Coletar entidades
            for entity in entry.entities:
                entities_mentioned.add(f"{entity.name} ({entity.type.value})")
            
            # Detectar uso de ferramentas
            if "executando ferramenta" in entry.content.lower():
                tool_match = entry.content.lower()
                if "'" in tool_match:
                    tool_name = tool_match.split("'")[1]
                    tools_used.add(tool_name)
            
            # Preservar entradas importantes
            if entry.importance_score >= 0.7:
                important_points.append(entry.content[:100] + "...")
        
        # Construir resumo
        summary_parts = []
        
        if tools_used:
            summary_parts.append(f"Ferramentas utilizadas: {', '.join(tools_used)}")
        
        if entities_mentioned:
            entities_list = list(entities_mentioned)[:5]  # Limitar a 5
            summary_parts.append(f"Contexto: {', '.join(entities_list)}")
        
        if important_points:
            summary_parts.append("Pontos importantes:")
            summary_parts.extend(important_points[:3])  # Máximo 3 pontos
        
        # Informações sobre o período
        start_time = entries[0].timestamp
        end_time = entries[-1].timestamp
        duration = end_time - start_time
        
        summary_parts.insert(0, f"[RESUMO: {len(entries)} interações em {duration}]")
        
        summary_content = "\n".join(summary_parts)
        
        # Criar entrada de resumo
        summary_entry = HistoryEntry(
            content=summary_content,
            role="system",
            session_id=session_id,
            importance_score=0.6,
            metadata={
                "type": "summary",
                "original_entries": len(entries),
                "summary_created": datetime.now().isoformat(),
                "entities_count": len(entities_mentioned),
                "tools_count": len(tools_used)
            }
        )
        
        return summary_entry
    
    def _calculate_entry_relevance(self, entry: HistoryEntry, query: str) -> float:
        """Calcula relevância de uma entrada para uma consulta."""
        content_lower = entry.content.lower()
        relevance = 0.0
        
        # Correspondência direta de texto
        if query in content_lower:
            relevance += 0.5
        
        # Correspondência de palavras individuais
        query_words = query.split()
        content_words = content_lower.split()
        
        matching_words = sum(1 for word in query_words if word in content_words)
        if query_words:
            word_match_ratio = matching_words / len(query_words)
            relevance += word_match_ratio * 0.3
        
        # Boost para entradas importantes
        relevance += entry.importance_score * 0.2
        
        # Boost para entradas recentes
        age_hours = (datetime.now() - entry.timestamp).total_seconds() / 3600
        if age_hours < 1:
            relevance += 0.2
        elif age_hours < 6:
            relevance += 0.1
        
        # Boost para entradas com entidades relevantes
        for entity in entry.entities:
            if query in entity.name.lower() or any(query in alias.lower() for alias in entity.aliases):
                relevance += 0.3
                break
        
        return min(1.0, relevance)
    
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
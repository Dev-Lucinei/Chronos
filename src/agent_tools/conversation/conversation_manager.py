"""
Gerenciador central de conversas com contexto e memória avançada.
"""

import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any

from .models import (
    ConversationContext, ConversationConfig, HistoryEntry,
    ResolvedText, Entity, OptimizationResult
)
from .history_manager import HistoryManager
from .context_resolver import ContextResolver


class ConversationManager:
    """
    Coordenador central para gerenciamento de conversas contextuais.

    Funcionalidades:
    - Processamento de entrada com enriquecimento contextual
    - Resolução de referências implícitas
    - Gerenciamento de sessões de conversa
    - Otimização automática de histórico
    """

    def __init__(self, config: ConversationConfig):
        self.config = config
        self.history_manager = HistoryManager(config)
        self.context_resolver = ContextResolver()
        self.logger = logging.getLogger(__name__)

        # Cache para sessões ativas
        self._active_sessions: Dict[str, datetime] = {}

        self.logger.info("ConversationManager inicializado com configuração: "
                        "max_entries=%s, token_limit=%s",
                        config.max_history_entries, config.token_limit)

    def _process_and_add_entry(self, content: str, role: str, session_id: str,
                              entry_options: Optional[Dict[str, Any]] = None) -> HistoryEntry:
        """Helper para processar e adicionar entrada ao histórico.

        Args:
            content: Conteúdo da entrada
            role: Papel (user, agent, system)
            session_id: ID da sessão
            entry_options: Opções adicionais (importance_score, metadata)

        Returns:
            HistoryEntry criada e adicionada ao histórico
        """
        try:
            options = entry_options or {}
            importance_score = options.get('importance_score', 0.5)
            metadata = options.get('metadata', {})

            entities = self.context_resolver.extract_entities(content)
            context = self.history_manager.get_or_create_session(session_id)

            if entities:
                self.context_resolver.track_entity_mentions(entities, context)

            entry = HistoryEntry(
                content=content,
                role=role,
                session_id=session_id,
                entities=entities,
                importance_score=importance_score,
                metadata=metadata
            )

            self.history_manager.add_entry(entry, session_id)
            return entry
        except Exception as e:
            self.logger.error("Erro ao processar entrada: %s", str(e), exc_info=True)
            # Criar entrada básica sem entidades em caso de erro
            basic_entry = HistoryEntry(
                content=content,
                role=role,
                session_id=session_id,
                importance_score=options.get('importance_score', 0.5) if entry_options else 0.5,
                metadata=options.get('metadata', {}) if entry_options else {}
            )
            self.history_manager.add_entry(basic_entry, session_id)
            return basic_entry

    def process_user_input(self, user_input: str, session_id: str) -> ResolvedText:
        """
        Processa entrada do usuário com enriquecimento contextual.

        Args:
            user_input: Entrada original do usuário
            session_id: ID da sessão

        Returns:
            Texto com referências resolvidas e contexto enriquecido
        """
        context = self.history_manager.get_or_create_session(session_id)

        # Resolver referências implícitas
        if self.config.enable_reference_resolution:
            resolved_text = self.context_resolver.resolve_references(user_input, context)
        else:
            resolved_text = ResolvedText(
                original_text=user_input,
                resolved_text=user_input
            )

        # Processar e adicionar entrada
        entry = self._process_and_add_entry(user_input, "user", session_id)

        # Atualizar sessão ativa
        self._active_sessions[session_id] = datetime.now()

        self.logger.debug("Entrada processada para sessão %s: "
                         "entidades=%s, resoluções=%s",
                         session_id, len(entry.entities), len(resolved_text.resolutions))

        return resolved_text

    def add_agent_response(self, response: str, session_id: str,
                          metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Adiciona resposta do agente ao histórico.

        Args:
            response: Resposta do agente
            session_id: ID da sessão
            metadata: Metadados adicionais (opcional)
        """
        entry = self._process_and_add_entry(
            response, "agent", session_id,
            {'metadata': metadata} if metadata else None
        )

        self.logger.debug("Resposta do agente adicionada à sessão %s: "
                         "entidades=%s",
                         session_id, len(entry.entities))

    def add_tool_execution(self, tool_name: str, parameters: Dict[str, Any],
                          result: str, session_id: str) -> None:
        """
        Adiciona execução de ferramenta ao histórico.

        Args:
            tool_name: Nome da ferramenta executada
            parameters: Parâmetros da ferramenta
            result: Resultado da execução
            session_id: ID da sessão
        """
        command_text = f"Executando ferramenta '{tool_name}' com parâmetros: {parameters}"
        self._process_and_add_entry(
            command_text, "system", session_id,
            {
                'importance_score': 0.8,
                'metadata': {
                    'type': 'tool_execution',
                    'tool_name': tool_name,
                    'parameters': parameters
                }
            }
        )

        if len(result) > 50:
            self._process_and_add_entry(
                f"Resultado da ferramenta '{tool_name}': {result}", "system", session_id,
                {
                    'importance_score': 0.7,
                    'metadata': {
                        'type': 'tool_result',
                        'tool_name': tool_name,
                        'result_length': len(result)
                    }
                }
            )

        self.logger.info("Execução de ferramenta '%s' registrada na sessão %s",
                        tool_name, session_id)

    def get_conversation_context(self, session_id: str) -> ConversationContext:
        """
        Obtém contexto completo de uma conversa.

        Args:
            session_id: ID da sessão

        Returns:
            Contexto da conversa
        """
        return self.history_manager.get_or_create_session(session_id)

    def get_contextual_history(self, session_id: str, query: Optional[str] = None,
                             limit: int = 10) -> List[HistoryEntry]:
        """
        Obtém histórico contextual para uma sessão.

        Args:
            session_id: ID da sessão
            query: Consulta para busca contextual (opcional)
            limit: Número máximo de entradas

        Returns:
            Lista de entradas do histórico
        """
        if query:
            # Busca contextual
            return self.history_manager.get_relevant_context(query, session_id, limit)
        # Histórico recente
        return self.history_manager.get_recent_history(session_id, limit)

    def clear_conversation(self, session_id: str) -> bool:
        """
        Limpa uma conversa completamente.

        Args:
            session_id: ID da sessão a limpar

        Returns:
            True se a sessão foi limpa
        """
        success = self.history_manager.clear_session(session_id)

        if success and session_id in self._active_sessions:
            del self._active_sessions[session_id]

        self.logger.info("Conversa %s %s",
                        session_id, 'limpa' if success else 'não encontrada')
        return success

    def optimize_conversation(self, session_id: str) -> Optional[OptimizationResult]:
        """
        Força otimização de uma conversa específica.

        Args:
            session_id: ID da sessão

        Returns:
            Resultado da otimização ou None se sessão não existe
        """
        if session_id not in self.history_manager.sessions:
            return None

        result = self.history_manager.optimize_history(session_id)
        self.logger.info("Otimização manual executada para sessão %s: %s",
                        session_id, result.get_summary())

        return result

    def get_session_summary(self, session_id: str) -> str:
        """
        Gera resumo de uma sessão.

        Args:
            session_id: ID da sessão

        Returns:
            Resumo textual da sessão
        """
        return self.history_manager.get_session_summary(session_id)

    def get_active_entities(self, session_id: str, limit: int = 10) -> List[Entity]:
        """
        Obtém entidades ativas em uma sessão.

        Args:
            session_id: ID da sessão
            limit: Número máximo de entidades

        Returns:
            Lista de entidades ordenadas por relevância
        """
        context = self.history_manager.get_or_create_session(session_id)
        return context.get_relevant_entities(threshold=self.config.min_entity_relevance)[:limit]

    def get_current_focus(self, session_id: str) -> Optional[Entity]:
        """
        Determina o foco atual da conversa.

        Args:
            session_id: ID da sessão

        Returns:
            Entidade em foco ou None
        """
        context = self.history_manager.get_or_create_session(session_id)
        return self.context_resolver.get_current_focus(context)

    def search_conversation_history(self, session_id: str, query: str,
                                  limit: int = 5) -> List[HistoryEntry]:
        """
        Busca no histórico da conversa.

        Args:
            session_id: ID da sessão
            query: Termo de busca
            limit: Número máximo de resultados

        Returns:
            Lista de entradas relevantes
        """
        return self.history_manager.get_relevant_context(query, session_id, limit)

    def get_conversation_statistics(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Obtém estatísticas das conversas.

        Args:
            session_id: ID da sessão específica (opcional)

        Returns:
            Dicionário com estatísticas
        """
        if session_id:
            # Estatísticas de uma sessão específica
            if session_id not in self.history_manager.sessions:
                return {'error': 'Sessão não encontrada'}

            context = self.history_manager.sessions[session_id]
            return {
                'session_id': session_id,
                'total_interactions': context.total_interactions,
                'history_entries': len(context.recent_history),
                'total_tokens': context.estimate_total_tokens(),
                'active_entities': len(context.current_entities),
                'relevant_entities': len(context.get_relevant_entities()),
                'created_at': context.created_at.isoformat(),
                'last_activity': context.last_activity.isoformat(),
                'has_summary': context.conversation_summary is not None
            }
        # Estatísticas gerais
        general_stats = self.history_manager.get_statistics()
        general_stats.update({
            'active_sessions_count': len(self._active_sessions),
            'config': self.config.to_dict()
        })
        return general_stats

    def cleanup_old_sessions(self, max_age_hours: int = 24) -> int:
        """
        Remove sessões antigas.

        Args:
            max_age_hours: Idade máxima em horas

        Returns:
            Número de sessões removidas
        """
        # Limpar do history manager
        removed_count = self.history_manager.cleanup_old_sessions(max_age_hours)

        # Limpar do cache de sessões ativas
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        old_active_sessions = [
            sid for sid, last_activity in self._active_sessions.items()
            if last_activity < cutoff_time
        ]

        for session_id in old_active_sessions:
            del self._active_sessions[session_id]

        total_removed = removed_count + len(old_active_sessions)

        if total_removed > 0:
            self.logger.info("Limpeza concluída: %s sessões antigas removidas",
                            total_removed)

        return total_removed

    def generate_session_id(self) -> str:
        """
        Gera um novo ID de sessão único.

        Returns:
            ID de sessão único
        """
        return str(uuid.uuid4())[:8]  # 8 caracteres para facilitar debug

    def export_conversation(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Exporta uma conversa completa.

        Args:
            session_id: ID da sessão

        Returns:
            Dicionário com dados da conversa ou None se não existe
        """
        if session_id not in self.history_manager.sessions:
            return None

        context = self.history_manager.sessions[session_id]

        return context.to_dict()


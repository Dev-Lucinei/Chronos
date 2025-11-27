"""
Conversation Command Handlers.

Handlers para comandos relacionados ao sistema conversacional.
"""

from typing import Any
from . import CommandHandler


class ConversationHistoryHandler(CommandHandler):
    """Handler para exibir histórico da conversa."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/history"]
    
    @property
    def category(self) -> str:
        return "conversation"
    
    def execute(self) -> bool:
        """Exibe histórico da conversa atual."""
        conversation_manager = self.dependencies.get('conversation_manager')
        session_id = self.dependencies.get('session_id')
        
        if not conversation_manager or not session_id:
            self.view.display_message("⚠️ Sistema conversacional não disponível")
            return True
        
        history = conversation_manager.get_contextual_history(session_id, limit=10)
        
        if not history:
            self.view.display_message("Nenhum histórico de conversa disponível.")
            return True
        
        self.view.display_message("=== Histórico da Conversa ===")
        
        for i, entry in enumerate(history, 1):
            role_icon = "👤" if entry.role == "user" else "🤖" if entry.role == "agent" else "⚙️"
            timestamp = entry.timestamp.strftime("%H:%M:%S")
            
            # Truncar conteúdo longo
            content = entry.content
            if len(content) > 100:
                content = content[:97] + "..."
            
            self.view.display_message(f"{i}. {role_icon} [{timestamp}] {content}")
            
            # Mostrar entidades se houver
            if entry.entities:
                entity_names = [e.name for e in entry.entities[:3]]
                entities_str = ", ".join(entity_names)
                if len(entry.entities) > 3:
                    entities_str += f" (e mais {len(entry.entities) - 3})"
                self.view.display_message(f"   📎 Entidades: {entities_str}")
        
        return True


class ClearConversationHandler(CommandHandler):
    """Handler para limpar a conversa atual."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/clear"]
    
    @property
    def category(self) -> str:
        return "conversation"
    
    def execute(self) -> bool:
        """Limpa a conversa atual."""
        conversation_manager = self.dependencies.get('conversation_manager')
        session_id = self.dependencies.get('session_id')
        
        if not conversation_manager or not session_id:
            self.view.display_message("⚠️ Sistema conversacional não disponível")
            return True
        
        success = conversation_manager.clear_conversation(session_id)
        
        if success:
            # Nota: O session_id será regerado pelo caller
            self.view.display_message("✅ Conversa limpa. Nova sessão iniciada.")
        else:
            self.view.display_message("⚠️ Nenhuma conversa ativa para limpar.")
        
        return True


class ConversationSummaryHandler(CommandHandler):
    """Handler para exibir resumo da conversa."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/summary"]
    
    @property
    def category(self) -> str:
        return "conversation"
    
    def execute(self) -> bool:
        """Exibe resumo da conversa atual."""
        conversation_manager = self.dependencies.get('conversation_manager')
        session_id = self.dependencies.get('session_id')
        
        if not conversation_manager or not session_id:
            self.view.display_message("⚠️ Sistema conversacional não disponível")
            return True
        
        summary = conversation_manager.get_session_summary(session_id)
        
        self.view.display_message("=== Resumo da Conversa ===")
        self.view.display_message(summary)
        
        # Mostrar foco atual
        current_focus = conversation_manager.get_current_focus(session_id)
        if current_focus:
            self.view.display_message(f"\n🎯 Foco atual: {current_focus.name} ({current_focus.type.value})")
        
        return True


class TrackedEntitiesHandler(CommandHandler):
    """Handler para exibir entidades rastreadas."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/entities"]
    
    @property
    def category(self) -> str:
        return "conversation"
    
    def execute(self) -> bool:
        """Exibe entidades rastreadas na conversa."""
        conversation_manager = self.dependencies.get('conversation_manager')
        session_id = self.dependencies.get('session_id')
        
        if not conversation_manager or not session_id:
            self.view.display_message("⚠️ Sistema conversacional não disponível")
            return True
        
        entities = conversation_manager.get_active_entities(session_id, limit=15)
        
        if not entities:
            self.view.display_message("Nenhuma entidade rastreada na conversa atual.")
            return True
        
        self.view.display_message("=== Entidades Rastreadas ===")
        
        # Agrupar por tipo
        entities_by_type = {}
        for entity in entities:
            entity_type = entity.type.value
            if entity_type not in entities_by_type:
                entities_by_type[entity_type] = []
            entities_by_type[entity_type].append(entity)
        
        # Mostrar por tipo
        type_icons = {
            'file': '📄',
            'project': '📁',
            'tool': '🔧',
            'concept': '💡',
            'command': '⚙️',
            'result': '📊'
        }
        
        for entity_type, type_entities in entities_by_type.items():
            icon = type_icons.get(entity_type, '📌')
            self.view.display_message(f"\n{icon} {entity_type.upper()}:")
            
            for entity in type_entities:
                relevance = f"{entity.relevance_score:.2f}"
                mentions = f"{entity.mention_count}x"
                
                aliases_str = ""
                if entity.aliases:
                    aliases_str = f" (aliases: {', '.join(entity.aliases[:2])})"
                
                self.view.display_message(
                    f"  • {entity.name} - relevância: {relevance}, menções: {mentions}{aliases_str}"
                )
        
        return True


class ConversationStatsHandler(CommandHandler):
    """Handler para exibir estatísticas da conversa."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/conversation-stats", "/conv-stats"]
    
    @property
    def category(self) -> str:
        return "conversation"
    
    def execute(self) -> bool:
        """Exibe estatísticas da conversa atual."""
        conversation_manager = self.dependencies.get('conversation_manager')
        session_id = self.dependencies.get('session_id')
        
        if not conversation_manager or not session_id:
            self.view.display_message("⚠️ Sistema conversacional não disponível")
            return True
        
        # Obter estatísticas básicas
        history = conversation_manager.get_contextual_history(session_id)
        entities = conversation_manager.get_active_entities(session_id)
        
        user_messages = sum(1 for entry in history if entry.role == "user")
        agent_messages = sum(1 for entry in history if entry.role == "agent")
        tool_executions = sum(1 for entry in history if entry.role == "tool")
        
        self.view.display_message("=== Estatísticas da Conversa ===")
        self.view.display_message(f"📊 Total de mensagens: {len(history)}")
        self.view.display_message(f"👤 Mensagens do usuário: {user_messages}")
        self.view.display_message(f"🤖 Mensagens do agente: {agent_messages}")
        self.view.display_message(f"⚙️ Execuções de ferramentas: {tool_executions}")
        self.view.display_message(f"📎 Entidades rastreadas: {len(entities)}")
        
        return True

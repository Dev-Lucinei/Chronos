"""
Command Pattern Implementation for Agent Commands.

Este módulo implementa o padrão Command para desacoplar a execução de comandos
CLI da lógica principal do AgentPresenter, reduzindo complexidade e melhorando
testabilidade.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class CommandHandler(ABC):
    """
    Classe base abstrata para handlers de comandos.
    
    Cada comando específico deve herdar desta classe e implementar
    o método execute().
    """
    
    def __init__(self, view: Any, **dependencies):
        """
        Inicializa o handler com suas dependências.
        
        Args:
            view: Interface de visualização (ConsoleView)
            **dependencies: Dependências específicas do comando (opcional)
        """
        self.view = view
        self.dependencies = dependencies
    
    @abstractmethod
    def execute(self) -> bool:
        """
        Executa a lógica do comando.
        
        Returns:
            bool: True se o comando foi executado com sucesso, False caso contrário.
        """
        pass
    
    @property
    @abstractmethod
    def command_names(self) -> list[str]:
        """
        Retorna lista de nomes/aliases que acionam este comando.
        
        Returns:
            list[str]: Lista de strings de comando (ex: ["/help", "/?"])
        """
        pass
    
    @property
    def category(self) -> str:
        """
        Categoria do comando para agrupamento em ajuda.
        
        Returns:
            str: Nome da categoria (ex: "optimization", "conversation")
        """
        return "general"
    
    def _safe_execute(self, func, error_message: str):
        """
        Helper para executar funções com tratamento de erro.
        
        Args:
            func: Função a ser executada
            error_message: Mensagem de erro a exibir se falhar
        """
        try:
            return func()
        except Exception as e:
            logger.error(f"{error_message}: {e}", exc_info=True)
            self.view.display_message(f"❌ {error_message}: {e}")
            return None


class CommandRegistry:
    """
    Registry Pattern para gerenciar handlers de comandos.
    
    Responsável por:
    - Registrar handlers de comando
    - Mapear strings de comando para handlers
    - Executar comandos baseados em input do usuário
    """
    
    def __init__(self):
        """Inicializa o registry vazio."""
        self._handlers: Dict[str, CommandHandler] = {}
        self._command_map: Dict[str, str] = {}  # comando -> handler_id
        logger.info("CommandRegistry inicializado")
    
    def register(self, handler: CommandHandler, handler_id: Optional[str] = None):
        """
        Registra um novo handler de comando.
        
        Args:
            handler: Instância do handler a registrar
            handler_id: ID único para o handler (opcional, usa nome da classe se não fornecido)
        """
        if handler_id is None:
            handler_id = handler.__class__.__name__
        
        self._handlers[handler_id] = handler
        
        # Mapear todos os nomes de comando para este handler
        for cmd in handler.command_names:
            self._command_map[cmd.lower()] = handler_id
        
        logger.debug(f"Handler '{handler_id}' registrado com comandos: {handler.command_names}")
    
    def execute(self, user_input: str) -> bool:
        """
        Tenta executar um comando baseado no input do usuário.
        
        Args:
            user_input: String de input do usuário
        
        Returns:
            bool: True se um comando foi encontrado e executado, False caso contrário
        """
        command = user_input.lower().strip()
        
        if command in self._command_map:
            handler_id = self._command_map[command]
            handler = self._handlers[handler_id]
            
            logger.debug(f"Executando comando '{command}' via handler '{handler_id}'")
            return handler.execute()
        
        return False
    
    def get_all_commands(self) -> Dict[str, list[str]]:
        """
        Retorna todos os comandos agrupados por categoria.
        
        Returns:
            Dict[str, list[str]]: Mapeamento de categoria -> lista de comandos
        """
        categorized = {}
        
        for handler_id, handler in self._handlers.items():
            category = handler.category
            if category not in categorized:
                categorized[category] = []
            categorized[category].extend(handler.command_names)
        
        return categorized
    
    def get_handler_count(self) -> int:
        """Retorna o número de handlers registrados."""
        return len(self._handlers)
    
    def get_command_count(self) -> int:
        """Retorna o número total de comandos mapeados."""
        return len(self._command_map)

import os
import json
import logging
from typing import Dict, Any, Optional, List


class ToolRegistry:
    """Armazena e gerencia as ferramentas disponíveis para o agente."""

    def __init__(self):
        self.tools: Dict[str, Dict[str, str]] = {}
        logging.info("ToolRegistry inicializado.")

    def register_tool(self, intent: str, script: str, function: str):
        """
        Registra uma única ferramenta.

        Args:
            intent: A intenção que aciona a ferramenta (ex: 'create_plan').
            script: O nome do arquivo de script da ferramenta (ex: 'planning_tool.py').
            function: O nome da função principal dentro do script.
        """
        self.tools[intent] = {"script": script, "function": function}
        logging.debug(
            f"Ferramenta '{intent}' registrada com script '{script}' e função '{function}'."
        )

    def load_tools_from_config(self, config_path: str):
        """Carrega e registra ferramentas a partir de um arquivo de configuração JSON."""
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)

            for tool in config.get("tools", []):
                self.register_tool(tool["intent"], tool["script"], tool["function"])
        except FileNotFoundError:
            logging.error(
                f"Arquivo de configuração de ferramentas não encontrado em: {config_path}"
            )
        except (json.JSONDecodeError, KeyError) as e:
            logging.error(
                f"Erro ao parsear o arquivo de configuração de ferramentas {config_path}: {e}"
            )

    def get_tool_info(self, intent: str) -> Optional[Dict[str, str]]:
        """Retorna o dicionário de informações de uma ferramenta pela sua intenção."""
        return self.tools.get(intent)

    def get_path_parameter_keys(self) -> Dict[str, bool]:
        """
        Retorna um dicionário de todos os parâmetros que são caminhos de arquivo
        e se eles esperam uma lista.
        Ex: {'path_to_analyze': False, 'context_files': True}
        """
        path_keys = {}
        for tool_info in self.tools.values():
            path_keys.update(tool_info.get("path_parameters", {}))
        return path_keys

    def list_tools(self) -> Dict[str, Dict[str, str]]:
        """Retorna um dicionário completo de intenções e suas informações associadas."""
        return self.tools


class ApplicationState:
    """Contém o estado geral da aplicação (o 'Model' no padrão MVP)."""

    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.reasoning_model: Optional[str] = None
        self.conversation_history: List[Dict[str, str]] = []

    def set_reasoning_model(self, model_name: str):
        self.reasoning_model = model_name

    def add_to_history(self, role: str, content: str):
        """Adiciona uma nova entrada ao histórico da conversa."""
        self.conversation_history.append({"role": role, "content": content})
        logging.debug(f"Adicionado ao histórico: {role}")

    def get_formatted_history(self) -> str:
        """Formata o histórico da conversa para ser injetado em um prompt."""
        if not self.conversation_history:
            return "Nenhum histórico de conversa ainda."

        formatted_history = "\n".join(
            [f"- {entry['role']}: {entry['content']}" for entry in self.conversation_history]
        )
        return formatted_history

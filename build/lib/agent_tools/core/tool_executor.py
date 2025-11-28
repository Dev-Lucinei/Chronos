import subprocess
import sys
import os
import logging
import importlib
from pathlib import Path


class ToolExecutor:
    """
    Responsável por executar funções de ferramentas, seja por importação direta (preferencial)
    ou como subprocessos (legado).
    """

    def __init__(self, venv_python_path: str):
        self.venv_python_path = venv_python_path
        logging.info(f"ToolExecutor inicializado com Python do venv: {self.venv_python_path}")

    def execute_tool(
        self, tool_script_path: str, function_name: str, args: dict
    ) -> tuple[str, str, int]:
        """
        Executa uma função de ferramenta Python via importação direta.

        Args:
            tool_script_path: O caminho para o script da ferramenta (ex: 'planning_tool.py').
            function_name: O nome da função a ser executada dentro do módulo.
            args: Um dicionário de argumentos a serem passados para a função da ferramenta.

        Returns:
            Uma tupla contendo (stdout, stderr, exit_code).
        """
        # Constrói o nome completo do módulo no formato 'src.agent_tools.tools.modulo'
        # Ex: 'src.agent_tools.tools.docs_tool'
        module_stem = Path(tool_script_path).stem

        # Determinar o pacote correto baseado no caminho
        if "methodology" in tool_script_path:
            full_module_name = f"src.agent_tools.methodology.{module_stem}"
        elif "tools" in tool_script_path:
            full_module_name = f"src.agent_tools.tools.{module_stem}"
        else:
            # Fallback para estrutura antiga
            package_name = Path(tool_script_path).parent.name
            full_module_name = f"src.agent_tools.{package_name}.{module_stem}"

        if not function_name:
            error_message = (
                f"Erro: Nenhum nome de função foi fornecido para a ferramenta '{module_stem}'."
            )
            logging.error(error_message)
            return "", error_message, 1

        try:
            # Importa o módulo dinamicamente usando seu nome completo.
            # Isso garante que as importações relativas dentro do módulo funcionem.
            tool_module = importlib.import_module(full_module_name)
            tool_function = getattr(tool_module, function_name)

            logging.debug(
                f"Executando função '{function_name}' do módulo '{full_module_name}' com args: {args}"
            )

            # Chama a função diretamente com os parâmetros desempacotados
            result = tool_function(**args)

            logging.info(f"Função '{function_name}' executada com sucesso.")
            return (
                str(result),
                "",
                0,
            )  # Retorna resultado como stdout, sem erro, e código de saída 0

        except Exception as e:
            error_message = f"Erro ao executar a ferramenta '{tool_script_path}' via import: {e}"
            logging.error(error_message, exc_info=True)
            return "", error_message, 1

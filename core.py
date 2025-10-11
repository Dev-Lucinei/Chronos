import sys
import os
import json
import logging
from textwrap import dedent
from typing import Dict, Any

from .gemini_api import call_gemini, get_available_models
from .tool_executor import ToolExecutor
# Importando os novos componentes do MVP
from .view import ConsoleView
from .state import ApplicationState

# Configuração do logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

PROMPTS_DIR = os.path.dirname(__file__)

class AgentPresenter:
    """
    O "Apresentador" no padrão MVP.
    Orquestra a lógica da aplicação, mediando entre a View (console) e o Model (estado).
    """
    # Constantes para intenções e comandos
    INTENT_UNKNOWN = "unknown"
    INTENT_LIST_TOOLS = "list_tools"
    EXIT_COMMANDS = ["sair", "exit", "quit"]


    def __init__(self, model: ApplicationState, view: ConsoleView):
        print("DEBUG: AgentPresenter inicializado.", file=sys.stderr)
        logging.info("Inicializando o AgentPresenter.")
        self.model = model
        self.view = view
        
        # Usa o mesmo interpretador Python que está executando este script.
        # Isso garante que as ferramentas rodem no mesmo ambiente virtual.
        current_python_executable = sys.executable
        self.tool_executor = ToolExecutor(current_python_executable)
        logging.info(f"ToolExecutor usará o interpretador: {current_python_executable}")

        self._select_reasoning_model()
        self._register_tools()

    def _select_reasoning_model(self):
        """Orquestra a seleção interativa do modelo de raciocínio."""
        logging.debug("Selecionando modelo Gemini para raciocínio interno...")
        available_models = get_available_models()
        if not available_models:
            logging.critical("Nenhum modelo Gemini encontrado. Verifique sua chave de API.")
            sys.exit(1)

        # Simplificado para usar a lógica da view
        chosen_model = self.view.prompt_for_model_choice(available_models)
        self.model.set_reasoning_model(chosen_model)
        logging.info(f"Modelo Gemini selecionado para raciocínio: {self.model.reasoning_model}")

    def _register_tools(self):
        """Registra as ferramentas a partir de um arquivo de configuração."""
        config_path = os.path.join(os.path.dirname(__file__), 'tools_config.json')
        self.model.tool_registry.load_tools_from_config(config_path)
        logging.info(f"Ferramentas registradas a partir de {config_path}")

    def _load_prompt(self, filename: str) -> str:
        """Carrega um template de prompt de um arquivo."""
        try:
            with open(os.path.join(PROMPTS_DIR, filename), 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logging.error(f"Arquivo de prompt não encontrado: {filename}")
            return "" # Retorna string vazia para evitar quebras

    def _interpret_user_intent(self, user_input: str) -> dict:
        """
        Usa a API Gemini para interpretar a intenção do usuário e extrair parâmetros.
        """
        history = self.model.get_formatted_history()
        prompt_template = self._load_prompt('interpret_intent.prompt')
        prompt = prompt_template.format(history=history, user_input=user_input)
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            # Tenta extrair o JSON da resposta do Gemini
            if "```json" in response_text and "```" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                logging.warning(f"Resposta do Gemini não contém JSON esperado: {response_text}")
                return {"intent": "unknown", "parameters": {}}
        except Exception as e:
            logging.error(f"Erro ao interpretar intenção: {e}", exc_info=True)
            return {"intent": "unknown", "parameters": {}}

    def _formulate_conversational_response(self, user_input: str, tool_script: str, parameters: dict, stdout: str, stderr: str, exit_code: int) -> str:
        """
        Usa a API Gemini para gerar uma resposta conversacional a partir do resultado de uma ferramenta.
        """
        prompt_template = self._load_prompt('formulate_response.prompt')
        prompt = prompt_template.format(user_input=user_input, tool_script=tool_script, parameters=parameters, stdout=stdout, stderr=stderr, exit_code=exit_code)
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            return response_text.strip()
        except Exception as e:
            logging.error(f"Erro ao formular resposta conversacional: {e}", exc_info=True)
            return "Desculpe, não consegui formular uma resposta conversacional para este resultado."

    def _formulate_clarification_response(self, user_input: str) -> str:
        """Gera uma resposta para interações que não acionam uma ferramenta."""
        history = self.model.get_formatted_history()
        prompt_template = self._load_prompt('formulate_clarification.prompt')
        prompt = prompt_template.format(history=history, user_input=user_input)
        response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
        return response_text.strip()

    def _resolve_parameter_paths(self, parameters: dict) -> dict:
        """
        Converte todos os parâmetros que representam caminhos de arquivo para caminhos absolutos.
        """
        # Lê os metadados de caminhos do registro de ferramentas
        path_keys = self.model.tool_registry.get_path_parameter_keys()

        for key, is_list in path_keys.items():
            if key in parameters:
                if is_list and isinstance(parameters[key], list):
                    parameters[key] = [os.path.abspath(p) for p in parameters[key]]
                elif not is_list and isinstance(parameters[key], str):
                    parameters[key] = os.path.abspath(parameters[key])
        
        logging.debug(f"Parâmetros com caminhos resolvidos: {parameters}")
        return parameters

    def run(self):
        """
        Inicia o loop principal de interação do agente.
        """
        self.view.show_startup_message()
        while True:
            try:
                user_input = self.view.get_user_input()

                if user_input.lower() in self.EXIT_COMMANDS:
                    self.view.show_shutdown_message()
                    break
                
                if not user_input.strip():
                    continue

                logging.debug(f"Interpretando intenção para: '{user_input}'")
                intent_data = self._interpret_user_intent(user_input)
                intent = intent_data.get("intent", self.INTENT_UNKNOWN)
                parameters = intent_data.get("parameters", {})

                if intent == self.INTENT_LIST_TOOLS:
                    self._handle_list_tools(user_input)
                elif intent != self.INTENT_UNKNOWN:
                    resolved_params = self._resolve_parameter_paths(parameters)
                    self._handle_tool_execution(user_input, intent, resolved_params)
                else:
                    self._handle_unknown_intent(user_input)

            except (KeyboardInterrupt, EOFError):
                self.view.show_shutdown_message()
                break
            except Exception as e:
                logging.critical(f"Ocorreu um erro inesperado no loop principal: {e}", exc_info=True)
                break

    def _handle_list_tools(self, user_input: str):
        """Lida com a intenção de listar as ferramentas disponíveis."""
        tools = self.model.tool_registry.list_tools()
        stdout = "\n".join([f"- {name} (script: {info['script']})" for name, info in tools.items()])
        
        conversational_response = self._formulate_conversational_response(
            user_input=user_input,
            tool_script="list_tools (internal command)",
            parameters={},
            stdout=stdout,
            stderr="",
            exit_code=0
        )
        self.view.display_message(conversational_response)
        self.model.add_to_history("user", user_input)
        self.model.add_to_history("agent", conversational_response)

    def _handle_tool_execution(self, user_input: str, intent: str, parameters: Dict[str, Any]):
        """Lida com a execução de uma ferramenta baseada na intenção."""
        tool_info = self.model.tool_registry.get_tool_info(intent)
        if not tool_info:
            self.view.display_message(f"A intenção '{intent}' foi reconhecida, mas não há nenhuma ferramenta registrada para executá-la.")
            self.model.add_to_history("user", user_input)
            self.model.add_to_history("agent", f"Intenção '{intent}' reconhecida, mas sem ferramenta.")
            return

        tool_script_name = tool_info.get('script')
        function_name = tool_info.get('function')
        tool_script_path = os.path.join(os.path.dirname(__file__), tool_script_name)

        if not function_name:
            logging.error(f"Nenhuma função definida para a ferramenta '{tool_script_name}' no registro.")
            return

        self.view.display_message(f"Intenção '{intent}' reconhecida. Executando a ferramenta '{tool_script_name}'...")
        stdout, stderr, exit_code = self.tool_executor.execute_tool(tool_script_path, function_name, parameters)
        
        conversational_response = self._formulate_conversational_response(
            user_input=user_input,
            tool_script=tool_script_name,
            parameters=parameters,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code
        )
        self.view.display_message(conversational_response)

    def _handle_unknown_intent(self, user_input: str):
        """Lida com uma intenção não reconhecida, pedindo clarificação."""
        clarification_response = self._formulate_clarification_response(user_input)
        self.view.display_message(clarification_response)
        self.model.add_to_history("user", user_input)
        self.model.add_to_history("agent", clarification_response)

if __name__ == "__main__":
    # O ponto de entrada agora monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    presenter.run()

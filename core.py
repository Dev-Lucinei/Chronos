import sys
import os
import json
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini, get_available_models
from tool_executor import ToolExecutor
# Importando os novos componentes do MVP
from view import ConsoleView
from state import ApplicationState

class AgentPresenter:
    """
    O "Apresentador" no padrão MVP.
    Orquestra a lógica da aplicação, mediando entre a View (console) e o Model (estado).
    """
    def __init__(self, model: ApplicationState, view: ConsoleView):
        print("DEBUG: AgentPresenter inicializado.", file=sys.stderr)
        self.model = model
        self.view = view
        
        # Usa o mesmo interpretador Python que está executando este script.
        # Isso garante que as ferramentas rodem no mesmo ambiente virtual.
        current_python_executable = sys.executable
        self.tool_executor = ToolExecutor(current_python_executable)
        print(f"DEBUG: ToolExecutor usará o interpretador: {current_python_executable}", file=sys.stderr)

        self._select_reasoning_model()
        self._register_tools()

    def _select_reasoning_model(self):
        """Orquestra a seleção interativa do modelo de raciocínio."""
        print("DEBUG: Selecionando modelo Gemini para raciocínio interno...", file=sys.stderr)
        available_models = get_available_models()
        if not available_models:
            print("ERRO: Nenhum modelo Gemini encontrado. Verifique sua chave de API.", file=sys.stderr)
            sys.exit(1)

        prioritized_models = self._get_prioritized_models(available_models)
        if not prioritized_models:
            print("ERRO: Nenhum modelo Gemini filtrado pôde ser selecionado.", file=sys.stderr)
            sys.exit(1)

        chosen_model = self._prompt_user_for_model_choice(prioritized_models)
        self.model.set_reasoning_model(chosen_model)
        print(f"DEBUG: Modelo Gemini selecionado para raciocínio: {self.model.reasoning_model}", file=sys.stderr)

    def _get_prioritized_models(self, available_models: list, limit: int = 5) -> list:
        """Filtra e prioriza a lista de modelos para apresentar ao usuário."""
        model_families = ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-1.0-pro", "gemini-pro"]
        filtered_models = []
        found_families = set()

        # Prioriza versões 'latest'
        for family in model_families:
            latest_version = f"models/{family}-latest"
            if latest_version in available_models and family not in found_families:
                filtered_models.append(latest_version)
                found_families.add(family)
        
        # Adiciona outros modelos se a lista ainda não estiver cheia
        for model in available_models:
            if len(filtered_models) >= limit:
                break
            if model not in filtered_models and "gemini" in model:
                try:
                    family_name = model.split('/')[1].rsplit('-', 1)[0]
                    if family_name not in found_families:
                        filtered_models.append(model)
                        found_families.add(family_name)
                except IndexError:
                    continue # Ignora modelos com nomes malformados
        
        return filtered_models

    def _prompt_user_for_model_choice(self, models: list) -> str:
        """Exibe a lista de modelos e captura a escolha do usuário."""
        print("\nPor favor, escolha um modelo para o raciocínio do agente:")
        for i, model_name in enumerate(models):
            print(f"  [{i + 1}] {model_name}")

        while True:
            try:
                choice = input(f"Digite o número do modelo (1-{len(models)}): ")
                choice_index = int(choice) - 1
                if 0 <= choice_index < len(models):
                    return models[choice_index]
                else:
                    print("Seleção inválida. Por favor, tente novamente.")
            except ValueError:
                print("Entrada inválida. Por favor, digite um número.")
            except (KeyboardInterrupt, EOFError):
                print("\nSeleção de modelo cancelada. Encerrando agente.")
                sys.exit(0)

    def _register_tools(self):
        """
        Registra as ferramentas disponíveis no ToolRegistry.
        """
        # Acessa o tool_registry através do modelo
        self.model.tool_registry.register_tool("analyze_quality", "quality_tool.py")
        self.model.tool_registry.register_tool("create_plan", "planning_tool.py")
        self.model.tool_registry.register_tool("generate_docs", "docs_tool.py")
        self.model.tool_registry.register_tool("create_requirements", "requirements_tool.py")
        self.model.tool_registry.register_tool("scaffold_test", "testing_tool.py")
        self.model.tool_registry.register_tool("propose_architecture", "architecture_tool.py")
        # Adicionar outras ferramentas conforme forem sendo desenvolvidas/integradas

    def _interpret_user_intent(self, user_input: str) -> dict:
        """
        Usa a API Gemini para interpretar a intenção do usuário e extrair parâmetros.
        """
        prompt = f"""
        Você é um assistente de IA que interpreta comandos de usuário para orquestrar ferramentas de desenvolvimento.
        Sua tarefa é analisar a solicitação do usuário e identificar a intenção principal e quaisquer parâmetros relevantes.

        As intenções possíveis são:
        - `list_tools`: Listar todas as ferramentas disponíveis. Não possui parâmetros.
        - `analyze_quality`: Analisar a qualidade de um arquivo de código. Parâmetros: `file_path` (string).
        - `create_plan`: Criar um plano de ação. Parâmetros: `task_description` (string) ou `context_files` (list[string]).
        - `generate_docs`: Gerar documentação para um arquivo ou projeto. Parâmetros: `path` (string, pode ser arquivo ou diretório).
        - `create_requirements`: Criar uma especificação de requisitos. Parâmetros: `task_description` (string).
        - `scaffold_test`: Gerar um esqueleto de teste para um arquivo. Parâmetros: `source_file` (string), `framework` (string, opcional, padrão 'pytest').
        - `propose_architecture`: Propor uma arquitetura de software. Parâmetros: `context_files` (list[string]).
        - `unknown`: Se a intenção não puder ser claramente identificada.

        A saída deve ser um objeto JSON com as chaves "intent" e "parameters".
        Se a intenção for `unknown`, os parâmetros devem ser um objeto vazio.
        Certifique-se de que o JSON seja válido e completo.

        Exemplos de saída:
        - Usuário: "Analise a qualidade do meu arquivo main.py"
          Saída: ```json\n{{ "intent": "analyze_quality", "parameters": {{ "file_path": "main.py" }} }}\n```
        - Usuário: "Crie um plano para desenvolver um sistema de login"
          Saída: ```json\n{{ "intent": "create_plan", "parameters": {{ "task_description": "desenvolver um sistema de login" }} }}\n```
        - Usuário: "Gere a documentação para a pasta src"
          Saída: ```json\n{{ "intent": "generate_docs", "parameters": {{ "path": "src" }} }}\n```
        - Usuário: "leia os arquivos README.md e ROADMAP.md para criar um plano"
          Saída: ```json\n{{ "intent": "create_plan", "parameters": {{ "context_files": ["README.md", "ROADMAP.md"] }} }}\n```
        - Usuário: "Olá"
          Saída: ```json\n{{ "intent": "unknown", "parameters": {{}} }}\n```

        **Solicitação do Usuário:**
        "{user_input}"
        """
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            # Tenta extrair o JSON da resposta do Gemini
            if "```json" in response_text and "```" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                print(f"WARN: Resposta do Gemini não contém JSON esperado: {response_text}", file=sys.stderr)
                return {"intent": "unknown", "parameters": {}}
        except Exception as e:
            print(f"ERROR: Erro ao interpretar intenção: {e}", file=sys.stderr)
            return {"intent": "unknown", "parameters": {}}

    def _formulate_conversational_response(self, user_input: str, tool_script: str, parameters: dict, stdout: str, stderr: str, exit_code: int) -> str:
        """
        Usa a API Gemini para gerar uma resposta conversacional a partir do resultado de uma ferramenta.
        """
        prompt = f"""
        Você é um assistente de IA que ajuda a apresentar resultados técnicos de forma clara e conversacional para um usuário.
        O usuário fez a seguinte solicitação: "{user_input}"
        A ferramenta executada foi: "{tool_script}" com os parâmetros: {parameters}.
        O resultado técnico obtido foi:
        --- Saída Padrão (stdout) ---
        {stdout}
        --- Saída de Erro (stderr) ---
        {stderr}
        --- Código de Saída ---
        {exit_code}

        Por favor, resuma este resultado em uma resposta amigável e útil para o usuário. Se houve erros, explique-os de forma compreensível. Se a execução foi bem-sucedida, descreva o que foi feito ou qual o resultado principal. Evite jargões técnicos excessivos.
        """
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            return response_text.strip()
        except Exception as e:
            print(f"ERROR: Erro ao formular resposta conversacional: {e}", file=sys.stderr)
            return "Desculpe, não consegui formular uma resposta conversacional para este resultado."

    def _formulate_clarification_response(self, user_input: str) -> str:
        """Gera uma resposta para interações que não acionam uma ferramenta."""
        prompt = f"""
        Você é um assistente de IA amigável e prestativo. O usuário disse algo que você não entendeu como um comando para uma ferramenta.
        Sua tarefa é responder de forma natural e conversacional.

        - Se for uma saudação, responda à saudação.
        - Se for uma pergunta vaga, peça mais detalhes.
        - Se parecer que o usuário está perdido, sugira que ele pode pedir para 'listar as ferramentas disponíveis'.

        Entrada do usuário: "{user_input}"
        """
        response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
        return response_text.strip()

    def run(self):
        """
        Inicia o loop principal de interação do agente.
        """
        self.view.show_startup_message()

        while True:
            try:
                user_input = self.view.get_user_input()

                if user_input.lower() in ["sair", "exit", "quit"]:
                    self.view.show_shutdown_message()
                    break
                
                if not user_input.strip(): # Ignora entradas vazias
                    continue

                print(f"DEBUG: Interpretando intenção para: '{user_input}'", file=sys.stderr)
                intent_data = self._interpret_user_intent(user_input)
                
                intent = intent_data.get("intent", "unknown")
                parameters = intent_data.get("parameters", {})

                # Converte caminhos de arquivo para absolutos para evitar ambiguidades
                path_keys_single = ['file_path', 'path', 'source_file']
                path_keys_list = ['context_files']

                for key in path_keys_single:
                    if key in parameters and isinstance(parameters[key], str):
                        parameters[key] = os.path.abspath(parameters[key])
                
                for key in path_keys_list:
                    if key in parameters and isinstance(parameters[key], list):
                        parameters[key] = [os.path.abspath(p) for p in parameters[key]]

                if intent == 'list_tools':
                    tools = self.model.tool_registry.list_tools()
                    self.view.display_tool_list(tools)
                    continue # Volta para o início do loop

                # Se a intenção for conhecida, executa a ferramenta
                if intent != 'unknown':
                    tool_script = self.model.tool_registry.get_tool_path(intent)
                    if tool_script:
                        self.view.display_message(
                            f"Intenção '{intent}' reconhecida. Executando a ferramenta '{tool_script}'..."
                        )

                        # Lógica de seleção de parâmetros para evitar enviar dados extras para as ferramentas.
                        # Para 'create_plan', se 'context_files' existir, use apenas ele.
                        tool_params = parameters
                        if intent == 'create_plan' and 'context_files' in parameters:
                            tool_params = {'context_files': parameters['context_files']}
                        elif intent == 'propose_architecture' and 'context_files' in parameters:
                            tool_params = {'context_files': parameters['context_files']}

                        stdout, stderr, exit_code = self.tool_executor.execute_tool(tool_script, tool_params)
                        
                        # --- NEW LOGIC FOR CONVERSATIONAL RESPONSE ---
                        conversational_response = self._formulate_conversational_response(
                            user_input=user_input,
                            tool_script=tool_script,
                            parameters=parameters,
                            stdout=stdout,
                            stderr=stderr,
                            exit_code=exit_code
                        )
                        self.view.display_message(conversational_response)
                        # --- END NEW LOGIC ---
                    else:
                        self.view.display_message(
                            f"A intenção '{intent}' foi reconhecida, mas não há nenhuma ferramenta registrada para executá-la."
                        )
                else:
                    clarification_response = self._formulate_clarification_response(user_input)
                    self.view.display_message(clarification_response)

            except (KeyboardInterrupt, EOFError):
                self.view.show_shutdown_message()
                break
            except Exception as e:
                print(f"\nOcorreu um erro inesperado no loop principal: {e}", file=sys.stderr)
                break

if __name__ == "__main__":
    # O ponto de entrada agora monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    presenter.run()

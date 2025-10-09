import sys
import os
import json
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini, get_available_models
from tool_registry import ToolRegistry
from tool_executor import ToolExecutor

class AgentCore:
    """
    O núcleo do agente de codificação autônomo.
    Responsável por interpretar a intenção do usuário, orquestrar ferramentas e gerenciar o fluxo da conversa.
    """
    def __init__(self):
        print("DEBUG: AgentCore inicializado.")
        self.tool_registry = ToolRegistry()
        
        # Caminho para o executável Python do ambiente virtual
        venv_python_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'venv', 'Scripts', 'python.exe')
        self.tool_executor = ToolExecutor(venv_python_path)

        self.reasoning_model = None
        self._select_reasoning_model()
        self._register_tools()

    def _select_reasoning_model(self):
        """
        Seleciona um modelo Gemini disponível para o raciocínio interno do agente.
        """
        print("DEBUG: Selecionando modelo Gemini para raciocínio interno...")
        available_models = get_available_models()
        
        for model in available_models:
            if "gemini" in model["name"] and "generateContent" in model["supported_methods"]:
                self.reasoning_model = model["name"]
                print(f"DEBUG: Modelo Gemini selecionado para raciocínio: {self.reasoning_model}")
                return
        
        print("ERRO: Nenhum modelo Gemini adequado encontrado para raciocínio interno. Verifique sua chave de API e a disponibilidade de modelos.", file=sys.stderr)
        sys.exit(1)

    def _register_tools(self):
        """
        Registra as ferramentas disponíveis no ToolRegistry.
        """
        # Exemplo de registro de ferramentas. Expandir conforme necessário.
        self.tool_registry.register_tool("analyze_quality", "quality_tool.py")
        self.tool_registry.register_tool("create_plan", "planning_tool.py")
        self.tool_registry.register_tool("generate_docs", "docs_tool.py")
        self.tool_registry.register_tool("create_requirements", "requirements_tool.py")
        self.tool_registry.register_tool("scaffold_test", "testing_tool.py")
        self.tool_registry.register_tool("propose_architecture", "architecture_tool.py")
        # Adicionar outras ferramentas conforme forem sendo desenvolvidas/integradas

    def _interpret_user_intent(self, user_input: str) -> dict:
        """
        Usa a API Gemini para interpretar a intenção do usuário e extrair parâmetros.
        """
        prompt = f"""
        Você é um assistente de IA que interpreta comandos de usuário para orquestrar ferramentas de desenvolvimento.
        Sua tarefa é analisar a solicitação do usuário e identificar a intenção principal e quaisquer parâmetros relevantes.

        As intenções possíveis são:
        - `analyze_quality`: Analisar a qualidade de um arquivo de código. Parâmetros: `file_path` (string).
        - `create_plan`: Criar um plano de ação. Parâmetros: `task_description` (string) ou `requirements_file` (string).
        - `generate_docs`: Gerar documentação para um arquivo ou projeto. Parâmetros: `path` (string, pode ser arquivo ou diretório).
        - `create_requirements`: Criar uma especificação de requisitos. Parâmetros: `task_description` (string).
        - `scaffold_test`: Gerar um esqueleto de teste para um arquivo. Parâmetros: `source_file` (string), `framework` (string, opcional, padrão 'pytest').
        - `propose_architecture`: Propor uma arquitetura de software. Parâmetros: `requirements_file` (string).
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
        - Usuário: "Olá"
          Saída: ```json\n{{ "intent": "unknown", "parameters": {{}} }}\n```

        **Solicitação do Usuário:**
        "{user_input}"
        """
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.reasoning_model)
            # Tenta extrair o JSON da resposta do Gemini
            if "```json" in response_text and "```" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                print(f"DEBUG: Resposta do Gemini não contém JSON esperado: {response_text}", file=sys.stderr)
                return {"intent": "unknown", "parameters": {}}
        except Exception as e:
            print(f"DEBUG: Erro ao interpretar intenção: {e}", file=sys.stderr)
            return {"intent": "unknown", "parameters": {}}

    def run(self):
        """
        Inicia o loop principal de interação do agente.
        """
        print("--- Agente de Codificação Iniciado ---")
        print("Digite 'sair' ou 'exit' para encerrar a sessão.")
        print("-" * 60)

        while True:
            try:
                user_input = input("Você: ")

                if user_input.lower() in ["sair", "exit", "quit"]:
                    print("\n--- Sessão do Agente encerrada. ---")
                    break
                
                if not user_input.strip(): # Ignora entradas vazias
                    continue

                print(f"DEBUG: Interpretando intenção para: '{user_input}'")
                intent_data = self._interpret_user_intent(user_input)
                
                intent = intent_data.get("intent", "unknown")
                parameters = intent_data.get("parameters", {})

                print(f"Agente: Intenção reconhecida: '{intent}' com parâmetros: {parameters}\n")

            except (KeyboardInterrupt, EOFError):
                print("\n\n--- Sessão do Agente encerrada pelo usuário. ---")
                break
            except Exception as e:
                print(f"\nOcorreu um erro inesperado no loop principal: {e}", file=sys.stderr)
                break

if __name__ == "__main__":
    agent = AgentCore()
    agent.run()

import argparse
import sys
import os
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def create_action_plan(requirements_spec: str) -> str:
    """
    Usa a API Gemini para gerar um plano de ação detalhado a partir de uma especificação de requisitos.
    """
    prompt = f"""
    Você é um gerente de projetos de software de IA. Sua tarefa é criar um plano de ação detalhado para um desenvolvedor de IA.
    O plano deve ser baseado na especificação de requisitos em formato YAML fornecida abaixo.

    Crie um plano de ação em Markdown com fases claras (ex: Configuração, Implementação, Testes, Documentação).
    Divida cada fase em tarefas atômicas e, se aplicável, liste as dependências entre elas.
    O plano deve ser prático e fácil de seguir.

    **Especificação de Requisitos (YAML):**
    ---
    {requirements_spec}
    ---
    """

    try:
        # Chama a API Gemini para gerar o plano
        action_plan = call_gemini(dedent(prompt))
        return action_plan
    except Exception as e:
        return f"Erro ao gerar o plano de ação: {e}"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Cria um plano de ação detalhado usando a API Gemini."
    )
    parser.add_argument(
        "requirements_file",
        nargs="?",
        type=argparse.FileType("r", encoding="utf-8"),
        default=sys.stdin,
        help="Caminho para o arquivo requirements.yaml (lê da entrada padrão se não for fornecido).",
    )
    args = parser.parse_args()

    with args.requirements_file as f:
        requirements_data = f.read()

    print("--- Plano de Ação (Gerado pela API) ---")
    action_plan = create_action_plan(requirements_data)
    print(action_plan)
    print("--- Fim do Plano de Ação ---")

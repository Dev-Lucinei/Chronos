import argparse
import sys
import os
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
# ao executar o script diretamente
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def create_requirements_spec(task_description: str) -> str:
    """
    Usa a API Gemini para transformar uma descrição de tarefa em uma especificação YAML estruturada.
    """
    prompt = f"""
    Você é um assistente de engenharia de software. Sua tarefa é converter uma solicitação de usuário em uma especificação de requisitos detalhada no formato YAML.

    Analise a seguinte descrição da tarefa e extraia:
    1.  **primary_goals**: Os principais objetivos ou resultados esperados.
    2.  **non_functional_requirements**: Requisitos como desempenho, segurança, legibilidade.
    3.  **constraints**: Quaisquer limitações ou tecnologias obrigatórias.
    4.  **ambiguities**: Pontos que estão vagos e precisam de esclarecimento.

    A saída deve ser apenas o código YAML.

    **Descrição da Tarefa:**
    "{task_description}"
    """

    # Chama a API Gemini para gerar a especificação
    yaml_spec = call_gemini(dedent(prompt))
    return yaml_spec

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Cria uma especificação de requisitos estruturada usando a API Gemini."
    )
    parser.add_argument(
        "task_description",
        type=str,
        help="A descrição da tarefa em linguagem natural.",
    )
    args = parser.parse_args()

    requirement_spec = create_requirements_spec(args.task_description)
    print("--- Especificação de Requisitos (Gerada pela API) ---")
    print(requirement_spec)
    print("--- Fim da Especificação ---")

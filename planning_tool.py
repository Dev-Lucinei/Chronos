import argparse
import sys
import os
from textwrap import dedent
from pathlib import Path

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def create_action_plan(context_files: list[str]) -> str:
    """
    Usa a API Gemini para gerar um plano de ação detalhado a partir do conteúdo de um ou mais arquivos de contexto.
    """
    aggregated_content = ""
    for file_path in context_files:
        try:
            content = Path(file_path).read_text(encoding="utf-8")
            aggregated_content += f"--- Conteúdo de: {os.path.basename(file_path)} ---\n{content}\n\n"
        except FileNotFoundError:
            return f"Erro: O arquivo de contexto '{file_path}' não foi encontrado."
        except Exception as e:
            return f"Erro ao ler o arquivo '{file_path}': {e}"

    if not aggregated_content:
        return "Erro: Nenhum conteúdo foi fornecido para criar o plano."

    prompt = f"""
    Você é um gerente de projetos de software de IA. Sua tarefa é criar um plano de ação detalhado para um desenvolvedor de IA.
    O plano deve ser baseado no contexto fornecido abaixo, que pode incluir arquivos de requisitos, READMEs ou outros documentos.

    Crie um plano de ação em Markdown com fases claras (ex: Configuração, Implementação, Testes, Documentação).
    Divida cada fase em tarefas atômicas e, se aplicável, liste as dependências entre elas.
    O plano deve ser prático e fácil de seguir.

    **Contexto do Projeto Fornecido:**
    ---
    {aggregated_content}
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
        description="Cria um plano de ação detalhado a partir de um ou mais arquivos de contexto usando a API Gemini."
    )
    parser.add_argument(
        "context_files",
        nargs="+",  # Aceita um ou mais argumentos
        type=str,
        help="Caminho para um ou mais arquivos de contexto (ex: README.md, requirements.yaml).",
    )
    args = parser.parse_args()

    print("--- Plano de Ação (Gerado pela API) ---")
    action_plan = create_action_plan(args.context_files)
    print(action_plan)
    print("--- Fim do Plano de Ação ---")

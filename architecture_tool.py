import argparse
import sys
import os
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def propose_architecture(requirements_spec: str) -> str:
    """
    Usa a API Gemini para propor uma arquitetura de software a partir de uma especificação de requisitos.
    """
    prompt = f"""
    Você é um arquiteto de software sênior. Sua tarefa é projetar uma arquitetura de alto nível para um novo projeto de software.
    A arquitetura deve ser baseada na especificação de requisitos em formato YAML fornecida abaixo.

    Sua proposta deve ser em formato Markdown e incluir:
    1.  Uma visão geral da arquitetura escolhida (ex: Monolito, Microsserviços, etc.) e a justificativa.
    2.  Um diagrama de componentes usando a sintaxe do Mermaid.js (`graph TD`).
    3.  Uma breve descrição da responsabilidade de cada componente no diagrama.

    **Especificação de Requisitos (YAML):**
    ---
    {requirements_spec}
    ---
    """

    # Chama a API Gemini para gerar a proposta de arquitetura
    architecture_proposal = call_gemini(dedent(prompt))
    return architecture_proposal

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Propõe uma arquitetura de software usando a API Gemini."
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

    print("--- Proposta de Arquitetura (Gerada pela API) ---")
    architecture_proposal = propose_architecture(requirements_data)
    print(architecture_proposal)
    print("--- Fim da Proposta de Arquitetura ---")

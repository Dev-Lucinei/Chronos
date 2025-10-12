from textwrap import dedent

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from pathlib import Path

def propose_architecture(requirements_spec: str = None, context_content: str = None) -> str:
    """
    Usa a API Gemini para propor uma arquitetura de software a partir de uma especificação de requisitos ou arquivos de contexto.
    """
    if not requirements_spec and not context_content:
        return "Erro: É necessário fornecer uma especificação de requisitos ou arquivos de contexto."

    context_str = ""
    if requirements_spec:
        context_str += f"Especificação de Requisitos (YAML):\n---\n{requirements_spec}\n---\n\n"

    if context_content:
        context_str += f"Arquivos de Contexto Adicionais:\n{context_content}"

    prompt = f"""
    Você é um arquiteto de software sênior.
    Sua tarefa é projetar uma arquitetura de alto nível para um novo projeto de software.
    A arquitetura deve ser baseada no contexto fornecido abaixo.

    Sua proposta deve ser em formato Markdown e incluir:
    1.  Uma visão geral da arquitetura escolhida (ex: Monolito, Microsserviços, etc.) e a justificativa.
    2.  Um diagrama de componentes usando a sintaxe do Mermaid.js (`graph TD`).
    3.  Uma breve descrição da responsabilidade de cada componente no diagrama.

    **Contexto do Projeto Fornecido:**
    ---
    {context_str}
    ---
    """

    # Chama a API Gemini para gerar a proposta de arquitetura
    architecture_proposal = call_gemini(dedent(prompt))
    return architecture_proposal

import sys
import os
from textwrap import dedent

from .gemini_api import call_gemini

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

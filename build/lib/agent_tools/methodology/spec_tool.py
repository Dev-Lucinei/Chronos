"""
spec_tool.py: Ferramenta para Geração de Especificações de Requisitos.

Esta ferramenta transforma uma descrição de alto nível de uma funcionalidade em um
documento de requisitos estruturado no formato Markdown, contendo User Stories
e Critérios de Aceitação no formato EARS.
"""

import sys
import os
from textwrap import dedent
from typing import Dict

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from ..api.gemini_api import call_gemini


def generate_spec(description: str) -> Dict[str, str]:
    """
    Gera um documento de requisitos a partir de uma descrição de funcionalidade.

    Args:
        description: A descrição em linguagem natural da funcionalidade desejada.

    Returns:
        Um dicionário contendo o conteúdo do `requirements.md` gerado.
        Ex: {"requirements_content": "# Requisitos\n..."}
    """
    if not description:
        raise ValueError("A descrição da funcionalidade não pode ser vazia.")

    prompt = dedent(
        f"""
        Você é um Analista de Negócios Sênior especializado em engenharia de requisitos de software.
        Sua tarefa é converter uma descrição de alto nível de uma funcionalidade em um documento de requisitos formal e estruturado em Markdown.

        O documento DEVE seguir estritamente a seguinte estrutura:
        1.  **Introdução**: Um parágrafo conciso explicando o propósito e o valor da funcionalidade.
        2.  **User Stories**: Uma ou mais histórias de usuário no formato "Como [tipo de usuário], eu quero [funcionalidade], para que [benefício]".
        3.  **Critérios de Aceitação**: Para cada User Story, liste critérios de aceitação claros e testáveis usando o formato EARS (Event-Action-Response-State). Exemplo: "QUANDO o usuário clica no botão 'Salvar' com dados inválidos, ENTÃO o sistema DEVE exibir uma mensagem de erro específica."
        4.  **Requisitos Não-Funcionais**: (Opcional, mas recomendado) Liste requisitos como Performance, Segurança, Usabilidade, etc.

        A saída deve ser APENAS o conteúdo Markdown do documento, começando com um título `# Requisitos: [Nome da Funcionalidade]`.
        Não inclua nenhuma explicação ou texto adicional fora do documento Markdown.

        **Descrição da Funcionalidade Fornecida:**
        ---
        {description}
        ---
    """
    )

    try:
        requirements_content = call_gemini(prompt)
        return {"requirements_content": requirements_content}
    except Exception as e:
        error_message = f"Erro ao chamar a API Gemini para gerar especificações: {e}"
        # Em um cenário real, poderíamos logar o erro e talvez tentar novamente.
        raise RuntimeError(error_message) from e

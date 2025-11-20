"""
impact_analysis_tool.py: Ferramenta para Análise de Impacto Sistêmico.

Esta ferramenta analisa um conjunto de requisitos em relação a um contexto de
código-fonte para identificar componentes afetados, estimar o nível de risco
e propor uma estratégia de teste inicial.
"""

import sys
import os
import json
from textwrap import dedent
from typing import Dict, Any

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ..api.gemini_api import call_gemini

def analyze_impact(requirements_content: str, codebase_context: str) -> Dict[str, Any]:
    """
    Analisa o impacto de requisitos no código-fonte.

    Args:
        requirements_content: O conteúdo do documento de requisitos em Markdown.
        codebase_context: Uma string representando a estrutura ou código relevante do projeto.

    Returns:
        Um dicionário estruturado com a análise de impacto.
    """
    if not requirements_content:
        raise ValueError("O conteúdo dos requisitos não pode ser vazio.")

    prompt = dedent(f"""
        Você é um Arquiteto de Software Sênior e especialista em Análise de Impacto Sistêmico (AIS).
        Sua tarefa é analisar um documento de requisitos e, se fornecido, o contexto de um código-fonte para prever o impacto das mudanças.

        **Instruções:**
        1.  Leia os requisitos fornecidos.
        2.  Analise o contexto do código-fonte (se disponível) para entender a estrutura atual.
        3.  Identifique os arquivos ou componentes que serão **diretamente impactados** (criação ou modificação).
        4.  Identifique os arquivos ou componentes que serão **indiretamente impactados** (ex: testes, dependências que consomem o código modificado).
        5.  Estime o **nível de risco** da implementação (low, medium, high) com base na complexidade e no alcance das mudanças.
        6.  Proponha uma **estratégia de teste** inicial para validar a implementação.

        **Formato da Saída:**
        Sua resposta DEVE ser um objeto JSON válido, sem nenhum texto adicional ou formatação Markdown.
        Use o seguinte schema:
        {{
          "direct_impact": ["caminho/para/arquivo1.py", "modulo/componenteA.py"],
          "indirect_impact": ["testes/test_arquivo1.py"],
          "risk_level": "low" | "medium" | "high",
          "testing_strategy": "Descrição da estratégia de teste, como 'Criar testes de unidade para a nova função X e testes de integração para o fluxo Y.'"
        }}

        **Requisitos:**
        ---
        {requirements_content}
        ---

        **Contexto do Código-Fonte (se disponível):**
        ---
        {codebase_context if codebase_context else "Nenhum contexto de código-fonte fornecido. Baseie a análise apenas nos requisitos."}
        ---
    """)

    try:
        response_text = call_gemini(prompt)
        
        # Limpar resposta se estiver envolvida em blocos de código markdown
        cleaned_response = response_text.strip()
        if cleaned_response.startswith('```json'):
            cleaned_response = cleaned_response[7:]  # Remove ```json
        if cleaned_response.startswith('```'):
            cleaned_response = cleaned_response[3:]   # Remove ```
        if cleaned_response.endswith('```'):
            cleaned_response = cleaned_response[:-3]  # Remove ``` final
        
        cleaned_response = cleaned_response.strip()
        
        return json.loads(cleaned_response)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"A resposta da API não foi um JSON válido: {response_text}") from e
    except Exception as e:
        raise RuntimeError(f"Erro ao chamar a API Gemini para análise de impacto: {e}") from e

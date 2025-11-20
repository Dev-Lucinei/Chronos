"""
design_tool.py: Ferramenta para Geração de Design de Software.

Esta ferramenta gera um documento de design baseado em requisitos e análise de impacto.
"""

from textwrap import dedent
from typing import Any

from ..api.gemini_api import call_gemini

def propose_design(requirements_content: str, impact_analysis: Any = None) -> str:
    """
    Gera um documento de design baseado em requisitos e análise de impacto.

    Args:
        requirements_content: Conteúdo dos requisitos em Markdown.
        impact_analysis: Resultado da análise de impacto (opcional). Pode ser dict ou string.

    Returns:
        String com o documento de design em Markdown.
    """
    if not requirements_content:
        raise ValueError("O conteúdo dos requisitos não pode ser vazio.")

    impact_context = ""
    if impact_analysis:
        # Aceitar tanto dict quanto string
        if isinstance(impact_analysis, dict):
            impact_context = f"""
        **Análise de Impacto:**
        - Componentes diretamente impactados: {impact_analysis.get('direct_impact', [])}
        - Componentes indiretamente impactados: {impact_analysis.get('indirect_impact', [])}
        - Nível de risco: {impact_analysis.get('risk_level', 'unknown')}
        - Estratégia de teste: {impact_analysis.get('testing_strategy', 'N/A')}
        """
        elif isinstance(impact_analysis, str):
            impact_context = f"""
        **Análise de Impacto:**
        {impact_analysis}
        """
        else:
            impact_context = f"""
        **Análise de Impacto:**
        {str(impact_analysis)}
        """

    prompt = dedent(f"""
        Você é um Arquiteto de Software Sênior especializado em design de sistemas.
        
        Crie um documento de design técnico baseado nos requisitos fornecidos.

        **Estrutura do Documento:**
        
        # Design Técnico
        
        ## Visão Geral
        [Resumo da solução proposta]
        
        ## Arquitetura
        [Descrição da arquitetura escolhida]
        
        ## Componentes
        [Detalhamento dos componentes principais]
        
        ## Interfaces
        [APIs e interfaces entre componentes]
        
        ## Fluxo de Dados
        [Como os dados fluem pelo sistema]
        
        ## Considerações Técnicas
        [Decisões técnicas importantes]

        **Requisitos:**
        ---
        {requirements_content}
        ---

        {impact_context}
    """)

    try:
        design_document = call_gemini(prompt)
        return design_document
    except Exception as e:
        raise RuntimeError(f"Erro ao gerar documento de design: {e}") from e
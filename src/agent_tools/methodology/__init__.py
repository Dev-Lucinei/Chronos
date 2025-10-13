"""
Módulo do Sistema Metodológico.

Este módulo implementa o ciclo de desenvolvimento orientado por especificações,
incluindo geração de requisitos, análise de impacto e orquestração do
desenvolvimento.
"""

from .spec_tool import generate_spec
from .impact_analysis_tool import analyze_impact
from .conductor import MethodologyConductor

__all__ = [
    "generate_spec",
    "analyze_impact",
    "MethodologyConductor",
]
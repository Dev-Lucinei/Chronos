"""
Módulo de Metodologias Avançadas do Agent Tools Toolkit.

Este módulo contém ferramentas especializadas para desenvolvimento metodológico:
- spec_tool: Geração de especificações de requisitos
- impact_analysis_tool: Análise de impacto sistêmico
- methodology_conductor: Orquestrador de desenvolvimento metodológico
"""

__version__ = "1.0.0"
__author__ = "Agent Tools Team"

# Importações principais para facilitar o uso
from .spec_tool import generate_spec
from .impact_analysis_tool import analyze_impact
from .methodology_conductor import MethodologyConductor

__all__ = [
    'generate_spec',
    'analyze_impact', 
    'MethodologyConductor'
]

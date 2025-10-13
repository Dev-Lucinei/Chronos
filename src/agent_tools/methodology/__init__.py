"""
Módulo do Sistema Metodológico.

Este módulo implementa o ciclo de desenvolvimento orientado por especificações,
incluindo geração de requisitos, análise de impacto, design, decomposição de tarefas,
execução segura, validação e auto-correção.
"""

from .spec_tool import generate_spec
from .impact_analyzer import analyze_impact
from .design_tool import propose_design
from .task_decomposition_tool import decompose_into_tasks
from .sandbox_executor import execute_safely, create_safe_config, create_testing_config
from .validation_tool import validate_implementation
from .self_correction_tool import auto_correct
from .conductor import MethodologyConductor, run_development_cycle

__all__ = [
    "generate_spec",
    "analyze_impact", 
    "propose_design",
    "decompose_into_tasks",
    "execute_safely",
    "create_safe_config",
    "create_testing_config",
    "validate_implementation",
    "auto_correct",
    "MethodologyConductor",
    "run_development_cycle",
]
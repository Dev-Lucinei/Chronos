"""
Core components for Smart Commit Tool

Este módulo contém os componentes principais do sistema:
- GitAnalyzer: Análise de repositório Git
- PatternAnalyzer: Análise de padrões históricos
- CommitCategorizer: Categorização de mudanças
- MessageGenerator: Geração de mensagens
- CommitExecutor: Execução de commits
"""

from .git_analyzer import GitAnalyzer
from .pattern_analyzer import PatternAnalyzer
from .commit_categorizer import CommitCategorizer, CategorizationConfig
from .message_generator import MessageGenerator
from .commit_executor import CommitExecutor

__all__ = [
    "GitAnalyzer",
    "PatternAnalyzer",
    "CommitCategorizer",
    "CategorizationConfig",
    "MessageGenerator",
    "CommitExecutor",
]

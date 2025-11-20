"""
Smart Commit Tool - Sistema de Commits Inteligentes

Ferramenta para automatizar commits Git de forma inteligente,
analisando mudanças, categorizando arquivos e gerando mensagens organizadas.
"""

from .core import (
    GitAnalyzer,
    PatternAnalyzer,
    CommitCategorizer,
    MessageGenerator,
    CommitExecutor
)
from .config import SmartCommitConfig
from .ui import UIFeedback
from .__main__ import SmartCommitTool

# Import exceptions
from .exceptions import (
    SmartCommitError,
    GitError,
    CategorizationError,
    MessageGenerationError,
    CommitExecutionError,
    ConfigurationError,
    FileSystemError,
)

__version__ = "1.0.0"

__all__ = [
    'SmartCommitTool',
    'GitAnalyzer',
    'PatternAnalyzer',
    'CommitCategorizer',
    'MessageGenerator',
    'CommitExecutor',
    'SmartCommitConfig',
    'UIFeedback',
    'SmartCommitError',
    'GitError',
    'CategorizationError',
    'MessageGenerationError',
    'CommitExecutionError',
    'ConfigurationError',
    'FileSystemError',
]

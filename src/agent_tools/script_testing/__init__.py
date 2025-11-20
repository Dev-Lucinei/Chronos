"""
Script Testing and Correction System

Sistema automatizado de teste e correção de scripts Python.
"""

from .script_discovery import ScriptDiscovery
from .script_analyzer import (
    ScriptAnalyzer,
    SyntaxAnalysisResult,
    SyntaxErrorInfo,
    ImportAnalysisResult,
    ImportStatement
)
from .dependency_graph import (
    DependencyGraph,
    CircularDependency,
    DependencyMetrics
)
from .dependency_analyzer import (
    DependencyAnalyzer,
    DependencyAnalysisResult
)
from .error_detector import (
    ErrorDetector,
    RuntimeErrorResult,
    RuntimeErrorInfo,
    ErrorType
)
from .path_validator import (
    PathValidator,
    PathValidationResult,
    PathReference,
    PathIssue
)
from .auto_corrector import (
    AutoCorrector,
    CorrectionAction,
    ImportCorrectionResult
)
from .syntax_corrector import (
    SyntaxCorrector,
    SyntaxCorrectionAction,
    SyntaxCorrectionResult
)

__all__ = [
    'ScriptDiscovery',
    'ScriptAnalyzer',
    'SyntaxAnalysisResult',
    'SyntaxErrorInfo',
    'ImportAnalysisResult',
    'ImportStatement',
    'DependencyGraph',
    'CircularDependency',
    'DependencyMetrics',
    'DependencyAnalyzer',
    'DependencyAnalysisResult',
    'ErrorDetector',
    'RuntimeErrorResult',
    'RuntimeErrorInfo',
    'ErrorType',
    'PathValidator',
    'PathValidationResult',
    'PathReference',
    'PathIssue',
    'AutoCorrector',
    'CorrectionAction',
    'ImportCorrectionResult',
    'SyntaxCorrector',
    'SyntaxCorrectionAction',
    'SyntaxCorrectionResult',
]

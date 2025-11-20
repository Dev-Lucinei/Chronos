"""
Code Generation Module for Agent Tools Toolkit.

This module provides automatic code generation from technical specifications,
supporting multiple languages (Python, JavaScript, TypeScript, HTML, CSS) and
frameworks (React, Angular, Electron).
"""

__version__ = "1.0.0"

from .models import (
    SpecificationData,
    Requirement,
    DesignData,
    Task,
    TargetConfig,
    GenerationContext,
    GeneratedCode,
    GeneratedFile,
    ValidationResult,
    GenerationResult,
    GenerationStatistics,
    CodeGenConfig,
)
from .spec_parser import SpecificationParser
from .language_detector import LanguageDetector

__all__ = [
    "SpecificationData",
    "Requirement",
    "DesignData",
    "Task",
    "TargetConfig",
    "GenerationContext",
    "GeneratedCode",
    "GeneratedFile",
    "ValidationResult",
    "GenerationResult",
    "GenerationStatistics",
    "CodeGenConfig",
    "SpecificationParser",
    "LanguageDetector",
]

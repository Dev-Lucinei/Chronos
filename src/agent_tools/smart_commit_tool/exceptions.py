"""
Custom exceptions for Smart Commit Tool

Define exceções específicas para diferentes tipos de erros que podem ocorrer
durante a execução do sistema de commit inteligente.
"""


class SmartCommitError(Exception):
    """Base exception for smart commit errors."""

    pass


class GitError(SmartCommitError):
    """Git-related errors."""

    pass


class CategorizationError(SmartCommitError):
    """Categorization failures."""

    pass


class MessageGenerationError(SmartCommitError):
    """Message generation failures."""

    pass


class CommitExecutionError(SmartCommitError):
    """Commit execution failures."""

    pass


class ConfigurationError(SmartCommitError):
    """Configuration-related errors."""

    pass


class FileSystemError(SmartCommitError):
    """File system operation errors."""

    pass

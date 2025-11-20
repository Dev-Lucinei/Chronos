"""
Enumerations for the Smart Commit Tool.

This module defines the core enums used throughout the smart commit system.
"""

from enum import Enum


class CommitType(Enum):
    """Types of commits following conventional commit standards."""
    
    FEAT = "feat"           # Nova funcionalidade
    FIX = "fix"             # Correção de bug
    DOCS = "docs"           # Documentação
    STYLE = "style"         # Formatação, espaços em branco
    REFACTOR = "refactor"   # Refatoração de código
    TEST = "test"           # Adição ou correção de testes
    CHORE = "chore"         # Tarefas de manutenção
    CLEANUP = "cleanup"     # Remoção de código/arquivos
    PERF = "perf"           # Melhorias de performance


class ChangeType(Enum):
    """Types of file changes in a repository."""
    
    ADDED = "added"         # Arquivo adicionado
    MODIFIED = "modified"   # Arquivo modificado
    DELETED = "deleted"     # Arquivo removido
    RENAMED = "renamed"     # Arquivo renomeado


class MessageStyle(Enum):
    """Styles of commit messages."""
    
    IMPERATIVE = "imperative"     # Estilo imperativo (ex: "Add feature")
    DESCRIPTIVE = "descriptive"   # Estilo descritivo (ex: "Added feature")

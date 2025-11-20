"""
Data models for the Smart Commit Tool.

This module defines the core dataclasses used throughout the smart commit system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Set, Tuple

from .enums import ChangeType, CommitType, MessageStyle


@dataclass
class FileChange:
    """Represents a change to a single file."""
    
    path: str
    change_type: ChangeType
    diff: Optional[str] = None
    is_binary: bool = False
    size: int = 0


@dataclass
class ChangeSet:
    """Represents the complete set of changes in a repository."""
    
    modified: List[FileChange] = field(default_factory=list)
    added: List[FileChange] = field(default_factory=list)
    deleted: List[FileChange] = field(default_factory=list)
    renamed: List[Tuple[str, str]] = field(default_factory=list)
    untracked: List[str] = field(default_factory=list)


@dataclass
class CommitInfo:
    """Information about a commit in the repository history."""
    
    hash: str
    message: str
    author: str
    date: datetime
    files_changed: int


@dataclass
class CommitPatterns:
    """Patterns identified from commit history analysis."""
    
    prefixes: Set[str] = field(default_factory=set)
    language: str = "en-US"
    style: MessageStyle = MessageStyle.IMPERATIVE
    avg_message_length: int = 50
    uses_body: bool = False


@dataclass
class CommitGroup:
    """A group of related file changes for a single commit."""
    
    commit_type: CommitType
    files: List[FileChange]
    related_by: str  # 'directory', 'functionality', 'feature'
    priority: int = 0


@dataclass
class CommitMessage:
    """A formatted commit message."""
    
    subject: str
    body: Optional[str] = None
    footer: Optional[str] = None
    
    def format(self) -> str:
        """
        Format the commit message for git commit.
        
        Returns:
            str: Formatted commit message with subject, body, and footer.
        """
        parts = [self.subject]
        
        if self.body:
            parts.append("")  # Empty line between subject and body
            parts.append(self.body)
        
        if self.footer:
            parts.append("")  # Empty line before footer
            parts.append(self.footer)
        
        return "\n".join(parts)


@dataclass
class CommitPlan:
    """A plan for executing a single commit."""
    
    group: CommitGroup
    message: CommitMessage
    files_to_stage: List[str]
    order: int


@dataclass
class CommitResult:
    """Result of a single commit execution."""
    
    success: bool
    commit_hash: Optional[str] = None
    message: str = ""
    error: Optional[str] = None


@dataclass
class BatchResult:
    """Result of executing multiple commits."""
    
    results: List[CommitResult] = field(default_factory=list)
    total_commits: int = 0
    successful: int = 0
    failed: int = 0
    duration: float = 0.0

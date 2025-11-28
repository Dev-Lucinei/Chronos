"""
Data models for the documentation organization system.

This module defines the core data structures used throughout the documentation
organization system, including enums, dataclasses, and serialization methods.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Dict, Optional, Any
import json


class DocumentType(Enum):
    """Types of documentation supported by the system."""

    API = "api"
    API_REFERENCE = "api_reference"
    ARCHITECTURE = "architecture"
    IMPLEMENTATION = "implementation"
    USER_GUIDE = "user_guide"
    TUTORIAL = "tutorial"
    TROUBLESHOOTING = "troubleshooting"
    REQUIREMENTS = "requirements"
    DESIGN = "design"
    TASKS = "tasks"
    EXECUTIVE_REPORT = "executive_report"
    SUMMARY = "summary"
    ROADMAP = "roadmap"
    GUIDELINES = "guidelines"
    TEMPLATES = "templates"
    PROCESSES = "processes"
    CHANGELOG = "changelog"
    README = "readme"
    SPECIFICATION = "specification"
    GENERAL = "general"
    MISC = "misc"


class CategoryType(Enum):
    """Main categories for organizing documentation."""

    TECHNICAL = "technical"
    USER = "user"
    SPECS = "specs"
    EXECUTIVE = "executive"
    CONTRIBUTING = "contributing"
    MISC = "misc"


class ValidationStatus(Enum):
    """Status of document validation."""

    VALID = "valid"
    WARNING = "warning"
    ERROR = "error"
    NOT_VALIDATED = "not_validated"


@dataclass(frozen=True)
class DocumentInfo:
    """Information about a single document."""

    path: str
    title: str
    doc_type: DocumentType
    category: CategoryType
    last_modified: datetime
    size: int
    quality_score: float = 0.0
    dependencies: tuple = field(default_factory=tuple)
    validation_status: ValidationStatus = ValidationStatus.NOT_VALIDATED
    validation_issues: tuple = field(default_factory=tuple)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "path": self.path,
            "title": self.title,
            "doc_type": self.doc_type.value,
            "category": self.category.value,
            "last_modified": self.last_modified.isoformat(),
            "size": self.size,
            "quality_score": self.quality_score,
            "dependencies": list(self.dependencies),
            "validation_status": self.validation_status.value,
            "validation_issues": list(self.validation_issues),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocumentInfo":
        """Create instance from dictionary."""
        return cls(
            path=data["path"],
            title=data["title"],
            doc_type=DocumentType(data["doc_type"]),
            category=CategoryType(data["category"]),
            last_modified=datetime.fromisoformat(data["last_modified"]),
            size=data["size"],
            quality_score=data.get("quality_score", 0.0),
            dependencies=tuple(data.get("dependencies", [])),
            validation_status=ValidationStatus(data.get("validation_status", "not_validated")),
            validation_issues=tuple(data.get("validation_issues", [])),
        )


@dataclass
class FileMove:
    """Represents a file move operation in migration."""

    source_path: str
    target_path: str
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "source_path": self.source_path,
            "target_path": self.target_path,
            "reason": self.reason,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FileMove":
        """Create instance from dictionary."""
        return cls(
            source_path=data["source_path"], target_path=data["target_path"], reason=data["reason"]
        )


@dataclass
class FileMerge:
    """Represents a file merge operation in migration."""

    source_paths: List[str]
    target_path: str
    merge_strategy: str
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "source_paths": self.source_paths,
            "target_path": self.target_path,
            "merge_strategy": self.merge_strategy,
            "reason": self.reason,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FileMerge":
        """Create instance from dictionary."""
        return cls(
            source_paths=data["source_paths"],
            target_path=data["target_path"],
            merge_strategy=data["merge_strategy"],
            reason=data["reason"],
        )


@dataclass
class NewFile:
    """Represents a new file to be created in migration."""

    path: str
    content_template: str
    doc_type: DocumentType
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "path": self.path,
            "content_template": self.content_template,
            "doc_type": self.doc_type.value,
            "reason": self.reason,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NewFile":
        """Create instance from dictionary."""
        return cls(
            path=data["path"],
            content_template=data["content_template"],
            doc_type=DocumentType(data["doc_type"]),
            reason=data["reason"],
        )


@dataclass
class DocumentationInventory:
    """Complete inventory of project documentation."""

    technical_docs: List[DocumentInfo] = field(default_factory=list)
    user_docs: List[DocumentInfo] = field(default_factory=list)
    spec_docs: List[DocumentInfo] = field(default_factory=list)
    executive_docs: List[DocumentInfo] = field(default_factory=list)
    contributing_docs: List[DocumentInfo] = field(default_factory=list)
    misc_docs: List[DocumentInfo] = field(default_factory=list)
    total_files: int = 0
    total_size: int = 0
    scan_timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Calculate totals after initialization."""
        self._update_totals()

    def _update_totals(self):
        """Update total files and size."""
        all_docs = (
            self.technical_docs
            + self.user_docs
            + self.spec_docs
            + self.executive_docs
            + self.contributing_docs
            + self.misc_docs
        )
        self.total_files = len(all_docs)
        self.total_size = sum(doc.size for doc in all_docs)

    def add_document(self, doc: DocumentInfo):
        """Add a document to the appropriate category."""
        if doc.category == CategoryType.TECHNICAL:
            self.technical_docs.append(doc)
        elif doc.category == CategoryType.USER:
            self.user_docs.append(doc)
        elif doc.category == CategoryType.SPECS:
            self.spec_docs.append(doc)
        elif doc.category == CategoryType.EXECUTIVE:
            self.executive_docs.append(doc)
        elif doc.category == CategoryType.CONTRIBUTING:
            self.contributing_docs.append(doc)
        else:
            self.misc_docs.append(doc)

        self._update_totals()

    def get_all_documents(self) -> List[DocumentInfo]:
        """Get all documents as a single list."""
        return (
            self.technical_docs
            + self.user_docs
            + self.spec_docs
            + self.executive_docs
            + self.contributing_docs
            + self.misc_docs
        )

    def get_documents_by_type(self, doc_type: DocumentType) -> List[DocumentInfo]:
        """Get all documents of a specific type."""
        return [doc for doc in self.get_all_documents() if doc.doc_type == doc_type]

    def get_documents_by_category(self, category: CategoryType) -> List[DocumentInfo]:
        """Get all documents in a specific category."""
        if category == CategoryType.TECHNICAL:
            return self.technical_docs
        elif category == CategoryType.USER:
            return self.user_docs
        elif category == CategoryType.SPECS:
            return self.spec_docs
        elif category == CategoryType.EXECUTIVE:
            return self.executive_docs
        elif category == CategoryType.CONTRIBUTING:
            return self.contributing_docs
        else:
            return self.misc_docs

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "technical_docs": [doc.to_dict() for doc in self.technical_docs],
            "user_docs": [doc.to_dict() for doc in self.user_docs],
            "spec_docs": [doc.to_dict() for doc in self.spec_docs],
            "executive_docs": [doc.to_dict() for doc in self.executive_docs],
            "contributing_docs": [doc.to_dict() for doc in self.contributing_docs],
            "misc_docs": [doc.to_dict() for doc in self.misc_docs],
            "total_files": self.total_files,
            "total_size": self.total_size,
            "scan_timestamp": self.scan_timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DocumentationInventory":
        """Create instance from dictionary."""
        inventory = cls(
            technical_docs=[DocumentInfo.from_dict(doc) for doc in data.get("technical_docs", [])],
            user_docs=[DocumentInfo.from_dict(doc) for doc in data.get("user_docs", [])],
            spec_docs=[DocumentInfo.from_dict(doc) for doc in data.get("spec_docs", [])],
            executive_docs=[DocumentInfo.from_dict(doc) for doc in data.get("executive_docs", [])],
            contributing_docs=[
                DocumentInfo.from_dict(doc) for doc in data.get("contributing_docs", [])
            ],
            misc_docs=[DocumentInfo.from_dict(doc) for doc in data.get("misc_docs", [])],
            total_files=data.get("total_files", 0),
            total_size=data.get("total_size", 0),
            scan_timestamp=datetime.fromisoformat(
                data.get("scan_timestamp", datetime.now().isoformat())
            ),
        )
        return inventory

    def save_to_file(self, file_path: str):
        """Save inventory to JSON file."""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load_from_file(cls, file_path: str) -> "DocumentationInventory":
        """Load inventory from JSON file."""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)


@dataclass
class MigrationPlan:
    """Plan for migrating documentation to new structure."""

    moves: List[FileMove] = field(default_factory=list)
    merges: List[FileMerge] = field(default_factory=list)
    deletions: List[str] = field(default_factory=list)
    new_files: List[NewFile] = field(default_factory=list)
    estimated_time_minutes: int = 0
    backup_required: bool = True
    created_timestamp: datetime = field(default_factory=datetime.now)

    def add_move(self, source: str, target: str, reason: str):
        """Add a file move operation."""
        self.moves.append(FileMove(source, target, reason))

    def add_merge(self, sources: List[str], target: str, strategy: str, reason: str):
        """Add a file merge operation."""
        self.merges.append(FileMerge(sources, target, strategy, reason))

    def add_deletion(self, file_path: str):
        """Add a file deletion."""
        self.deletions.append(file_path)

    def add_new_file(self, path: str, template: str, doc_type: DocumentType, reason: str):
        """Add a new file creation."""
        self.new_files.append(NewFile(path, template, doc_type, reason))

    def get_total_operations(self) -> int:
        """Get total number of operations in the plan."""
        return len(self.moves) + len(self.merges) + len(self.deletions) + len(self.new_files)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "moves": [move.to_dict() for move in self.moves],
            "merges": [merge.to_dict() for merge in self.merges],
            "deletions": self.deletions,
            "new_files": [new_file.to_dict() for new_file in self.new_files],
            "estimated_time_minutes": self.estimated_time_minutes,
            "backup_required": self.backup_required,
            "created_timestamp": self.created_timestamp.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MigrationPlan":
        """Create instance from dictionary."""
        return cls(
            moves=[FileMove.from_dict(move) for move in data.get("moves", [])],
            merges=[FileMerge.from_dict(merge) for merge in data.get("merges", [])],
            deletions=data.get("deletions", []),
            new_files=[NewFile.from_dict(new_file) for new_file in data.get("new_files", [])],
            estimated_time_minutes=data.get("estimated_time_minutes", 0),
            backup_required=data.get("backup_required", True),
            created_timestamp=datetime.fromisoformat(
                data.get("created_timestamp", datetime.now().isoformat())
            ),
        )

    def save_to_file(self, file_path: str):
        """Save migration plan to JSON file."""
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)

    @classmethod
    def load_from_file(cls, file_path: str) -> "MigrationPlan":
        """Load migration plan from JSON file."""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)

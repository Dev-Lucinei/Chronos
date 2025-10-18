"""
Documentation organization system for Agent Tools Toolkit.

This module provides tools for organizing, standardizing, and maintaining
project documentation in a professional structure.
"""

from .models import (
    DocumentType,
    CategoryType,
    ValidationStatus,
    DocumentInfo,
    DocumentationInventory,
    MigrationPlan,
    FileMove,
    FileMerge,
    NewFile
)

from .organizer import ContentOrganizer
from .template_engine import TemplateEngine
from .validation import ValidationSystem
from .structure import DocumentationStructure
from .portal import DocumentationPortal
from .cross_references import (
    CrossReferenceSystem,
    CrossReference,
    RelatedDocument,
    BacklinkInfo
)
from .cross_reference_manager import CrossReferenceManager

__all__ = [
    # Enums
    'DocumentType',
    'CategoryType', 
    'ValidationStatus',
    # Data Models
    'DocumentInfo',
    'DocumentationInventory',
    'MigrationPlan',
    'FileMove',
    'FileMerge',
    'NewFile',
    # Core Classes
    'ContentOrganizer',
    'TemplateEngine',
    'ValidationSystem',
    'DocumentationStructure',
    'DocumentationPortal',
    # Cross-reference system
    'CrossReferenceSystem',
    'CrossReference',
    'RelatedDocument',
    'BacklinkInfo',
    'CrossReferenceManager'
]
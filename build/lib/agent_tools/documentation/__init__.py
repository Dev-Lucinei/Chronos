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
from .search import DocumentationSearchEngine, SearchQuery, SearchResults
from .web_portal import DocumentationWebPortal, create_documentation_web_portal

# Semantic redundancy analysis system
from .semantic_analyzer import (
    SemanticAnalyzer,
    SemanticConcept,
    SemanticSimilarity,
    RedundancyReport
)
from .functional_analyzer import (
    FunctionalAnalyzer,
    APIEndpoint,
    DataFlowPattern,
    FunctionalDuplicate,
    FunctionalAnalysisReport
)
from .consolidation_recommender import (
    ConsolidationRecommender,
    ConsolidationScore,
    RefactoringPattern,
    ImpactAnalysis,
    ConsolidationRecommendation,
    ConsolidationPlan
)
from .semantic_redundancy_system import SemanticRedundancySystem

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
    'CrossReferenceManager',
    # Search system
    'DocumentationSearchEngine',
    'SearchQuery',
    'SearchResults',
    # Web portal
    'DocumentationWebPortal',
    'create_documentation_web_portal',
    # Semantic redundancy analysis
    'SemanticAnalyzer',
    'SemanticConcept',
    'SemanticSimilarity',
    'RedundancyReport',
    'FunctionalAnalyzer',
    'APIEndpoint',
    'DataFlowPattern',
    'FunctionalDuplicate',
    'FunctionalAnalysisReport',
    'ConsolidationRecommender',
    'ConsolidationScore',
    'RefactoringPattern',
    'ImpactAnalysis',
    'ConsolidationRecommendation',
    'ConsolidationPlan',
    'SemanticRedundancySystem'
]
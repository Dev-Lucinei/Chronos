"""
Cross-Reference System for Documentation Portal.

This module provides functionality for creating automatic links between related
documents, implementing bidirectional references, and suggesting related content
based on document analysis and content similarity.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import hashlib

from .models import DocumentInfo, DocumentationInventory, CategoryType, DocumentType


@dataclass
class CrossReference:
    """Represents a cross-reference between documents."""
    source_path: str
    target_path: str
    reference_type: str  # 'explicit', 'implicit', 'related'
    context: str  # Text context where reference appears
    confidence: float = 0.0  # Confidence score for implicit references
    bidirectional: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'source_path': self.source_path,
            'target_path': self.target_path,
            'reference_type': self.reference_type,
            'context': self.context,
            'confidence': self.confidence,
            'bidirectional': self.bidirectional
        }


@dataclass
class RelatedDocument:
    """Represents a document related to another document."""
    path: str
    title: str
    similarity_score: float
    relationship_type: str  # 'content', 'category', 'dependency', 'temporal'
    shared_keywords: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'path': self.path,
            'title': self.title,
            'similarity_score': self.similarity_score,
            'relationship_type': self.relationship_type,
            'shared_keywords': self.shared_keywords
        }


@dataclass
class BacklinkInfo:
    """Information about backlinks to a document."""
    source_path: str
    source_title: str
    link_text: str
    context: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'source_path': self.source_path,
            'source_title': self.source_title,
            'link_text': self.link_text,
            'context': self.context
        }


class CrossReferenceSystem:
    """
    System for managing cross-references between documentation.
    
    Provides automatic link detection, bidirectional references,
    and related document suggestions based on content analysis.
    """
    
    def __init__(self, inventory: DocumentationInventory, base_path: str = "docs"):
        """
        Initialize the cross-reference system.
        
        Args:
            inventory: Documentation inventory
            base_path: Base path for documentation
        """
        self.inventory = inventory
        self.base_path = Path(base_path)
        self.cross_references: Dict[str, List[CrossReference]] = defaultdict(list)
        self.backlinks: Dict[str, List[BacklinkInfo]] = defaultdict(list)
        self.related_documents: Dict[str, List[RelatedDocument]] = defaultdict(list)
        self.document_keywords: Dict[str, Set[str]] = {}
        
    def analyze_all_documents(self) -> Dict[str, Any]:
        """
        Analyze all documents for cross-references and relationships.
        
        Returns:
            Analysis report with statistics and findings
        """
        all_docs = self.inventory.get_all_documents()
        
        # Extract keywords from all documents
        self._extract_document_keywords(all_docs)
        
        # Find explicit cross-references
        explicit_refs = self._find_explicit_references(all_docs)
        
        # Find implicit relationships
        implicit_refs = self._find_implicit_relationships(all_docs)
        
        # Generate related document suggestions
        self._generate_related_suggestions(all_docs)
        
        # Build backlink index
        self._build_backlink_index()
        
        return {
            'total_documents': len(all_docs),
            'explicit_references': len(explicit_refs),
            'implicit_references': len(implicit_refs),
            'total_cross_references': sum(len(refs) for refs in self.cross_references.values()),
            'documents_with_backlinks': len(self.backlinks),
            'documents_with_related': len(self.related_documents)
        }
    
    def _extract_document_keywords(self, documents: List[DocumentInfo]):
        """Extract keywords from document content for similarity analysis."""
        for doc in documents:
            try:
                # Handle both absolute and relative paths
                doc_path = Path(doc.path)
                if not doc_path.is_absolute():
                    # Try relative to current working directory
                    if not doc_path.exists():
                        # Try relative to base_path
                        doc_path = self.base_path / doc.path
                
                if doc_path.exists() and doc_path.suffix.lower() in ['.md', '.txt']:
                    with open(doc_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Extract keywords using simple text analysis
                    keywords = self._extract_keywords_from_content(content)
                    self.document_keywords[doc.path] = keywords
                else:
                    print(f"Debug: File not found at {doc_path}")
                    
            except Exception as e:
                print(f"Warning: Could not extract keywords from {doc.path}: {e}")
                self.document_keywords[doc.path] = set()
    
    def _extract_keywords_from_content(self, content: str) -> Set[str]:
        """Extract meaningful keywords from document content."""
        # Remove markdown syntax and normalize text
        clean_content = re.sub(r'[#*`\[\](){}]', ' ', content.lower())
        
        # Split into words and filter
        words = re.findall(r'\b[a-zA-Z]{3,}\b', clean_content)
        
        # Common stop words to exclude
        stop_words = {
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had',
            'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his',
            'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy',
            'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use', 'will', 'with'
        }
        
        # Filter out stop words and get unique keywords
        keywords = {word for word in words if word not in stop_words and len(word) > 3}
        
        # Limit to most frequent keywords (top 50)
        word_freq = defaultdict(int)
        for word in words:
            if word in keywords:
                word_freq[word] += 1
        
        # Return top keywords by frequency
        sorted_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return {word for word, _ in sorted_keywords[:50]}
    
    def _find_explicit_references(self, documents: List[DocumentInfo]) -> List[CrossReference]:
        """Find explicit references like markdown links and file references."""
        explicit_refs = []
        
        for doc in documents:
            try:
                # Handle both absolute and relative paths
                doc_path = Path(doc.path)
                if not doc_path.is_absolute():
                    # Try relative to current working directory
                    if not doc_path.exists():
                        # Try relative to base_path
                        doc_path = self.base_path / doc.path
                
                if not doc_path.exists() or doc_path.suffix.lower() not in ['.md', '.txt']:
                    continue
                
                with open(doc_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Find markdown links
                markdown_links = re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', content)
                for match in markdown_links:
                    link_text = match.group(1)
                    link_target = match.group(2)
                    
                    # Skip external links
                    if link_target.startswith(('http://', 'https://', 'mailto:')):
                        continue
                    
                    # Resolve relative paths
                    target_path = self._resolve_link_path(doc.path, link_target)
                    if target_path:
                        context = self._extract_context(content, match.start(), match.end())
                        ref = CrossReference(
                            source_path=doc.path,
                            target_path=target_path,
                            reference_type='explicit',
                            context=context,
                            confidence=1.0
                        )
                        explicit_refs.append(ref)
                        self.cross_references[doc.path].append(ref)
                
                # Find file path references
                file_refs = re.finditer(r'`([^`]+\.(py|md|txt|json|yaml|yml))`', content)
                for match in file_refs:
                    file_path = match.group(1)
                    target_path = self._resolve_file_reference(file_path)
                    
                    if target_path:
                        context = self._extract_context(content, match.start(), match.end())
                        ref = CrossReference(
                            source_path=doc.path,
                            target_path=target_path,
                            reference_type='explicit',
                            context=context,
                            confidence=0.8
                        )
                        explicit_refs.append(ref)
                        self.cross_references[doc.path].append(ref)
                        
            except Exception as e:
                print(f"Warning: Could not analyze {doc.path}: {e}")
        
        return explicit_refs
    
    def _find_implicit_relationships(self, documents: List[DocumentInfo]) -> List[CrossReference]:
        """Find implicit relationships based on content similarity and patterns."""
        implicit_refs = []
        
        for i, doc1 in enumerate(documents):
            for doc2 in documents[i+1:]:
                # Skip if same document
                if doc1.path == doc2.path:
                    continue
                
                # Calculate similarity score
                similarity = self._calculate_document_similarity(doc1, doc2)
                
                if similarity > 0.3:  # Threshold for implicit relationship
                    # Create bidirectional implicit references
                    ref1 = CrossReference(
                        source_path=doc1.path,
                        target_path=doc2.path,
                        reference_type='implicit',
                        context=f"Related content similarity: {similarity:.2f}",
                        confidence=similarity,
                        bidirectional=True
                    )
                    
                    ref2 = CrossReference(
                        source_path=doc2.path,
                        target_path=doc1.path,
                        reference_type='implicit',
                        context=f"Related content similarity: {similarity:.2f}",
                        confidence=similarity,
                        bidirectional=True
                    )
                    
                    implicit_refs.extend([ref1, ref2])
                    self.cross_references[doc1.path].append(ref1)
                    self.cross_references[doc2.path].append(ref2)
        
        return implicit_refs
    
    def _calculate_document_similarity(self, doc1: DocumentInfo, doc2: DocumentInfo) -> float:
        """Calculate similarity between two documents."""
        keywords1 = self.document_keywords.get(doc1.path, set())
        keywords2 = self.document_keywords.get(doc2.path, set())
        
        if not keywords1 or not keywords2:
            return 0.0
        
        # Jaccard similarity
        intersection = len(keywords1.intersection(keywords2))
        union = len(keywords1.union(keywords2))
        
        if union == 0:
            return 0.0
        
        jaccard_similarity = intersection / union
        
        # Boost similarity for same category or type
        category_boost = 0.2 if doc1.category == doc2.category else 0.0
        type_boost = 0.1 if doc1.doc_type == doc2.doc_type else 0.0
        
        # Boost for dependency relationships
        dependency_boost = 0.3 if (doc2.path in doc1.dependencies or 
                                  doc1.path in doc2.dependencies) else 0.0
        
        return min(1.0, jaccard_similarity + category_boost + type_boost + dependency_boost)
    
    def _generate_related_suggestions(self, documents: List[DocumentInfo]):
        """Generate related document suggestions for each document."""
        for doc in documents:
            related = []
            
            # Get cross-references for this document
            doc_refs = self.cross_references.get(doc.path, [])
            
            # Add explicitly referenced documents
            for ref in doc_refs:
                if ref.reference_type == 'explicit':
                    target_doc = self._find_document_by_path(ref.target_path, documents)
                    if target_doc:
                        related.append(RelatedDocument(
                            path=target_doc.path,
                            title=target_doc.title,
                            similarity_score=1.0,
                            relationship_type='explicit_reference'
                        ))
            
            # Add similar documents based on content
            doc_keywords = self.document_keywords.get(doc.path, set())
            for other_doc in documents:
                if other_doc.path == doc.path:
                    continue
                
                similarity = self._calculate_document_similarity(doc, other_doc)
                if similarity > 0.2:
                    shared_keywords = list(doc_keywords.intersection(
                        self.document_keywords.get(other_doc.path, set())
                    ))[:10]  # Limit to top 10 shared keywords
                    
                    related.append(RelatedDocument(
                        path=other_doc.path,
                        title=other_doc.title,
                        similarity_score=similarity,
                        relationship_type='content_similarity',
                        shared_keywords=shared_keywords
                    ))
            
            # Sort by similarity score and limit to top 10
            related.sort(key=lambda x: x.similarity_score, reverse=True)
            self.related_documents[doc.path] = related[:10]
    
    def _build_backlink_index(self):
        """Build index of backlinks for each document."""
        all_docs = self.inventory.get_all_documents()
        doc_by_path = {doc.path: doc for doc in all_docs}
        
        for source_path, refs in self.cross_references.items():
            source_doc = doc_by_path.get(source_path)
            if not source_doc:
                continue
            
            for ref in refs:
                if ref.reference_type == 'explicit':
                    backlink = BacklinkInfo(
                        source_path=source_path,
                        source_title=source_doc.title,
                        link_text=self._extract_link_text(ref.context),
                        context=ref.context
                    )
                    self.backlinks[ref.target_path].append(backlink)
    
    def _resolve_link_path(self, source_path: str, link_target: str) -> Optional[str]:
        """Resolve a relative link path to absolute path."""
        try:
            source_dir = Path(source_path).parent
            target_path = (source_dir / link_target).resolve()
            
            # Check if target exists
            if target_path.exists():
                return str(target_path)
            
            # Try without extension
            if not target_path.suffix:
                for ext in ['.md', '.txt']:
                    test_path = target_path.with_suffix(ext)
                    if test_path.exists():
                        return str(test_path)
            
            return None
        except Exception:
            return None
    
    def _resolve_file_reference(self, file_path: str) -> Optional[str]:
        """Resolve a file reference to actual file path."""
        # Search in common locations
        search_paths = [
            Path(file_path),
            self.base_path / file_path,
            Path("src") / file_path,
            Path("K@-75") / file_path
        ]
        
        for search_path in search_paths:
            if search_path.exists():
                return str(search_path.resolve())
        
        return None
    
    def _extract_context(self, content: str, start: int, end: int, 
                        context_length: int = 100) -> str:
        """Extract context around a reference."""
        context_start = max(0, start - context_length)
        context_end = min(len(content), end + context_length)
        
        context = content[context_start:context_end].strip()
        
        # Clean up context
        context = re.sub(r'\s+', ' ', context)
        
        return context
    
    def _extract_link_text(self, context: str) -> str:
        """Extract link text from context."""
        match = re.search(r'\[([^\]]+)\]', context)
        return match.group(1) if match else "Link"
    
    def _find_document_by_path(self, path: str, documents: List[DocumentInfo]) -> Optional[DocumentInfo]:
        """Find document by path in document list."""
        for doc in documents:
            if doc.path == path:
                return doc
        return None
    
    def get_cross_references(self, document_path: str) -> List[CrossReference]:
        """Get all cross-references for a document."""
        return self.cross_references.get(document_path, [])
    
    def get_backlinks(self, document_path: str) -> List[BacklinkInfo]:
        """Get all backlinks to a document."""
        return self.backlinks.get(document_path, [])
    
    def get_related_documents(self, document_path: str) -> List[RelatedDocument]:
        """Get related document suggestions for a document."""
        return self.related_documents.get(document_path, [])
    
    def generate_cross_reference_markdown(self, document_path: str) -> str:
        """Generate markdown content for cross-references section."""
        refs = self.get_cross_references(document_path)
        backlinks = self.get_backlinks(document_path)
        related = self.get_related_documents(document_path)
        
        if not refs and not backlinks and not related:
            return ""
        
        markdown = "\n## Cross-References\n\n"
        
        # Outgoing references
        if refs:
            markdown += "### Referenced Documents\n\n"
            for ref in refs:
                if ref.reference_type == 'explicit':
                    target_doc = self._find_document_by_path(
                        ref.target_path, 
                        self.inventory.get_all_documents()
                    )
                    if target_doc:
                        rel_path = os.path.relpath(ref.target_path, 
                                                 Path(document_path).parent)
                        markdown += f"- [{target_doc.title}]({rel_path})\n"
            markdown += "\n"
        
        # Backlinks
        if backlinks:
            markdown += "### Referenced By\n\n"
            for backlink in backlinks:
                rel_path = os.path.relpath(backlink.source_path, 
                                         Path(document_path).parent)
                markdown += f"- [{backlink.source_title}]({rel_path})\n"
            markdown += "\n"
        
        # Related documents
        if related:
            markdown += "### Related Documents\n\n"
            for rel_doc in related[:5]:  # Limit to top 5
                rel_path = os.path.relpath(rel_doc.path, 
                                         Path(document_path).parent)
                score_text = f" (similarity: {rel_doc.similarity_score:.2f})"
                markdown += f"- [{rel_doc.title}]({rel_path}){score_text}\n"
            markdown += "\n"
        
        return markdown
    
    def export_cross_reference_data(self) -> Dict[str, Any]:
        """Export all cross-reference data for external use."""
        return {
            'cross_references': {
                path: [ref.to_dict() for ref in refs]
                for path, refs in self.cross_references.items()
            },
            'backlinks': {
                path: [backlink.to_dict() for backlink in backlinks]
                for path, backlinks in self.backlinks.items()
            },
            'related_documents': {
                path: [rel.to_dict() for rel in related]
                for path, related in self.related_documents.items()
            }
        }
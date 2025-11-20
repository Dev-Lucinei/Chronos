"""
Documentation Search System - Full-text search across all documentation.

This module provides comprehensive search functionality for the documentation
portal, including full-text search, filtering, and result ranking.
"""

import os
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Set
from dataclasses import dataclass, field
from collections import defaultdict
import json

from .models import (
    DocumentInfo, 
    DocumentationInventory, 
    CategoryType, 
    DocumentType
)


@dataclass
class SearchResult:
    """Represents a single search result."""
    document: DocumentInfo
    relevance_score: float
    matched_snippets: List[str] = field(default_factory=list)
    matched_terms: Set[str] = field(default_factory=set)
    context_snippets: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'document': self.document.to_dict(),
            'relevance_score': self.relevance_score,
            'matched_snippets': self.matched_snippets,
            'matched_terms': list(self.matched_terms),
            'context_snippets': self.context_snippets
        }


@dataclass
class SearchQuery:
    """Represents a search query with filters."""
    query: str
    categories: List[CategoryType] = field(default_factory=list)
    document_types: List[DocumentType] = field(default_factory=list)
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    max_results: int = 50
    include_content: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'query': self.query,
            'categories': [cat.value for cat in self.categories],
            'document_types': [dt.value for dt in self.document_types],
            'date_from': self.date_from.isoformat() if self.date_from else None,
            'date_to': self.date_to.isoformat() if self.date_to else None,
            'max_results': self.max_results,
            'include_content': self.include_content
        }


@dataclass
class SearchResults:
    """Container for search results with metadata."""
    results: List[SearchResult]
    total_matches: int
    query: SearchQuery
    search_time_ms: float
    suggestions: List[str] = field(default_factory=list)
    facets: Dict[str, Dict[str, int]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'results': [result.to_dict() for result in self.results],
            'total_matches': self.total_matches,
            'query': self.query.to_dict(),
            'search_time_ms': self.search_time_ms,
            'suggestions': self.suggestions,
            'facets': self.facets
        }


class DocumentSearchIndex:
    """
    Full-text search index for documentation.
    
    Provides efficient searching across document content with ranking
    and filtering capabilities.
    """
    
    def __init__(self, base_path: str = "docs"):
        """
        Initialize the search index.
        
        Args:
            base_path: Base directory for documentation
        """
        self.base_path = Path(base_path)
        self.index: Dict[str, Dict[str, Any]] = {}
        self.word_index: Dict[str, Set[str]] = defaultdict(set)
        self.document_content: Dict[str, str] = {}
        
    def _tokenize_text(self, text: str) -> List[str]:
        """
        Tokenize text into searchable terms.
        
        Args:
            text: Text to tokenize
            
        Returns:
            List of normalized tokens
        """
        # Convert to lowercase and split on non-alphanumeric characters
        tokens = re.findall(r'\b\w+\b', text.lower())
        
        # Filter out very short tokens and common stop words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we',
            'they', 'me', 'him', 'her', 'us', 'them'
        }
        
        return [token for token in tokens if len(token) > 2 and token not in stop_words]
    
    def _extract_content_from_file(self, file_path: str) -> str:
        """
        Extract searchable content from a documentation file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Extracted text content
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # For markdown files, extract text content
            if file_path.endswith('.md'):
                # Remove markdown syntax for better searching
                content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)  # Remove code blocks
                content = re.sub(r'`[^`]+`', '', content)  # Remove inline code
                content = re.sub(r'!\[.*?\]\(.*?\)', '', content)  # Remove images
                content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)  # Keep link text
                content = re.sub(r'#{1,6}\s+', '', content)  # Remove headers
                content = re.sub(r'\*\*([^*]+)\*\*', r'\1', content)  # Remove bold
                content = re.sub(r'\*([^*]+)\*', r'\1', content)  # Remove italic
                content = re.sub(r'^\s*[-*+]\s+', '', content, flags=re.MULTILINE)  # Remove list markers
            
            return content
            
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return ""
    
    def index_document(self, document: DocumentInfo):
        """
        Add a document to the search index.
        
        Args:
            document: Document to index
        """
        # Extract content
        full_path = self.base_path / document.path
        content = self._extract_content_from_file(str(full_path))
        
        if not content:
            return
        
        # Store content for snippet generation
        self.document_content[document.path] = content
        
        # Tokenize content
        tokens = self._tokenize_text(content)
        title_tokens = self._tokenize_text(document.title)
        
        # Create document index entry
        self.index[document.path] = {
            'document': document,
            'tokens': set(tokens),
            'title_tokens': set(title_tokens),
            'content_length': len(content),
            'token_count': len(tokens)
        }
        
        # Update word index
        for token in tokens:
            self.word_index[token].add(document.path)
        
        # Add title tokens with higher weight
        for token in title_tokens:
            self.word_index[token].add(document.path)
    
    def index_inventory(self, inventory: DocumentationInventory):
        """
        Index all documents in an inventory.
        
        Args:
            inventory: Documentation inventory to index
        """
        for document in inventory.get_all_documents():
            self.index_document(document)
    
    def _calculate_relevance_score(self, document_path: str, query_tokens: List[str]) -> Tuple[float, Set[str]]:
        """
        Calculate relevance score for a document given query tokens.
        
        Args:
            document_path: Path to the document
            query_tokens: Tokenized query terms
            
        Returns:
            Tuple of (relevance_score, matched_terms)
        """
        if document_path not in self.index:
            return 0.0, set()
        
        doc_data = self.index[document_path]
        doc_tokens = doc_data['tokens']
        title_tokens = doc_data['title_tokens']
        matched_terms = set()
        
        score = 0.0
        
        for token in query_tokens:
            if token in doc_tokens:
                matched_terms.add(token)
                # Base score for content match
                score += 1.0
                
                # Bonus for title match
                if token in title_tokens:
                    score += 2.0
        
        # Normalize by document length (shorter documents get slight boost)
        if doc_data['token_count'] > 0:
            length_factor = 1.0 / (1.0 + doc_data['token_count'] / 1000.0)
            score *= (0.8 + 0.2 * length_factor)
        
        # Bonus for multiple term matches
        if len(matched_terms) > 1:
            score *= (1.0 + 0.1 * (len(matched_terms) - 1))
        
        return score, matched_terms
    
    def _generate_snippets(self, document_path: str, query_tokens: List[str], max_snippets: int = 3) -> List[str]:
        """
        Generate content snippets showing query matches.
        
        Args:
            document_path: Path to the document
            query_tokens: Tokenized query terms
            max_snippets: Maximum number of snippets to return
            
        Returns:
            List of content snippets
        """
        if document_path not in self.document_content:
            return []
        
        content = self.document_content[document_path]
        snippets = []
        
        # Find sentences containing query terms
        sentences = re.split(r'[.!?]+', content)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:  # Skip very short sentences
                continue
            
            sentence_tokens = self._tokenize_text(sentence)
            matches = sum(1 for token in query_tokens if token in sentence_tokens)
            
            if matches > 0:
                # Highlight matching terms (simplified)
                highlighted = sentence
                for token in query_tokens:
                    pattern = re.compile(re.escape(token), re.IGNORECASE)
                    highlighted = pattern.sub(f"**{token}**", highlighted)
                
                snippets.append(highlighted[:200] + "..." if len(highlighted) > 200 else highlighted)
                
                if len(snippets) >= max_snippets:
                    break
        
        return snippets
    
    def search(self, query: SearchQuery) -> SearchResults:
        """
        Perform a search query against the index.
        
        Args:
            query: Search query with filters
            
        Returns:
            Search results with metadata
        """
        start_time = datetime.now()
        
        # Tokenize query
        query_tokens = self._tokenize_text(query.query)
        
        if not query_tokens:
            return SearchResults(
                results=[],
                total_matches=0,
                query=query,
                search_time_ms=0.0
            )
        
        # Find candidate documents
        candidate_docs = set()
        for token in query_tokens:
            if token in self.word_index:
                candidate_docs.update(self.word_index[token])
        
        # Score and filter candidates
        scored_results = []
        
        for doc_path in candidate_docs:
            if doc_path not in self.index:
                continue
            
            document = self.index[doc_path]['document']
            
            # Apply category filter
            if query.categories and document.category not in query.categories:
                continue
            
            # Apply document type filter
            if query.document_types and document.doc_type not in query.document_types:
                continue
            
            # Apply date filter
            if query.date_from and document.last_modified < query.date_from:
                continue
            if query.date_to and document.last_modified > query.date_to:
                continue
            
            # Calculate relevance score
            score, matched_terms = self._calculate_relevance_score(doc_path, query_tokens)
            
            if score > 0:
                # Generate snippets if requested
                snippets = []
                if query.include_content:
                    snippets = self._generate_snippets(doc_path, query_tokens)
                
                result = SearchResult(
                    document=document,
                    relevance_score=score,
                    matched_snippets=snippets,
                    matched_terms=matched_terms
                )
                scored_results.append(result)
        
        # Sort by relevance score
        scored_results.sort(key=lambda x: x.relevance_score, reverse=True)
        
        # Limit results
        limited_results = scored_results[:query.max_results]
        
        # Generate facets
        facets = self._generate_facets(scored_results)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(query.query, query_tokens)
        
        # Calculate search time
        search_time = (datetime.now() - start_time).total_seconds() * 1000
        
        return SearchResults(
            results=limited_results,
            total_matches=len(scored_results),
            query=query,
            search_time_ms=search_time,
            suggestions=suggestions,
            facets=facets
        )
    
    def _generate_facets(self, results: List[SearchResult]) -> Dict[str, Dict[str, int]]:
        """
        Generate facet counts for search results.
        
        Args:
            results: Search results
            
        Returns:
            Facet counts by category and type
        """
        facets = {
            'categories': defaultdict(int),
            'document_types': defaultdict(int),
            'years': defaultdict(int)
        }
        
        for result in results:
            doc = result.document
            facets['categories'][doc.category.value] += 1
            facets['document_types'][doc.doc_type.value] += 1
            facets['years'][str(doc.last_modified.year)] += 1
        
        # Convert to regular dicts
        return {
            'categories': dict(facets['categories']),
            'document_types': dict(facets['document_types']),
            'years': dict(facets['years'])
        }
    
    def _generate_suggestions(self, original_query: str, query_tokens: List[str]) -> List[str]:
        """
        Generate search suggestions based on the query.
        
        Args:
            original_query: Original query string
            query_tokens: Tokenized query terms
            
        Returns:
            List of suggested queries
        """
        suggestions = []
        
        # Find related terms in the index
        related_terms = set()
        for token in query_tokens:
            if token in self.word_index:
                # Find documents containing this term
                docs_with_term = self.word_index[token]
                
                # Find other common terms in those documents
                for doc_path in list(docs_with_term)[:5]:  # Limit to avoid performance issues
                    if doc_path in self.index:
                        doc_tokens = self.index[doc_path]['tokens']
                        related_terms.update(list(doc_tokens)[:10])  # Add some tokens from each doc
        
        # Remove original query tokens
        related_terms -= set(query_tokens)
        
        # Generate suggestions by adding related terms
        for term in list(related_terms)[:5]:
            suggestions.append(f"{original_query} {term}")
        
        return suggestions
    
    def get_recent_documents(self, days: int = 30, limit: int = 10) -> List[DocumentInfo]:
        """
        Get recently modified documents.
        
        Args:
            days: Number of days to look back
            limit: Maximum number of documents to return
            
        Returns:
            List of recently modified documents
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_docs = []
        
        for doc_data in self.index.values():
            document = doc_data['document']
            if document.last_modified >= cutoff_date:
                recent_docs.append(document)
        
        # Sort by modification date (newest first)
        recent_docs.sort(key=lambda d: d.last_modified, reverse=True)
        
        return recent_docs[:limit]
    
    def get_popular_terms(self, limit: int = 20) -> List[Tuple[str, int]]:
        """
        Get most common terms in the index.
        
        Args:
            limit: Maximum number of terms to return
            
        Returns:
            List of (term, document_count) tuples
        """
        term_counts = [(term, len(docs)) for term, docs in self.word_index.items()]
        term_counts.sort(key=lambda x: x[1], reverse=True)
        
        return term_counts[:limit]


class DocumentationSearchEngine:
    """
    High-level search engine for documentation portal.
    
    Combines search index with additional features like auto-complete,
    search history, and analytics.
    """
    
    def __init__(self, base_path: str = "docs", inventory: Optional[DocumentationInventory] = None):
        """
        Initialize the search engine.
        
        Args:
            base_path: Base directory for documentation
            inventory: Documentation inventory
        """
        self.base_path = base_path
        self.index = DocumentSearchIndex(base_path)
        self.search_history: List[Dict[str, Any]] = []
        
        if inventory:
            self.index.index_inventory(inventory)
    
    def search(self, query_text: str, **filters) -> SearchResults:
        """
        Perform a search with optional filters.
        
        Args:
            query_text: Search query text
            **filters: Additional search filters
            
        Returns:
            Search results
        """
        # Create search query
        query = SearchQuery(
            query=query_text,
            categories=[CategoryType(cat) for cat in filters.get('categories', [])],
            document_types=[DocumentType(dt) for dt in filters.get('document_types', [])],
            date_from=filters.get('date_from'),
            date_to=filters.get('date_to'),
            max_results=filters.get('max_results', 50),
            include_content=filters.get('include_content', True)
        )
        
        # Perform search
        results = self.index.search(query)
        
        # Record search in history
        self.search_history.append({
            'query': query_text,
            'timestamp': datetime.now().isoformat(),
            'results_count': results.total_matches,
            'search_time_ms': results.search_time_ms
        })
        
        return results
    
    def get_autocomplete_suggestions(self, partial_query: str, limit: int = 10) -> List[str]:
        """
        Get autocomplete suggestions for a partial query.
        
        Args:
            partial_query: Partial search query
            limit: Maximum number of suggestions
            
        Returns:
            List of suggested completions
        """
        partial_tokens = self._tokenize_text(partial_query.lower())
        if not partial_tokens:
            return []
        
        last_token = partial_tokens[-1]
        suggestions = []
        
        # Find terms that start with the last token
        for term in self.index.word_index.keys():
            if term.startswith(last_token) and term != last_token:
                # Replace last token with the suggestion
                suggested_query = ' '.join(partial_tokens[:-1] + [term])
                suggestions.append(suggested_query)
                
                if len(suggestions) >= limit:
                    break
        
        return suggestions
    
    def _tokenize_text(self, text: str) -> List[str]:
        """Tokenize text (delegate to index method)."""
        return self.index._tokenize_text(text)
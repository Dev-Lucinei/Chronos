"""
Semantic Analysis System for Documentation Redundancy Detection.

This module implements NLP-based analysis to detect conceptual overlaps and
functional redundancy between documents and code artifacts.
"""

import ast
import hashlib
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
import json
import logging

# Try to import NLP libraries, fall back to basic analysis if not available
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.stem import PorterStemmer
    from nltk.tag import pos_tag
    from nltk.chunk import ne_chunk
    from nltk.tree import Tree
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    logging.warning("NLTK not available. Using basic text analysis.")

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logging.warning("scikit-learn not available. Using basic similarity metrics.")

from .models import DocumentInfo, DocumentType


@dataclass
class SemanticConcept:
    """Represents a semantic concept extracted from text."""
    term: str
    frequency: int
    context: List[str] = field(default_factory=list)
    category: str = "general"
    confidence: float = 1.0


@dataclass
class FunctionSignature:
    """Represents a function signature for redundancy detection."""
    name: str
    parameters: List[str]
    return_type: Optional[str] = None
    docstring: Optional[str] = None
    complexity_score: int = 0
    file_path: str = ""
    line_number: int = 0


@dataclass
class SemanticSimilarity:
    """Represents semantic similarity between two documents."""
    doc1_path: str
    doc2_path: str
    similarity_score: float
    shared_concepts: List[str]
    redundancy_type: str  # 'conceptual', 'functional', 'structural'
    confidence: float
    recommendation: str


@dataclass
class RedundancyReport:
    """Report of semantic redundancy analysis."""
    similarities: List[SemanticSimilarity] = field(default_factory=list)
    function_duplicates: List[Tuple[FunctionSignature, FunctionSignature]] = field(default_factory=list)
    concept_clusters: Dict[str, List[str]] = field(default_factory=dict)
    consolidation_recommendations: List[Dict[str, Any]] = field(default_factory=list)
    analysis_timestamp: str = ""
    total_documents_analyzed: int = 0
    redundancy_threshold: float = 0.7


class SemanticAnalyzer:
    """Main class for semantic analysis and redundancy detection."""
    
    def __init__(self, similarity_threshold: float = 0.7):
        """Initialize the semantic analyzer.
        
        Args:
            similarity_threshold: Minimum similarity score to consider documents redundant
        """
        self.similarity_threshold = similarity_threshold
        self.stemmer = PorterStemmer() if NLTK_AVAILABLE else None
        self.stop_words = set(stopwords.words('english')) if NLTK_AVAILABLE else set()
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        ) if SKLEARN_AVAILABLE else None
        
        # Initialize NLTK data if available
        if NLTK_AVAILABLE:
            self._ensure_nltk_data()
    
    def _ensure_nltk_data(self):
        """Ensure required NLTK data is downloaded."""
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('corpora/stopwords')
            nltk.data.find('taggers/averaged_perceptron_tagger')
            nltk.data.find('chunkers/maxent_ne_chunker')
            nltk.data.find('corpora/words')
        except LookupError:
            logging.info("Downloading required NLTK data...")
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            nltk.download('averaged_perceptron_tagger', quiet=True)
            nltk.download('maxent_ne_chunker', quiet=True)
            nltk.download('words', quiet=True)
    
    def extract_concepts(self, text: str, file_path: str = "") -> List[SemanticConcept]:
        """Extract semantic concepts from text.
        
        Args:
            text: Text to analyze
            file_path: Path of the source file for context
            
        Returns:
            List of extracted semantic concepts
        """
        concepts = []
        
        if NLTK_AVAILABLE:
            concepts.extend(self._extract_concepts_nltk(text, file_path))
        else:
            concepts.extend(self._extract_concepts_basic(text, file_path))
        
        return concepts
    
    def _extract_concepts_nltk(self, text: str, file_path: str) -> List[SemanticConcept]:
        """Extract concepts using NLTK."""
        concepts = []
        
        # Tokenize and clean text
        sentences = sent_tokenize(text)
        word_freq = defaultdict(int)
        
        for sentence in sentences:
            words = word_tokenize(sentence.lower())
            words = [word for word in words if word.isalnum() and word not in self.stop_words]
            
            # Count word frequencies
            for word in words:
                stemmed = self.stemmer.stem(word) if self.stemmer else word
                word_freq[stemmed] += 1
        
        # Extract named entities
        for sentence in sentences:
            tokens = word_tokenize(sentence)
            pos_tags = pos_tag(tokens)
            chunks = ne_chunk(pos_tags)
            
            for chunk in chunks:
                if isinstance(chunk, Tree):
                    entity = " ".join([token for token, pos in chunk.leaves()])
                    concepts.append(SemanticConcept(
                        term=entity,
                        frequency=1,
                        context=[sentence],
                        category=chunk.label(),
                        confidence=0.8
                    ))
        
        # Create concepts from frequent terms
        for term, freq in word_freq.items():
            if freq > 1:  # Only include terms that appear multiple times
                concepts.append(SemanticConcept(
                    term=term,
                    frequency=freq,
                    category="term",
                    confidence=min(freq / 10.0, 1.0)
                ))
        
        return concepts
    
    def _extract_concepts_basic(self, text: str, file_path: str) -> List[SemanticConcept]:
        """Extract concepts using basic text analysis."""
        concepts = []
        
        # Basic word frequency analysis
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = defaultdict(int)
        
        # Simple stop words
        basic_stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        
        for word in words:
            if word not in basic_stop_words:
                word_freq[word] += 1
        
        # Create concepts from frequent terms
        for term, freq in word_freq.items():
            if freq > 2:  # Only include terms that appear multiple times
                concepts.append(SemanticConcept(
                    term=term,
                    frequency=freq,
                    category="term",
                    confidence=min(freq / 10.0, 1.0)
                ))
        
        # Extract technical terms (camelCase, snake_case, etc.)
        tech_terms = re.findall(r'\b[a-z]+[A-Z][a-zA-Z]*\b|\b[a-z]+_[a-z_]+\b', text)
        for term in set(tech_terms):
            concepts.append(SemanticConcept(
                term=term,
                frequency=text.count(term),
                category="technical",
                confidence=0.9
            ))
        
        return concepts
    
    def calculate_semantic_similarity(self, doc1: DocumentInfo, doc2: DocumentInfo, 
                                    content1: str, content2: str) -> SemanticSimilarity:
        """Calculate semantic similarity between two documents.
        
        Args:
            doc1: First document info
            doc2: Second document info
            content1: Content of first document
            content2: Content of second document
            
        Returns:
            SemanticSimilarity object with analysis results
        """
        if SKLEARN_AVAILABLE:
            return self._calculate_similarity_sklearn(doc1, doc2, content1, content2)
        else:
            return self._calculate_similarity_basic(doc1, doc2, content1, content2)
    
    def _calculate_similarity_sklearn(self, doc1: DocumentInfo, doc2: DocumentInfo,
                                    content1: str, content2: str) -> SemanticSimilarity:
        """Calculate similarity using scikit-learn."""
        try:
            # Vectorize the documents
            documents = [content1, content2]
            tfidf_matrix = self.vectorizer.fit_transform(documents)
            
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(tfidf_matrix)
            similarity_score = similarity_matrix[0, 1]
            
            # Extract shared concepts
            feature_names = self.vectorizer.get_feature_names_out()
            doc1_vector = tfidf_matrix[0].toarray()[0]
            doc2_vector = tfidf_matrix[1].toarray()[0]
            
            shared_concepts = []
            for i, (score1, score2) in enumerate(zip(doc1_vector, doc2_vector)):
                if score1 > 0 and score2 > 0:  # Both documents contain this feature
                    shared_concepts.append(feature_names[i])
            
            # Determine redundancy type
            redundancy_type = self._determine_redundancy_type(doc1, doc2, shared_concepts)
            
            # Generate recommendation
            recommendation = self._generate_recommendation(similarity_score, redundancy_type, doc1, doc2)
            
            return SemanticSimilarity(
                doc1_path=doc1.path,
                doc2_path=doc2.path,
                similarity_score=similarity_score,
                shared_concepts=shared_concepts[:10],  # Top 10 shared concepts
                redundancy_type=redundancy_type,
                confidence=min(similarity_score * 1.2, 1.0),
                recommendation=recommendation
            )
            
        except Exception as e:
            logging.error(f"Error calculating similarity with sklearn: {e}")
            return self._calculate_similarity_basic(doc1, doc2, content1, content2)
    
    def _calculate_similarity_basic(self, doc1: DocumentInfo, doc2: DocumentInfo,
                                  content1: str, content2: str) -> SemanticSimilarity:
        """Calculate similarity using basic text analysis."""
        # Extract concepts from both documents
        concepts1 = self.extract_concepts(content1, doc1.path)
        concepts2 = self.extract_concepts(content2, doc2.path)
        
        # Create term sets
        terms1 = {concept.term for concept in concepts1}
        terms2 = {concept.term for concept in concepts2}
        
        # Calculate Jaccard similarity
        intersection = terms1.intersection(terms2)
        union = terms1.union(terms2)
        
        similarity_score = len(intersection) / len(union) if union else 0.0
        
        # Determine redundancy type
        redundancy_type = self._determine_redundancy_type(doc1, doc2, list(intersection))
        
        # Generate recommendation
        recommendation = self._generate_recommendation(similarity_score, redundancy_type, doc1, doc2)
        
        return SemanticSimilarity(
            doc1_path=doc1.path,
            doc2_path=doc2.path,
            similarity_score=similarity_score,
            shared_concepts=list(intersection)[:10],
            redundancy_type=redundancy_type,
            confidence=similarity_score,
            recommendation=recommendation
        )
    
    def _determine_redundancy_type(self, doc1: DocumentInfo, doc2: DocumentInfo, 
                                 shared_concepts: List[str]) -> str:
        """Determine the type of redundancy between documents."""
        # Check if documents are of the same type
        if doc1.doc_type == doc2.doc_type:
            return "structural"
        
        # Check for functional redundancy based on shared technical terms
        tech_terms = [term for term in shared_concepts 
                     if any(char in term for char in ['_', 'camelCase', 'API', 'function'])]
        
        if len(tech_terms) > len(shared_concepts) * 0.5:
            return "functional"
        
        return "conceptual"
    
    def _generate_recommendation(self, similarity_score: float, redundancy_type: str,
                               doc1: DocumentInfo, doc2: DocumentInfo) -> str:
        """Generate consolidation recommendation based on analysis."""
        if similarity_score >= self.similarity_threshold:
            if redundancy_type == "structural":
                return f"Consider merging {doc1.path} and {doc2.path} as they have similar structure and content."
            elif redundancy_type == "functional":
                return f"Review {doc1.path} and {doc2.path} for functional overlap and potential consolidation."
            else:
                return f"Documents {doc1.path} and {doc2.path} share conceptual content that could be unified."
        else:
            return "No consolidation recommended - documents have distinct content."
    
    def analyze_functional_redundancy(self, file_paths: List[str]) -> List[Tuple[FunctionSignature, FunctionSignature]]:
        """Analyze Python files for functional redundancy.
        
        Args:
            file_paths: List of Python file paths to analyze
            
        Returns:
            List of function signature pairs that appear to be redundant
        """
        function_signatures = []
        
        for file_path in file_paths:
            if not file_path.endswith('.py'):
                continue
                
            try:
                signatures = self._extract_function_signatures(file_path)
                function_signatures.extend(signatures)
            except Exception as e:
                logging.error(f"Error analyzing {file_path}: {e}")
        
        # Find similar function signatures
        duplicates = []
        for i, sig1 in enumerate(function_signatures):
            for sig2 in function_signatures[i+1:]:
                if self._are_functions_similar(sig1, sig2):
                    duplicates.append((sig1, sig2))
        
        return duplicates
    
    def _extract_function_signatures(self, file_path: str) -> List[FunctionSignature]:
        """Extract function signatures from a Python file."""
        signatures = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    signature = FunctionSignature(
                        name=node.name,
                        parameters=[arg.arg for arg in node.args.args],
                        return_type=ast.unparse(node.returns) if node.returns else None,
                        docstring=ast.get_docstring(node),
                        complexity_score=self._calculate_complexity(node),
                        file_path=file_path,
                        line_number=node.lineno
                    )
                    signatures.append(signature)
        
        except Exception as e:
            logging.error(f"Error parsing {file_path}: {e}")
        
        return signatures
    
    def _calculate_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function."""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try, ast.With)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _are_functions_similar(self, sig1: FunctionSignature, sig2: FunctionSignature) -> bool:
        """Check if two function signatures are similar enough to be considered redundant."""
        # Don't compare functions from the same file
        if sig1.file_path == sig2.file_path:
            return False
        
        # Check name similarity
        name_similarity = self._calculate_string_similarity(sig1.name, sig2.name)
        if name_similarity < 0.6:
            return False
        
        # Check parameter similarity
        param_similarity = self._calculate_list_similarity(sig1.parameters, sig2.parameters)
        if param_similarity < 0.7:
            return False
        
        # Check docstring similarity if both exist
        if sig1.docstring and sig2.docstring:
            doc_similarity = self._calculate_string_similarity(sig1.docstring, sig2.docstring)
            if doc_similarity > 0.8:
                return True
        
        # Consider similar if name and parameters are very similar
        return name_similarity > 0.8 and param_similarity > 0.8
    
    def _calculate_string_similarity(self, str1: str, str2: str) -> float:
        """Calculate similarity between two strings using Levenshtein distance."""
        if not str1 or not str2:
            return 0.0
        
        # Simple Levenshtein distance implementation
        len1, len2 = len(str1), len(str2)
        if len1 == 0:
            return 0.0 if len2 > 0 else 1.0
        if len2 == 0:
            return 0.0
        
        matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
        
        for i in range(len1 + 1):
            matrix[i][0] = i
        for j in range(len2 + 1):
            matrix[0][j] = j
        
        for i in range(1, len1 + 1):
            for j in range(1, len2 + 1):
                cost = 0 if str1[i-1] == str2[j-1] else 1
                matrix[i][j] = min(
                    matrix[i-1][j] + 1,      # deletion
                    matrix[i][j-1] + 1,      # insertion
                    matrix[i-1][j-1] + cost  # substitution
                )
        
        distance = matrix[len1][len2]
        max_len = max(len1, len2)
        return 1.0 - (distance / max_len)
    
    def _calculate_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """Calculate similarity between two lists of strings."""
        if not list1 and not list2:
            return 1.0
        if not list1 or not list2:
            return 0.0
        
        set1, set2 = set(list1), set(list2)
        intersection = set1.intersection(set2)
        union = set1.union(set2)
        
        return len(intersection) / len(union) if union else 0.0
    
    def generate_similarity_matrix(self, documents: List[Tuple[DocumentInfo, str]]) -> Dict[str, Dict[str, float]]:
        """Generate a similarity matrix for all document pairs.
        
        Args:
            documents: List of (DocumentInfo, content) tuples
            
        Returns:
            Dictionary mapping document paths to similarity scores
        """
        matrix = {}
        
        for i, (doc1, content1) in enumerate(documents):
            matrix[doc1.path] = {}
            
            for j, (doc2, content2) in enumerate(documents):
                if i == j:
                    matrix[doc1.path][doc2.path] = 1.0
                elif doc2.path in matrix and doc1.path in matrix[doc2.path]:
                    # Use already calculated similarity
                    matrix[doc1.path][doc2.path] = matrix[doc2.path][doc1.path]
                else:
                    # Calculate new similarity
                    similarity = self.calculate_semantic_similarity(doc1, doc2, content1, content2)
                    matrix[doc1.path][doc2.path] = similarity.similarity_score
        
        return matrix
    
    def analyze_documents(self, documents: List[Tuple[DocumentInfo, str]]) -> RedundancyReport:
        """Perform comprehensive semantic analysis on a set of documents.
        
        Args:
            documents: List of (DocumentInfo, content) tuples to analyze
            
        Returns:
            RedundancyReport with analysis results
        """
        report = RedundancyReport()
        report.total_documents_analyzed = len(documents)
        report.redundancy_threshold = self.similarity_threshold
        report.analysis_timestamp = str(datetime.now())
        
        # Calculate pairwise similarities
        similarities = []
        for i, (doc1, content1) in enumerate(documents):
            for j, (doc2, content2) in enumerate(documents[i+1:], i+1):
                similarity = self.calculate_semantic_similarity(doc1, doc2, content1, content2)
                if similarity.similarity_score >= self.similarity_threshold:
                    similarities.append(similarity)
        
        report.similarities = similarities
        
        # Analyze functional redundancy in Python files
        python_files = [doc.path for doc, _ in documents if doc.path.endswith('.py')]
        if python_files:
            report.function_duplicates = self.analyze_functional_redundancy(python_files)
        
        # Generate consolidation recommendations
        report.consolidation_recommendations = self._generate_consolidation_recommendations(similarities)
        
        # Create concept clusters
        report.concept_clusters = self._create_concept_clusters(documents)
        
        return report


# Import datetime at the top level
from datetime import datetime


def _create_concept_clusters(self, documents: List[Tuple[DocumentInfo, str]]) -> Dict[str, List[str]]:
    """Create clusters of documents based on shared concepts."""
    concept_to_docs = defaultdict(list)
    
    # Extract concepts from all documents
    for doc, content in documents:
        concepts = self.extract_concepts(content, doc.path)
        for concept in concepts:
            if concept.confidence > 0.5:  # Only include high-confidence concepts
                concept_to_docs[concept.term].append(doc.path)
    
    # Create clusters of documents that share concepts
    clusters = {}
    for concept, doc_paths in concept_to_docs.items():
        if len(doc_paths) > 1:  # Only include concepts shared by multiple documents
            clusters[concept] = doc_paths
    
    return clusters


def _generate_consolidation_recommendations(self, similarities: List[SemanticSimilarity]) -> List[Dict[str, Any]]:
    """Generate prioritized consolidation recommendations."""
    recommendations = []
    
    # Group similarities by score
    high_similarity = [s for s in similarities if s.similarity_score >= 0.9]
    medium_similarity = [s for s in similarities if 0.7 <= s.similarity_score < 0.9]
    
    # High priority recommendations
    for sim in high_similarity:
        recommendations.append({
            'priority': 'high',
            'action': 'merge',
            'documents': [sim.doc1_path, sim.doc2_path],
            'similarity_score': sim.similarity_score,
            'reason': f"Very high similarity ({sim.similarity_score:.2f}) suggests near-duplicate content",
            'estimated_effort': 'low'
        })
    
    # Medium priority recommendations
    for sim in medium_similarity:
        recommendations.append({
            'priority': 'medium',
            'action': 'review',
            'documents': [sim.doc1_path, sim.doc2_path],
            'similarity_score': sim.similarity_score,
            'reason': f"Moderate similarity ({sim.similarity_score:.2f}) suggests potential consolidation",
            'estimated_effort': 'medium'
        })
    
    return recommendations


# Add the missing methods to the SemanticAnalyzer class
SemanticAnalyzer._create_concept_clusters = _create_concept_clusters
SemanticAnalyzer._generate_consolidation_recommendations = _generate_consolidation_recommendations
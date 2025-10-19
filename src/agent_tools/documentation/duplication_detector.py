"""
Advanced duplication detection and reporting system.

This module implements sophisticated algorithms for detecting literal duplication
using hash-based methods, fuzzy matching, and Levenshtein distance calculations.
It provides detailed reporting with severity categorization as specified in the requirements.
"""

import hashlib
import re
from dataclasses import dataclass, field
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Set
import json

from .models import DocumentInfo, DocumentationInventory


class SimilarityLevel(str):
    """Enum-like class for similarity levels."""
    EXACT = "exact"
    NEAR_EXACT = "near_exact"
    PARTIAL = "partial"
    DIFFERENT = "different"


@dataclass
class DuplicationMatch:
    """Represents a duplication match between two documents."""
    doc1: DocumentInfo
    doc2: DocumentInfo
    similarity_score: float
    similarity_level: SimilarityLevel
    match_type: str  # "content_hash", "fuzzy_match", "levenshtein"
    line_matches: List[Tuple[int, int]] = field(default_factory=list)
    common_content: str = ""
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'doc1_path': self.doc1.path,
            'doc2_path': self.doc2.path,
            'similarity_score': self.similarity_score,
            'similarity_level': self.similarity_level,
            'match_type': self.match_type,
            'line_matches': self.line_matches,
            'common_content': self.common_content[:500] + "..." if len(self.common_content) > 500 else self.common_content
        }


@dataclass
class DuplicationGroup:
    """Represents a group of documents with similar content."""
    documents: List[DocumentInfo]
    similarity_matrix: Dict[Tuple[str, str], float] = field(default_factory=dict)
    group_type: str = "content_similarity"
    consolidation_priority: int = 0
    
    def get_best_document(self) -> DocumentInfo:
        """Get the document with highest quality score as consolidation target."""
        return max(self.documents, key=lambda d: d.quality_score)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'document_paths': [doc.path for doc in self.documents],
            'similarity_matrix': {f"{k[0]}|{k[1]}": v for k, v in self.similarity_matrix.items()},
            'group_type': self.group_type,
            'consolidation_priority': self.consolidation_priority,
            'best_document': self.get_best_document().path
        }


@dataclass
class DuplicationReport:
    """Comprehensive duplication analysis report."""
    exact_matches: List[DuplicationMatch] = field(default_factory=list)
    near_exact_matches: List[DuplicationMatch] = field(default_factory=list)
    partial_matches: List[DuplicationMatch] = field(default_factory=list)
    duplication_groups: List[DuplicationGroup] = field(default_factory=list)
    total_documents_analyzed: int = 0
    total_duplications_found: int = 0
    consolidation_candidates: List[DuplicationGroup] = field(default_factory=list)
    analysis_timestamp: datetime = field(default_factory=datetime.now)
    
    def get_consolidation_recommendations(self) -> List[DuplicationGroup]:
        """Get groups recommended for immediate consolidation (>=85% similarity)."""
        return [group for group in self.duplication_groups 
                if any(sim >= 0.85 for sim in group.similarity_matrix.values())]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            'exact_matches': [match.to_dict() for match in self.exact_matches],
            'near_exact_matches': [match.to_dict() for match in self.near_exact_matches],
            'partial_matches': [match.to_dict() for match in self.partial_matches],
            'duplication_groups': [group.to_dict() for group in self.duplication_groups],
            'total_documents_analyzed': self.total_documents_analyzed,
            'total_duplications_found': self.total_duplications_found,
            'consolidation_candidates': [group.to_dict() for group in self.consolidation_candidates],
            'analysis_timestamp': self.analysis_timestamp.isoformat()
        }
    
    def save_to_file(self, file_path: str):
        """Save report to JSON file."""
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)


class DuplicationDetector:
    """Advanced duplication detection system with multiple algorithms."""
    
    def __init__(self, project_root: str):
        """Initialize detector with project root."""
        self.project_root = Path(project_root)
        self.exact_threshold = 1.0
        self.near_exact_threshold = 0.85
        self.partial_threshold = 0.50
        
    def analyze_duplications(self, inventory: DocumentationInventory) -> DuplicationReport:
        """Perform comprehensive duplication analysis."""
        report = DuplicationReport()
        all_docs = inventory.get_all_documents()
        report.total_documents_analyzed = len(all_docs)
        
        # Load document contents
        doc_contents = self._load_document_contents(all_docs)
        
        # Detect exact duplicates using hash-based algorithm
        exact_groups = self._detect_exact_duplicates(all_docs, doc_contents)
        
        # Detect fuzzy matches using similarity algorithms
        fuzzy_matches = self._detect_fuzzy_matches(all_docs, doc_contents)
        
        # Categorize matches by similarity level
        self._categorize_matches(fuzzy_matches, report)
        
        # Create duplication groups
        report.duplication_groups = self._create_duplication_groups(exact_groups, fuzzy_matches)
        
        # Identify consolidation candidates
        report.consolidation_candidates = report.get_consolidation_recommendations()
        
        # Calculate totals
        report.total_duplications_found = (
            len(report.exact_matches) + 
            len(report.near_exact_matches) + 
            len(report.partial_matches)
        )
        
        return report
    
    def _load_document_contents(self, documents: List[DocumentInfo]) -> Dict[str, str]:
        """Load content for all documents."""
        contents = {}
        for doc in documents:
            try:
                file_path = self.project_root / doc.path
                if file_path.exists():
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        contents[doc.path] = f.read()
                else:
                    contents[doc.path] = ""
            except Exception as e:
                print(f"Warning: Could not load {doc.path}: {e}")
                contents[doc.path] = ""
        return contents
    
    def _detect_exact_duplicates(self, documents: List[DocumentInfo], 
                               contents: Dict[str, str]) -> List[List[DocumentInfo]]:
        """Detect exact duplicates using MD5 and SHA256 hashes."""
        hash_groups = {}
        
        for doc in documents:
            content = contents.get(doc.path, "")
            if not content.strip():
                continue
                
            # Calculate multiple hashes for verification
            md5_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
            sha256_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()
            
            # Use combined hash as key
            combined_hash = f"{md5_hash}:{sha256_hash}"
            
            if combined_hash not in hash_groups:
                hash_groups[combined_hash] = []
            hash_groups[combined_hash].append(doc)
        
        # Return groups with multiple documents
        return [docs for docs in hash_groups.values() if len(docs) > 1]
    
    def _detect_fuzzy_matches(self, documents: List[DocumentInfo], 
                            contents: Dict[str, str]) -> List[DuplicationMatch]:
        """Detect fuzzy matches using Levenshtein distance and sequence matching."""
        matches = []
        
        for i, doc1 in enumerate(documents):
            for doc2 in documents[i+1:]:
                content1 = contents.get(doc1.path, "").strip()
                content2 = contents.get(doc2.path, "").strip()
                
                if not content1 or not content2:
                    continue
                
                # Calculate similarity using SequenceMatcher (optimized Levenshtein)
                similarity = SequenceMatcher(None, content1, content2).ratio()
                
                if similarity >= self.partial_threshold:
                    # Find line-level matches
                    line_matches = self._find_line_matches(content1, content2)
                    
                    # Extract common content
                    common_content = self._extract_common_content(content1, content2)
                    
                    match = DuplicationMatch(
                        doc1=doc1,
                        doc2=doc2,
                        similarity_score=similarity,
                        similarity_level=self._get_similarity_level(similarity),
                        match_type="fuzzy_match",
                        line_matches=line_matches,
                        common_content=common_content
                    )
                    matches.append(match)
        
        return matches
    
    def _find_line_matches(self, content1: str, content2: str) -> List[Tuple[int, int]]:
        """Find matching lines between two documents."""
        lines1 = content1.split('\n')
        lines2 = content2.split('\n')
        matches = []
        
        for i, line1 in enumerate(lines1):
            line1_clean = line1.strip()
            if len(line1_clean) < 5:  # Skip very short lines (reduced threshold)
                continue
                
            for j, line2 in enumerate(lines2):
                line2_clean = line2.strip()
                if len(line2_clean) < 5:
                    continue
                
                # Check for exact line match
                if line1_clean == line2_clean:
                    matches.append((i + 1, j + 1))  # 1-based line numbers
                    break  # Avoid duplicate matches for same line
                # Check for high similarity line match
                elif SequenceMatcher(None, line1_clean, line2_clean).ratio() > 0.9:
                    matches.append((i + 1, j + 1))
                    break  # Avoid duplicate matches for same line
        
        return matches[:50]  # Limit to first 50 matches to avoid huge reports
    
    def _extract_common_content(self, content1: str, content2: str) -> str:
        """Extract common content blocks between two documents."""
        # Find longest common subsequences
        matcher = SequenceMatcher(None, content1, content2)
        common_blocks = []
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'equal' and (i2 - i1) > 50:  # Only significant blocks
                common_blocks.append(content1[i1:i2])
        
        return '\n---\n'.join(common_blocks[:5])  # Limit to 5 blocks
    
    def _get_similarity_level(self, similarity: float) -> SimilarityLevel:
        """Determine similarity level based on score."""
        if similarity >= self.exact_threshold:
            return SimilarityLevel.EXACT
        elif similarity >= self.near_exact_threshold:
            return SimilarityLevel.NEAR_EXACT
        elif similarity >= self.partial_threshold:
            return SimilarityLevel.PARTIAL
        else:
            return SimilarityLevel.DIFFERENT
    
    def _categorize_matches(self, matches: List[DuplicationMatch], report: DuplicationReport):
        """Categorize matches by similarity level."""
        for match in matches:
            if match.similarity_level == SimilarityLevel.EXACT:
                report.exact_matches.append(match)
            elif match.similarity_level == SimilarityLevel.NEAR_EXACT:
                report.near_exact_matches.append(match)
            elif match.similarity_level == SimilarityLevel.PARTIAL:
                report.partial_matches.append(match)
    
    def _create_duplication_groups(self, exact_groups: List[List[DocumentInfo]], 
                                 fuzzy_matches: List[DuplicationMatch]) -> List[DuplicationGroup]:
        """Create duplication groups from exact matches and fuzzy matches."""
        groups = []
        
        # Create groups from exact matches
        for exact_group in exact_groups:
            group = DuplicationGroup(
                documents=exact_group,
                group_type="exact_duplicate",
                consolidation_priority=10  # Highest priority
            )
            
            # Add similarity matrix (all 1.0 for exact matches)
            for i, doc1 in enumerate(exact_group):
                for doc2 in exact_group[i+1:]:
                    group.similarity_matrix[(doc1.path, doc2.path)] = 1.0
            
            groups.append(group)
        
        # Create groups from high-similarity fuzzy matches
        processed_docs = set()
        
        for match in fuzzy_matches:
            if match.similarity_score >= self.near_exact_threshold:
                doc1_path = match.doc1.path
                doc2_path = match.doc2.path
                
                if doc1_path in processed_docs or doc2_path in processed_docs:
                    continue
                
                # Find all related documents
                related_docs = [match.doc1, match.doc2]
                related_paths = {doc1_path, doc2_path}
                
                # Look for other documents similar to these
                for other_match in fuzzy_matches:
                    if (other_match.doc1.path in related_paths or 
                        other_match.doc2.path in related_paths):
                        if other_match.doc1.path not in related_paths:
                            related_docs.append(other_match.doc1)
                            related_paths.add(other_match.doc1.path)
                        if other_match.doc2.path not in related_paths:
                            related_docs.append(other_match.doc2)
                            related_paths.add(other_match.doc2.path)
                
                if len(related_docs) > 1:
                    group = DuplicationGroup(
                        documents=related_docs,
                        group_type="similarity_cluster",
                        consolidation_priority=5 if match.similarity_score >= 0.85 else 3
                    )
                    
                    # Build similarity matrix for the group
                    for other_match in fuzzy_matches:
                        if (other_match.doc1.path in related_paths and 
                            other_match.doc2.path in related_paths):
                            group.similarity_matrix[(other_match.doc1.path, other_match.doc2.path)] = other_match.similarity_score
                    
                    groups.append(group)
                    processed_docs.update(related_paths)
        
        return groups
    
    def generate_detailed_report(self, report: DuplicationReport) -> str:
        """Generate a detailed text report of duplications."""
        lines = []
        lines.append("# Relatório de Detecção de Duplicação Literal")
        lines.append(f"**Data da Análise:** {report.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"**Documentos Analisados:** {report.total_documents_analyzed}")
        lines.append(f"**Duplicações Encontradas:** {report.total_duplications_found}")
        lines.append("")
        
        # Executive Summary
        lines.append("## Resumo Executivo")
        lines.append(f"- **Duplicatas Exatas:** {len(report.exact_matches)}")
        lines.append(f"- **Duplicatas Quase Exatas (≥85%):** {len(report.near_exact_matches)}")
        lines.append(f"- **Duplicatas Parciais (≥50%):** {len(report.partial_matches)}")
        lines.append(f"- **Grupos de Consolidação:** {len(report.duplication_groups)}")
        lines.append(f"- **Candidatos para Consolidação Imediata:** {len(report.consolidation_candidates)}")
        lines.append("")
        
        # Consolidation Recommendations
        if report.consolidation_candidates:
            lines.append("## Recomendações de Consolidação Imediata (≥85% Similaridade)")
            for i, group in enumerate(report.consolidation_candidates, 1):
                lines.append(f"### Grupo {i}: {group.group_type}")
                lines.append(f"**Prioridade:** {group.consolidation_priority}")
                lines.append(f"**Documento Alvo:** `{group.get_best_document().path}`")
                lines.append("**Documentos para Consolidar:**")
                for doc in group.documents:
                    if doc.path != group.get_best_document().path:
                        lines.append(f"- `{doc.path}` (Qualidade: {doc.quality_score:.1f})")
                lines.append("")
        
        # Detailed Matches
        if report.exact_matches:
            lines.append("## Duplicatas Exatas")
            for i, match in enumerate(report.exact_matches, 1):
                lines.append(f"### Match {i}")
                lines.append(f"- **Arquivo 1:** `{match.doc1.path}`")
                lines.append(f"- **Arquivo 2:** `{match.doc2.path}`")
                lines.append(f"- **Similaridade:** {match.similarity_score:.1%}")
                lines.append(f"- **Linhas Correspondentes:** {len(match.line_matches)}")
                lines.append("")
        
        if report.near_exact_matches:
            lines.append("## Duplicatas Quase Exatas (≥85%)")
            for i, match in enumerate(report.near_exact_matches, 1):
                lines.append(f"### Match {i}")
                lines.append(f"- **Arquivo 1:** `{match.doc1.path}`")
                lines.append(f"- **Arquivo 2:** `{match.doc2.path}`")
                lines.append(f"- **Similaridade:** {match.similarity_score:.1%}")
                lines.append(f"- **Linhas Correspondentes:** {len(match.line_matches)}")
                if match.line_matches[:5]:  # Show first 5 line matches
                    lines.append("- **Primeiras Linhas Correspondentes:**")
                    for line1, line2 in match.line_matches[:5]:
                        lines.append(f"  - Linha {line1} ↔ Linha {line2}")
                lines.append("")
        
        # Similarity Matrix for Groups
        if report.duplication_groups:
            lines.append("## Matriz de Similaridade por Grupo")
            for i, group in enumerate(report.duplication_groups, 1):
                if len(group.documents) > 1:
                    lines.append(f"### Grupo {i}")
                    lines.append("| Documento 1 | Documento 2 | Similaridade |")
                    lines.append("|-------------|-------------|--------------|")
                    for (doc1_path, doc2_path), similarity in group.similarity_matrix.items():
                        lines.append(f"| `{Path(doc1_path).name}` | `{Path(doc2_path).name}` | {similarity:.1%} |")
                    lines.append("")
        
        return '\n'.join(lines)
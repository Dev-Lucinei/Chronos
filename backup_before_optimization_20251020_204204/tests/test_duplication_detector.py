"""
Tests for the duplication detection system.

This module tests the advanced duplication detection algorithms including
hash-based exact matching, fuzzy matching, and reporting functionality.
"""

import tempfile
import shutil
from pathlib import Path
from datetime import datetime

import pytest

from src.agent_tools.documentation.duplication_detector import (
    DuplicationDetector, DuplicationReport, DuplicationMatch, 
    DuplicationGroup, SimilarityLevel
)
from src.agent_tools.documentation.models import (
    DocumentInfo, DocumentationInventory, DocumentType, CategoryType
)


class TestDuplicationDetector:
    """Test cases for DuplicationDetector class."""
    
    @pytest.fixture
    def temp_project(self):
        """Create a temporary project directory with test files."""
        temp_dir = tempfile.mkdtemp()
        project_path = Path(temp_dir)
        
        # Create test documents with various levels of duplication
        test_files = {
            'doc1.md': """# Test Document 1
This is a test document with some content.
It has multiple lines and paragraphs.

## Section 1
Some detailed content here.
More content in this section.
""",
            'doc2.md': """# Test Document 1
This is a test document with some content.
It has multiple lines and paragraphs.

## Section 1
Some detailed content here.
More content in this section.
""",  # Exact duplicate of doc1
            'doc3.md': """# Test Document 3
This is a test document with similar content.
It has multiple lines and paragraphs.

## Section 1
Some detailed content here.
Different content in this section.
""",  # Near-exact match with doc1
            'doc4.md': """# Completely Different Document
This document has entirely different content.
No similarity to other documents.

## Different Section
Unique content here.
""",
            'doc5.md': """# Test Document 1
This is a test document with some content.
""",  # Partial match with doc1
        }
        
        for filename, content in test_files.items():
            file_path = project_path / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        yield project_path
        
        # Cleanup
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_inventory(self, temp_project):
        """Create a sample documentation inventory."""
        inventory = DocumentationInventory()
        
        # Add documents to inventory
        for i, filename in enumerate(['doc1.md', 'doc2.md', 'doc3.md', 'doc4.md', 'doc5.md']):
            doc = DocumentInfo(
                path=filename,
                title=f"Test Document {i+1}",
                doc_type=DocumentType.MISC,
                category=CategoryType.MISC,
                last_modified=datetime.now(),
                size=100 + i * 50,
                quality_score=70.0 + i * 5
            )
            inventory.add_document(doc)
        
        return inventory
    
    def test_detector_initialization(self, temp_project):
        """Test detector initialization."""
        detector = DuplicationDetector(str(temp_project))
        
        assert detector.project_root == temp_project
        assert detector.exact_threshold == 1.0
        assert detector.near_exact_threshold == 0.85
        assert detector.partial_threshold == 0.50
    
    def test_load_document_contents(self, temp_project, sample_inventory):
        """Test loading document contents."""
        detector = DuplicationDetector(str(temp_project))
        documents = sample_inventory.get_all_documents()
        
        contents = detector._load_document_contents(documents)
        
        assert len(contents) == 5
        assert 'doc1.md' in contents
        assert 'Test Document 1' in contents['doc1.md']
        assert contents['doc1.md'] == contents['doc2.md']  # Should be identical
    
    def test_detect_exact_duplicates(self, temp_project, sample_inventory):
        """Test exact duplicate detection using hashes."""
        detector = DuplicationDetector(str(temp_project))
        documents = sample_inventory.get_all_documents()
        contents = detector._load_document_contents(documents)
        
        exact_groups = detector._detect_exact_duplicates(documents, contents)
        
        # Should find one group with doc1.md and doc2.md
        assert len(exact_groups) == 1
        assert len(exact_groups[0]) == 2
        
        paths = [doc.path for doc in exact_groups[0]]
        assert 'doc1.md' in paths
        assert 'doc2.md' in paths
    
    def test_detect_fuzzy_matches(self, temp_project, sample_inventory):
        """Test fuzzy matching detection."""
        detector = DuplicationDetector(str(temp_project))
        documents = sample_inventory.get_all_documents()
        contents = detector._load_document_contents(documents)
        
        fuzzy_matches = detector._detect_fuzzy_matches(documents, contents)
        
        # Should find several matches with different similarity levels
        assert len(fuzzy_matches) > 0
        
        # Check for high similarity between doc1 and doc3
        doc1_doc3_match = None
        for match in fuzzy_matches:
            if ((match.doc1.path == 'doc1.md' and match.doc2.path == 'doc3.md') or
                (match.doc1.path == 'doc3.md' and match.doc2.path == 'doc1.md')):
                doc1_doc3_match = match
                break
        
        assert doc1_doc3_match is not None
        assert doc1_doc3_match.similarity_score > 0.7  # Should be high similarity
        assert doc1_doc3_match.similarity_level in [SimilarityLevel.NEAR_EXACT, SimilarityLevel.PARTIAL]
    
    def test_find_line_matches(self, temp_project):
        """Test line-level matching."""
        detector = DuplicationDetector(str(temp_project))
        
        content1 = """Line 1
Line 2
Line 3
Different line
Line 5"""
        
        content2 = """Line 1
Line 2
Modified line 3
Different content
Line 5"""
        
        line_matches = detector._find_line_matches(content1, content2)
        
        # Should find matches for identical lines
        assert len(line_matches) >= 3  # Lines 1, 2, and 5 should match
        assert (1, 1) in line_matches  # Line 1
        assert (2, 2) in line_matches  # Line 2
        assert (5, 5) in line_matches  # Line 5
    
    def test_similarity_level_categorization(self, temp_project):
        """Test similarity level determination."""
        detector = DuplicationDetector(str(temp_project))
        
        assert detector._get_similarity_level(1.0) == SimilarityLevel.EXACT
        assert detector._get_similarity_level(0.95) == SimilarityLevel.NEAR_EXACT
        assert detector._get_similarity_level(0.85) == SimilarityLevel.NEAR_EXACT
        assert detector._get_similarity_level(0.70) == SimilarityLevel.PARTIAL
        assert detector._get_similarity_level(0.30) == SimilarityLevel.DIFFERENT
    
    def test_full_analysis(self, temp_project, sample_inventory):
        """Test complete duplication analysis."""
        detector = DuplicationDetector(str(temp_project))
        
        report = detector.analyze_duplications(sample_inventory)
        
        # Verify report structure
        assert isinstance(report, DuplicationReport)
        assert report.total_documents_analyzed == 5
        assert report.total_duplications_found > 0
        
        # Should have exact matches (doc1 and doc2)
        assert len(report.exact_matches) >= 1
        
        # Should have some duplication groups
        assert len(report.duplication_groups) > 0
        
        # Should have consolidation candidates
        consolidation_candidates = report.get_consolidation_recommendations()
        assert len(consolidation_candidates) > 0
    
    def test_duplication_group_creation(self, temp_project, sample_inventory):
        """Test creation of duplication groups."""
        detector = DuplicationDetector(str(temp_project))
        documents = sample_inventory.get_all_documents()
        contents = detector._load_document_contents(documents)
        
        exact_groups = detector._detect_exact_duplicates(documents, contents)
        fuzzy_matches = detector._detect_fuzzy_matches(documents, contents)
        
        groups = detector._create_duplication_groups(exact_groups, fuzzy_matches)
        
        assert len(groups) > 0
        
        # Check exact duplicate group
        exact_group = next((g for g in groups if g.group_type == "exact_duplicate"), None)
        assert exact_group is not None
        assert len(exact_group.documents) == 2
        assert exact_group.consolidation_priority == 10
    
    def test_report_serialization(self, temp_project, sample_inventory):
        """Test report serialization to dictionary and JSON."""
        detector = DuplicationDetector(str(temp_project))
        report = detector.analyze_duplications(sample_inventory)
        
        # Test dictionary conversion
        report_dict = report.to_dict()
        assert isinstance(report_dict, dict)
        assert 'exact_matches' in report_dict
        assert 'total_documents_analyzed' in report_dict
        assert 'analysis_timestamp' in report_dict
        
        # Test JSON file saving
        json_path = temp_project / 'duplication_report.json'
        report.save_to_file(str(json_path))
        
        assert json_path.exists()
        
        # Verify JSON content
        import json
        with open(json_path, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data['total_documents_analyzed'] == 5
    
    def test_detailed_report_generation(self, temp_project, sample_inventory):
        """Test detailed text report generation."""
        detector = DuplicationDetector(str(temp_project))
        report = detector.analyze_duplications(sample_inventory)
        
        detailed_report = detector.generate_detailed_report(report)
        
        assert isinstance(detailed_report, str)
        assert "Relatório de Detecção de Duplicação Literal" in detailed_report
        assert "Resumo Executivo" in detailed_report
        assert "Documentos Analisados:" in detailed_report
        assert str(report.total_documents_analyzed) in detailed_report
        
        if report.consolidation_candidates:
            assert "Recomendações de Consolidação Imediata" in detailed_report
    
    def test_consolidation_recommendations(self, temp_project, sample_inventory):
        """Test consolidation recommendation logic."""
        detector = DuplicationDetector(str(temp_project))
        report = detector.analyze_duplications(sample_inventory)
        
        recommendations = report.get_consolidation_recommendations()
        
        # Should have at least one recommendation (exact duplicates)
        assert len(recommendations) > 0
        
        # All recommendations should have high similarity
        for group in recommendations:
            max_similarity = max(group.similarity_matrix.values()) if group.similarity_matrix else 0
            assert max_similarity >= 0.85
    
    def test_best_document_selection(self, sample_inventory):
        """Test selection of best document in a group."""
        docs = sample_inventory.get_all_documents()
        
        # Create a group with documents of different quality scores
        group = DuplicationGroup(documents=docs[:3])
        
        best_doc = group.get_best_document()
        
        # Should select document with highest quality score
        expected_best = max(docs[:3], key=lambda d: d.quality_score)
        assert best_doc.path == expected_best.path
    
    def test_empty_content_handling(self, temp_project):
        """Test handling of empty or missing files."""
        detector = DuplicationDetector(str(temp_project))
        
        # Create inventory with non-existent file
        inventory = DocumentationInventory()
        doc = DocumentInfo(
            path="nonexistent.md",
            title="Non-existent Document",
            doc_type=DocumentType.MISC,
            category=CategoryType.MISC,
            last_modified=datetime.now(),
            size=0,
            quality_score=50.0
        )
        inventory.add_document(doc)
        
        # Should handle gracefully without crashing
        report = detector.analyze_duplications(inventory)
        
        assert report.total_documents_analyzed == 1
        assert report.total_duplications_found == 0


if __name__ == "__main__":
    pytest.main([__file__])
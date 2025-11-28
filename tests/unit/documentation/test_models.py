"""
Unit tests for documentation models.

Tests the core data structures including DocumentInfo, DocumentationInventory,
MigrationPlan, and related enums and data classes.
"""

import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import json

from src.agent_tools.documentation.models import (
    DocumentInfo,
    DocumentationInventory,
    MigrationPlan,
    DocumentType,
    CategoryType,
    ValidationStatus,
    FileMove,
    FileMerge,
    NewFile,
)


class TestDocumentInfo:
    """Test cases for DocumentInfo class."""

    def test_document_info_creation(self):
        """Test basic DocumentInfo creation."""
        doc = DocumentInfo(
            path="docs/api/readme.md",
            title="API Documentation",
            doc_type=DocumentType.API,
            category=CategoryType.TECHNICAL,
            last_modified=datetime(2024, 1, 1, 12, 0, 0),
            size=1024,
            quality_score=85.5,
            dependencies=("docs/user/guide.md",),
            validation_status=ValidationStatus.VALID,
            validation_issues=(),
        )

        assert doc.path == "docs/api/readme.md"
        assert doc.title == "API Documentation"
        assert doc.doc_type == DocumentType.API
        assert doc.category == CategoryType.TECHNICAL
        assert doc.size == 1024
        assert doc.quality_score == 85.5
        assert doc.dependencies == ("docs/user/guide.md",)
        assert doc.validation_status == ValidationStatus.VALID
        assert doc.validation_issues == ()

    def test_document_info_defaults(self):
        """Test DocumentInfo with default values."""
        doc = DocumentInfo(
            path="test.md",
            title="Test Doc",
            doc_type=DocumentType.README,
            category=CategoryType.MISC,
            last_modified=datetime.now(),
            size=100,
        )

        assert doc.quality_score == 0.0
        assert doc.dependencies == ()
        assert doc.validation_status == ValidationStatus.NOT_VALIDATED
        assert doc.validation_issues == ()

    def test_document_info_serialization(self):
        """Test DocumentInfo to_dict and from_dict methods."""
        original = DocumentInfo(
            path="docs/test.md",
            title="Test Document",
            doc_type=DocumentType.USER_GUIDE,
            category=CategoryType.USER,
            last_modified=datetime(2024, 1, 1, 12, 0, 0),
            size=2048,
            quality_score=90.0,
            dependencies=("other.md",),
            validation_status=ValidationStatus.WARNING,
            validation_issues=("Missing section",),
        )

        # Test serialization
        data = original.to_dict()
        assert data["path"] == "docs/test.md"
        assert data["title"] == "Test Document"
        assert data["doc_type"] == "user_guide"
        assert data["category"] == "user"
        assert data["last_modified"] == "2024-01-01T12:00:00"
        assert data["size"] == 2048
        assert data["quality_score"] == 90.0
        assert data["dependencies"] == ["other.md"]
        assert data["validation_status"] == "warning"
        assert data["validation_issues"] == ["Missing section"]

        # Test deserialization
        restored = DocumentInfo.from_dict(data)
        assert restored.path == original.path
        assert restored.title == original.title
        assert restored.doc_type == original.doc_type
        assert restored.category == original.category
        assert restored.last_modified == original.last_modified
        assert restored.size == original.size
        assert restored.quality_score == original.quality_score
        assert restored.dependencies == original.dependencies
        assert restored.validation_status == original.validation_status
        assert restored.validation_issues == original.validation_issues


class TestDocumentationInventory:
    """Test cases for DocumentationInventory class."""

    def test_empty_inventory_creation(self):
        """Test creating an empty inventory."""
        inventory = DocumentationInventory()

        assert len(inventory.technical_docs) == 0
        assert len(inventory.user_docs) == 0
        assert len(inventory.spec_docs) == 0
        assert len(inventory.executive_docs) == 0
        assert len(inventory.contributing_docs) == 0
        assert len(inventory.misc_docs) == 0
        assert inventory.total_files == 0
        assert inventory.total_size == 0
        assert isinstance(inventory.scan_timestamp, datetime)

    def test_add_document_to_inventory(self):
        """Test adding documents to inventory."""
        inventory = DocumentationInventory()

        # Add technical document
        tech_doc = DocumentInfo(
            path="api.md",
            title="API",
            doc_type=DocumentType.API,
            category=CategoryType.TECHNICAL,
            last_modified=datetime.now(),
            size=1000,
        )
        inventory.add_document(tech_doc)

        # Add user document
        user_doc = DocumentInfo(
            path="guide.md",
            title="Guide",
            doc_type=DocumentType.USER_GUIDE,
            category=CategoryType.USER,
            last_modified=datetime.now(),
            size=2000,
        )
        inventory.add_document(user_doc)

        assert len(inventory.technical_docs) == 1
        assert len(inventory.user_docs) == 1
        assert inventory.total_files == 2
        assert inventory.total_size == 3000
        assert inventory.technical_docs[0] == tech_doc
        assert inventory.user_docs[0] == user_doc

    def test_get_all_documents(self):
        """Test getting all documents from inventory."""
        inventory = DocumentationInventory()

        docs = [
            DocumentInfo(
                "tech.md", "Tech", DocumentType.API, CategoryType.TECHNICAL, datetime.now(), 100
            ),
            DocumentInfo(
                "user.md", "User", DocumentType.USER_GUIDE, CategoryType.USER, datetime.now(), 200
            ),
            DocumentInfo(
                "spec.md",
                "Spec",
                DocumentType.REQUIREMENTS,
                CategoryType.SPECS,
                datetime.now(),
                300,
            ),
        ]

        for doc in docs:
            inventory.add_document(doc)

        all_docs = inventory.get_all_documents()
        assert len(all_docs) == 3
        assert all(doc in all_docs for doc in docs)

    def test_get_documents_by_type(self):
        """Test filtering documents by type."""
        inventory = DocumentationInventory()

        api_doc = DocumentInfo(
            "api.md", "API", DocumentType.API, CategoryType.TECHNICAL, datetime.now(), 100
        )
        guide_doc = DocumentInfo(
            "guide.md", "Guide", DocumentType.USER_GUIDE, CategoryType.USER, datetime.now(), 200
        )
        another_api_doc = DocumentInfo(
            "api2.md", "API2", DocumentType.API, CategoryType.TECHNICAL, datetime.now(), 150
        )

        inventory.add_document(api_doc)
        inventory.add_document(guide_doc)
        inventory.add_document(another_api_doc)

        api_docs = inventory.get_documents_by_type(DocumentType.API)
        assert len(api_docs) == 2
        assert api_doc in api_docs
        assert another_api_doc in api_docs
        assert guide_doc not in api_docs

    def test_get_documents_by_category(self):
        """Test filtering documents by category."""
        inventory = DocumentationInventory()

        tech_doc1 = DocumentInfo(
            "api.md", "API", DocumentType.API, CategoryType.TECHNICAL, datetime.now(), 100
        )
        tech_doc2 = DocumentInfo(
            "arch.md",
            "Arch",
            DocumentType.ARCHITECTURE,
            CategoryType.TECHNICAL,
            datetime.now(),
            200,
        )
        user_doc = DocumentInfo(
            "guide.md", "Guide", DocumentType.USER_GUIDE, CategoryType.USER, datetime.now(), 300
        )

        inventory.add_document(tech_doc1)
        inventory.add_document(tech_doc2)
        inventory.add_document(user_doc)

        tech_docs = inventory.get_documents_by_category(CategoryType.TECHNICAL)
        assert len(tech_docs) == 2
        assert tech_doc1 in tech_docs
        assert tech_doc2 in tech_docs
        assert user_doc not in tech_docs

    def test_inventory_serialization(self):
        """Test inventory serialization and deserialization."""
        inventory = DocumentationInventory()

        doc1 = DocumentInfo(
            "test1.md",
            "Test 1",
            DocumentType.API,
            CategoryType.TECHNICAL,
            datetime(2024, 1, 1),
            100,
        )
        doc2 = DocumentInfo(
            "test2.md",
            "Test 2",
            DocumentType.USER_GUIDE,
            CategoryType.USER,
            datetime(2024, 1, 2),
            200,
        )

        inventory.add_document(doc1)
        inventory.add_document(doc2)

        # Test to_dict
        data = inventory.to_dict()
        assert len(data["technical_docs"]) == 1
        assert len(data["user_docs"]) == 1
        assert data["total_files"] == 2
        assert data["total_size"] == 300

        # Test from_dict
        restored = DocumentationInventory.from_dict(data)
        assert len(restored.technical_docs) == 1
        assert len(restored.user_docs) == 1
        assert restored.total_files == 2
        assert restored.total_size == 300
        assert restored.technical_docs[0].title == "Test 1"
        assert restored.user_docs[0].title == "Test 2"

    def test_inventory_file_operations(self):
        """Test saving and loading inventory from file."""
        inventory = DocumentationInventory()

        doc = DocumentInfo(
            "test.md", "Test", DocumentType.README, CategoryType.MISC, datetime.now(), 100
        )
        inventory.add_document(doc)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            # Test save
            inventory.save_to_file(temp_path)

            # Verify file exists and has content
            with open(temp_path, "r") as f:
                data = json.load(f)
            assert data["total_files"] == 1

            # Test load
            loaded = DocumentationInventory.load_from_file(temp_path)
            assert loaded.total_files == 1
            assert len(loaded.misc_docs) == 1
            assert loaded.misc_docs[0].title == "Test"

        finally:
            Path(temp_path).unlink(missing_ok=True)


class TestMigrationPlan:
    """Test cases for MigrationPlan class."""

    def test_empty_migration_plan(self):
        """Test creating an empty migration plan."""
        plan = MigrationPlan()

        assert len(plan.moves) == 0
        assert len(plan.merges) == 0
        assert len(plan.deletions) == 0
        assert len(plan.new_files) == 0
        assert plan.estimated_time_minutes == 0
        assert plan.backup_required is True
        assert isinstance(plan.created_timestamp, datetime)

    def test_add_operations_to_plan(self):
        """Test adding different operations to migration plan."""
        plan = MigrationPlan()

        # Add move
        plan.add_move("old/path.md", "new/path.md", "Reorganization")
        assert len(plan.moves) == 1
        assert plan.moves[0].source_path == "old/path.md"
        assert plan.moves[0].target_path == "new/path.md"
        assert plan.moves[0].reason == "Reorganization"

        # Add merge
        plan.add_merge(["file1.md", "file2.md"], "merged.md", "content_merge", "Duplicate content")
        assert len(plan.merges) == 1
        assert plan.merges[0].source_paths == ["file1.md", "file2.md"]
        assert plan.merges[0].target_path == "merged.md"
        assert plan.merges[0].merge_strategy == "content_merge"

        # Add deletion
        plan.add_deletion("obsolete.md")
        assert len(plan.deletions) == 1
        assert plan.deletions[0] == "obsolete.md"

        # Add new file
        plan.add_new_file(
            "new.md", "template_content", DocumentType.README, "Missing documentation"
        )
        assert len(plan.new_files) == 1
        assert plan.new_files[0].path == "new.md"
        assert plan.new_files[0].doc_type == DocumentType.README

    def test_get_total_operations(self):
        """Test counting total operations in plan."""
        plan = MigrationPlan()

        assert plan.get_total_operations() == 0

        plan.add_move("a.md", "b.md", "test")
        plan.add_merge(["c.md", "d.md"], "e.md", "merge", "test")
        plan.add_deletion("f.md")
        plan.add_new_file("g.md", "template", DocumentType.README, "test")

        assert plan.get_total_operations() == 4

    def test_migration_plan_serialization(self):
        """Test migration plan serialization."""
        plan = MigrationPlan()
        plan.add_move("old.md", "new.md", "Move reason")
        plan.add_merge(["a.md", "b.md"], "merged.md", "strategy", "Merge reason")
        plan.add_deletion("delete.md")
        plan.add_new_file("create.md", "template", DocumentType.API, "Create reason")
        plan.estimated_time_minutes = 30

        # Test to_dict
        data = plan.to_dict()
        assert len(data["moves"]) == 1
        assert len(data["merges"]) == 1
        assert len(data["deletions"]) == 1
        assert len(data["new_files"]) == 1
        assert data["estimated_time_minutes"] == 30

        # Test from_dict
        restored = MigrationPlan.from_dict(data)
        assert len(restored.moves) == 1
        assert len(restored.merges) == 1
        assert len(restored.deletions) == 1
        assert len(restored.new_files) == 1
        assert restored.estimated_time_minutes == 30
        assert restored.moves[0].source_path == "old.md"
        assert restored.merges[0].target_path == "merged.md"
        assert restored.deletions[0] == "delete.md"
        assert restored.new_files[0].path == "create.md"

    def test_migration_plan_file_operations(self):
        """Test saving and loading migration plan from file."""
        plan = MigrationPlan()
        plan.add_move("test.md", "moved.md", "Test move")
        plan.estimated_time_minutes = 15

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            temp_path = f.name

        try:
            # Test save
            plan.save_to_file(temp_path)

            # Test load
            loaded = MigrationPlan.load_from_file(temp_path)
            assert len(loaded.moves) == 1
            assert loaded.moves[0].source_path == "test.md"
            assert loaded.estimated_time_minutes == 15

        finally:
            Path(temp_path).unlink(missing_ok=True)


class TestFileOperationClasses:
    """Test cases for file operation classes."""

    def test_file_move_serialization(self):
        """Test FileMove serialization."""
        move = FileMove("source.md", "target.md", "Test reason")

        data = move.to_dict()
        assert data["source_path"] == "source.md"
        assert data["target_path"] == "target.md"
        assert data["reason"] == "Test reason"

        restored = FileMove.from_dict(data)
        assert restored.source_path == "source.md"
        assert restored.target_path == "target.md"
        assert restored.reason == "Test reason"

    def test_file_merge_serialization(self):
        """Test FileMerge serialization."""
        merge = FileMerge(["a.md", "b.md"], "merged.md", "content_merge", "Duplicate files")

        data = merge.to_dict()
        assert data["source_paths"] == ["a.md", "b.md"]
        assert data["target_path"] == "merged.md"
        assert data["merge_strategy"] == "content_merge"
        assert data["reason"] == "Duplicate files"

        restored = FileMerge.from_dict(data)
        assert restored.source_paths == ["a.md", "b.md"]
        assert restored.target_path == "merged.md"
        assert restored.merge_strategy == "content_merge"
        assert restored.reason == "Duplicate files"

    def test_new_file_serialization(self):
        """Test NewFile serialization."""
        new_file = NewFile("new.md", "template_content", DocumentType.USER_GUIDE, "Missing guide")

        data = new_file.to_dict()
        assert data["path"] == "new.md"
        assert data["content_template"] == "template_content"
        assert data["doc_type"] == "user_guide"
        assert data["reason"] == "Missing guide"

        restored = NewFile.from_dict(data)
        assert restored.path == "new.md"
        assert restored.content_template == "template_content"
        assert restored.doc_type == DocumentType.USER_GUIDE
        assert restored.reason == "Missing guide"


class TestEnums:
    """Test cases for enum classes."""

    def test_document_type_enum(self):
        """Test DocumentType enum values."""
        assert DocumentType.API.value == "api"
        assert DocumentType.USER_GUIDE.value == "user_guide"
        assert DocumentType.REQUIREMENTS.value == "requirements"
        assert DocumentType.MISC.value == "misc"

    def test_category_type_enum(self):
        """Test CategoryType enum values."""
        assert CategoryType.TECHNICAL.value == "technical"
        assert CategoryType.USER.value == "user"
        assert CategoryType.SPECS.value == "specs"
        assert CategoryType.EXECUTIVE.value == "executive"
        assert CategoryType.CONTRIBUTING.value == "contributing"
        assert CategoryType.MISC.value == "misc"

    def test_validation_status_enum(self):
        """Test ValidationStatus enum values."""
        assert ValidationStatus.VALID.value == "valid"
        assert ValidationStatus.WARNING.value == "warning"
        assert ValidationStatus.ERROR.value == "error"
        assert ValidationStatus.NOT_VALIDATED.value == "not_validated"

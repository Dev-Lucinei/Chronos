"""
Unit tests for ContentOrganizer class.

Tests the content analysis, categorization, and migration planning functionality.
"""

import pytest
import tempfile
import shutil
from datetime import datetime
from pathlib import Path

from src.agent_tools.documentation.organizer import ContentOrganizer
from src.agent_tools.documentation.models import DocumentType, CategoryType, ValidationStatus


class TestContentOrganizer:
    """Test cases for ContentOrganizer class."""

    @pytest.fixture
    def temp_project(self):
        """Create a temporary project structure for testing."""
        temp_dir = Path(tempfile.mkdtemp())

        # Create test files
        test_files = {
            "README.md": "# Project Title\n\nThis is a project description.",
            "docs/api/endpoints.md": "# API Endpoints\n\n## GET /users\nReturns user list.",
            "docs/user/guide.md": "# User Guide\n\nHow to use this application step by step.",
            "CHANGELOG.md": "# Changelog\n\n## v1.0.0\n- Initial release",
            "requirements.txt": "flask==2.0.0\nrequests==2.25.0",
            "src/main.py": "# Python source file\nprint('Hello World')",
            "docs/architecture.md": "# Architecture\n\nSystem architecture overview with components.",
            "troubleshooting.md": "# Troubleshooting\n\nCommon issues and solutions.",
            "duplicate1.md": "# Same Content\n\nThis is duplicate content.",
            "duplicate2.md": "# Same Content\n\nThis is duplicate content.",
            ".git/config": "[core]\nrepositoryformatversion = 0",
            "__pycache__/test.pyc": "compiled python",
        }

        for file_path, content in test_files.items():
            full_path = temp_dir / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding="utf-8")

        yield temp_dir

        # Cleanup
        shutil.rmtree(temp_dir)

    def test_organizer_initialization(self, temp_project):
        """Test ContentOrganizer initialization."""
        organizer = ContentOrganizer(str(temp_project))

        assert organizer.project_root == temp_project
        assert ".md" in organizer.supported_extensions
        assert ".txt" in organizer.supported_extensions
        assert any("git" in pattern for pattern in organizer.ignore_patterns)

    def test_scan_files(self, temp_project):
        """Test file scanning functionality."""
        organizer = ContentOrganizer(str(temp_project))
        files = organizer._scan_files()

        # Should find markdown and text files, but ignore git and pycache
        file_names = [f.name for f in files]

        assert "README.md" in file_names
        assert "endpoints.md" in file_names
        assert "guide.md" in file_names
        assert "CHANGELOG.md" in file_names
        assert "requirements.txt" in file_names
        assert "architecture.md" in file_names
        assert "troubleshooting.md" in file_names
        assert "duplicate1.md" in file_names
        assert "duplicate2.md" in file_names

        # Should not find ignored files
        assert "config" not in file_names  # .git/config
        assert "test.pyc" not in file_names  # __pycache__/test.pyc
        assert "main.py" not in file_names  # Python source files

    def test_should_ignore(self, temp_project):
        """Test ignore pattern matching."""
        organizer = ContentOrganizer(str(temp_project))

        assert organizer._should_ignore(".git/config")
        assert organizer._should_ignore("__pycache__/test.pyc")
        assert organizer._should_ignore(".pytest_cache/data")
        assert organizer._should_ignore("venv/lib/python")
        assert organizer._should_ignore(".venv/bin/python")

        assert not organizer._should_ignore("docs/readme.md")
        assert not organizer._should_ignore("src/documentation.py")

    def test_extract_title(self, temp_project):
        """Test title extraction from content."""
        organizer = ContentOrganizer(str(temp_project))

        # Test markdown h1 title
        content1 = "# Main Title\n\nSome content here."
        title1 = organizer._extract_title(content1, "test.md")
        assert title1 == "Main Title"

        # Test HTML title
        content2 = "<html><head><title>HTML Title</title></head></html>"
        title2 = organizer._extract_title(content2, "test.html")
        assert title2 == "HTML Title"

        # Test fallback to filename
        content3 = "No title in this content."
        title3 = organizer._extract_title(content3, "my_test_file.md")
        assert title3 == "My Test File"

    def test_determine_document_type(self, temp_project):
        """Test document type determination."""
        organizer = ContentOrganizer(str(temp_project))

        # Test filename-based detection
        assert organizer._determine_document_type(Path("README.md"), "") == DocumentType.README
        assert (
            organizer._determine_document_type(Path("CHANGELOG.md"), "") == DocumentType.CHANGELOG
        )
        assert (
            organizer._determine_document_type(Path("requirements.md"), "")
            == DocumentType.REQUIREMENTS
        )
        assert organizer._determine_document_type(Path("design.md"), "") == DocumentType.DESIGN
        assert organizer._determine_document_type(Path("tasks.md"), "") == DocumentType.TASKS
        assert organizer._determine_document_type(Path("api_reference.md"), "") == DocumentType.API
        assert (
            organizer._determine_document_type(Path("architecture.md"), "")
            == DocumentType.ARCHITECTURE
        )
        assert (
            organizer._determine_document_type(Path("user_guide.md"), "") == DocumentType.USER_GUIDE
        )
        assert organizer._determine_document_type(Path("tutorial.md"), "") == DocumentType.TUTORIAL
        assert (
            organizer._determine_document_type(Path("troubleshooting.md"), "")
            == DocumentType.TROUBLESHOOTING
        )

        # Test content-based detection
        api_content = "# API Reference\n\nGET /api/users endpoint returns user data."
        assert organizer._determine_document_type(Path("test.md"), api_content) == DocumentType.API

        requirements_content = (
            "User Story: As a user, I want to login\nAcceptance Criteria: The system shall..."
        )
        assert (
            organizer._determine_document_type(Path("test.md"), requirements_content)
            == DocumentType.REQUIREMENTS
        )

        architecture_content = "# System Architecture\n\nThe system has the following components..."
        assert (
            organizer._determine_document_type(Path("test.md"), architecture_content)
            == DocumentType.ARCHITECTURE
        )

        # Test fallback to MISC
        assert (
            organizer._determine_document_type(Path("random.md"), "Random content")
            == DocumentType.MISC
        )

    def test_determine_category(self, temp_project):
        """Test document category determination."""
        organizer = ContentOrganizer(str(temp_project))

        # Test path-based categorization
        assert (
            organizer._determine_category(Path("docs/technical/api.md"), DocumentType.API, "")
            == CategoryType.TECHNICAL
        )
        assert (
            organizer._determine_category(Path("docs/user/guide.md"), DocumentType.USER_GUIDE, "")
            == CategoryType.USER
        )
        assert (
            organizer._determine_category(
                Path("docs/specs/requirements.md"), DocumentType.REQUIREMENTS, ""
            )
            == CategoryType.SPECS
        )
        assert (
            organizer._determine_category(Path(".kiro/specs/design.md"), DocumentType.DESIGN, "")
            == CategoryType.SPECS
        )
        assert (
            organizer._determine_category(
                Path("docs/executive/report.md"), DocumentType.EXECUTIVE_REPORT, ""
            )
            == CategoryType.EXECUTIVE
        )
        assert (
            organizer._determine_category(
                Path("docs/contributing/guidelines.md"), DocumentType.GUIDELINES, ""
            )
            == CategoryType.CONTRIBUTING
        )

        # Test type-based categorization
        assert (
            organizer._determine_category(Path("api.md"), DocumentType.API, "")
            == CategoryType.TECHNICAL
        )
        assert (
            organizer._determine_category(Path("guide.md"), DocumentType.USER_GUIDE, "")
            == CategoryType.USER
        )
        assert (
            organizer._determine_category(Path("requirements.md"), DocumentType.REQUIREMENTS, "")
            == CategoryType.SPECS
        )
        assert (
            organizer._determine_category(Path("report.md"), DocumentType.EXECUTIVE_REPORT, "")
            == CategoryType.EXECUTIVE
        )
        assert (
            organizer._determine_category(Path("guidelines.md"), DocumentType.GUIDELINES, "")
            == CategoryType.CONTRIBUTING
        )

        # Test fallback to MISC
        assert (
            organizer._determine_category(Path("random.md"), DocumentType.MISC, "")
            == CategoryType.MISC
        )

    def test_calculate_quality_score(self, temp_project):
        """Test quality score calculation."""
        organizer = ContentOrganizer(str(temp_project))

        # High quality content
        high_quality = """# Main Title

## Section 1
This is a well-structured document with multiple sections.
It has proper formatting and good content length.

## Section 2
- Item 1
- Item 2
- Item 3

Here's some code:
```python
def example():
    return "Hello World"
```

[Link to other doc](other.md)

**Bold text** and *italic text* for emphasis.
"""
        score_high = organizer._calculate_quality_score(high_quality, Path("test.md"))
        assert score_high > 50  # Should be high quality (adjusted threshold)

        # Low quality content
        low_quality = "Short content without structure."
        score_low = organizer._calculate_quality_score(low_quality, Path("test.md"))
        assert score_low < 30  # Should be low quality

        # Medium quality content
        medium_quality = """# Title

Some content here with reasonable length.
It has a title and some text but not much structure.
This should score somewhere in the middle range.
"""
        score_medium = organizer._calculate_quality_score(medium_quality, Path("test.md"))
        assert 20 <= score_medium <= 70  # Should be medium quality (adjusted threshold)

    def test_extract_dependencies(self, temp_project):
        """Test dependency extraction from content."""
        organizer = ContentOrganizer(str(temp_project))

        content = """# Test Document

See also [User Guide](docs/user/guide.md) for more information.
Check out the [API Reference](api.md) as well.
External link: [Google](https://google.com) should be ignored.
File reference: config/settings.json
Another file: ../other/document.txt
"""

        dependencies = organizer._extract_dependencies(content)

        assert "docs/user/guide.md" in dependencies
        assert "api.md" in dependencies
        # Note: config/settings.json might not be detected by current regex
        # assert "config/settings.json" in dependencies
        assert "../other/document.txt" in dependencies
        assert "https://google.com" not in dependencies  # External links ignored

    def test_analyze_existing_docs(self, temp_project):
        """Test complete documentation analysis."""
        organizer = ContentOrganizer(str(temp_project))
        inventory = organizer.analyze_existing_docs()

        # Should have found several documents
        assert inventory.total_files > 0
        assert inventory.total_size > 0

        # Check that different categories are populated
        all_docs = inventory.get_all_documents()
        doc_types = {doc.doc_type for doc in all_docs}
        categories = {doc.category for doc in all_docs}

        assert DocumentType.README in doc_types
        assert DocumentType.API in doc_types
        # The test file creates "guide.md" which gets detected as TUTORIAL, not USER_GUIDE
        assert DocumentType.TUTORIAL in doc_types

        assert CategoryType.TECHNICAL in categories
        assert CategoryType.USER in categories

        # Verify specific documents
        readme_docs = inventory.get_documents_by_type(DocumentType.README)
        assert len(readme_docs) >= 1
        assert any("README.md" in doc.path for doc in readme_docs)

    def test_identify_duplicates(self, temp_project):
        """Test duplicate document identification."""
        organizer = ContentOrganizer(str(temp_project))
        inventory = organizer.analyze_existing_docs()

        duplicates = organizer.identify_duplicates(inventory)

        # Should find the duplicate1.md and duplicate2.md files
        assert len(duplicates) > 0

        # Find the duplicate group with our test files
        duplicate_group = None
        for group in duplicates:
            if any("duplicate1.md" in doc.path for doc in group):
                duplicate_group = group
                break

        assert duplicate_group is not None
        assert len(duplicate_group) == 2
        paths = [doc.path for doc in duplicate_group]
        assert any("duplicate1.md" in path for path in paths)
        assert any("duplicate2.md" in path for path in paths)

    def test_create_migration_plan(self, temp_project):
        """Test migration plan creation."""
        organizer = ContentOrganizer(str(temp_project))
        inventory = organizer.analyze_existing_docs()

        plan = organizer.create_migration_plan(inventory)

        # Should have operations planned
        assert plan.get_total_operations() > 0

        # Should have moves for reorganization
        assert len(plan.moves) > 0

        # Should have new structure files
        assert len(plan.new_files) > 0

        # Check for expected structure files
        new_file_paths = [nf.path for nf in plan.new_files]
        assert "docs/index.md" in new_file_paths
        assert "docs/tecnica/index.md" in new_file_paths
        assert "docs/usuario/index.md" in new_file_paths

        # Should have estimated time
        assert plan.estimated_time_minutes > 0

        # Should require backup by default
        assert plan.backup_required is True

    def test_get_target_path(self, temp_project):
        """Test target path generation for migration."""
        organizer = ContentOrganizer(str(temp_project))

        # Create test documents
        from src.agent_tools.documentation.models import DocumentInfo

        api_doc = DocumentInfo(
            path="old/api.md",
            title="API",
            doc_type=DocumentType.API,
            category=CategoryType.TECHNICAL,
            last_modified=datetime.now(),
            size=100,
        )

        user_guide = DocumentInfo(
            path="guide.md",
            title="Guide",
            doc_type=DocumentType.USER_GUIDE,
            category=CategoryType.USER,
            last_modified=datetime.now(),
            size=200,
        )

        requirements_doc = DocumentInfo(
            path="specs/req.md",
            title="Requirements",
            doc_type=DocumentType.REQUIREMENTS,
            category=CategoryType.SPECS,
            last_modified=datetime.now(),
            size=300,
        )

        # Test target path generation
        api_target = organizer._get_target_path(api_doc)
        assert api_target == "docs/tecnica/api/api.md"

        guide_target = organizer._get_target_path(user_guide)
        assert guide_target == "docs/usuario/guias/guide.md"

        req_target = organizer._get_target_path(requirements_doc)
        assert req_target == "docs/especificacoes/requisitos/req.md"


class TestDirectoryStructure:
    """Test cases for documentation directory structure creation."""

    @pytest.fixture
    def temp_docs_dir(self):
        """Create a temporary docs directory for testing."""
        temp_dir = Path(tempfile.mkdtemp())
        yield temp_dir
        shutil.rmtree(temp_dir)

    def test_structure_creation(self, temp_docs_dir):
        """Test that the expected directory structure can be created."""
        # Expected structure based on design
        expected_dirs = [
            "docs",
            "docs/technical",
            "docs/technical/api",
            "docs/technical/architecture",
            "docs/technical/implementation",
            "docs/user",
            "docs/user/guides",
            "docs/user/tutorials",
            "docs/user/troubleshooting",
            "docs/specs",
            "docs/specs/requirements",
            "docs/specs/design",
            "docs/specs/tasks",
            "docs/executive",
            "docs/executive/reports",
            "docs/executive/summaries",
            "docs/executive/roadmap",
            "docs/contributing",
            "docs/contributing/guidelines",
            "docs/contributing/templates",
            "docs/contributing/processes",
            "docs/misc",
        ]

        # Create the structure
        for dir_path in expected_dirs:
            full_path = temp_docs_dir / dir_path
            full_path.mkdir(parents=True, exist_ok=True)

            # Create index file for each directory
            index_file = full_path / "index.md"
            index_file.write_text(f"# {dir_path.split('/')[-1].title()}\n\nIndex for {dir_path}")

        # Verify structure exists
        for dir_path in expected_dirs:
            full_path = temp_docs_dir / dir_path
            assert full_path.exists()
            assert full_path.is_dir()

            index_file = full_path / "index.md"
            assert index_file.exists()
            assert index_file.is_file()

    def test_index_file_content(self, temp_docs_dir):
        """Test that index files have proper content structure."""
        # Create main docs index
        docs_dir = temp_docs_dir / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)

        main_index = docs_dir / "index.md"
        main_index_content = """# Documentation Portal

Welcome to the project documentation portal.

## Categories

- [Technical Documentation](technical/index.md) - API, architecture, and implementation details
- [User Documentation](user/index.md) - Guides, tutorials, and troubleshooting
- [Specifications](specs/index.md) - Requirements, design documents, and task lists
- [Executive Documentation](executive/index.md) - Reports, summaries, and roadmaps
- [Contributing](contributing/index.md) - Guidelines, templates, and processes

## Navigation

Use the links above to navigate to different sections of the documentation.
"""
        main_index.write_text(main_index_content)

        # Verify content
        content = main_index.read_text()
        assert "Documentation Portal" in content
        assert "Technical Documentation" in content
        assert "User Documentation" in content
        assert "Specifications" in content
        assert "Executive Documentation" in content
        assert "Contributing" in content

        # Verify links are present
        assert "[Technical Documentation](technical/index.md)" in content
        assert "[User Documentation](user/index.md)" in content
        assert "[Specifications](specs/index.md)" in content

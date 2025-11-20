"""
Tests for the TemplateApplicator class.
"""

import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch

from src.agent_tools.documentation.template_applicator import TemplateApplicator
from src.agent_tools.documentation.template_engine import TemplateEngine, Template
from src.agent_tools.documentation.models import DocumentType


class TestTemplateApplicator:
    """Test cases for TemplateApplicator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.project_root = Path(self.temp_dir)
        self.applicator = TemplateApplicator(project_root=str(self.project_root))
    
    def test_init_with_default_template_engine(self):
        """Test initialization with default template engine."""
        applicator = TemplateApplicator()
        assert isinstance(applicator.template_engine, TemplateEngine)
        assert applicator.project_root == Path(".")
    
    def test_init_with_custom_template_engine(self):
        """Test initialization with custom template engine."""
        custom_engine = Mock(spec=TemplateEngine)
        applicator = TemplateApplicator(template_engine=custom_engine)
        assert applicator.template_engine == custom_engine
    
    def test_determine_document_type_by_filename(self):
        """Test document type determination by filename."""
        test_cases = [
            ("README.md", DocumentType.README),
            ("index.md", DocumentType.README),
            ("api-docs.md", DocumentType.API),
            ("architecture.md", DocumentType.ARCHITECTURE),
            ("user-guide.md", DocumentType.USER_GUIDE),
            ("tutorial.md", DocumentType.TUTORIAL),
            ("troubleshooting.md", DocumentType.TROUBLESHOOTING),
            ("requirements.md", DocumentType.REQUIREMENTS),
            ("design.md", DocumentType.DESIGN),
            ("tasks.md", DocumentType.TASKS),
            ("executive-report.md", DocumentType.EXECUTIVE_REPORT),
            ("summary.md", DocumentType.SUMMARY),
            ("roadmap.md", DocumentType.ROADMAP),
            ("contributing.md", DocumentType.GUIDELINES),
            ("changelog.md", DocumentType.CHANGELOG)
        ]
        
        for filename, expected_type in test_cases:
            file_path = Path(filename)
            result = self.applicator._determine_document_type(file_path)
            assert result == expected_type, f"Failed for {filename}"
    
    def test_determine_document_type_by_directory(self):
        """Test document type determination by parent directory."""
        api_file = Path("api/endpoints.md")
        result = self.applicator._determine_document_type(api_file)
        assert result == DocumentType.API
        
        user_file = Path("user/manual.md")
        result = self.applicator._determine_document_type(user_file)
        assert result == DocumentType.USER_GUIDE
    
    def test_extract_document_metadata(self):
        """Test metadata extraction from document content."""
        content = """# Test Document
        
        This is a test document for metadata extraction.
        
        ## Section 1
        
        Some content here.
        """
        
        file_path = Path("test.md")
        metadata = self.applicator._extract_document_metadata(content, file_path)
        
        assert metadata['title'] == "Test Document"
        assert "test document" in metadata['description'].lower()
        assert metadata['version'] == "1.0"
        assert metadata['file_name'] == "test.md"
    
    def test_extract_content_sections(self):
        """Test content section extraction."""
        content = """# Main Title
        
        ## Overview
        
        This is the overview section.
        
        ## Installation
        
        Installation instructions here.
        
        ### Subsection
        
        Subsection content.
        """
        
        sections = self.applicator._extract_content_sections(content)
        
        assert 'overview' in sections
        assert 'installation' in sections
        assert "overview section" in sections['overview']
        assert "Installation instructions" in sections['installation']
    
    def test_normalize_section_name(self):
        """Test section name normalization."""
        test_cases = [
            ("Overview", "overview"),
            ("Getting Started", "getting_started"),
            ("API Reference", "api_reference"),
            ("FAQ & Troubleshooting", "faq_troubleshooting")
        ]
        
        for input_name, expected in test_cases:
            result = self.applicator._normalize_section_name(input_name)
            assert result == expected
    
    def test_apply_template_to_file_success(self):
        """Test successful template application to file."""
        # Create test file
        test_file = self.project_root / "test.md"
        original_content = "# Old Title\n\nOld content here."
        test_file.write_text(original_content, encoding='utf-8')
        
        # Mock template
        mock_template = Mock(spec=Template)
        mock_template.name = "test_template"
        mock_template.render.return_value = "# New Title\n\nNew content here."
        
        with patch.object(self.applicator, '_get_template_for_type', return_value=mock_template):
            result = self.applicator.apply_template_to_file(
                str(test_file),
                DocumentType.README,
                preserve_content=False,
                backup=False
            )
        
        assert result['success'] is True
        assert result['changes_made'] is True
        assert result['template_applied'] == "test_template"
        
        # Check file content was updated
        new_content = test_file.read_text(encoding='utf-8')
        assert "New Title" in new_content
    
    def test_apply_template_to_file_not_found(self):
        """Test template application to non-existent file."""
        result = self.applicator.apply_template_to_file(
            "nonexistent.md",
            DocumentType.README
        )
        
        assert result['success'] is False
        assert "File not found" in result['error']
    
    def test_apply_template_to_file_with_backup(self):
        """Test template application with backup creation."""
        # Create test file
        test_file = self.project_root / "test.md"
        original_content = "# Original Title\n\nOriginal content."
        test_file.write_text(original_content, encoding='utf-8')
        
        # Mock template
        mock_template = Mock(spec=Template)
        mock_template.name = "test_template"
        mock_template.render.return_value = "# New Title\n\nNew content."
        
        with patch.object(self.applicator, '_get_template_for_type', return_value=mock_template):
            result = self.applicator.apply_template_to_file(
                str(test_file),
                DocumentType.README,
                preserve_content=False,
                backup=True
            )
        
        assert result['success'] is True
        assert result['backup_path'] is not None
        
        # Check backup file exists and contains original content
        backup_path = Path(result['backup_path'])
        assert backup_path.exists()
        backup_content = backup_path.read_text(encoding='utf-8')
        assert backup_content == original_content
    
    def test_apply_templates_to_directory(self):
        """Test applying templates to all files in a directory."""
        # Create test files
        (self.project_root / "README.md").write_text("# Old README", encoding='utf-8')
        (self.project_root / "api.md").write_text("# Old API", encoding='utf-8')
        (self.project_root / "other.txt").write_text("Not markdown", encoding='utf-8')
        
        # Mock template
        mock_template = Mock(spec=Template)
        mock_template.name = "test_template"
        mock_template.render.return_value = "# New Content"
        
        with patch.object(self.applicator, '_get_template_for_type', return_value=mock_template):
            result = self.applicator.apply_templates_to_directory(
                str(self.project_root),
                backup=False
            )
        
        assert result['success'] is True
        assert result['total_files'] == 2  # Only .md files
        assert result['successful_applications'] == 2
        assert len(result['results']) == 2
    
    def test_validate_template_application_success(self):
        """Test successful template application validation."""
        # Create test file
        test_file = self.project_root / "test.md"
        test_file.write_text("# Test", encoding='utf-8')
        
        # Mock template exists
        with patch.object(self.applicator, '_get_template_for_type', return_value=Mock()):
            result = self.applicator.validate_template_application(
                str(test_file),
                DocumentType.README
            )
        
        assert result['valid'] is True
        assert len(result['errors']) == 0
    
    def test_validate_template_application_file_not_found(self):
        """Test validation with non-existent file."""
        result = self.applicator.validate_template_application(
            "nonexistent.md",
            DocumentType.README
        )
        
        assert result['valid'] is False
        assert any("File not found" in error for error in result['errors'])
    
    def test_validate_template_application_no_template(self):
        """Test validation when no template is available."""
        # Create test file
        test_file = self.project_root / "test.md"
        test_file.write_text("# Test", encoding='utf-8')
        
        # Mock no template available
        with patch.object(self.applicator, '_get_template_for_type', return_value=None):
            result = self.applicator.validate_template_application(
                str(test_file),
                DocumentType.README
            )
        
        assert result['valid'] is False
        assert any("No template available" in error for error in result['errors'])
    
    def test_get_applicable_templates(self):
        """Test getting list of applicable templates for a file."""
        file_path = "README.md"
        
        # Mock template engine to return templates for some types
        mock_templates = {
            DocumentType.README: Mock(name="readme_template"),
            DocumentType.USER_GUIDE: Mock(name="guide_template")
        }
        
        def mock_get_template(doc_type):
            return mock_templates.get(doc_type)
        
        with patch.object(self.applicator, '_get_template_for_type', side_effect=mock_get_template):
            result = self.applicator.get_applicable_templates(file_path)
        
        # Should return templates sorted by confidence
        assert len(result) > 0
        assert result[0][0] == DocumentType.README  # Highest confidence for README.md
    
    def test_calculate_template_confidence(self):
        """Test template confidence calculation."""
        # README file should have high confidence for README template
        readme_path = Path("README.md")
        confidence = self.applicator._calculate_template_confidence(readme_path, DocumentType.README)
        assert confidence > 0.5
        
        # API file should have high confidence for API template
        api_path = Path("api/endpoints.md")
        confidence = self.applicator._calculate_template_confidence(api_path, DocumentType.API)
        assert confidence > 0.5
        
        # Unrelated file should have low confidence
        random_path = Path("random.md")
        confidence = self.applicator._calculate_template_confidence(random_path, DocumentType.API)
        assert confidence < 0.5
    
    def test_create_project_template_config(self):
        """Test creating project template configuration."""
        config_path = self.applicator.create_project_template_config()
        
        assert Path(config_path).exists()
        
        # Verify config content
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        assert 'custom_templates' in config
        assert 'application_rules' in config
        assert len(config['custom_templates']) > 0
        assert len(config['application_rules']) > 0
    
    def test_load_project_customizations(self):
        """Test loading project-specific customizations."""
        # Create config file
        config_dir = self.project_root / ".kiro" / "documentation"
        config_dir.mkdir(parents=True, exist_ok=True)
        
        config = {
            "custom_templates": [
                {
                    "name": "custom_readme",
                    "doc_type": "readme",
                    "content": "# {{title}}\n\nCustom template",
                    "placeholders": {"title": "Custom Project"}
                }
            ],
            "application_rules": {
                ".*custom.*\\.md$": "readme"
            }
        }
        
        config_path = config_dir / "templates.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f)
        
        # Create new applicator to load config
        new_applicator = TemplateApplicator(project_root=str(self.project_root))
        
        assert DocumentType.README in new_applicator.custom_templates
        assert ".*custom.*\\.md$" in new_applicator.application_rules
    
    def test_preserve_content_during_template_application(self):
        """Test that existing content is preserved when applying templates."""
        # Create test file with existing content
        test_file = self.project_root / "test.md"
        original_content = """# Existing Title

        ## Overview
        
        This is existing overview content that should be preserved.
        
        ## Installation
        
        Existing installation instructions.
        """
        test_file.write_text(original_content, encoding='utf-8')
        
        # Create mock template that expects overview and installation sections
        mock_template = Mock(spec=Template)
        mock_template.name = "test_template"
        mock_template.placeholders = {
            'title': 'Default Title',
            'overview': 'Default overview',
            'installation': 'Default installation'
        }
        
        def mock_render(**kwargs):
            return f"# {kwargs['title']}\n\n## Overview\n\n{kwargs['overview']}\n\n## Installation\n\n{kwargs['installation']}"
        
        mock_template.render = mock_render
        
        with patch.object(self.applicator, '_get_template_for_type', return_value=mock_template):
            result = self.applicator.apply_template_to_file(
                str(test_file),
                DocumentType.README,
                preserve_content=True,
                backup=False
            )
        
        if not result['success']:
            print(f"Error: {result.get('error', 'Unknown error')}")
        assert result['success'] is True
        
        # Check that existing content was preserved
        new_content = test_file.read_text(encoding='utf-8')
        assert "existing overview content" in new_content.lower()
        assert "existing installation instructions" in new_content.lower()


if __name__ == "__main__":
    pytest.main([__file__])
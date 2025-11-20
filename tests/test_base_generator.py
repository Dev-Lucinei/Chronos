"""
Tests for BaseCodeGenerator.

This module tests the base code generator functionality including
style guide application, context validation, and helper methods.
"""

from src.agent_tools.codegen.generators.base import BaseCodeGenerator
from src.agent_tools.codegen.models import (
    GenerationContext,
    GeneratedCode,
    Language,
    SpecificationData,
    TargetConfig,
    DesignData
)


class ConcreteCodeGenerator(BaseCodeGenerator):
    """Concrete implementation of BaseCodeGenerator for testing."""

    def __init__(self, language: Language = Language.PYTHON, style_guide=None):
        super().__init__(language, style_guide)

    def generate(self, context: GenerationContext) -> GeneratedCode:
        """Simple test implementation."""
        return self.create_generated_code(
            content="# Test code\nprint('Hello, World!')\n",
            file_path="test_file",
            metadata={"test": True}
        )

    def get_file_extension(self) -> str:
        """Return .py extension for testing."""
        return ".py"


class TestBaseCodeGenerator:
    """Test suite for BaseCodeGenerator."""

    def test_initialization(self):
        """Test generator initialization."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        assert generator.language == Language.PYTHON
        assert generator.style_guide == {}
        assert generator.get_generation_count() == 0

    def test_initialization_with_style_guide(self):
        """Test generator initialization with style guide."""
        style_guide = {"max_line_length": 88, "use_black": True}
        generator = ConcreteCodeGenerator(Language.PYTHON, style_guide)
        assert generator.style_guide == style_guide
        assert generator.get_style_preference("max_line_length") == 88
        assert generator.get_style_preference("use_black") is True

    def test_get_file_extension(self):
        """Test file extension retrieval."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        assert generator.get_file_extension() == ".py"

    def test_apply_style_guide_removes_trailing_whitespace(self):
        """Test that style guide removes trailing whitespace."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        code = "line1   \nline2  \nline3\n"
        formatted = generator.apply_style_guide(code)
        assert formatted == "line1\nline2\nline3\n"

    def test_apply_style_guide_ensures_final_newline(self):
        """Test that style guide ensures file ends with newline."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        code = "line1\nline2"
        formatted = generator.apply_style_guide(code)
        assert formatted.endswith("\n")
        assert not formatted.endswith("\n\n")

    def test_apply_style_guide_limits_blank_lines(self):
        """Test that style guide limits consecutive blank lines."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        code = "line1\n\n\n\n\nline2\n"
        formatted = generator.apply_style_guide(code)
        # Should reduce 5 newlines to max 3
        assert "\n\n\n\n" not in formatted

    def test_validate_context_valid(self):
        """Test context validation with valid context."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        spec_data = SpecificationData(
            requirements=[],
            design=DesignData(overview="Test", architecture="Test"),
            tasks=[]
        )
        target_config = TargetConfig(language=Language.PYTHON)
        context = GenerationContext(
            spec_data=spec_data,
            target_config=target_config
        )

        assert generator.validate_context(context) is True

    def test_validate_context_invalid_language(self):
        """Test context validation with mismatched language."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        spec_data = SpecificationData(
            requirements=[],
            design=DesignData(overview="Test", architecture="Test"),
            tasks=[]
        )
        target_config = TargetConfig(language=Language.JAVASCRIPT)
        context = GenerationContext(
            spec_data=spec_data,
            target_config=target_config
        )

        assert generator.validate_context(context) is False

    def test_validate_context_none(self):
        """Test context validation with None context."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        assert generator.validate_context(None) is False

    def test_get_style_preference(self):
        """Test getting style preferences."""
        style_guide = {"max_line_length": 88, "use_black": True}
        generator = ConcreteCodeGenerator(Language.PYTHON, style_guide)

        assert generator.get_style_preference("max_line_length") == 88
        assert generator.get_style_preference("use_black") is True
        assert generator.get_style_preference("nonexistent") is None
        assert generator.get_style_preference("nonexistent", "default") == "default"

    def test_generation_count(self):
        """Test generation count tracking."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        assert generator.get_generation_count() == 0

        generator.increment_generation_count()
        assert generator.get_generation_count() == 1

        generator.increment_generation_count()
        assert generator.get_generation_count() == 2

    def test_create_generated_code(self):
        """Test creating GeneratedCode objects."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        code = generator.create_generated_code(
            content="print('test')",
            file_path="test_file",
            metadata={"custom": "value"}
        )

        assert isinstance(code, GeneratedCode)
        assert code.language == "python"
        assert code.file_path == "test_file.py"
        assert code.metadata["custom"] == "value"
        assert code.metadata["generator"] == "ConcreteCodeGenerator"
        assert code.metadata["style_guide_applied"] is True

    def test_create_generated_code_adds_extension(self):
        """Test that create_generated_code adds file extension."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        code = generator.create_generated_code(
            content="print('test')",
            file_path="test_file"
        )

        assert code.file_path.endswith(".py")

    def test_extract_component_name(self):
        """Test extracting component names from descriptions."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        assert generator.extract_component_name("Create user authentication") == "user_authentication"
        assert generator.extract_component_name("Implement data validator") == "data_validator"
        assert generator.extract_component_name("Add error handler") == "error_handler"
        assert generator.extract_component_name("user service") == "user_service"

    def test_format_docstring_basic(self):
        """Test basic docstring formatting."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        docstring = generator.format_docstring("This is a test function.")
        assert "This is a test function." in docstring

    def test_format_docstring_with_args(self):
        """Test docstring formatting with arguments."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        docstring = generator.format_docstring(
            "This is a test function.",
            args={"param1": "First parameter", "param2": "Second parameter"}
        )

        assert "Args:" in docstring
        assert "param1: First parameter" in docstring
        assert "param2: Second parameter" in docstring

    def test_format_docstring_with_returns(self):
        """Test docstring formatting with return value."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        docstring = generator.format_docstring(
            "This is a test function.",
            returns="The result value"
        )

        assert "Returns:" in docstring
        assert "The result value" in docstring

    def test_format_docstring_with_raises(self):
        """Test docstring formatting with exceptions."""
        generator = ConcreteCodeGenerator(Language.PYTHON)

        docstring = generator.format_docstring(
            "This is a test function.",
            raises={"ValueError": "If value is invalid", "TypeError": "If type is wrong"}
        )

        assert "Raises:" in docstring
        assert "ValueError: If value is invalid" in docstring
        assert "TypeError: If type is wrong" in docstring

    def test_repr(self):
        """Test string representation."""
        generator = ConcreteCodeGenerator(Language.PYTHON)
        repr_str = repr(generator)

        assert "ConcreteCodeGenerator" in repr_str
        assert "python" in repr_str

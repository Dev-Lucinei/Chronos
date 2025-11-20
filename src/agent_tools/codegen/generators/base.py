"""
Base Code Generator for Code Generation System.

This module provides the abstract base class for all code generators.
Each language-specific generator inherits from BaseCodeGenerator and
implements the required methods for generating code in that language.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import re
from ..models import (
    GenerationContext,
    GeneratedCode,
    Language
)


class BaseCodeGenerator(ABC):
    """
    Abstract base class for all code generators.

    This class defines the interface that all language-specific generators
    must implement. It provides common functionality for code generation,
    style guide application, and file extension handling.

    Attributes:
        language: The target programming language for this generator
        style_guide: Style guide configuration for code formatting
    """

    def __init__(self, language: Language, style_guide: Optional[Dict[str, Any]] = None):
        """
        Initialize the base code generator.

        Args:
            language: Target programming language
            style_guide: Optional style guide configuration
        """
        self.language = language
        self.style_guide = style_guide or {}
        self._generation_count = 0

    @abstractmethod
    def generate(self, context: GenerationContext) -> GeneratedCode:
        """
        Generate code based on the provided context.

        This is the main method that must be implemented by all subclasses.
        It takes a generation context containing specifications, requirements,
        and templates, and produces generated code.

        Args:
            context: Generation context with all necessary information

        Returns:
            GeneratedCode object containing the generated code and metadata

        Raises:
            CodeGenerationFailure: If code generation fails
        """
        ...

    @abstractmethod
    def get_file_extension(self) -> str:
        """
        Get the file extension for this language.

        Returns:
            File extension string (e.g., '.py', '.js', '.ts')
        """
        ...

    def apply_style_guide(self, code: str) -> str:
        """
        Apply style guide rules to generated code.

        This base implementation provides common formatting operations.
        Subclasses can override this method to add language-specific
        style guide enforcement.

        Args:
            code: Raw generated code

        Returns:
            Formatted code following style guide rules
        """
        if not code:
            return code

        # Apply common formatting rules
        formatted_code = code

        # Remove trailing whitespace from each line
        lines = formatted_code.split('\n')
        lines = [line.rstrip() for line in lines]
        formatted_code = '\n'.join(lines)

        # Ensure file ends with single newline
        formatted_code = formatted_code.rstrip() + '\n'

        # Remove multiple consecutive blank lines (max 2)
        formatted_code = re.sub(r'\n{4,}', '\n\n\n', formatted_code)

        # Apply language-specific style guide
        formatted_code = self._apply_language_style_guide(formatted_code)

        return formatted_code

    def _apply_language_style_guide(self, code: str) -> str:
        """
        Apply language-specific style guide rules.

        This method can be overridden by subclasses to implement
        language-specific formatting rules.

        Args:
            code: Code to format

        Returns:
            Formatted code
        """
        # Base implementation does nothing
        # Subclasses override this for language-specific formatting
        return code

    def validate_context(self, context: GenerationContext) -> bool:
        """
        Validate that the generation context is suitable for this generator.

        Args:
            context: Generation context to validate

        Returns:
            True if context is valid, False otherwise
        """
        if not context:
            return False

        if not context.spec_data:
            return False

        if not context.target_config:
            return False

        # Check if target language matches this generator
        if context.target_config.language != self.language:
            return False

        return True

    def get_style_preference(self, key: str, default: Any = None) -> Any:
        """
        Get a style preference from the style guide.

        Args:
            key: Style preference key
            default: Default value if key not found

        Returns:
            Style preference value or default
        """
        return self.style_guide.get(key, default)

    def increment_generation_count(self) -> int:
        """
        Increment and return the generation count.

        Useful for tracking how many times this generator has been used.

        Returns:
            Updated generation count
        """
        self._generation_count += 1
        return self._generation_count

    def get_generation_count(self) -> int:
        """
        Get the current generation count.

        Returns:
            Number of times generate() has been called
        """
        return self._generation_count

    def create_generated_code(
        self,
        content: str,
        file_path: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> GeneratedCode:
        """
        Create a GeneratedCode object with proper formatting.

        Helper method to create GeneratedCode objects with consistent
        formatting and metadata.

        Args:
            content: Generated code content
            file_path: Target file path for the code
            metadata: Optional metadata dictionary

        Returns:
            GeneratedCode object
        """
        # Apply style guide to content
        formatted_content = self.apply_style_guide(content)

        # Ensure file path has correct extension
        if not file_path.endswith(self.get_file_extension()):
            file_path = file_path + self.get_file_extension()

        # Build metadata
        final_metadata = metadata or {}
        final_metadata.update({
            'generator': self.__class__.__name__,
            'language': self.language.value,
            'generation_count': self._generation_count,
            'style_guide_applied': True
        })

        return GeneratedCode(
            content=formatted_content,
            file_path=file_path,
            language=self.language.value,
            metadata=final_metadata
        )

    def extract_component_name(self, description: str) -> str:
        """
        Extract a component name from a description string.

        Useful for generating class names, function names, etc. from
        task descriptions or requirements.

        Args:
            description: Description text

        Returns:
            Extracted component name
        """
        # Remove common prefixes
        description = re.sub(
            r'^(create|implement|add|build|generate|write)\s+',
            '',
            description,
            flags=re.IGNORECASE
        )

        # Extract first meaningful word or phrase
        words = description.split()
        if words:
            # Take first 1-3 words as component name
            name = '_'.join(words[:min(3, len(words))])
            # Clean up non-alphanumeric characters
            name = re.sub(r'[^\w\s]', '', name)
            name = re.sub(r'\s+', '_', name)
            return name.lower()

        return 'component'

    def format_docstring(
        self,
        description: str,
        args: Optional[Dict[str, str]] = None,
        returns: Optional[str] = None,
        raises: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Format a docstring according to the style guide.

        This base implementation provides a generic format.
        Subclasses should override this for language-specific docstring formats.

        Args:
            description: Main description text
            args: Dictionary of argument names to descriptions
            returns: Return value description
            raises: Dictionary of exception types to descriptions

        Returns:
            Formatted docstring
        """
        lines = [description]

        if args:
            lines.append("")
            lines.append("Args:")
            for arg_name, arg_desc in args.items():
                lines.append(f"    {arg_name}: {arg_desc}")

        if returns:
            lines.append("")
            lines.append("Returns:")
            lines.append(f"    {returns}")

        if raises:
            lines.append("")
            lines.append("Raises:")
            for exc_type, exc_desc in raises.items():
                lines.append(f"    {exc_type}: {exc_desc}")

        return "\n".join(lines)

    def __repr__(self) -> str:
        """String representation of the generator."""
        return f"{self.__class__.__name__}(language={self.language.value})"

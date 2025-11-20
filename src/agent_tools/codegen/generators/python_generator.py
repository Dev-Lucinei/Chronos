"""
Python Code Generator for Code Generation System.

This module provides the PythonCodeGenerator class that generates Python code
following PEP 8 style guidelines and best practices. It supports generating
classes, functions, and MVP (Model-View-Presenter) components.
"""

import re
from typing import Dict, Any, Optional, List
from ..models import (
    GenerationContext,
    GeneratedCode,
    Language,
    CodeGenerationFailure
)
from .base import BaseCodeGenerator


class PythonCodeGenerator(BaseCodeGenerator):
    """
    Code generator for Python language.

    This generator creates Python code following PEP 8 style guidelines,
    including proper indentation, naming conventions, docstrings, and
    type hints. It supports generating classes, functions, and MVP components.

    Attributes:
        language: Always set to Language.PYTHON
        style_guide: Python-specific style guide configuration
    """

    def __init__(self, style_guide: Optional[Dict[str, Any]] = None):
        """
        Initialize the Python code generator.

        Args:
            style_guide: Optional Python style guide configuration
        """
        # Set default Python style guide
        default_style = {
            'max_line_length': 88,
            'use_black': True,
            'docstring_style': 'google',
            'indent_size': 4,
            'use_type_hints': True
        }
        
        # Merge with provided style guide
        if style_guide:
            default_style.update(style_guide)
        
        super().__init__(Language.PYTHON, default_style)

    def generate(self, context: GenerationContext) -> GeneratedCode:
        """
        Generate Python code based on the provided context.

        This method analyzes the generation context and determines what type
        of Python code to generate (class, function, MVP component, etc.).

        Args:
            context: Generation context with specifications and requirements

        Returns:
            GeneratedCode object containing the generated Python code

        Raises:
            CodeGenerationFailure: If code generation fails
        """
        # Validate context
        if not self.validate_context(context):
            raise CodeGenerationFailure(
                "Invalid generation context for Python generator"
            )

        self.increment_generation_count()

        try:
            # Determine what to generate based on context
            if context.current_task:
                code_content = self._generate_from_task(context)
                file_path = self._determine_file_path(context)
            else:
                # Generate from overall specification
                code_content = self._generate_from_spec(context)
                file_path = self._determine_file_path(context)

            # Create and return GeneratedCode object
            return self.create_generated_code(
                content=code_content,
                file_path=file_path,
                metadata={
                    'task_id': context.current_task.id if context.current_task else None,
                    'requirements': context.current_task.requirements if context.current_task else []
                }
            )

        except Exception as e:
            raise CodeGenerationFailure(
                f"Failed to generate Python code: {str(e)}"
            ) from e

    def get_file_extension(self) -> str:
        """
        Get the file extension for Python files.

        Returns:
            '.py' file extension
        """
        return '.py'

    def generate_class(
        self,
        class_name: str,
        description: str,
        methods: Optional[List[Dict[str, Any]]] = None,
        base_classes: Optional[List[str]] = None,
        attributes: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Generate a Python class definition.

        Args:
            class_name: Name of the class (will be converted to PascalCase)
            description: Class description for docstring
            methods: List of method specifications
            base_classes: List of base class names
            attributes: Dictionary of attribute names to type hints

        Returns:
            Generated Python class code
        """
        # Convert to PascalCase
        class_name = self._to_pascal_case(class_name)
        
        # Build class definition
        lines = []
        
        # Class declaration
        if base_classes:
            bases = ', '.join(base_classes)
            lines.append(f"class {class_name}({bases}):")
        else:
            lines.append(f"class {class_name}:")
        
        # Class docstring
        lines.append(f'    """')
        lines.append(f'    {description}')
        
        if attributes:
            lines.append('')
            lines.append('    Attributes:')
            for attr_name, attr_type in attributes.items():
                lines.append(f'        {attr_name}: {attr_type}')
        
        lines.append('    """')
        lines.append('')
        
        # Constructor if attributes are provided
        if attributes:
            lines.append('    def __init__(self' + self._format_init_params(attributes) + '):')
            lines.append('        """')
            lines.append(f'        Initialize {class_name}.')
            lines.append('')
            lines.append('        Args:')
            for attr_name, attr_type in attributes.items():
                lines.append(f'            {attr_name}: {attr_type}')
            lines.append('        """')
            for attr_name in attributes.keys():
                lines.append(f'        self.{attr_name} = {attr_name}')
            lines.append('')
        
        # Generate methods
        if methods:
            for method_spec in methods:
                method_code = self._generate_method(method_spec)
                lines.append(method_code)
                lines.append('')
        
        # If no methods or attributes, add pass
        if not methods and not attributes:
            lines.append('    pass')
        
        return '\n'.join(lines)

    def generate_function(
        self,
        function_name: str,
        description: str,
        parameters: Optional[Dict[str, str]] = None,
        return_type: Optional[str] = None,
        raises: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Generate a Python function definition.

        Args:
            function_name: Name of the function (will be converted to snake_case)
            description: Function description for docstring
            parameters: Dictionary of parameter names to type hints
            return_type: Return type hint
            raises: Dictionary of exception types to descriptions

        Returns:
            Generated Python function code
        """
        # Convert to snake_case
        function_name = self._to_snake_case(function_name)
        
        lines = []
        
        # Function signature
        params_str = self._format_function_params(parameters)
        return_annotation = f" -> {return_type}" if return_type else ""
        lines.append(f"def {function_name}({params_str}){return_annotation}:")
        
        # Docstring
        lines.append('    """')
        lines.append(f'    {description}')
        
        if parameters:
            lines.append('')
            lines.append('    Args:')
            for param_name, param_type in parameters.items():
                lines.append(f'        {param_name}: {param_type}')
        
        if return_type:
            lines.append('')
            lines.append('    Returns:')
            lines.append(f'        {return_type}')
        
        if raises:
            lines.append('')
            lines.append('    Raises:')
            for exc_type, exc_desc in raises.items():
                lines.append(f'        {exc_type}: {exc_desc}')
        
        lines.append('    """')
        
        # Function body placeholder
        lines.append('    pass')
        
        return '\n'.join(lines)

    def generate_mvp_component(
        self,
        component_type: str,
        component_name: str,
        description: str,
        spec: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate an MVP (Model-View-Presenter) component.

        Args:
            component_type: Type of component ('model', 'view', or 'presenter')
            component_name: Name of the component
            description: Component description
            spec: Optional component specification with additional details

        Returns:
            Generated MVP component code

        Raises:
            CodeGenerationFailure: If component_type is invalid
        """
        component_type = component_type.lower()
        
        if component_type == 'model':
            return self._generate_model_component(component_name, description, spec)
        elif component_type == 'view':
            return self._generate_view_component(component_name, description, spec)
        elif component_type == 'presenter':
            return self._generate_presenter_component(component_name, description, spec)
        else:
            raise CodeGenerationFailure(
                f"Invalid MVP component type: {component_type}. "
                "Must be 'model', 'view', or 'presenter'."
            )

    def _apply_language_style_guide(self, code: str) -> str:
        """
        Apply Python-specific style guide rules (PEP 8).

        Args:
            code: Code to format

        Returns:
            Formatted code following PEP 8
        """
        lines = code.split('\n')
        formatted_lines = []
        
        for line in lines:
            # Ensure proper indentation (4 spaces)
            if line.startswith('\t'):
                # Convert tabs to spaces
                line = line.replace('\t', '    ')
            
            # Limit line length
            max_length = self.get_style_preference('max_line_length', 88)
            if len(line) > max_length and not line.strip().startswith('#'):
                # Don't break comments or strings automatically
                # This is a simple check; real formatting would be more sophisticated
                pass
            
            formatted_lines.append(line)
        
        formatted_code = '\n'.join(formatted_lines)
        
        # Ensure proper spacing around operators (basic implementation)
        # Real PEP 8 formatting would use tools like black or autopep8
        formatted_code = re.sub(r'([^\s])=([^\s=])', r'\1 = \2', formatted_code)
        
        return formatted_code

    def _generate_from_task(self, context: GenerationContext) -> str:
        """
        Generate code from a specific task.

        Args:
            context: Generation context with current task

        Returns:
            Generated code content
        """
        task = context.current_task
        description = task.description
        
        # Analyze task description to determine what to generate
        description_lower = description.lower()
        
        # Check for class generation
        if 'class' in description_lower or 'model' in description_lower:
            class_name = self.extract_component_name(description)
            return self._generate_class_from_task(task, class_name, context)
        
        # Check for function generation
        elif 'function' in description_lower or 'method' in description_lower:
            function_name = self.extract_component_name(description)
            return self.generate_function(
                function_name=function_name,
                description=description,
                parameters={'data': 'Any'},
                return_type='Any'
            )
        
        # Check for MVP component
        elif any(mvp in description_lower for mvp in ['presenter', 'view', 'model']):
            return self._generate_mvp_from_task(task, context)
        
        # Default: generate a module with placeholder
        else:
            return self._generate_module_from_task(task, context)

    def _generate_from_spec(self, context: GenerationContext) -> str:
        """
        Generate code from overall specification.

        Args:
            context: Generation context with specification data

        Returns:
            Generated code content
        """
        spec_data = context.spec_data
        design = spec_data.design
        
        # Generate module header
        lines = []
        lines.append('"""')
        lines.append(design.overview if design.overview else 'Generated module.')
        lines.append('"""')
        lines.append('')
        
        # Generate imports
        lines.append('from typing import Any, Dict, List, Optional')
        lines.append('')
        
        # Generate classes for each component
        for component in design.components:
            class_code = self.generate_class(
                class_name=component.name,
                description=component.description,
                attributes=component.properties if component.properties else None
            )
            lines.append(class_code)
            lines.append('')
        
        return '\n'.join(lines)

    def _generate_class_from_task(
        self,
        task: Any,
        class_name: str,
        context: GenerationContext
    ) -> str:
        """Generate a class from task specification."""
        # Extract attributes from task metadata or design
        attributes = {}
        methods = []
        
        # Look for related data models in design
        for data_model in context.spec_data.design.data_models:
            if self._to_snake_case(data_model.name) == self._to_snake_case(class_name):
                attributes = data_model.fields
                break
        
        return self.generate_class(
            class_name=class_name,
            description=task.description,
            attributes=attributes if attributes else None,
            methods=methods if methods else None
        )

    def _generate_mvp_from_task(self, task: Any, context: GenerationContext) -> str:
        """Generate MVP component from task."""
        description = task.description.lower()
        component_name = self.extract_component_name(task.description)
        
        if 'model' in description:
            return self.generate_mvp_component('model', component_name, task.description)
        elif 'view' in description:
            return self.generate_mvp_component('view', component_name, task.description)
        elif 'presenter' in description:
            return self.generate_mvp_component('presenter', component_name, task.description)
        
        return self._generate_module_from_task(task, context)

    def _generate_module_from_task(self, task: Any, context: GenerationContext) -> str:
        """Generate a basic module from task.
        
        Args:
            task: Task specification
            context: Generation context (for future use)
        """
        lines = []
        lines.append('"""')
        lines.append(task.description)
        lines.append('"""')
        lines.append('')
        lines.append('from typing import Any')
        lines.append('')
        lines.append('')
        lines.append('# TODO: Implement functionality for this task')
        lines.append('pass')
        
        return '\n'.join(lines)

    def _generate_model_component(
        self,
        name: str,
        description: str,
        spec: Optional[Dict[str, Any]]
    ) -> str:
        """Generate a Model component for MVP pattern.
        
        Args:
            name: Component name
            description: Component description
            spec: Optional specification with additional attributes
        """
        class_name = self._to_pascal_case(name) + 'Model'
        
        attributes = {
            'data': 'Dict[str, Any]'
        }
        
        if spec and 'attributes' in spec:
            attributes.update(spec['attributes'])
        
        methods = [
            {
                'name': 'load_data',
                'description': 'Load data into the model',
                'parameters': {'data': 'Dict[str, Any]'},
                'return_type': 'None'
            },
            {
                'name': 'get_data',
                'description': 'Get current model data',
                'parameters': {},
                'return_type': 'Dict[str, Any]'
            }
        ]
        
        return self.generate_class(
            class_name=class_name,
            description=f"{description}\n\nModel component in MVP pattern.",
            attributes=attributes,
            methods=methods
        )

    def _generate_view_component(
        self,
        name: str,
        description: str,
        spec: Optional[Dict[str, Any]]
    ) -> str:
        """Generate a View component for MVP pattern.
        
        Args:
            name: Component name
            description: Component description
            spec: Optional specification (reserved for future use)
        """
        class_name = self._to_pascal_case(name) + 'View'
        
        methods = [
            {
                'name': 'display',
                'description': 'Display data to the user',
                'parameters': {'data': 'Any'},
                'return_type': 'None'
            },
            {
                'name': 'get_user_input',
                'description': 'Get input from the user',
                'parameters': {'prompt': 'str'},
                'return_type': 'str'
            }
        ]
        
        return self.generate_class(
            class_name=class_name,
            description=f"{description}\n\nView component in MVP pattern.",
            methods=methods
        )

    def _generate_presenter_component(
        self,
        name: str,
        description: str,
        spec: Optional[Dict[str, Any]]
    ) -> str:
        """Generate a Presenter component for MVP pattern.
        
        Args:
            name: Component name
            description: Component description
            spec: Optional specification (reserved for future use)
        """
        class_name = self._to_pascal_case(name) + 'Presenter'
        
        attributes = {
            'model': 'Any',
            'view': 'Any'
        }
        
        methods = [
            {
                'name': 'handle_user_action',
                'description': 'Handle user action and update model/view',
                'parameters': {'action': 'str', 'data': 'Any'},
                'return_type': 'None'
            },
            {
                'name': 'update_view',
                'description': 'Update view with current model data',
                'parameters': {},
                'return_type': 'None'
            }
        ]
        
        return self.generate_class(
            class_name=class_name,
            description=f"{description}\n\nPresenter component in MVP pattern.",
            attributes=attributes,
            methods=methods
        )

    def _generate_method(self, method_spec: Dict[str, Any]) -> str:
        """Generate a method definition."""
        name = method_spec.get('name', 'method')
        description = method_spec.get('description', 'Method description')
        parameters = method_spec.get('parameters', {})
        return_type = method_spec.get('return_type')
        
        # Add self parameter
        params_list = ['self']
        if parameters:
            for param_name, param_type in parameters.items():
                if self.get_style_preference('use_type_hints', True):
                    params_list.append(f'{param_name}: {param_type}')
                else:
                    params_list.append(param_name)
        
        params_str = ', '.join(params_list)
        return_annotation = f" -> {return_type}" if return_type else ""
        
        lines = []
        lines.append(f'    def {name}({params_str}){return_annotation}:')
        lines.append('        """')
        lines.append(f'        {description}')
        
        if parameters:
            lines.append('')
            lines.append('        Args:')
            for param_name, param_type in parameters.items():
                lines.append(f'            {param_name}: {param_type}')
        
        if return_type:
            lines.append('')
            lines.append('        Returns:')
            lines.append(f'            {return_type}')
        
        lines.append('        """')
        lines.append('        pass')
        
        return '\n'.join(lines)

    def _format_init_params(self, attributes: Dict[str, str]) -> str:
        """Format __init__ parameters."""
        if not attributes:
            return ''
        
        params = []
        for attr_name, attr_type in attributes.items():
            if self.get_style_preference('use_type_hints', True):
                params.append(f'{attr_name}: {attr_type}')
            else:
                params.append(attr_name)
        
        return ', ' + ', '.join(params)

    def _format_function_params(self, parameters: Optional[Dict[str, str]]) -> str:
        """Format function parameters."""
        if not parameters:
            return ''
        
        params = []
        for param_name, param_type in parameters.items():
            if self.get_style_preference('use_type_hints', True):
                params.append(f'{param_name}: {param_type}')
            else:
                params.append(param_name)
        
        return ', '.join(params)

    def _determine_file_path(self, context: GenerationContext) -> str:
        """Determine the output file path for generated code."""
        if context.current_task:
            # Extract file path from task description or metadata
            task = context.current_task
            
            # Check metadata for explicit file path
            if 'file_path' in task.metadata:
                return task.metadata['file_path']
            
            # Generate file path from task description
            component_name = self.extract_component_name(task.description)
            return f"{component_name}.py"
        
        # Default file path
        return "generated_module.py"

    def _to_snake_case(self, text: str) -> str:
        """Convert text to snake_case."""
        # Replace spaces and hyphens with underscores
        text = re.sub(r'[\s\-]+', '_', text)
        # Insert underscore before uppercase letters
        text = re.sub(r'([a-z])([A-Z])', r'\1_\2', text)
        # Convert to lowercase
        text = text.lower()
        # Remove non-alphanumeric characters except underscores
        text = re.sub(r'[^\w]', '', text)
        # Remove leading/trailing underscores
        text = text.strip('_')
        return text

    def _to_pascal_case(self, text: str) -> str:
        """Convert text to PascalCase."""
        # Split on spaces, hyphens, and underscores
        words = re.split(r'[\s\-_]+', text)
        # Capitalize first letter of each word
        words = [word.capitalize() for word in words if word]
        return ''.join(words)

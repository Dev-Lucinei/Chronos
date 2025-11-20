# Code Generation Templates

This directory contains templates for generating code in various languages and frameworks.

## Directory Structure

- `python/` - Python code templates
- `javascript/` - JavaScript code templates
- `react/` - React component templates
- `angular/` - Angular component templates
- `electron/` - Electron application templates
- `html/` - HTML page templates

## Template Format

Templates use Jinja2 syntax for variable substitution and control flow.

### Example Template Variables

- `{{ class_name }}` - Name of the class
- `{{ function_name }}` - Name of the function
- `{{ description }}` - Description or docstring
- `{{ imports }}` - Import statements
- `{{ properties }}` - Class properties or component props
- `{{ methods }}` - Class methods or functions

## Adding Custom Templates

To add a custom template:

1. Create a new `.template` file in the appropriate language directory
2. Use Jinja2 syntax for dynamic content
3. Register the template in your code using `TemplateEngine.register_custom_template()`

## Template Best Practices

- Follow the style guide for each language
- Include appropriate comments and documentation
- Use meaningful variable names
- Keep templates modular and reusable
- Include error handling where appropriate

"""Testes unitários para TemplateEngine."""

import unittest
import tempfile
import os
from pathlib import Path
from src.agent_tools.documentation.template_engine import TemplateEngine
from src.agent_tools.documentation.models import DocumentType


class TestTemplateEngine(unittest.TestCase):
    """Testes para TemplateEngine."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.engine = TemplateEngine()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_apply_api_template(self):
        """Testar aplicação de template de API."""
        content = "# API Test\nSome content"
        result = self.engine.apply_template(content, DocumentType.API)
        
        self.assertIn("# API Test", result)
        self.assertIn("## Visão Geral", result)
        self.assertIn("## Endpoints", result)
        self.assertIn("Some content", result)

    def test_apply_guide_template(self):
        """Testar aplicação de template de guia."""
        content = "# Guide Test\nGuide content"
        result = self.engine.apply_template(content, DocumentType.GUIDE)
        
        self.assertIn("# Guide Test", result)
        self.assertIn("## Pré-requisitos", result)
        self.assertIn("## Passo a Passo", result)
        self.assertIn("Guide content", result)

    def test_apply_spec_template(self):
        """Testar aplicação de template de especificação."""
        content = "# Spec Test\nSpec content"
        result = self.engine.apply_template(content, DocumentType.SPEC)
        
        self.assertIn("# Spec Test", result)
        self.assertIn("## Requisitos", result)
        self.assertIn("## Arquitetura", result)
        self.assertIn("Spec content", result)

    def test_preserve_existing_content(self):
        """Testar preservação de conteúdo existente."""
        original_content = """# My API
        
## Custom Section
This is my custom content.

## Another Section
More custom content here.
"""
        result = self.engine.apply_template(original_content, DocumentType.API)
        
        # Verificar se conteúdo original foi preservado
        self.assertIn("Custom Section", result)
        self.assertIn("This is my custom content", result)
        self.assertIn("Another Section", result)
        self.assertIn("More custom content here", result)

    def test_validate_template_conformance(self):
        """Testar validação de conformidade com template."""
        # Documento conforme
        conformant_doc = """# API Documentation

## Visão Geral
API overview

## Endpoints
API endpoints

## Autenticação
Auth info
"""
        
        # Documento não conforme
        non_conformant_doc = """# API Documentation

## Random Section
Some content
"""
        
        self.assertTrue(self.engine.validate_template_conformance(
            conformant_doc, DocumentType.API))
        self.assertFalse(self.engine.validate_template_conformance(
            non_conformant_doc, DocumentType.API))

    def test_get_template_sections(self):
        """Testar obtenção de seções do template."""
        api_sections = self.engine.get_template_sections(DocumentType.API)
        
        expected_sections = [
            "Visão Geral", "Endpoints", "Autenticação", 
            "Parâmetros", "Respostas", "Exemplos", "Códigos de Erro"
        ]
        
        for section in expected_sections:
            self.assertIn(section, api_sections)

    def test_apply_template_to_file(self):
        """Testar aplicação de template a arquivo."""
        test_file = Path(self.temp_dir) / "test_api.md"
        original_content = "# Test API\nOriginal content"
        
        test_file.write_text(original_content, encoding='utf-8')
        
        self.engine.apply_template_to_file(str(test_file), DocumentType.API)
        
        result_content = test_file.read_text(encoding='utf-8')
        self.assertIn("# Test API", result_content)
        self.assertIn("## Visão Geral", result_content)
        self.assertIn("Original content", result_content)

    def test_custom_template_variables(self):
        """Testar variáveis customizadas em templates."""
        content = "# {title}\n{description}"
        variables = {"title": "Custom API", "description": "Custom description"}
        
        result = self.engine.apply_template(content, DocumentType.API, variables)
        
        self.assertIn("Custom API", result)
        self.assertIn("Custom description", result)

    def test_template_formatting_preservation(self):
        """Testar preservação de formatação."""
        content = """# API Test

```python
def example():
    return "test"
```

- Item 1
- Item 2

| Column 1 | Column 2 |
|----------|----------|
| Value 1  | Value 2  |
"""
        
        result = self.engine.apply_template(content, DocumentType.API)
        
        # Verificar preservação de código
        self.assertIn("```python", result)
        self.assertIn("def example():", result)
        
        # Verificar preservação de listas
        self.assertIn("- Item 1", result)
        self.assertIn("- Item 2", result)
        
        # Verificar preservação de tabelas
        self.assertIn("| Column 1 | Column 2 |", result)
        self.assertIn("| Value 1  | Value 2  |", result)


if __name__ == '__main__':
    unittest.main()
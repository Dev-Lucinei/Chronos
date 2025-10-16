"""
Template engine for standardizing documentation format and structure.

This module provides the TemplateEngine class that applies standardized templates
to different types of documentation, ensuring consistency across the project.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .models import DocumentType, DocumentInfo


class Template:
    """Represents a documentation template."""
    
    def __init__(self, name: str, content: str, placeholders: Dict[str, str] = None):
        """Initialize template with content and placeholders."""
        self.name = name
        self.content = content
        self.placeholders = placeholders or {}
    
    def render(self, **kwargs) -> str:
        """Render template with provided values."""
        rendered = self.content
        
        # Replace placeholders
        for placeholder, default_value in self.placeholders.items():
            value = kwargs.get(placeholder, default_value)
            rendered = rendered.replace(f"{{{{{placeholder}}}}}", str(value))
        
        return rendered


class TemplateEngine:
    """Engine for applying templates to documentation."""
    
    def __init__(self):
        """Initialize template engine with built-in templates."""
        self.templates = {}
        self._load_builtin_templates()
    
    def _load_builtin_templates(self):
        """Load built-in templates for different document types."""
        
        # Main documentation portal template
        self.templates[DocumentType.README] = Template(
            name="main_index",
            content="""# {{title}}

{{description}}

## Navegação

### 📚 [Documentação Técnica](tecnica/)
- Referência da API
- Documentação de Arquitetura  
- Detalhes de Implementação

### 👥 [Documentação do Usuário](usuario/)
- Guias do Usuário
- Tutoriais
- Solução de Problemas

### 📋 [Especificações](especificacoes/)
- Requisitos
- Documentos de Design
- Lista de Tarefas

### 📊 [Documentação Executiva](executivo/)
- Relatórios de Status
- Resumos Executivos
- Roadmap do Projeto

### 🤝 [Contribuição](contribuicao/)
- Diretrizes de Contribuição
- Configuração de Desenvolvimento
- Padrões de Código

---

*Última atualização: {{last_updated}}*
*Total de documentos: {{total_docs}}*
""",
            placeholders={
                "title": "Documentação do Projeto",
                "description": "Bem-vindo ao portal de documentação do projeto.",
                "last_updated": datetime.now().strftime("%d/%m/%Y"),
                "total_docs": "0"
            }
        )
        
        # Technical index template
        self.templates["technical_index"] = Template(
            name="technical_index", 
            content="""# Documentação Técnica

Esta seção contém documentação técnica para desenvolvedores e administradores de sistema.

## Documentação da API
{{api_docs}}

## Arquitetura
{{architecture_docs}}

## Detalhes de Implementação
{{implementation_docs}}

## Links Rápidos
- [Documentação Principal](../index.md)
- [Documentação do Usuário](../usuario/index.md)
- [Diretrizes de Contribuição](../contribuicao/index.md)

---

*Última atualização: {{last_updated}}*
""",
            placeholders={
                "api_docs": "- Nenhuma documentação de API disponível",
                "architecture_docs": "- Nenhuma documentação de arquitetura disponível", 
                "implementation_docs": "- Nenhuma documentação de implementação disponível",
                "last_updated": datetime.now().strftime("%d/%m/%Y")
            }
        )
        
        # API documentation template
        self.templates[DocumentType.API] = Template(
            name="api_template",
            content="""# {{title}}

{{description}}

## Overview

{{overview}}

## Authentication

{{authentication}}

## Endpoints

{{endpoints}}

## Data Models

{{data_models}}

## Error Handling

{{error_handling}}

## Examples

{{examples}}

## Rate Limiting

{{rate_limiting}}

---

*API Version: {{version}}*
*Last updated: {{last_updated}}*
""",
            placeholders={
                "title": "API Documentation",
                "description": "API documentation for the service.",
                "overview": "This API provides...",
                "authentication": "Authentication details...",
                "endpoints": "### GET /endpoint\nDescription...",
                "data_models": "Data model definitions...",
                "error_handling": "Error response format...",
                "examples": "Usage examples...",
                "rate_limiting": "Rate limiting information...",
                "version": "1.0.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # User guide template
        self.templates[DocumentType.USER_GUIDE] = Template(
            name="user_guide_template",
            content="""# {{title}}

{{description}}

## Prerequisites

{{prerequisites}}

## Getting Started

{{getting_started}}

## Step-by-Step Guide

{{steps}}

## Configuration

{{configuration}}

## Troubleshooting

{{troubleshooting}}

## Advanced Usage

{{advanced_usage}}

## Related Documentation

{{related_docs}}

---

*Last updated: {{last_updated}}*
""",
            placeholders={
                "title": "User Guide",
                "description": "This guide will help you...",
                "prerequisites": "- Requirement 1\n- Requirement 2",
                "getting_started": "To get started...",
                "steps": "1. First step\n2. Second step",
                "configuration": "Configuration options...",
                "troubleshooting": "Common issues and solutions...",
                "advanced_usage": "Advanced features...",
                "related_docs": "- [Related Guide](link)",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Requirements template
        self.templates[DocumentType.REQUIREMENTS] = Template(
            name="requirements_template",
            content="""# Requirements Document - {{title}}

## Introduction

{{introduction}}

## Glossary

{{glossary}}

## Requirements

{{requirements}}

---

*Document Version: {{version}}*
*Last updated: {{last_updated}}*
""",
            placeholders={
                "title": "Feature Name",
                "introduction": "This document defines the requirements for...",
                "glossary": "- **Term**: Definition",
                "requirements": "### Requirement 1\n\n**User Story:** As a user...\n\n#### Acceptance Criteria\n\n1. THE system SHALL...",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Design template
        self.templates[DocumentType.DESIGN] = Template(
            name="design_template",
            content="""# Design Document - {{title}}

## Overview

{{overview}}

## Architecture

{{architecture}}

## Components and Interfaces

{{components}}

## Data Models

{{data_models}}

## Error Handling

{{error_handling}}

## Testing Strategy

{{testing_strategy}}

---

*Design Version: {{version}}*
*Last updated: {{last_updated}}*
""",
            placeholders={
                "title": "Feature Name",
                "overview": "This design document describes...",
                "architecture": "High-level architecture...",
                "components": "Component descriptions...",
                "data_models": "Data model definitions...",
                "error_handling": "Error handling strategy...",
                "testing_strategy": "Testing approach...",
                "version": "1.0",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
        
        # Executive report template
        self.templates[DocumentType.EXECUTIVE_REPORT] = Template(
            name="executive_report_template",
            content="""# {{title}}

## Executive Summary

{{executive_summary}}

## Key Achievements

{{achievements}}

## Current Status

{{status}}

## Metrics and KPIs

{{metrics}}

## Challenges and Risks

{{challenges}}

## Next Steps

{{next_steps}}

## Resource Requirements

{{resources}}

---

*Report Date: {{report_date}}*
*Prepared by: {{author}}*
""",
            placeholders={
                "title": "Executive Report",
                "executive_summary": "High-level summary of the project status...",
                "achievements": "- Achievement 1\n- Achievement 2",
                "status": "Current project status...",
                "metrics": "Key performance indicators...",
                "challenges": "Current challenges and risks...",
                "next_steps": "Planned next steps...",
                "resources": "Required resources...",
                "report_date": datetime.now().strftime("%Y-%m-%d"),
                "author": "Project Team"
            }
        )
        
        # Contributing guidelines template
        self.templates[DocumentType.GUIDELINES] = Template(
            name="contributing_template",
            content="""# Contributing Guidelines

## Welcome

{{welcome_message}}

## Getting Started

{{getting_started}}

## Development Setup

{{dev_setup}}

## Code Standards

{{code_standards}}

## Contribution Process

{{contribution_process}}

## Review Process

{{review_process}}

## Community Guidelines

{{community_guidelines}}

## Getting Help

{{getting_help}}

---

*Last updated: {{last_updated}}*
""",
            placeholders={
                "welcome_message": "Thank you for your interest in contributing!",
                "getting_started": "To get started contributing...",
                "dev_setup": "Development environment setup...",
                "code_standards": "Code formatting and style guidelines...",
                "contribution_process": "1. Fork the repository\n2. Create a feature branch",
                "review_process": "Pull request review process...",
                "community_guidelines": "Community behavior expectations...",
                "getting_help": "How to get help and support...",
                "last_updated": datetime.now().strftime("%Y-%m-%d")
            }
        )
    
    def get_template(self, doc_type: DocumentType) -> Optional[Template]:
        """Get template for document type."""
        return self.templates.get(doc_type)
    
    def get_template_by_name(self, name: str) -> Optional[Template]:
        """Get template by name."""
        for template in self.templates.values():
            if hasattr(template, 'name') and template.name == name:
                return template
        return None
    
    def apply_template(self, content: str, template: Template, preserve_content: bool = True, **kwargs) -> str:
        """Apply template to content, optionally preserving existing content."""
        if not preserve_content:
            return template.render(**kwargs)
        
        # Extract existing content sections
        existing_sections = self._extract_sections(content)
        
        # Merge with template placeholders
        template_kwargs = {}
        for placeholder, default_value in template.placeholders.items():
            if placeholder in existing_sections:
                template_kwargs[placeholder] = existing_sections[placeholder]
            elif placeholder in kwargs:
                template_kwargs[placeholder] = kwargs[placeholder]
            else:
                template_kwargs[placeholder] = default_value
        
        return template.render(**template_kwargs)
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from existing content."""
        sections = {}
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            # Check for markdown headers
            if line.strip().startswith('#'):
                # Save previous section
                if current_section and current_content:
                    sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line.strip().lstrip('#').strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            sections[current_section.lower().replace(' ', '_')] = '\n'.join(current_content).strip()
        
        return sections
    
    def validate_format(self, document: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate document format against template."""
        template = self.get_template(doc_type)
        if not template:
            return {"valid": False, "errors": ["No template available for document type"]}
        
        errors = []
        warnings = []
        
        # Check for required sections based on template
        required_sections = self._get_required_sections(template)
        existing_sections = set(self._extract_sections(document).keys())
        
        for section in required_sections:
            if section not in existing_sections:
                errors.append(f"Missing required section: {section}")
        
        # Check document structure
        if not document.strip().startswith('#'):
            warnings.append("Document should start with a title (# header)")
        
        # Check for empty sections
        sections = self._extract_sections(document)
        for section_name, content in sections.items():
            if not content.strip():
                warnings.append(f"Empty section: {section_name}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "score": max(0, 100 - len(errors) * 20 - len(warnings) * 5)
        }
    
    def _get_required_sections(self, template: Template) -> List[str]:
        """Extract required sections from template."""
        sections = []
        lines = template.content.split('\n')
        
        for line in lines:
            if line.strip().startswith('#'):
                section_name = line.strip().lstrip('#').strip()
                # Skip placeholder sections
                if not (section_name.startswith('{{') and section_name.endswith('}}')):
                    sections.append(section_name.lower().replace(' ', '_'))
        
        return sections
    
    def create_document_from_template(self, doc_type: DocumentType, **kwargs) -> str:
        """Create a new document from template."""
        template = self.get_template(doc_type)
        if not template:
            raise ValueError(f"No template available for document type: {doc_type}")
        
        return template.render(**kwargs)
    
    def add_custom_template(self, doc_type: DocumentType, template: Template):
        """Add a custom template for a document type."""
        self.templates[doc_type] = template
    
    def list_available_templates(self) -> List[str]:
        """List all available template names."""
        return [template.name for template in self.templates.values() if hasattr(template, 'name')]
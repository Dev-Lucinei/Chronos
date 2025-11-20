"""
Template applicator for automatic template application and management.

This module provides the TemplateApplicator class that automatically applies
templates to documents based on their type, preserving existing content and
allowing for project-specific customizations.
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime

from .models import DocumentType, CategoryType, DocumentInfo
from .template_engine import TemplateEngine, Template


class TemplateApplicator:
    """Applies templates automatically to documents with content preservation."""
    
    def __init__(self, template_engine: Optional[TemplateEngine] = None, project_root: str = "."):
        """Initialize template applicator."""
        self.template_engine = template_engine or TemplateEngine()
        self.project_root = Path(project_root)
        self.custom_templates = {}
        self.application_rules = {}
        self._load_project_customizations()
    
    def _load_project_customizations(self):
        """Load project-specific template customizations."""
        config_path = self.project_root / ".kiro" / "documentation" / "templates.json"
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # Load custom templates
                if 'custom_templates' in config:
                    for template_data in config['custom_templates']:
                        template = Template(
                            name=template_data['name'],
                            content=template_data['content'],
                            placeholders=template_data.get('placeholders', {})
                        )
                        # Convert string to DocumentType enum if needed
                        doc_type = template_data['doc_type']
                        if isinstance(doc_type, str):
                            try:
                                doc_type = DocumentType(doc_type)
                            except ValueError:
                                continue
                        self.custom_templates[doc_type] = template
                
                # Load application rules
                if 'application_rules' in config:
                    self.application_rules = config['application_rules']
                    
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Warning: Could not load template customizations: {e}")
    
    def apply_template_to_file(
        self, 
        file_path: str, 
        doc_type: DocumentType,
        preserve_content: bool = True,
        backup: bool = True,
        **template_vars
    ) -> Dict[str, Any]:
        """Apply template to a specific file."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {
                "success": False,
                "error": f"File not found: {file_path}",
                "backup_path": None
            }
        
        try:
            # Read existing content
            with open(file_path, 'r', encoding='utf-8') as f:
                original_content = f.read()
            
            # Create backup if requested
            backup_path = None
            if backup:
                backup_path = self._create_backup(file_path, original_content)
            
            # Get appropriate template
            template = self._get_template_for_type(doc_type)
            if not template:
                return {
                    "success": False,
                    "error": f"No template available for document type: {doc_type}",
                    "backup_path": backup_path
                }
            
            # Extract metadata from existing content
            metadata = self._extract_document_metadata(original_content, file_path)
            
            # Merge template variables
            merged_vars = {**metadata, **template_vars}
            
            # Apply template
            if preserve_content:
                new_content = self._apply_template_preserving_content(
                    original_content, template, merged_vars
                )
            else:
                new_content = template.render(**merged_vars)
            
            # Write new content
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return {
                "success": True,
                "backup_path": backup_path,
                "changes_made": original_content != new_content,
                "template_applied": template.name
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": f"Error applying template: {str(e)}",
                "backup_path": backup_path if 'backup_path' in locals() else None
            }
    
    def apply_templates_to_directory(
        self,
        directory: str,
        file_patterns: List[str] = None,
        preserve_content: bool = True,
        backup: bool = True
    ) -> Dict[str, Any]:
        """Apply templates to all applicable files in a directory."""
        directory = Path(directory)
        
        if not directory.exists():
            return {
                "success": False,
                "error": f"Directory not found: {directory}",
                "results": []
            }
        
        # Default patterns for markdown files
        if file_patterns is None:
            file_patterns = ["*.md", "*.markdown"]
        
        results = []
        total_files = 0
        successful_applications = 0
        
        # Find all matching files
        for pattern in file_patterns:
            for file_path in directory.rglob(pattern):
                if file_path.is_file():
                    total_files += 1
                    
                    # Determine document type
                    doc_type = self._determine_document_type(file_path)
                    
                    if doc_type and self._get_template_for_type(doc_type):
                        # Apply template
                        result = self.apply_template_to_file(
                            str(file_path),
                            doc_type,
                            preserve_content=preserve_content,
                            backup=backup
                        )
                        
                        result['file_path'] = str(file_path)
                        result['doc_type'] = doc_type.value
                        results.append(result)
                        
                        if result['success']:
                            successful_applications += 1
                    else:
                        results.append({
                            "file_path": str(file_path),
                            "success": False,
                            "error": "Could not determine document type",
                            "doc_type": None
                        })
        
        return {
            "success": True,
            "total_files": total_files,
            "successful_applications": successful_applications,
            "results": results
        }
    
    def _get_template_for_type(self, doc_type: DocumentType) -> Optional[Template]:
        """Get the appropriate template for a document type."""
        # Check for custom template first
        if doc_type in self.custom_templates:
            return self.custom_templates[doc_type]
        
        # Fall back to built-in template
        return self.template_engine.get_template(doc_type)
    
    def _determine_document_type(self, file_path: Path) -> Optional[DocumentType]:
        """Determine document type based on file path and content."""
        file_name = file_path.name.lower()
        parent_dir = file_path.parent.name.lower()
        
        # Check application rules first
        for rule_pattern, doc_type_str in self.application_rules.items():
            if re.match(rule_pattern, str(file_path)):
                try:
                    return DocumentType(doc_type_str)
                except ValueError:
                    continue
        
        # Built-in rules based on filename
        if file_name in ['readme.md', 'index.md']:
            return DocumentType.README
        elif 'api' in file_name or 'api' in parent_dir:
            return DocumentType.API
        elif 'architecture' in file_name or 'arch' in file_name:
            return DocumentType.ARCHITECTURE
        elif 'implementation' in file_name or 'impl' in file_name:
            return DocumentType.IMPLEMENTATION
        elif 'guide' in file_name or 'manual' in file_name:
            return DocumentType.USER_GUIDE
        elif 'tutorial' in file_name:
            return DocumentType.TUTORIAL
        elif 'troubleshoot' in file_name or 'faq' in file_name:
            return DocumentType.TROUBLESHOOTING
        elif 'requirements' in file_name or 'req' in file_name:
            return DocumentType.REQUIREMENTS
        elif 'design' in file_name:
            return DocumentType.DESIGN
        elif 'tasks' in file_name or 'todo' in file_name:
            return DocumentType.TASKS
        elif 'report' in file_name and ('executive' in file_name or 'exec' in parent_dir):
            return DocumentType.EXECUTIVE_REPORT
        elif 'summary' in file_name or 'resumo' in file_name:
            return DocumentType.SUMMARY
        elif 'roadmap' in file_name:
            return DocumentType.ROADMAP
        elif 'contributing' in file_name or 'contribute' in file_name:
            return DocumentType.GUIDELINES
        elif 'changelog' in file_name or 'changes' in file_name:
            return DocumentType.CHANGELOG
        
        # Try to determine from content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().lower()
            
            if 'api' in content and ('endpoint' in content or 'request' in content):
                return DocumentType.API
            elif 'user story' in content and 'acceptance criteria' in content:
                return DocumentType.REQUIREMENTS
            elif 'architecture' in content and ('component' in content or 'system' in content):
                return DocumentType.ARCHITECTURE
            elif 'implementation' in content and ('task' in content or 'todo' in content):
                return DocumentType.TASKS
                
        except Exception:
            pass
        
        return None
    
    def _extract_document_metadata(self, content: str, file_path: Path) -> Dict[str, str]:
        """Extract metadata from existing document content."""
        metadata = {}
        
        # Extract title from first header
        title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
        if title_match:
            metadata['title'] = title_match.group(1).strip()
        else:
            # Use filename as fallback
            metadata['title'] = file_path.stem.replace('_', ' ').replace('-', ' ').title()
        
        # Extract description from content after title
        lines = content.split('\n')
        description_lines = []
        found_title = False
        
        for line in lines:
            line = line.strip()
            if line.startswith('#') and not found_title:
                found_title = True
                continue
            elif line.startswith('#') and found_title:
                break
            elif found_title and line and not line.startswith('##'):
                description_lines.append(line)
            elif found_title and line.startswith('##'):
                break
        
        if description_lines:
            metadata['description'] = ' '.join(description_lines).strip()
        
        # Extract other common metadata
        metadata['last_updated'] = datetime.now().strftime("%Y-%m-%d")
        metadata['file_name'] = file_path.name
        
        # Look for existing metadata in content
        version_match = re.search(r'versão[:\s]+([0-9.]+)', content, re.IGNORECASE)
        if version_match:
            metadata['version'] = version_match.group(1)
        else:
            metadata['version'] = "1.0"
        
        author_match = re.search(r'autor[:\s]+(.+)', content, re.IGNORECASE)
        if author_match:
            metadata['author'] = author_match.group(1).strip()
        else:
            metadata['author'] = "Equipe de Desenvolvimento"
        
        return metadata
    
    def _apply_template_preserving_content(
        self, 
        original_content: str, 
        template: Template, 
        template_vars: Dict[str, str]
    ) -> str:
        """Apply template while preserving existing content sections."""
        try:
            # Extract existing sections
            existing_sections = self._extract_content_sections(original_content)
            
            # Merge existing content with template variables
            merged_vars = {}
            
            for placeholder, default_value in template.placeholders.items():
                if placeholder in existing_sections:
                    # Use existing content
                    merged_vars[placeholder] = existing_sections[placeholder]
                elif placeholder in template_vars:
                    # Use provided variable
                    merged_vars[placeholder] = template_vars[placeholder]
                else:
                    # Use default value
                    merged_vars[placeholder] = default_value
            
            # Override with any explicitly provided variables
            merged_vars.update(template_vars)
            
            return template.render(**merged_vars)
        except Exception as e:
            # If there's an error in content preservation, fall back to simple template rendering
            return template.render(**template_vars)
    
    def _extract_content_sections(self, content: str) -> Dict[str, str]:
        """Extract content sections from markdown document."""
        sections = {}
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            # Check for markdown headers
            header_match = re.match(r'^(#{1,6})\s+(.+)$', line.strip())
            if header_match:
                # Save previous section
                if current_section and current_content:
                    section_key = self._normalize_section_name(current_section)
                    sections[section_key] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = header_match.group(2).strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            section_key = self._normalize_section_name(current_section)
            sections[section_key] = '\n'.join(current_content).strip()
        
        return sections
    
    def _normalize_section_name(self, section_name: str) -> str:
        """Normalize section name to match template placeholders."""
        # Remove special characters and convert to lowercase
        normalized = re.sub(r'[^\w\s]', '', section_name.lower())
        # Replace spaces with underscores
        normalized = re.sub(r'\s+', '_', normalized)
        return normalized
    
    def _create_backup(self, file_path: Path, content: str) -> str:
        """Create backup of file before modification."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = file_path.with_suffix(f'.backup_{timestamp}{file_path.suffix}')
        
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return str(backup_path)
    
    def create_project_template_config(self, config_path: str = None) -> str:
        """Create a project-specific template configuration file."""
        if config_path is None:
            config_path = self.project_root / ".kiro" / "documentation" / "templates.json"
        
        config_path = Path(config_path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Default configuration
        config = {
            "custom_templates": [
                {
                    "name": "project_readme",
                    "doc_type": "readme",
                    "content": "# {{title}}\n\n{{description}}\n\n## Instalação\n\n{{installation}}\n\n## Uso\n\n{{usage}}\n\n## Contribuição\n\n{{contributing}}",
                    "placeholders": {
                        "title": "Nome do Projeto",
                        "description": "Descrição do projeto",
                        "installation": "Instruções de instalação",
                        "usage": "Instruções de uso",
                        "contributing": "Como contribuir"
                    }
                }
            ],
            "application_rules": {
                ".*README\\.md$": "readme",
                ".*/api/.*\\.md$": "api",
                ".*/docs/.*guide.*\\.md$": "user_guide",
                ".*/specs/.*requirements.*\\.md$": "requirements",
                ".*/specs/.*design.*\\.md$": "design",
                ".*/specs/.*tasks.*\\.md$": "tasks"
            }
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return str(config_path)
    
    def validate_template_application(self, file_path: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate if template can be applied to a file."""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {
                "valid": False,
                "errors": [f"File not found: {file_path}"],
                "warnings": []
            }
        
        errors = []
        warnings = []
        
        # Check if template exists
        template = self._get_template_for_type(doc_type)
        if not template:
            errors.append(f"No template available for document type: {doc_type}")
        
        # Check file permissions
        if not os.access(file_path, os.W_OK):
            errors.append(f"File is not writable: {file_path}")
        
        # Check file size (warn if very large)
        try:
            file_size = file_path.stat().st_size
            if file_size > 1024 * 1024:  # 1MB
                warnings.append(f"Large file ({file_size // 1024}KB) - template application may be slow")
        except Exception:
            warnings.append("Could not determine file size")
        
        # Check if file is binary
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                f.read(1024)  # Try to read first 1KB
        except UnicodeDecodeError:
            errors.append("File appears to be binary - cannot apply text template")
        except Exception as e:
            errors.append(f"Could not read file: {e}")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    def get_applicable_templates(self, file_path: str) -> List[Tuple[DocumentType, str]]:
        """Get list of templates that could be applied to a file."""
        file_path = Path(file_path)
        applicable = []
        
        # Check all available document types
        for doc_type in DocumentType:
            template = self._get_template_for_type(doc_type)
            if template:
                # Check if this type makes sense for the file
                confidence = self._calculate_template_confidence(file_path, doc_type)
                if confidence > 0:
                    applicable.append((doc_type, template.name, confidence))
        
        # Sort by confidence (highest first)
        applicable.sort(key=lambda x: x[2], reverse=True)
        
        return [(doc_type, template_name) for doc_type, template_name, _ in applicable]
    
    def _calculate_template_confidence(self, file_path: Path, doc_type: DocumentType) -> float:
        """Calculate confidence score for applying a template type to a file."""
        confidence = 0.0
        
        file_name = file_path.name.lower()
        parent_dir = file_path.parent.name.lower()
        
        # Filename-based confidence
        type_keywords = {
            DocumentType.README: ['readme', 'index'],
            DocumentType.API: ['api'],
            DocumentType.ARCHITECTURE: ['architecture', 'arch'],
            DocumentType.IMPLEMENTATION: ['implementation', 'impl'],
            DocumentType.USER_GUIDE: ['guide', 'manual'],
            DocumentType.TUTORIAL: ['tutorial', 'walkthrough'],
            DocumentType.TROUBLESHOOTING: ['troubleshoot', 'faq', 'problems'],
            DocumentType.REQUIREMENTS: ['requirements', 'req'],
            DocumentType.DESIGN: ['design'],
            DocumentType.TASKS: ['tasks', 'todo'],
            DocumentType.EXECUTIVE_REPORT: ['report', 'executive'],
            DocumentType.SUMMARY: ['summary', 'resumo'],
            DocumentType.ROADMAP: ['roadmap'],
            DocumentType.GUIDELINES: ['contributing', 'guidelines'],
            DocumentType.CHANGELOG: ['changelog', 'changes']
        }
        
        keywords = type_keywords.get(doc_type, [])
        for keyword in keywords:
            if keyword in file_name:
                confidence += 0.8
            if keyword in parent_dir:
                confidence += 0.4
        
        # Path-based confidence
        path_str = str(file_path).lower()
        if doc_type == DocumentType.API and 'api' in path_str:
            confidence += 0.6
        elif doc_type == DocumentType.USER_GUIDE and ('user' in path_str or 'guide' in path_str):
            confidence += 0.6
        elif doc_type == DocumentType.REQUIREMENTS and 'spec' in path_str:
            confidence += 0.5
        
        return min(confidence, 1.0)  # Cap at 1.0
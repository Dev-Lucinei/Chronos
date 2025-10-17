"""
Validation system for ensuring documentation quality and consistency.

This module provides the ValidationSystem class that validates documentation
against templates, checks links, verifies terminology consistency, and
assesses completeness.
"""

import re
import requests
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional, Any
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass
from datetime import datetime

from .models import DocumentInfo, DocumentType, ValidationStatus
from .template_engine import TemplateEngine


@dataclass
class ValidationIssue:
    """Represents a validation issue."""
    severity: str  # 'error', 'warning', 'info'
    message: str
    line_number: Optional[int] = None
    column: Optional[int] = None
    rule: Optional[str] = None


@dataclass
class ValidationReport:
    """Complete validation report for a document."""
    document_path: str
    validation_status: ValidationStatus
    score: float
    issues: List[ValidationIssue]
    checked_rules: List[str]
    timestamp: datetime
    
    def get_errors(self) -> List[ValidationIssue]:
        """Get all error-level issues."""
        return [issue for issue in self.issues if issue.severity == 'error']
    
    def get_warnings(self) -> List[ValidationIssue]:
        """Get all warning-level issues."""
        return [issue for issue in self.issues if issue.severity == 'warning']
    
    def get_info(self) -> List[ValidationIssue]:
        """Get all info-level issues."""
        return [issue for issue in self.issues if issue.severity == 'info']


@dataclass
class LinkValidationResult:
    """Result of link validation."""
    total_links: int
    valid_links: int
    broken_links: List[Tuple[str, str]]  # (link, reason)
    external_links: List[str]
    internal_links: List[str]


@dataclass
class TerminologyReport:
    """Report on terminology consistency."""
    total_terms: int
    consistent_terms: int
    inconsistent_terms: Dict[str, List[str]]  # term -> variations
    suggestions: Dict[str, str]  # variation -> preferred_term


class ValidationSystem:
    """System for validating documentation quality and consistency."""
    
    def __init__(self, project_root: str, template_engine: Optional[TemplateEngine] = None):
        """Initialize validation system."""
        self.project_root = Path(project_root)
        self.terminology_dict = self._load_terminology_dict()
        self.validation_rules = self._load_validation_rules()
        self.template_engine = template_engine or TemplateEngine()
    
    def _load_terminology_dict(self) -> Dict[str, Set[str]]:
        """Load project terminology dictionary."""
        # Default terminology for Agent Tools Toolkit
        return {
            "agent": {"agent", "AI agent", "intelligent agent"},
            "optimization": {"optimization", "optimisation"},
            "conversation": {"conversation", "chat", "dialogue"},
            "mcp": {"MCP", "Model Context Protocol"},
            "api": {"API", "Application Programming Interface"},
            "toolkit": {"toolkit", "tool kit", "tools"},
            "documentation": {"documentation", "docs"},
            "implementation": {"implementation", "impl"},
            "configuration": {"configuration", "config"},
            "validation": {"validation", "verification"},
            "template": {"template", "template engine"},
            "system": {"system", "framework"}
        }
    
    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules configuration."""
        return {
            "markdown": {
                "require_title": True,
                "require_sections": True,
                "max_line_length": 120,
                "require_toc_for_long_docs": True,
                "toc_threshold_lines": 100
            },
            "links": {
                "check_internal": True,
                "check_external": True,
                "timeout_seconds": 10,
                "allowed_external_domains": ["github.com", "docs.python.org", "stackoverflow.com"]
            },
            "content": {
                "min_content_length": 100,
                "require_examples": False,
                "check_spelling": False,
                "check_grammar": False
            },
            "structure": {
                "require_introduction": True,
                "require_conclusion": False,
                "max_heading_depth": 4
            }
        }
    
    def validate_document(self, doc_path: str, doc_type: Optional[DocumentType] = None) -> ValidationReport:
        """Validate a single document."""
        full_path = self.project_root / doc_path
        
        if not full_path.exists():
            return ValidationReport(
                document_path=doc_path,
                validation_status=ValidationStatus.ERROR,
                score=0.0,
                issues=[ValidationIssue("error", f"Document not found: {doc_path}")],
                checked_rules=[],
                timestamp=datetime.now()
            )
        
        try:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            return ValidationReport(
                document_path=doc_path,
                validation_status=ValidationStatus.ERROR,
                score=0.0,
                issues=[ValidationIssue("error", f"Could not read document: {e}")],
                checked_rules=[],
                timestamp=datetime.now()
            )
        
        issues = []
        checked_rules = []
        
        # Run validation checks
        issues.extend(self._validate_markdown_structure(content, checked_rules))
        issues.extend(self._validate_content_quality(content, checked_rules))
        issues.extend(self._validate_formatting(content, checked_rules))
        
        if doc_type:
            issues.extend(self._validate_document_type_specific(content, doc_type, checked_rules))
            # Add template conformance validation
            conformance_issues = self._validate_template_conformance(content, doc_type, checked_rules)
            issues.extend(conformance_issues)
        
        # Calculate score
        score = self._calculate_validation_score(issues, len(content))
        
        # Determine status
        error_count = len([i for i in issues if i.severity == 'error'])
        warning_count = len([i for i in issues if i.severity == 'warning'])
        
        if error_count > 0:
            status = ValidationStatus.ERROR
        elif warning_count > 0:
            status = ValidationStatus.WARNING
        else:
            status = ValidationStatus.VALID
        
        return ValidationReport(
            document_path=doc_path,
            validation_status=status,
            score=score,
            issues=issues,
            checked_rules=checked_rules,
            timestamp=datetime.now()
        )
    
    def _validate_markdown_structure(self, content: str, checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate markdown structure."""
        issues = []
        lines = content.split('\n')
        checked_rules.append("markdown_structure")
        
        # Check for title
        if self.validation_rules["markdown"]["require_title"]:
            if not any(line.strip().startswith('# ') for line in lines[:5]):
                issues.append(ValidationIssue(
                    "error", 
                    "Document should start with a title (# header)",
                    rule="require_title"
                ))
        
        # Check for sections
        if self.validation_rules["markdown"]["require_sections"]:
            headers = [line for line in lines if line.strip().startswith('#')]
            if len(headers) < 2:
                issues.append(ValidationIssue(
                    "warning",
                    "Document should have multiple sections",
                    rule="require_sections"
                ))
        
        # Check line length
        max_length = self.validation_rules["markdown"]["max_line_length"]
        for i, line in enumerate(lines, 1):
            if len(line) > max_length:
                issues.append(ValidationIssue(
                    "warning",
                    f"Line exceeds maximum length ({len(line)} > {max_length})",
                    line_number=i,
                    rule="max_line_length"
                ))
        
        # Check for TOC in long documents
        if (self.validation_rules["markdown"]["require_toc_for_long_docs"] and
            len(lines) > self.validation_rules["markdown"]["toc_threshold_lines"]):
            if not any("table of contents" in line.lower() or "toc" in line.lower() 
                      for line in lines[:20]):
                issues.append(ValidationIssue(
                    "info",
                    "Long document should include a table of contents",
                    rule="require_toc_for_long_docs"
                ))
        
        # Check heading depth
        max_depth = self.validation_rules["structure"]["max_heading_depth"]
        for i, line in enumerate(lines, 1):
            if line.strip().startswith('#'):
                depth = len(line) - len(line.lstrip('#'))
                if depth > max_depth:
                    issues.append(ValidationIssue(
                        "warning",
                        f"Heading depth too deep (level {depth}, max {max_depth})",
                        line_number=i,
                        rule="max_heading_depth"
                    ))
        
        return issues
    
    def _validate_content_quality(self, content: str, checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate content quality."""
        issues = []
        checked_rules.append("content_quality")
        
        # Check minimum content length
        min_length = self.validation_rules["content"]["min_content_length"]
        if len(content.strip()) < min_length:
            issues.append(ValidationIssue(
                "warning",
                f"Document content is too short ({len(content)} < {min_length} characters)",
                rule="min_content_length"
            ))
        
        # Check for introduction
        if self.validation_rules["structure"]["require_introduction"]:
            lines = content.split('\n')
            has_intro = False
            for line in lines[:20]:  # Check first 20 lines
                if any(word in line.lower() for word in ["introduction", "overview", "about"]):
                    has_intro = True
                    break
            
            if not has_intro:
                issues.append(ValidationIssue(
                    "info",
                    "Document should include an introduction or overview section",
                    rule="require_introduction"
                ))
        
        # Check for empty sections
        sections = self._extract_sections(content)
        for section_name, section_content in sections.items():
            if not section_content.strip():
                issues.append(ValidationIssue(
                    "warning",
                    f"Empty section: {section_name}",
                    rule="empty_sections"
                ))
        
        return issues
    
    def _validate_formatting(self, content: str, checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate formatting consistency."""
        issues = []
        checked_rules.append("formatting")
        
        lines = content.split('\n')
        
        # Check for consistent list formatting
        list_styles = set()
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('- '):
                list_styles.add('-')
            elif stripped.startswith('* '):
                list_styles.add('*')
            elif re.match(r'^\d+\. ', stripped):
                list_styles.add('numbered')
        
        if len(list_styles) > 2:  # Allow both unordered and numbered
            issues.append(ValidationIssue(
                "info",
                "Inconsistent list formatting styles used",
                rule="consistent_lists"
            ))
        
        # Check for proper code block formatting
        code_blocks = re.findall(r'```[\s\S]*?```', content)
        inline_code = re.findall(r'`[^`]+`', content)
        
        if '```' in content and len(code_blocks) * 2 != content.count('```'):
            issues.append(ValidationIssue(
                "error",
                "Unmatched code block delimiters (```)",
                rule="code_block_formatting"
            ))
        
        return issues
    
    def _validate_document_type_specific(self, content: str, doc_type: DocumentType, 
                                       checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate document type specific requirements."""
        issues = []
        checked_rules.append(f"document_type_{doc_type.value}")
        
        if doc_type == DocumentType.API:
            # API docs should have endpoints, examples
            if "endpoint" not in content.lower():
                issues.append(ValidationIssue(
                    "warning",
                    "API documentation should describe endpoints",
                    rule="api_endpoints"
                ))
            
            if "example" not in content.lower():
                issues.append(ValidationIssue(
                    "info",
                    "API documentation should include examples",
                    rule="api_examples"
                ))
        
        elif doc_type == DocumentType.USER_GUIDE:
            # User guides should have step-by-step instructions
            if not re.search(r'\d+\.\s', content):
                issues.append(ValidationIssue(
                    "info",
                    "User guide should include numbered steps",
                    rule="user_guide_steps"
                ))
        
        elif doc_type == DocumentType.REQUIREMENTS:
            # Requirements should have user stories and acceptance criteria
            if "user story" not in content.lower():
                issues.append(ValidationIssue(
                    "warning",
                    "Requirements document should include user stories",
                    rule="requirements_user_stories"
                ))
            
            if "acceptance criteria" not in content.lower():
                issues.append(ValidationIssue(
                    "warning",
                    "Requirements document should include acceptance criteria",
                    rule="requirements_acceptance_criteria"
                ))
        
        return issues
    
    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from content."""
        sections = {}
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            if line.strip().startswith('#'):
                # Save previous section
                if current_section and current_content:
                    sections[current_section] = '\n'.join(current_content).strip()
                
                # Start new section
                current_section = line.strip().lstrip('#').strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # Save last section
        if current_section and current_content:
            sections[current_section] = '\n'.join(current_content).strip()
        
        return sections
    
    def _calculate_validation_score(self, issues: List[ValidationIssue], content_length: int) -> float:
        """Calculate validation score based on issues and content quality."""
        base_score = 100.0
        
        # Deduct points for issues
        for issue in issues:
            if issue.severity == 'error':
                base_score -= 15
            elif issue.severity == 'warning':
                base_score -= 5
            elif issue.severity == 'info':
                base_score -= 1
        
        # Bonus for good content length
        if content_length > 1000:
            base_score += 5
        elif content_length > 500:
            base_score += 2
        
        return max(0.0, min(100.0, base_score))
    
    def check_links(self, document: str, doc_path: str = "") -> LinkValidationResult:
        """Check all links in a document."""
        # Find all markdown links
        link_pattern = r'\[([^\]]*)\]\(([^)]+)\)'
        links = re.findall(link_pattern, document)
        
        total_links = len(links)
        valid_links = 0
        broken_links = []
        external_links = []
        internal_links = []
        
        for link_text, link_url in links:
            if link_url.startswith(('http://', 'https://')):
                external_links.append(link_url)
                if self._check_external_link(link_url):
                    valid_links += 1
                else:
                    broken_links.append((link_url, "External link not accessible"))
            
            elif link_url.startswith(('mailto:', 'tel:')):
                # Skip special links
                valid_links += 1
            
            else:
                internal_links.append(link_url)
                if self._check_internal_link(link_url, doc_path):
                    valid_links += 1
                else:
                    broken_links.append((link_url, "Internal link target not found"))
        
        return LinkValidationResult(
            total_links=total_links,
            valid_links=valid_links,
            broken_links=broken_links,
            external_links=external_links,
            internal_links=internal_links
        )
    
    def _check_external_link(self, url: str) -> bool:
        """Check if external link is accessible."""
        if not self.validation_rules["links"]["check_external"]:
            return True
        
        try:
            timeout = self.validation_rules["links"]["timeout_seconds"]
            response = requests.head(url, timeout=timeout, allow_redirects=True)
            return response.status_code < 400
        except Exception:
            return False
    
    def _check_internal_link(self, link: str, current_doc_path: str) -> bool:
        """Check if internal link target exists."""
        if not self.validation_rules["links"]["check_internal"]:
            return True
        
        # Handle relative links
        if current_doc_path:
            current_dir = Path(current_doc_path).parent
            target_path = current_dir / link
        else:
            target_path = Path(link)
        
        # Check if target exists
        full_target_path = self.project_root / target_path
        return full_target_path.exists()
    
    def verify_terminology(self, content: str) -> TerminologyReport:
        """Verify terminology consistency."""
        total_terms = 0
        consistent_terms = 0
        inconsistent_terms = {}
        suggestions = {}
        
        # Check each term in the terminology dictionary
        for preferred_term, variations in self.terminology_dict.items():
            found_variations = []
            
            for variation in variations:
                # Case-insensitive search for whole words
                pattern = r'\b' + re.escape(variation) + r'\b'
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    found_variations.extend(matches)
                    total_terms += len(matches)
            
            if found_variations:
                # Check if all uses are consistent
                unique_variations = set(v.lower() for v in found_variations)
                if len(unique_variations) == 1:
                    consistent_terms += len(found_variations)
                else:
                    inconsistent_terms[preferred_term] = list(unique_variations)
                    # Suggest the most common variation or the preferred term
                    most_common = max(unique_variations, key=lambda x: 
                                    sum(1 for v in found_variations if v.lower() == x))
                    for variation in unique_variations:
                        if variation != most_common:
                            suggestions[variation] = most_common
        
        return TerminologyReport(
            total_terms=total_terms,
            consistent_terms=consistent_terms,
            inconsistent_terms=inconsistent_terms,
            suggestions=suggestions
        )
    
    def assess_completeness(self, doc_type: DocumentType, content: str) -> Dict[str, Any]:
        """Assess document completeness based on type."""
        completeness_score = 0.0
        missing_sections = []
        present_sections = []
        
        # Define required sections by document type
        required_sections = {
            DocumentType.API: ["overview", "endpoints", "authentication", "examples"],
            DocumentType.USER_GUIDE: ["introduction", "getting started", "examples"],
            DocumentType.REQUIREMENTS: ["introduction", "requirements", "glossary"],
            DocumentType.DESIGN: ["overview", "architecture", "components"],
            DocumentType.EXECUTIVE_REPORT: ["executive summary", "status", "next steps"]
        }
        
        if doc_type not in required_sections:
            return {
                "score": 100.0,
                "missing_sections": [],
                "present_sections": [],
                "assessment": "No specific requirements for this document type"
            }
        
        required = required_sections[doc_type]
        sections = self._extract_sections(content)
        section_names_lower = [name.lower() for name in sections.keys()]
        
        for required_section in required:
            found = any(required_section in section_name for section_name in section_names_lower)
            if found:
                present_sections.append(required_section)
                completeness_score += 100.0 / len(required)
            else:
                missing_sections.append(required_section)
        
        return {
            "score": completeness_score,
            "missing_sections": missing_sections,
            "present_sections": present_sections,
            "assessment": f"Document has {len(present_sections)}/{len(required)} required sections"
        }
    
    def _validate_template_conformance(self, content: str, doc_type: DocumentType, 
                                     checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate document conformance with its template."""
        issues = []
        checked_rules.append("template_conformance")
        
        try:
            conformance_result = self.template_engine.validate_template_conformance(content, doc_type)
            
            # Convert conformance errors to validation issues
            for error in conformance_result.get('errors', []):
                issues.append(ValidationIssue(
                    "error",
                    error,
                    rule="template_conformance"
                ))
            
            # Convert conformance warnings to validation issues
            for warning in conformance_result.get('warnings', []):
                issues.append(ValidationIssue(
                    "warning", 
                    warning,
                    rule="template_conformance"
                ))
            
            # Add info about conformance score if it's low
            conformance_score = conformance_result.get('conformance_score', 100.0)
            if conformance_score < 70:
                issues.append(ValidationIssue(
                    "warning",
                    f"Low template conformance score: {conformance_score:.1f}%",
                    rule="template_conformance_score"
                ))
            elif conformance_score < 50:
                issues.append(ValidationIssue(
                    "error",
                    f"Very low template conformance score: {conformance_score:.1f}%",
                    rule="template_conformance_score"
                ))
            
        except Exception as e:
            issues.append(ValidationIssue(
                "warning",
                f"Could not validate template conformance: {str(e)}",
                rule="template_conformance_error"
            ))
        
        return issues
    
    def validate_with_template_conformance(self, doc_path: str, doc_type: DocumentType) -> Dict[str, Any]:
        """Validate document including detailed template conformance analysis."""
        # Get standard validation report
        validation_report = self.validate_document(doc_path, doc_type)
        
        # Get detailed template conformance
        try:
            full_path = self.project_root / doc_path
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            conformance_result = self.template_engine.validate_template_conformance(content, doc_type)
            conformance_report = self.template_engine.generate_conformance_report(content, doc_type)
            
            return {
                'validation_report': validation_report,
                'conformance_result': conformance_result,
                'conformance_report': conformance_report,
                'overall_score': (validation_report.score + conformance_result['conformance_score']) / 2
            }
            
        except Exception as e:
            return {
                'validation_report': validation_report,
                'conformance_result': {'error': str(e)},
                'conformance_report': f"Error generating conformance report: {str(e)}",
                'overall_score': validation_report.score
            }
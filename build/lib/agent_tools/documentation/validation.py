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
from dataclasses import dataclass, field
from datetime import datetime

from .models import DocumentType, ValidationStatus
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
        return [issue for issue in self.issues if issue.severity == "error"]

    def get_warnings(self) -> List[ValidationIssue]:
        """Get all warning-level issues."""
        return [issue for issue in self.issues if issue.severity == "warning"]

    def get_info(self) -> List[ValidationIssue]:
        """Get all info-level issues."""
        return [issue for issue in self.issues if issue.severity == "info"]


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
    inconsistent_terms: Dict[str, Any]  # term -> {variations_found, counts, total_occurrences}
    suggestions: Dict[str, str]  # variation -> preferred_term
    consistency_score: float = 100.0
    term_usage_stats: Dict[str, Any] = field(default_factory=dict)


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
        # Default terminology for Agent Tools Toolkit (supporting Portuguese and English)
        return {
            "agent": {"agent", "AI agent", "intelligent agent", "agente", "agente de IA"},
            "optimization": {"optimization", "optimisation", "otimização", "otimizacao"},
            "conversation": {"conversation", "chat", "dialogue", "conversa", "diálogo", "dialogo"},
            "mcp": {"MCP", "Model Context Protocol", "Protocolo de Contexto do Modelo"},
            "api": {"API", "Application Programming Interface", "Interface de Programação"},
            "toolkit": {"toolkit", "tool kit", "tools", "conjunto de ferramentas", "ferramentas"},
            "documentation": {"documentation", "docs", "documentação", "documentacao"},
            "implementation": {"implementation", "impl", "implementação", "implementacao"},
            "configuration": {"configuration", "config", "configuração", "configuracao"},
            "validation": {
                "validation",
                "verification",
                "validação",
                "validacao",
                "verificação",
                "verificacao",
            },
            "template": {"template", "template engine", "modelo", "mecanismo de modelo"},
            "system": {"system", "framework", "sistema", "estrutura"},
            "requirements": {"requirements", "requisitos", "requerimentos"},
            "design": {"design", "projeto", "desenho"},
            "architecture": {"architecture", "arquitetura"},
            "component": {"component", "module", "componente", "módulo", "modulo"},
            "interface": {
                "interface",
                "UI",
                "user interface",
                "interface do usuário",
                "interface de usuário",
            },
            "database": {"database", "DB", "banco de dados", "base de dados"},
            "server": {"server", "servidor"},
            "client": {"client", "cliente"},
            "endpoint": {"endpoint", "route", "rota", "ponto de extremidade"},
            "authentication": {"authentication", "auth", "autenticação", "autenticacao"},
            "authorization": {"authorization", "authz", "autorização", "autorizacao"},
            "security": {"security", "segurança", "seguranca"},
            "performance": {"performance", "desempenho"},
            "scalability": {"scalability", "escalabilidade"},
            "maintainability": {"maintainability", "manutenibilidade"},
            "usability": {"usability", "usabilidade"},
            "accessibility": {"accessibility", "acessibilidade"},
            "testing": {"testing", "test", "teste", "testes"},
            "deployment": {"deployment", "deploy", "implantação", "implantacao"},
            "monitoring": {"monitoring", "monitoramento", "monitoração", "monitoracao"},
            "logging": {"logging", "log", "registro", "logs"},
            "error": {"error", "exception", "erro", "exceção", "excecao"},
            "warning": {"warning", "alert", "aviso", "alerta"},
            "success": {"success", "sucesso"},
            "failure": {"failure", "fail", "falha", "erro"},
        }

    def _load_validation_rules(self) -> Dict[str, Any]:
        """Load validation rules configuration."""
        return {
            "markdown": {
                "require_title": True,
                "require_sections": True,
                "max_line_length": 120,
                "require_toc_for_long_docs": True,
                "toc_threshold_lines": 100,
            },
            "links": {
                "check_internal": True,
                "check_external": True,
                "timeout_seconds": 10,
                "allowed_external_domains": ["github.com", "docs.python.org", "stackoverflow.com"],
            },
            "content": {
                "min_content_length": 100,
                "require_examples": False,
                "check_spelling": False,
                "check_grammar": False,
            },
            "structure": {
                "require_introduction": True,
                "require_conclusion": False,
                "max_heading_depth": 4,
            },
        }

    def validate_document(
        self, doc_path: str, doc_type: Optional[DocumentType] = None
    ) -> ValidationReport:
        """Validate a single document."""
        full_path = self.project_root / doc_path

        if not full_path.exists():
            return ValidationReport(
                document_path=doc_path,
                validation_status=ValidationStatus.ERROR,
                score=0.0,
                issues=[ValidationIssue("error", f"Document not found: {doc_path}")],
                checked_rules=[],
                timestamp=datetime.now(),
            )

        try:
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except Exception as e:
            return ValidationReport(
                document_path=doc_path,
                validation_status=ValidationStatus.ERROR,
                score=0.0,
                issues=[ValidationIssue("error", f"Could not read document: {e}")],
                checked_rules=[],
                timestamp=datetime.now(),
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
            conformance_issues = self._validate_template_conformance(
                content, doc_type, checked_rules
            )
            issues.extend(conformance_issues)

        # Calculate score
        score = self._calculate_validation_score(issues, len(content))

        # Determine status
        error_count = len([i for i in issues if i.severity == "error"])
        warning_count = len([i for i in issues if i.severity == "warning"])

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
            timestamp=datetime.now(),
        )

    def _validate_markdown_structure(
        self, content: str, checked_rules: List[str]
    ) -> List[ValidationIssue]:
        """Validate markdown structure."""
        issues = []
        lines = content.split("\n")
        checked_rules.append("markdown_structure")

        # Check for title
        if self.validation_rules["markdown"]["require_title"]:
            if not any(line.strip().startswith("# ") for line in lines[:5]):
                issues.append(
                    ValidationIssue(
                        "error",
                        "Document should start with a title (# header)",
                        rule="require_title",
                    )
                )

        # Check for sections
        if self.validation_rules["markdown"]["require_sections"]:
            headers = [line for line in lines if line.strip().startswith("#")]
            if len(headers) < 2:
                issues.append(
                    ValidationIssue(
                        "warning", "Document should have multiple sections", rule="require_sections"
                    )
                )

        # Check line length
        max_length = self.validation_rules["markdown"]["max_line_length"]
        for i, line in enumerate(lines, 1):
            if len(line) > max_length:
                issues.append(
                    ValidationIssue(
                        "warning",
                        f"Line exceeds maximum length ({len(line)} > {max_length})",
                        line_number=i,
                        rule="max_line_length",
                    )
                )

        # Check for TOC in long documents
        if (
            self.validation_rules["markdown"]["require_toc_for_long_docs"]
            and len(lines) > self.validation_rules["markdown"]["toc_threshold_lines"]
        ):
            if not any(
                "table of contents" in line.lower() or "toc" in line.lower() for line in lines[:20]
            ):
                issues.append(
                    ValidationIssue(
                        "info",
                        "Long document should include a table of contents",
                        rule="require_toc_for_long_docs",
                    )
                )

        # Check heading depth
        max_depth = self.validation_rules["structure"]["max_heading_depth"]
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("#"):
                depth = len(line) - len(line.lstrip("#"))
                if depth > max_depth:
                    issues.append(
                        ValidationIssue(
                            "warning",
                            f"Heading depth too deep (level {depth}, max {max_depth})",
                            line_number=i,
                            rule="max_heading_depth",
                        )
                    )

        return issues

    def _validate_content_quality(
        self, content: str, checked_rules: List[str]
    ) -> List[ValidationIssue]:
        """Validate content quality."""
        issues = []
        checked_rules.append("content_quality")

        # Check minimum content length
        min_length = self.validation_rules["content"]["min_content_length"]
        if len(content.strip()) < min_length:
            issues.append(
                ValidationIssue(
                    "warning",
                    f"Document content is too short ({len(content)} < {min_length} characters)",
                    rule="min_content_length",
                )
            )

        # Check for introduction
        if self.validation_rules["structure"]["require_introduction"]:
            lines = content.split("\n")
            has_intro = False
            for line in lines[:20]:  # Check first 20 lines
                if any(word in line.lower() for word in ["introduction", "overview", "about"]):
                    has_intro = True
                    break

            if not has_intro:
                issues.append(
                    ValidationIssue(
                        "info",
                        "Document should include an introduction or overview section",
                        rule="require_introduction",
                    )
                )

        # Check for empty sections
        sections = self._extract_sections(content)
        for section_name, section_content in sections.items():
            if not section_content.strip():
                issues.append(
                    ValidationIssue(
                        "warning", f"Empty section: {section_name}", rule="empty_sections"
                    )
                )

        return issues

    def _validate_formatting(self, content: str, checked_rules: List[str]) -> List[ValidationIssue]:
        """Validate formatting consistency."""
        issues = []
        checked_rules.append("formatting")

        lines = content.split("\n")

        # Check for consistent list formatting
        list_styles = set()
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("- "):
                list_styles.add("-")
            elif stripped.startswith("* "):
                list_styles.add("*")
            elif re.match(r"^\d+\. ", stripped):
                list_styles.add("numbered")

        if len(list_styles) > 2:  # Allow both unordered and numbered
            issues.append(
                ValidationIssue(
                    "info", "Inconsistent list formatting styles used", rule="consistent_lists"
                )
            )

        # Check for proper code block formatting
        code_blocks = re.findall(r"```[\s\S]*?```", content)

        if "```" in content and len(code_blocks) * 2 != content.count("```"):
            issues.append(
                ValidationIssue(
                    "error", "Unmatched code block delimiters (```)", rule="code_block_formatting"
                )
            )

        # Check for proper heading hierarchy
        heading_levels = []
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("#"):
                level = len(line) - len(line.lstrip("#"))
                heading_levels.append((level, i))

        # Validate heading hierarchy (no skipping levels)
        for i in range(1, len(heading_levels)):
            prev_level, _ = heading_levels[i - 1]
            curr_level, curr_line = heading_levels[i]

            if curr_level > prev_level + 1:
                issues.append(
                    ValidationIssue(
                        "warning",
                        f"Heading level jump from h{prev_level} to h{curr_level}",
                        line_number=curr_line,
                        rule="heading_hierarchy",
                    )
                )

        # Check for consistent emphasis formatting
        bold_styles = set()
        if "**" in content:
            bold_styles.add("**")
        if "__" in content:
            bold_styles.add("__")

        if len(bold_styles) > 1:
            issues.append(
                ValidationIssue(
                    "info",
                    "Inconsistent bold formatting (mix of ** and __)",
                    rule="consistent_emphasis",
                )
            )

        # Check for proper table formatting
        table_lines = [line for line in lines if "|" in line and line.strip().startswith("|")]
        if table_lines:
            # Check if tables have proper header separators
            for i, line in enumerate(lines):
                if "|" in line and line.strip().startswith("|"):
                    # Check if next line is a separator
                    if i + 1 < len(lines):
                        next_line = lines[i + 1].strip()
                        if "|" in next_line and "-" in next_line:
                            continue
                        elif "|" in lines[i + 1]:
                            # This might be a table without proper separator
                            issues.append(
                                ValidationIssue(
                                    "warning",
                                    "Table missing header separator line",
                                    line_number=i + 1,
                                    rule="table_formatting",
                                )
                            )
                            break

        # Check for trailing whitespace
        for i, line in enumerate(lines, 1):
            if line.endswith(" ") or line.endswith("\t"):
                issues.append(
                    ValidationIssue(
                        "info",
                        "Line has trailing whitespace",
                        line_number=i,
                        rule="trailing_whitespace",
                    )
                )

        # Check for multiple consecutive blank lines
        blank_line_count = 0
        for i, line in enumerate(lines, 1):
            if not line.strip():
                blank_line_count += 1
                if blank_line_count > 2:
                    issues.append(
                        ValidationIssue(
                            "info",
                            "Multiple consecutive blank lines",
                            line_number=i,
                            rule="excessive_blank_lines",
                        )
                    )
            else:
                blank_line_count = 0

        return issues

    def _validate_document_type_specific(
        self, content: str, doc_type: DocumentType, checked_rules: List[str]
    ) -> List[ValidationIssue]:
        """Validate document type specific requirements."""
        issues = []
        checked_rules.append(f"document_type_{doc_type.value}")

        if doc_type == DocumentType.API:
            # API docs should have endpoints, examples
            if "endpoint" not in content.lower():
                issues.append(
                    ValidationIssue(
                        "warning",
                        "API documentation should describe endpoints",
                        rule="api_endpoints",
                    )
                )

            if "example" not in content.lower():
                issues.append(
                    ValidationIssue(
                        "info", "API documentation should include examples", rule="api_examples"
                    )
                )

            # Check for authentication section
            if not any(
                word in content.lower() for word in ["authentication", "auth", "token", "key"]
            ):
                issues.append(
                    ValidationIssue(
                        "warning",
                        "API documentation should include authentication information",
                        rule="api_authentication",
                    )
                )

            # Check for error handling documentation
            if not any(word in content.lower() for word in ["error", "status code", "exception"]):
                issues.append(
                    ValidationIssue(
                        "info",
                        "API documentation should document error handling",
                        rule="api_error_handling",
                    )
                )

        elif doc_type == DocumentType.ARCHITECTURE:
            # Architecture docs should have components and diagrams
            if not any(word in content.lower() for word in ["component", "module", "service"]):
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Architecture documentation should describe components",
                        rule="architecture_components",
                    )
                )

            if not any(word in content.lower() for word in ["diagram", "mermaid", "flowchart"]):
                issues.append(
                    ValidationIssue(
                        "info",
                        "Architecture documentation should include diagrams",
                        rule="architecture_diagrams",
                    )
                )

        elif doc_type == DocumentType.USER_GUIDE:
            # User guides should have step-by-step instructions
            if not re.search(r"\d+\.\s", content):
                issues.append(
                    ValidationIssue(
                        "info", "User guide should include numbered steps", rule="user_guide_steps"
                    )
                )

            # Check for prerequisites section
            if "prerequisite" not in content.lower() and "requirement" not in content.lower():
                issues.append(
                    ValidationIssue(
                        "info",
                        "User guide should include prerequisites or requirements",
                        rule="user_guide_prerequisites",
                    )
                )

        elif doc_type == DocumentType.REQUIREMENTS:
            # Requirements should have user stories and acceptance criteria
            if "user story" not in content.lower() and "história de usuário" not in content.lower():
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Requirements document should include user stories",
                        rule="requirements_user_stories",
                    )
                )

            if (
                "acceptance criteria" not in content.lower()
                and "critérios de aceitação" not in content.lower()
            ):
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Requirements document should include acceptance criteria",
                        rule="requirements_acceptance_criteria",
                    )
                )

            # Check for EARS pattern compliance
            ears_patterns = ["SHALL", "DEVE", "WHEN", "QUANDO", "IF", "SE", "WHILE", "ENQUANTO"]
            if not any(pattern in content.upper() for pattern in ears_patterns):
                issues.append(
                    ValidationIssue(
                        "error",
                        "Requirements should follow EARS patterns (SHALL, WHEN, IF, WHILE)",
                        rule="requirements_ears_compliance",
                    )
                )

        elif doc_type == DocumentType.DESIGN:
            # Design docs should have architecture and components
            if not any(word in content.lower() for word in ["architecture", "arquitetura"]):
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Design document should include architecture section",
                        rule="design_architecture",
                    )
                )

            if not any(word in content.lower() for word in ["component", "interface", "modelo"]):
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Design document should describe components and interfaces",
                        rule="design_components",
                    )
                )

        elif doc_type == DocumentType.TASKS:
            # Task docs should have checkboxes and requirements references
            if not re.search(r"- \[[ x-]\]", content):
                issues.append(
                    ValidationIssue(
                        "error",
                        "Task document should use checkbox format (- [ ], - [x], - [-])",
                        rule="tasks_checkbox_format",
                    )
                )

            if "_Requisitos:" not in content and "_Requirements:" not in content:
                issues.append(
                    ValidationIssue(
                        "warning",
                        "Task items should reference requirements",
                        rule="tasks_requirements_reference",
                    )
                )

        return issues

    def _extract_sections(self, content: str) -> Dict[str, str]:
        """Extract sections from content."""
        sections = {}
        lines = content.split("\n")
        current_section = None
        current_content = []

        for line in lines:
            if line.strip().startswith("#"):
                # Save previous section
                if current_section and current_content:
                    sections[current_section] = "\n".join(current_content).strip()

                # Start new section
                current_section = line.strip().lstrip("#").strip()
                current_content = []
            else:
                if current_section:
                    current_content.append(line)

        # Save last section
        if current_section and current_content:
            sections[current_section] = "\n".join(current_content).strip()

        return sections

    def _calculate_validation_score(
        self, issues: List[ValidationIssue], content_length: int
    ) -> float:
        """Calculate validation score based on issues and content quality."""
        base_score = 100.0

        # Deduct points for issues
        for issue in issues:
            if issue.severity == "error":
                base_score -= 15
            elif issue.severity == "warning":
                base_score -= 5
            elif issue.severity == "info":
                base_score -= 1

        # Bonus for good content length
        if content_length > 1000:
            base_score += 5
        elif content_length > 500:
            base_score += 2

        return max(0.0, min(100.0, base_score))

    def check_links(self, document: str, doc_path: str = "") -> LinkValidationResult:
        """Check all links in a document."""
        # Find all markdown links and reference-style links
        link_pattern = r"\[([^\]]*)\]\(([^)]+)\)"
        ref_link_pattern = r"\[([^\]]*)\]\[([^\]]*)\]"
        ref_def_pattern = r"^\[([^\]]+)\]:\s*(.+)$"

        # Find direct links
        links = re.findall(link_pattern, document)

        # Find reference-style links and their definitions
        ref_links = re.findall(ref_link_pattern, document)
        ref_definitions = {}

        for line in document.split("\n"):
            ref_match = re.match(ref_def_pattern, line.strip())
            if ref_match:
                ref_id, ref_url = ref_match.groups()
                ref_definitions[ref_id.lower()] = ref_url.strip()

        # Resolve reference links
        for link_text, ref_id in ref_links:
            ref_key = ref_id.lower() if ref_id else link_text.lower()
            if ref_key in ref_definitions:
                links.append((link_text, ref_definitions[ref_key]))
            else:
                links.append((link_text, f"[UNRESOLVED_REF:{ref_id}]"))

        total_links = len(links)
        valid_links = 0
        broken_links = []
        external_links = []
        internal_links = []
        anchor_links = []

        for link_text, link_url in links:
            # Handle unresolved references
            if link_url.startswith("[UNRESOLVED_REF:"):
                broken_links.append((link_url, "Unresolved reference link"))
                continue

            # Handle anchor links (same document)
            if link_url.startswith("#"):
                anchor_links.append(link_url)
                if self._check_anchor_link(link_url, document):
                    valid_links += 1
                else:
                    broken_links.append((link_url, "Anchor target not found in document"))

            # Handle external links
            elif link_url.startswith(("http://", "https://")):
                external_links.append(link_url)
                if self._check_external_link(link_url):
                    valid_links += 1
                else:
                    broken_links.append((link_url, "External link not accessible"))

            # Handle special protocol links
            elif link_url.startswith(("mailto:", "tel:", "ftp:", "file:")):
                # Skip validation for special protocols but count as valid
                valid_links += 1

            # Handle internal links (relative paths)
            else:
                internal_links.append(link_url)
                # Check for anchor in internal link
                if "#" in link_url:
                    file_part, anchor_part = link_url.split("#", 1)
                    if self._check_internal_link(file_part, doc_path):
                        # Check if anchor exists in target file
                        if self._check_internal_anchor(file_part, anchor_part, doc_path):
                            valid_links += 1
                        else:
                            broken_links.append(
                                (link_url, f"Anchor '{anchor_part}' not found in target file")
                            )
                    else:
                        broken_links.append((link_url, "Internal link target file not found"))
                else:
                    if self._check_internal_link(link_url, doc_path):
                        valid_links += 1
                    else:
                        broken_links.append((link_url, "Internal link target not found"))

        return LinkValidationResult(
            total_links=total_links,
            valid_links=valid_links,
            broken_links=broken_links,
            external_links=external_links,
            internal_links=internal_links,
        )

    def _check_external_link(self, url: str) -> bool:
        """Check if external link is accessible."""
        if not self.validation_rules["links"]["check_external"]:
            return True

        try:
            timeout = self.validation_rules["links"]["timeout_seconds"]

            # Try HEAD request first (faster)
            try:
                response = requests.head(url, timeout=timeout, allow_redirects=True)
                if response.status_code < 400:
                    return True
                # If HEAD fails, try GET (some servers don't support HEAD)
                elif response.status_code == 405:  # Method Not Allowed
                    response = requests.get(url, timeout=timeout, allow_redirects=True, stream=True)
                    return response.status_code < 400
                else:
                    return False
            except requests.exceptions.RequestException:
                # If HEAD fails completely, try GET
                response = requests.get(url, timeout=timeout, allow_redirects=True, stream=True)
                return response.status_code < 400

        except requests.exceptions.Timeout:
            return False
        except requests.exceptions.ConnectionError:
            return False
        except requests.exceptions.RequestException:
            return False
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

        # Try different extensions if file doesn't exist
        if not full_target_path.exists():
            # Try with .md extension
            md_path = full_target_path.with_suffix(".md")
            if md_path.exists():
                return True

            # Try as directory with index.md
            index_path = full_target_path / "index.md"
            if index_path.exists():
                return True

            # Try README.md in directory
            readme_path = full_target_path / "README.md"
            if readme_path.exists():
                return True

        return full_target_path.exists()

    def _check_anchor_link(self, anchor: str, document_content: str) -> bool:
        """Check if anchor link target exists in the document."""
        # Remove the # prefix
        anchor_id = anchor[1:].lower()

        # Generate possible anchor targets from headers
        lines = document_content.split("\n")
        for line in lines:
            if line.strip().startswith("#"):
                # Extract header text and convert to anchor format
                header_text = line.strip().lstrip("#").strip()
                # Convert to anchor format (lowercase, spaces to hyphens, remove special chars)
                anchor_candidate = re.sub(r"[^\w\s-]", "", header_text.lower())
                anchor_candidate = re.sub(r"\s+", "-", anchor_candidate)

                if anchor_candidate == anchor_id:
                    return True

        return False

    def _check_internal_anchor(self, file_path: str, anchor: str, current_doc_path: str) -> bool:
        """Check if anchor exists in the target internal file."""
        try:
            # Resolve the target file path
            if current_doc_path:
                current_dir = Path(current_doc_path).parent
                target_path = current_dir / file_path
            else:
                target_path = Path(file_path)

            full_target_path = self.project_root / target_path

            # Try different file extensions if needed
            if not full_target_path.exists():
                md_path = full_target_path.with_suffix(".md")
                if md_path.exists():
                    full_target_path = md_path
                else:
                    return False

            # Read the target file and check for anchor
            with open(full_target_path, "r", encoding="utf-8", errors="ignore") as f:
                target_content = f.read()

            return self._check_anchor_link(f"#{anchor}", target_content)

        except Exception:
            return False

    def verify_terminology(self, content: str) -> TerminologyReport:
        """Verify terminology consistency."""
        total_terms = 0
        consistent_terms = 0
        inconsistent_terms = {}
        suggestions = {}
        term_usage_stats = {}

        # Check each term in the terminology dictionary
        for preferred_term, variations in self.terminology_dict.items():
            found_variations = []
            variation_counts = {}

            for variation in variations:
                # Case-insensitive search for whole words
                pattern = r"\b" + re.escape(variation) + r"\b"
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    found_variations.extend(matches)
                    variation_counts[variation.lower()] = len(matches)
                    total_terms += len(matches)

            if found_variations:
                # Store usage statistics
                term_usage_stats[preferred_term] = {
                    "total_occurrences": len(found_variations),
                    "variations_used": variation_counts,
                }

                # Check if all uses are consistent
                unique_variations = set(v.lower() for v in found_variations)
                if len(unique_variations) == 1:
                    consistent_terms += len(found_variations)
                else:
                    inconsistent_terms[preferred_term] = {
                        "variations_found": list(unique_variations),
                        "counts": variation_counts,
                        "total_occurrences": len(found_variations),
                    }

                    # Suggest the most common variation as the standard
                    most_common = max(
                        unique_variations,
                        key=lambda x: sum(1 for v in found_variations if v.lower() == x),
                    )

                    # Create suggestions for less common variations
                    for variation in unique_variations:
                        if variation != most_common:
                            suggestions[variation] = most_common

        # Calculate consistency score
        consistency_score = (consistent_terms / total_terms * 100) if total_terms > 0 else 100

        return TerminologyReport(
            total_terms=total_terms,
            consistent_terms=consistent_terms,
            inconsistent_terms=inconsistent_terms,
            suggestions=suggestions,
            consistency_score=consistency_score,
            term_usage_stats=term_usage_stats,
        )

    def assess_completeness(self, doc_type: DocumentType, content: str) -> Dict[str, Any]:
        """Assess document completeness based on type."""
        completeness_score = 0.0
        missing_sections = []
        present_sections = []

        # Define required sections by document type (supporting both English and Portuguese)
        required_sections = {
            DocumentType.API: [
                ("overview", ["overview", "visão geral", "introdução", "introduction"]),
                ("endpoints", ["endpoints", "api", "routes", "rotas"]),
                ("authentication", ["authentication", "autenticação", "auth"]),
                ("examples", ["examples", "exemplos", "samples"]),
            ],
            DocumentType.ARCHITECTURE: [
                ("overview", ["overview", "visão geral", "introdução", "introduction"]),
                ("components", ["components", "componentes", "modules", "módulos"]),
                ("data flow", ["data flow", "fluxo de dados", "process flow"]),
                ("technologies", ["technologies", "tecnologias", "tech stack"]),
            ],
            DocumentType.USER_GUIDE: [
                (
                    "introduction",
                    ["introduction", "introdução", "getting started", "primeiros passos"],
                ),
                ("steps", ["steps", "passos", "tutorial", "guide"]),
                ("examples", ["examples", "exemplos", "samples"]),
            ],
            DocumentType.REQUIREMENTS: [
                ("introduction", ["introduction", "introdução"]),
                ("glossary", ["glossary", "glossário", "terms", "termos"]),
                ("requirements", ["requirements", "requisitos", "user stories"]),
            ],
            DocumentType.DESIGN: [
                ("overview", ["overview", "visão geral", "introdução", "introduction"]),
                ("architecture", ["architecture", "arquitetura"]),
                ("components", ["components", "componentes", "interfaces"]),
                ("data models", ["data models", "modelos de dados", "models"]),
            ],
            DocumentType.TASKS: [
                ("overview", ["overview", "visão geral", "plano", "plan"]),
                ("tasks", ["tasks", "tarefas", "implementation", "implementação"]),
                ("timeline", ["timeline", "cronograma", "schedule"]),
            ],
            DocumentType.EXECUTIVE_REPORT: [
                ("executive summary", ["executive summary", "resumo executivo", "summary"]),
                ("status", ["status", "situação", "progress", "progresso"]),
                ("next steps", ["next steps", "próximos passos", "recommendations"]),
            ],
        }

        if doc_type not in required_sections:
            return {
                "score": 100.0,
                "missing_sections": [],
                "present_sections": [],
                "assessment": "No specific requirements for this document type",
            }

        required = required_sections[doc_type]
        sections = self._extract_sections(content)
        section_names_lower = [name.lower() for name in sections.keys()]

        for section_key, section_variants in required:
            found = False
            for section_name in section_names_lower:
                if any(variant in section_name for variant in section_variants):
                    found = True
                    break

            if found:
                present_sections.append(section_key)
                completeness_score += 100.0 / len(required)
            else:
                missing_sections.append(section_key)

        return {
            "score": completeness_score,
            "missing_sections": missing_sections,
            "present_sections": present_sections,
            "assessment": f"Document has {len(present_sections)}/{len(required)} required sections",
        }

    def _validate_template_conformance(
        self, content: str, doc_type: DocumentType, checked_rules: List[str]
    ) -> List[ValidationIssue]:
        """Validate document conformance with its template."""
        issues = []
        checked_rules.append("template_conformance")

        try:
            conformance_result = self.template_engine.validate_template_conformance(
                content, doc_type
            )

            # Convert conformance errors to validation issues
            for error in conformance_result.get("errors", []):
                issues.append(ValidationIssue("error", error, rule="template_conformance"))

            # Convert conformance warnings to validation issues
            for warning in conformance_result.get("warnings", []):
                issues.append(ValidationIssue("warning", warning, rule="template_conformance"))

            # Add info about conformance score if it's low
            conformance_score = conformance_result.get("conformance_score", 100.0)
            if conformance_score < 70:
                issues.append(
                    ValidationIssue(
                        "warning",
                        f"Low template conformance score: {conformance_score:.1f}%",
                        rule="template_conformance_score",
                    )
                )
            elif conformance_score < 50:
                issues.append(
                    ValidationIssue(
                        "error",
                        f"Very low template conformance score: {conformance_score:.1f}%",
                        rule="template_conformance_score",
                    )
                )

        except Exception as e:
            issues.append(
                ValidationIssue(
                    "warning",
                    f"Could not validate template conformance: {str(e)}",
                    rule="template_conformance_error",
                )
            )

        return issues

    def validate_with_template_conformance(
        self, doc_path: str, doc_type: DocumentType
    ) -> Dict[str, Any]:
        """Validate document including detailed template conformance analysis."""
        # Get standard validation report
        validation_report = self.validate_document(doc_path, doc_type)

        # Get detailed template conformance
        try:
            full_path = self.project_root / doc_path
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            conformance_result = self.template_engine.validate_template_conformance(
                content, doc_type
            )
            conformance_report = self.template_engine.generate_conformance_report(content, doc_type)

            return {
                "validation_report": validation_report,
                "conformance_result": conformance_result,
                "conformance_report": conformance_report,
                "overall_score": (validation_report.score + conformance_result["conformance_score"])
                / 2,
            }

        except Exception as e:
            return {
                "validation_report": validation_report,
                "conformance_result": {"error": str(e)},
                "conformance_report": f"Error generating conformance report: {str(e)}",
                "overall_score": validation_report.score,
            }

    def generate_link_validation_report(self, doc_path: str) -> Dict[str, Any]:
        """Generate a comprehensive link validation report for a document."""
        try:
            full_path = self.project_root / doc_path
            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            link_result = self.check_links(content, doc_path)

            # Generate detailed report
            report = {
                "document_path": doc_path,
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total_links": link_result.total_links,
                    "valid_links": link_result.valid_links,
                    "broken_links": len(link_result.broken_links),
                    "success_rate": (link_result.valid_links / link_result.total_links * 100)
                    if link_result.total_links > 0
                    else 100,
                },
                "link_categories": {
                    "external_links": len(link_result.external_links),
                    "internal_links": len(link_result.internal_links),
                    "anchor_links": len(
                        [link for link in link_result.internal_links if link.startswith("#")]
                    ),
                },
                "broken_links_details": [
                    {
                        "url": url,
                        "reason": reason,
                        "type": "external"
                        if url.startswith(("http://", "https://"))
                        else "internal",
                    }
                    for url, reason in link_result.broken_links
                ],
                "recommendations": [],
            }

            # Generate recommendations
            if link_result.broken_links:
                report["recommendations"].append(
                    f"Fix {len(link_result.broken_links)} broken links to improve document quality"
                )

            if len(link_result.external_links) > 10:
                report["recommendations"].append(
                    "Consider reducing external dependencies or adding fallback documentation"
                )

            if report["summary"]["success_rate"] < 90:
                report["recommendations"].append(
                    "Link success rate is below 90%. Review and fix broken links."
                )

            if not report["recommendations"]:
                report["recommendations"].append("All links are working correctly!")

            return report

        except Exception as e:
            return {
                "document_path": doc_path,
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "summary": {
                    "total_links": 0,
                    "valid_links": 0,
                    "broken_links": 0,
                    "success_rate": 0,
                },
            }

    def batch_validate_links(self, doc_paths: List[str]) -> Dict[str, Any]:
        """Validate links across multiple documents and generate consolidated report."""
        results = {}
        total_links = 0
        total_valid = 0
        total_broken = 0
        all_broken_links = []

        for doc_path in doc_paths:
            try:
                result = self.generate_link_validation_report(doc_path)
                results[doc_path] = result

                if "summary" in result:
                    total_links += result["summary"]["total_links"]
                    total_valid += result["summary"]["valid_links"]
                    total_broken += result["summary"]["broken_links"]

                    if "broken_links_details" in result:
                        for broken_link in result["broken_links_details"]:
                            broken_link["document"] = doc_path
                            all_broken_links.append(broken_link)

            except Exception as e:
                results[doc_path] = {"error": str(e)}

        # Generate consolidated report
        consolidated_report = {
            "timestamp": datetime.now().isoformat(),
            "documents_checked": len(doc_paths),
            "overall_summary": {
                "total_links": total_links,
                "valid_links": total_valid,
                "broken_links": total_broken,
                "success_rate": (total_valid / total_links * 100) if total_links > 0 else 100,
            },
            "broken_links_by_type": {
                "external": len([link for link in all_broken_links if link["type"] == "external"]),
                "internal": len([link for link in all_broken_links if link["type"] == "internal"]),
            },
            "most_common_issues": self._analyze_common_link_issues(all_broken_links),
            "individual_results": results,
            "recommendations": [],
        }

        # Generate consolidated recommendations
        if total_broken > 0:
            consolidated_report["recommendations"].append(
                f"Fix {total_broken} broken links across {len(doc_paths)} documents"
            )

        if consolidated_report["overall_summary"]["success_rate"] < 95:
            consolidated_report["recommendations"].append(
                "Overall link success rate is below 95%. Consider implementing link checking in CI/CD"
            )

        return consolidated_report

    def _analyze_common_link_issues(
        self, broken_links: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Analyze common patterns in broken links."""
        issue_patterns = {}

        for link in broken_links:
            reason = link["reason"]
            if reason in issue_patterns:
                issue_patterns[reason] += 1
            else:
                issue_patterns[reason] = 1

        # Sort by frequency
        sorted_issues = sorted(issue_patterns.items(), key=lambda x: x[1], reverse=True)

        return [
            {"issue": issue, "count": count, "percentage": (count / len(broken_links) * 100)}
            for issue, count in sorted_issues[:5]  # Top 5 issues
        ]

    def load_custom_terminology(self, terminology_file: str) -> bool:
        """Load custom terminology dictionary from file."""
        try:
            terminology_path = self.project_root / terminology_file
            if terminology_path.exists():
                import json

                with open(terminology_path, "r", encoding="utf-8") as f:
                    custom_terms = json.load(f)

                # Merge with existing terminology
                for term, variations in custom_terms.items():
                    if term in self.terminology_dict:
                        # Merge variations
                        self.terminology_dict[term].update(set(variations))
                    else:
                        # Add new term
                        self.terminology_dict[term] = set(variations)

                return True
        except Exception:
            pass

        return False

    def save_terminology_dictionary(self, output_file: str) -> bool:
        """Save current terminology dictionary to file."""
        try:
            output_path = self.project_root / output_file

            # Convert sets to lists for JSON serialization
            serializable_dict = {
                term: list(variations) for term, variations in self.terminology_dict.items()
            }

            import json

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(serializable_dict, f, indent=2, ensure_ascii=False)

            return True
        except Exception:
            return False

    def add_terminology_rule(self, preferred_term: str, variations: List[str]) -> None:
        """Add or update a terminology rule."""
        if preferred_term in self.terminology_dict:
            self.terminology_dict[preferred_term].update(set(variations))
        else:
            self.terminology_dict[preferred_term] = set(variations)

    def generate_terminology_report(self, content: str) -> str:
        """Generate a human-readable terminology consistency report."""
        report = self.verify_terminology(content)

        lines = [
            "# Relatório de Consistência Terminológica",
            "",
            f"**Score de Consistência:** {report.consistency_score:.1f}%",
            f"**Termos Totais:** {report.total_terms}",
            f"**Termos Consistentes:** {report.consistent_terms}",
            f"**Termos Inconsistentes:** {len(report.inconsistent_terms)}",
            "",
        ]

        if report.inconsistent_terms:
            lines.extend(["## ⚠️ Inconsistências Encontradas", ""])

            for term, details in report.inconsistent_terms.items():
                lines.append(f"### {term}")
                lines.append(f"**Ocorrências totais:** {details['total_occurrences']}")
                lines.append("**Variações encontradas:**")

                for variation, count in details["counts"].items():
                    lines.append(f"- `{variation}`: {count} ocorrências")

                lines.append("")

        if report.suggestions:
            lines.extend(["## 💡 Sugestões de Padronização", ""])

            for variation, suggestion in report.suggestions.items():
                lines.append(f"- Substituir `{variation}` por `{suggestion}`")

            lines.append("")

        if report.term_usage_stats:
            lines.extend(["## 📊 Estatísticas de Uso", ""])

            # Sort by usage frequency
            sorted_stats = sorted(
                report.term_usage_stats.items(),
                key=lambda x: x[1]["total_occurrences"],
                reverse=True,
            )

            for term, stats in sorted_stats[:10]:  # Top 10 most used terms
                lines.append(f"- **{term}**: {stats['total_occurrences']} ocorrências")

        if report.consistency_score >= 95:
            lines.extend(
                ["", "## ✅ Conclusão", "", "A terminologia está altamente consistente. Parabéns!"]
            )
        elif report.consistency_score >= 80:
            lines.extend(
                [
                    "",
                    "## 🔧 Conclusão",
                    "",
                    "A terminologia está razoavelmente consistente, mas há espaço para melhorias.",
                    "Considere padronizar os termos inconsistentes identificados.",
                ]
            )
        else:
            lines.extend(
                [
                    "",
                    "## ❌ Conclusão",
                    "",
                    "A terminologia precisa de atenção significativa.",
                    "Recomenda-se revisar e padronizar os termos para melhorar a consistência.",
                ]
            )

        return "\n".join(lines)

    def batch_terminology_analysis(self, doc_paths: List[str]) -> Dict[str, Any]:
        """Analyze terminology consistency across multiple documents."""
        results = {}
        all_terms = 0
        all_consistent = 0
        global_inconsistencies = {}
        global_suggestions = {}

        for doc_path in doc_paths:
            try:
                full_path = self.project_root / doc_path
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()

                report = self.verify_terminology(content)
                results[doc_path] = {
                    "consistency_score": report.consistency_score,
                    "total_terms": report.total_terms,
                    "consistent_terms": report.consistent_terms,
                    "inconsistent_count": len(report.inconsistent_terms),
                    "inconsistent_terms": report.inconsistent_terms,
                }

                all_terms += report.total_terms
                all_consistent += report.consistent_terms

                # Aggregate inconsistencies
                for term, details in report.inconsistent_terms.items():
                    if term not in global_inconsistencies:
                        global_inconsistencies[term] = {
                            "documents": [],
                            "total_occurrences": 0,
                            "variations": set(),
                        }

                    global_inconsistencies[term]["documents"].append(doc_path)
                    global_inconsistencies[term]["total_occurrences"] += details[
                        "total_occurrences"
                    ]
                    global_inconsistencies[term]["variations"].update(details["variations_found"])

                # Aggregate suggestions
                global_suggestions.update(report.suggestions)

            except Exception as e:
                results[doc_path] = {"error": str(e)}

        # Calculate global consistency score
        global_score = (all_consistent / all_terms * 100) if all_terms > 0 else 100

        return {
            "timestamp": datetime.now().isoformat(),
            "documents_analyzed": len(doc_paths),
            "global_summary": {
                "total_terms": all_terms,
                "consistent_terms": all_consistent,
                "consistency_score": global_score,
                "documents_with_issues": len(
                    [
                        r
                        for r in results.values()
                        if "inconsistent_count" in r and r["inconsistent_count"] > 0
                    ]
                ),
            },
            "most_problematic_terms": sorted(
                [
                    (term, len(details["documents"]), details["total_occurrences"])
                    for term, details in global_inconsistencies.items()
                ],
                key=lambda x: x[2],
                reverse=True,
            )[:10],
            "global_suggestions": global_suggestions,
            "individual_results": results,
        }

"""
Content organizer for analyzing and categorizing existing documentation.

This module provides the ContentOrganizer class that scans existing documentation,
categorizes content, identifies duplicates, and creates migration plans.
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import hashlib

from .models import (
    DocumentInfo,
    DocumentationInventory,
    MigrationPlan,
    DocumentType,
    CategoryType,
    ValidationStatus,
)


class ContentOrganizer:
    """Analyzes and organizes existing documentation."""

    def __init__(self, project_root: str):
        """Initialize with project root directory."""
        self.project_root = Path(project_root)
        self.supported_extensions = {".md", ".txt", ".rst", ".html"}
        self.ignore_patterns = {
            r"\.git.*",
            r"\.pytest_cache.*",
            r"__pycache__.*",
            r"\.venv.*",
            r"venv.*",
            r"node_modules.*",
            r"\.optimization_cache.*",
        }

    def analyze_existing_docs(self) -> DocumentationInventory:
        """Scan and analyze all existing documentation."""
        inventory = DocumentationInventory()

        # Scan all files in project
        for file_path in self._scan_files():
            try:
                doc_info = self._analyze_file(file_path)
                if doc_info:
                    inventory.add_document(doc_info)
            except Exception as e:
                print(f"Warning: Could not analyze {file_path}: {e}")

        return inventory

    def _scan_files(self) -> List[Path]:
        """Scan project for documentation files."""
        files = []

        for root, dirs, filenames in os.walk(self.project_root):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if not self._should_ignore(d)]

            for filename in filenames:
                file_path = Path(root) / filename

                # Check if file should be processed
                if (
                    file_path.suffix.lower() in self.supported_extensions
                    and not self._should_ignore(str(file_path.relative_to(self.project_root)))
                ):
                    files.append(file_path)

        return files

    def _should_ignore(self, path: str) -> bool:
        """Check if path should be ignored."""
        for pattern in self.ignore_patterns:
            if re.match(pattern, path):
                return True
        return False

    def _analyze_file(self, file_path: Path) -> Optional[DocumentInfo]:
        """Analyze a single file and extract information."""
        try:
            # Get file stats
            stat = file_path.stat()
            size = stat.st_size
            last_modified = datetime.fromtimestamp(stat.st_mtime)

            # Read file content for analysis
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()

            # Extract title
            title = self._extract_title(content, file_path.name)

            # Determine document type and category
            doc_type = self._determine_document_type(file_path, content)
            category = self._determine_category(file_path, doc_type, content)

            # Calculate quality score
            quality_score = self._calculate_quality_score(content, file_path)

            # Extract dependencies (links to other files)
            dependencies = self._extract_dependencies(content)

            return DocumentInfo(
                path=str(file_path.relative_to(self.project_root)),
                title=title,
                doc_type=doc_type,
                category=category,
                last_modified=last_modified,
                size=size,
                quality_score=quality_score,
                dependencies=tuple(dependencies),
                validation_status=ValidationStatus.NOT_VALIDATED,
            )

        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
            return None

    def _extract_title(self, content: str, filename: str) -> str:
        """Extract title from document content."""
        lines = content.split("\n")

        # Look for markdown h1 title
        for line in lines[:10]:  # Check first 10 lines
            line = line.strip()
            if line.startswith("# "):
                title = line[2:].strip()
                # Clean up common prefixes in Portuguese
                title = re.sub(
                    r"^(Documento de |Especificação de |Guia de |Manual de |Relatório de )",
                    "",
                    title,
                    flags=re.IGNORECASE,
                )
                return title

        # Look for HTML title
        title_match = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE)
        if title_match:
            return title_match.group(1).strip()

        # Look for common title patterns in Portuguese documents
        title_patterns = [
            r"^(?:título|title):\s*(.+)$",
            r"^(?:nome|name):\s*(.+)$",
            r"^\*\*(.+)\*\*$",  # Bold text as title
        ]

        for line in lines[:15]:
            line = line.strip()
            for pattern in title_patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    return match.group(1).strip()

        # Use filename as fallback with better Portuguese formatting
        title = filename.replace("_", " ").replace("-", " ").rsplit(".", 1)[0]
        # Capitalize properly for Portuguese
        return " ".join(word.capitalize() for word in title.split())

    def _determine_document_type(self, file_path: Path, content: str) -> DocumentType:
        """Determine document type based on path and content."""
        filename = file_path.name.lower()
        path_str = str(file_path).lower()
        content_lower = content.lower()

        # Check filename patterns (English and Portuguese)
        if "readme" in filename or "leiame" in filename:
            return DocumentType.README
        if "changelog" in filename or "mudanças" in filename or "alterações" in filename:
            return DocumentType.CHANGELOG
        if (
            "requirements" in filename
            or "requirement" in filename
            or "requisitos" in filename
            or "requisito" in filename
        ):
            return DocumentType.REQUIREMENTS
        if "design" in filename or "projeto" in filename:
            return DocumentType.DESIGN
        if (
            "tasks" in filename
            or "task" in filename
            or "tarefas" in filename
            or "tarefa" in filename
        ):
            return DocumentType.TASKS
        if "api" in filename or "api" in path_str:
            return DocumentType.API
        if "architecture" in filename or "arch" in filename or "arquitetura" in filename:
            return DocumentType.ARCHITECTURE
        if (
            "guide" in filename
            or "tutorial" in filename
            or "guia" in filename
            or "manual" in filename
        ):
            if "user" in filename or "usuario" in filename or "usuário" in filename:
                return DocumentType.USER_GUIDE
            return DocumentType.TUTORIAL
        if (
            "troubleshoot" in filename
            or "faq" in filename
            or "solução" in filename
            or "problemas" in filename
        ):
            return DocumentType.TROUBLESHOOTING
        if "roadmap" in filename or "roteiro" in filename:
            return DocumentType.ROADMAP
        if "template" in filename or "modelo" in filename:
            return DocumentType.TEMPLATES
        if (
            "guideline" in filename
            or "contributing" in filename
            or "diretrizes" in filename
            or "contribuição" in filename
        ):
            return DocumentType.GUIDELINES

        # Check content patterns (English and Portuguese)
        if (
            "api reference" in content_lower
            or "endpoint" in content_lower
            or "referência da api" in content_lower
            or "referencia da api" in content_lower
        ):
            return DocumentType.API
        if (
            ("user story" in content_lower and "acceptance criteria" in content_lower)
            or (
                "história de usuário" in content_lower and "critérios de aceitação" in content_lower
            )
            or (
                "historia de usuario" in content_lower and "criterios de aceitacao" in content_lower
            )
        ):
            return DocumentType.REQUIREMENTS
        if ("architecture" in content_lower and "component" in content_lower) or (
            "arquitetura" in content_lower
            and ("componente" in content_lower or "módulo" in content_lower)
        ):
            return DocumentType.ARCHITECTURE
        if ("implementation plan" in content_lower or "task list" in content_lower) or (
            "plano de implementação" in content_lower or "lista de tarefas" in content_lower
        ):
            return DocumentType.TASKS
        if ("executive summary" in content_lower or "status report" in content_lower) or (
            "resumo executivo" in content_lower or "relatório de status" in content_lower
        ):
            return DocumentType.EXECUTIVE_REPORT
        if ("how to" in content_lower or "step by step" in content_lower) or (
            "como fazer" in content_lower or "passo a passo" in content_lower
        ):
            return DocumentType.USER_GUIDE

        return DocumentType.MISC

    def _determine_category(
        self, file_path: Path, doc_type: DocumentType, content: str
    ) -> CategoryType:
        """Determine document category."""
        path_str = str(file_path).lower()

        # Check path-based categorization
        if "/docs/technical/" in path_str or "/technical/" in path_str:
            return CategoryType.TECHNICAL
        elif "/docs/user/" in path_str or "/user/" in path_str:
            return CategoryType.USER
        elif "/docs/specs/" in path_str or "/specs/" in path_str or "/.kiro/specs/" in path_str:
            return CategoryType.SPECS
        elif "/docs/executive/" in path_str or "/executive/" in path_str:
            return CategoryType.EXECUTIVE
        elif "/docs/contributing/" in path_str or "/contributing/" in path_str:
            return CategoryType.CONTRIBUTING

        # Type-based categorization
        if doc_type in [DocumentType.API, DocumentType.ARCHITECTURE, DocumentType.IMPLEMENTATION]:
            return CategoryType.TECHNICAL
        elif doc_type in [
            DocumentType.USER_GUIDE,
            DocumentType.TUTORIAL,
            DocumentType.TROUBLESHOOTING,
        ]:
            return CategoryType.USER
        elif doc_type in [DocumentType.REQUIREMENTS, DocumentType.DESIGN, DocumentType.TASKS]:
            return CategoryType.SPECS
        elif doc_type in [
            DocumentType.EXECUTIVE_REPORT,
            DocumentType.SUMMARY,
            DocumentType.ROADMAP,
        ]:
            return CategoryType.EXECUTIVE
        elif doc_type in [DocumentType.GUIDELINES, DocumentType.TEMPLATES, DocumentType.PROCESSES]:
            return CategoryType.CONTRIBUTING

        return CategoryType.MISC

    def _calculate_quality_score(self, content: str, file_path: Path) -> float:
        """Calculate a quality score for the document."""
        score = 0.0
        content_lower = content.lower()

        # Length score (0-20 points)
        length = len(content)
        if length > 1000:
            score += 20
        elif length > 500:
            score += 15
        elif length > 200:
            score += 10
        elif length > 50:
            score += 5

        # Structure score (0-30 points)
        lines = content.split("\n")
        has_title = any(line.strip().startswith("#") for line in lines[:5])
        has_sections = len([line for line in lines if line.strip().startswith("#")]) > 1
        has_lists = any(
            "- " in line or "* " in line or re.match(r"^\d+\.", line.strip()) for line in lines
        )

        if has_title:
            score += 10
        if has_sections:
            score += 10
        if has_lists:
            score += 10

        # Content quality score (0-30 points) - improved for Portuguese
        # Count sentences using both . and ! and ? as delimiters
        sentences = len([s for s in re.split(r"[.!?]", content) if len(s.strip()) > 10])
        if sentences > 20:
            score += 30
        elif sentences > 10:
            score += 20
        elif sentences > 5:
            score += 10

        # Portuguese-specific quality indicators (0-10 points)
        portuguese_indicators = [
            "objetivo",
            "descrição",
            "implementação",
            "requisitos",
            "funcionalidade",
            "exemplo",
            "configuração",
            "instalação",
            "uso",
            "documentação",
        ]
        indicator_count = sum(
            1 for indicator in portuguese_indicators if indicator in content_lower
        )
        if indicator_count >= 3:
            score += 10
        elif indicator_count >= 2:
            score += 7
        elif indicator_count >= 1:
            score += 4

        # Formatting score (0-20 points)
        has_code_blocks = "```" in content or "    " in content
        has_links = "[" in content and "](" in content
        has_emphasis = "*" in content or "_" in content
        has_tables = "|" in content and "---" in content

        if has_code_blocks:
            score += 6
        if has_links:
            score += 6
        if has_emphasis:
            score += 4
        if has_tables:
            score += 4

        return min(score, 100.0)

    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract file dependencies from content."""
        dependencies = []

        # Find markdown links to local files
        link_pattern = r"\[.*?\]\(([^)]+)\)"
        for match in re.finditer(link_pattern, content):
            link = match.group(1)
            if not link.startswith(("http://", "https://", "mailto:", "#")):
                # Clean up the link
                link = link.split("#")[0]  # Remove anchors
                if link:
                    dependencies.append(link)

        # Find relative file references (improved for Portuguese filenames)
        file_pattern = r"(?:\.\/|\.\.\/|[a-zA-Z0-9_\-àáâãäéêëíîïóôõöúûüç]+\/)*[a-zA-Z0-9_\-àáâãäéêëíîïóôõöúûüç]+\.[a-zA-Z]{2,4}"
        for match in re.finditer(file_pattern, content):
            file_ref = match.group(0)
            if file_ref.endswith((".md", ".txt", ".rst", ".html", ".pdf", ".doc", ".docx")):
                dependencies.append(file_ref)

        # Find references to other documents in Portuguese
        doc_ref_patterns = [
            r"(?:veja|consulte|ver)\s+(?:o\s+)?(?:documento|arquivo|spec|especificação)\s+([^\s\.,;]+)",
            r"(?:conforme|segundo)\s+(?:descrito\s+em\s+)?([^\s\.,;]+\.(?:md|txt|rst|html))",
            r"#\[\[file:([^\]]+)\]\]",  # Kiro file references
        ]

        for pattern in doc_ref_patterns:
            for match in re.finditer(pattern, content, re.IGNORECASE):
                ref = match.group(1)
                if ref and not ref.startswith(("http://", "https://")):
                    dependencies.append(ref)

        return list(set(dependencies))  # Remove duplicates

    def analyze_content_language(self, content: str) -> str:
        """Analyze the primary language of the document content."""
        content_lower = content.lower()

        # Portuguese indicators
        portuguese_words = [
            "documentação",
            "implementação",
            "configuração",
            "instalação",
            "descrição",
            "funcionalidade",
            "requisitos",
            "especificação",
            "usuário",
            "sistema",
            "projeto",
            "desenvolvimento",
            "código",
            "exemplo",
            "tutorial",
            "guia",
            "manual",
            "relatório",
        ]

        # English indicators
        english_words = [
            "documentation",
            "implementation",
            "configuration",
            "installation",
            "description",
            "functionality",
            "requirements",
            "specification",
            "user",
            "system",
            "project",
            "development",
            "code",
            "example",
            "tutorial",
            "guide",
            "manual",
            "report",
        ]

        pt_count = sum(1 for word in portuguese_words if word in content_lower)
        en_count = sum(1 for word in english_words if word in content_lower)

        if pt_count > en_count:
            return "pt-br"
        elif en_count > pt_count:
            return "en"
        else:
            return "unknown"

    def identify_duplicates(self, inventory: DocumentationInventory) -> List[List[DocumentInfo]]:
        """Identify potential duplicate documents."""
        duplicates = []
        all_docs = inventory.get_all_documents()

        # Group by content hash for exact duplicates
        content_hashes = {}
        for doc in all_docs:
            try:
                file_path = self.project_root / doc.path
                if file_path.exists():
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    content_hash = hashlib.md5(content.encode()).hexdigest()

                    if content_hash not in content_hashes:
                        content_hashes[content_hash] = []
                    content_hashes[content_hash].append(doc)
            except Exception:
                continue

        # Find groups with multiple documents
        for docs in content_hashes.values():
            if len(docs) > 1:
                duplicates.append(docs)

        # Group by similar titles
        title_groups = {}
        for doc in all_docs:
            normalized_title = re.sub(r"[^a-zA-Z0-9]", "", doc.title.lower())
            if len(normalized_title) > 5:  # Only consider meaningful titles
                if normalized_title not in title_groups:
                    title_groups[normalized_title] = []
                title_groups[normalized_title].append(doc)

        for docs in title_groups.values():
            if len(docs) > 1:
                # Check if not already in duplicates by comparing paths
                doc_paths = {doc.path for doc in docs}
                if not any(doc_paths == {d.path for d in dup_group} for dup_group in duplicates):
                    duplicates.append(docs)

        return duplicates

    def detect_outdated_content(self, inventory: DocumentationInventory) -> List[DocumentInfo]:
        """Detect potentially outdated documents."""
        outdated = []
        all_docs = inventory.get_all_documents()

        # Calculate average modification time
        if not all_docs:
            return outdated

        avg_timestamp = sum(doc.last_modified.timestamp() for doc in all_docs) / len(all_docs)

        for doc in all_docs:
            is_outdated = False
            reasons = []

            # Check if document is significantly older than average
            if doc.last_modified.timestamp() < avg_timestamp - (365 * 24 * 3600):  # 1 year older
                is_outdated = True
                reasons.append("Documento não atualizado há mais de 1 ano")

            # Check for broken dependencies
            broken_deps = []
            for dep in doc.dependencies:
                dep_path = self.project_root / dep
                if not dep_path.exists():
                    broken_deps.append(dep)

            if broken_deps:
                is_outdated = True
                reasons.append(f"Referências quebradas: {', '.join(broken_deps)}")

            # Check for low quality score
            if doc.quality_score < 30:
                is_outdated = True
                reasons.append("Baixa qualidade de conteúdo")

            if is_outdated:
                # Create a new DocumentInfo with validation issues
                outdated_doc = DocumentInfo(
                    path=doc.path,
                    title=doc.title,
                    doc_type=doc.doc_type,
                    category=doc.category,
                    last_modified=doc.last_modified,
                    size=doc.size,
                    quality_score=doc.quality_score,
                    dependencies=doc.dependencies,
                    validation_status=ValidationStatus.WARNING,
                    validation_issues=tuple(reasons),
                )
                outdated.append(outdated_doc)

        return outdated

    def create_migration_plan(self, inventory: DocumentationInventory) -> MigrationPlan:
        """Create a migration plan for reorganizing documentation."""
        plan = MigrationPlan()

        # Create new directory structure files
        self._add_structure_files(plan)

        # Plan moves for existing documents
        for doc in inventory.get_all_documents():
            target_path = self._get_target_path(doc)
            if target_path != doc.path:
                plan.add_move(
                    source=doc.path,
                    target=target_path,
                    reason=f"Move {doc.doc_type.value} to {doc.category.value} category",
                )

        # Identify and plan merges for duplicates
        duplicates = self.identify_duplicates(inventory)
        for dup_group in duplicates:
            if len(dup_group) > 1:
                # Choose the best document as target
                target_doc = max(dup_group, key=lambda d: d.quality_score)
                source_docs = [d for d in dup_group if d != target_doc]

                plan.add_merge(
                    sources=[d.path for d in source_docs],
                    target=self._get_target_path(target_doc),
                    strategy="content_merge",
                    reason="Merge duplicate documents",
                )

        # Estimate time (rough calculation)
        plan.estimated_time_minutes = (
            len(plan.moves) * 2
            + len(plan.merges) * 10  # 2 minutes per move
            + len(plan.new_files) * 5  # 10 minutes per merge  # 5 minutes per new file
        )

        return plan

    def _add_structure_files(self, plan: MigrationPlan):
        """Add new structure files to migration plan."""
        structure_files = [
            (
                "docs/index.md",
                "indice_principal",
                DocumentType.README,
                "Portal principal da documentação",
            ),
            (
                "docs/tecnica/index.md",
                "indice_tecnico",
                DocumentType.README,
                "Índice da documentação técnica",
            ),
            (
                "docs/usuario/index.md",
                "indice_usuario",
                DocumentType.README,
                "Índice da documentação do usuário",
            ),
            (
                "docs/especificacoes/index.md",
                "indice_specs",
                DocumentType.README,
                "Índice das especificações",
            ),
            (
                "docs/executivo/index.md",
                "indice_executivo",
                DocumentType.README,
                "Índice da documentação executiva",
            ),
            (
                "docs/contribuicao/index.md",
                "indice_contribuicao",
                DocumentType.README,
                "Índice das diretrizes de contribuição",
            ),
        ]

        for path, template, doc_type, reason in structure_files:
            plan.add_new_file(path, template, doc_type, reason)

    def _get_target_path(self, doc: DocumentInfo) -> str:
        """Get target path for a document in new structure."""
        category_map = {
            CategoryType.TECHNICAL: "docs/tecnica",
            CategoryType.USER: "docs/usuario",
            CategoryType.SPECS: "docs/especificacoes",
            CategoryType.EXECUTIVE: "docs/executivo",
            CategoryType.CONTRIBUTING: "docs/contribuicao",
            CategoryType.MISC: "docs/diversos",
        }

        base_dir = category_map.get(doc.category, "docs/diversos")

        # Create subdirectories based on document type (in Portuguese)
        type_subdir_map = {
            DocumentType.API: "api",
            DocumentType.ARCHITECTURE: "arquitetura",
            DocumentType.IMPLEMENTATION: "implementacao",
            DocumentType.USER_GUIDE: "guias",
            DocumentType.TUTORIAL: "tutoriais",
            DocumentType.TROUBLESHOOTING: "solucao-problemas",
            DocumentType.REQUIREMENTS: "requisitos",
            DocumentType.DESIGN: "design",
            DocumentType.TASKS: "tarefas",
            DocumentType.EXECUTIVE_REPORT: "relatorios",
            DocumentType.SUMMARY: "resumos",
            DocumentType.ROADMAP: "roteiro",
            DocumentType.GUIDELINES: "diretrizes",
            DocumentType.TEMPLATES: "modelos",
            DocumentType.PROCESSES: "processos",
        }

        subdir = type_subdir_map.get(doc.doc_type, "")
        if subdir:
            target_dir = f"{base_dir}/{subdir}"
        else:
            target_dir = base_dir

        # Keep original filename
        filename = Path(doc.path).name
        return f"{target_dir}/{filename}"

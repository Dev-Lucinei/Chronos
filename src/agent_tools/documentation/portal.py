"""
Documentation Portal - Central hub for accessing all project documentation.

This module provides the DocumentationPortal class that creates a centralized
interface for navigating, searching, and accessing all project documentation.
"""

import os
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field

from .models import DocumentInfo, DocumentationInventory, CategoryType, DocumentType
from .cross_references import CrossReferenceSystem


@dataclass
class NavigationItem:
    """Represents a navigation menu item."""

    title: str
    path: str
    category: CategoryType
    children: List["NavigationItem"] = field(default_factory=list)
    description: str = ""
    icon: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "title": self.title,
            "path": self.path,
            "category": self.category.value,
            "children": [child.to_dict() for child in self.children],
            "description": self.description,
            "icon": self.icon,
        }


@dataclass
class BreadcrumbItem:
    """Represents a breadcrumb navigation item."""

    title: str
    path: str
    is_current: bool = False


@dataclass
class PortalPage:
    """Represents a portal page with navigation context."""

    title: str
    content: str
    breadcrumbs: List[BreadcrumbItem]
    navigation: List[NavigationItem]
    sidebar_items: List[NavigationItem] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class DocumentationPortal:
    """
    Central hub for accessing all project documentation.

    Provides hierarchical navigation, search functionality, and cross-reference
    linking between documents in a responsive web interface.
    """

    def __init__(self, base_path: str = "docs", inventory: Optional[DocumentationInventory] = None):
        """
        Initialize the documentation portal.

        Args:
            base_path: Base directory for documentation
            inventory: Documentation inventory for content organization
        """
        self.base_path = Path(base_path)
        self.inventory = inventory or DocumentationInventory()
        self.navigation_structure = self._build_navigation_structure()
        self.cross_ref_system = CrossReferenceSystem(self.inventory, base_path)

    def _build_navigation_structure(self) -> List[NavigationItem]:
        """Build the main navigation structure for the portal."""
        navigation = []

        # Technical Documentation
        technical_nav = NavigationItem(
            title="Documentação Técnica",
            path="/category/technical",
            category=CategoryType.TECHNICAL,
            description="Documentação de API, guias de arquitetura e detalhes de implementação",
            icon="🔧",
        )

        technical_nav.children = [
            NavigationItem(
                "Referência da API",
                "/category/technical/api",
                CategoryType.TECHNICAL,
                description="Documentação completa da API e referência",
            ),
            NavigationItem(
                "Arquitetura",
                "/category/technical/architecture",
                CategoryType.TECHNICAL,
                description="Arquitetura do sistema e padrões de design",
            ),
            NavigationItem(
                "Implementação",
                "/category/technical/implementation",
                CategoryType.TECHNICAL,
                description="Guias de implementação e exemplos de código",
            ),
        ]
        navigation.append(technical_nav)

        # User Documentation
        user_nav = NavigationItem(
            title="Documentação do Usuário",
            path="/category/user",
            category=CategoryType.USER,
            description="Guias do usuário, tutoriais e solução de problemas",
            icon="👤",
        )

        user_nav.children = [
            NavigationItem(
                "Primeiros Passos",
                "/category/user/guides",
                CategoryType.USER,
                description="Guias de início rápido e uso básico",
            ),
            NavigationItem(
                "Tutoriais",
                "/category/user/tutorials",
                CategoryType.USER,
                description="Tutoriais passo a passo e exemplos",
            ),
            NavigationItem(
                "Solução de Problemas",
                "/category/user/troubleshooting",
                CategoryType.USER,
                description="Problemas comuns e soluções",
            ),
        ]
        navigation.append(user_nav)

        # Specifications
        specs_nav = NavigationItem(
            title="Especificações",
            path="/category/specs",
            category=CategoryType.SPECS,
            description="Requisitos, documentos de design e especificações de tarefas",
            icon="📋",
        )

        specs_nav.children = [
            NavigationItem(
                "Requisitos",
                "/category/specs/requirements",
                CategoryType.SPECS,
                description="Requisitos de funcionalidades e critérios de aceitação",
            ),
            NavigationItem(
                "Documentos de Design",
                "/category/specs/design",
                CategoryType.SPECS,
                description="Design do sistema e especificações de arquitetura",
            ),
            NavigationItem(
                "Listas de Tarefas",
                "/category/specs/tasks",
                CategoryType.SPECS,
                description="Tarefas de implementação e planejamento de projeto",
            ),
        ]
        navigation.append(specs_nav)

        # Executive Documentation
        executive_nav = NavigationItem(
            title="Documentação Executiva",
            path="/category/executive",
            category=CategoryType.EXECUTIVE,
            description="Relatórios, resumos e roadmaps do projeto",
            icon="📊",
        )

        executive_nav.children = [
            NavigationItem(
                "Relatórios",
                "/category/executive/reports",
                CategoryType.EXECUTIVE,
                description="Relatórios do projeto e atualizações de status",
            ),
            NavigationItem(
                "Resumos",
                "/category/executive/summaries",
                CategoryType.EXECUTIVE,
                description="Resumos executivos e visões gerais",
            ),
            NavigationItem(
                "Roadmap",
                "/category/executive/roadmap",
                CategoryType.EXECUTIVE,
                description="Roadmap do projeto e planejamento futuro",
            ),
        ]
        navigation.append(executive_nav)

        # Contributing
        contributing_nav = NavigationItem(
            title="Contribuição",
            path="/category/contributing",
            category=CategoryType.CONTRIBUTING,
            description="Diretrizes, templates e processos para contribuidores",
            icon="🤝",
        )

        contributing_nav.children = [
            NavigationItem(
                "Diretrizes",
                "/category/contributing/guidelines",
                CategoryType.CONTRIBUTING,
                description="Diretrizes de contribuição e padrões",
            ),
            NavigationItem(
                "Templates",
                "/category/contributing/templates",
                CategoryType.CONTRIBUTING,
                description="Templates de documentos e exemplos",
            ),
            NavigationItem(
                "Processos",
                "/category/contributing/processes",
                CategoryType.CONTRIBUTING,
                description="Processos de desenvolvimento e revisão",
            ),
        ]
        navigation.append(contributing_nav)

        return navigation

    def generate_breadcrumbs(self, current_path: str) -> List[BreadcrumbItem]:
        """
        Generate breadcrumb navigation for a given path.

        Args:
            current_path: Current page path

        Returns:
            List of breadcrumb items
        """
        breadcrumbs = [BreadcrumbItem("Início", "/")]

        if current_path == "/" or not current_path:
            breadcrumbs[0].is_current = True
            return breadcrumbs

        # Split path and build breadcrumbs
        path_parts = [part for part in current_path.split("/") if part]
        current_full_path = ""

        for i, part in enumerate(path_parts):
            current_full_path += f"/{part}"
            is_current = i == len(path_parts) - 1

            # Convert path part to readable title
            title = part.replace("-", " ").replace("_", " ").title()

            breadcrumbs.append(
                BreadcrumbItem(title=title, path=current_full_path, is_current=is_current)
            )

        return breadcrumbs

    def get_sidebar_navigation(self, current_path: str) -> List[NavigationItem]:
        """
        Get sidebar navigation items based on current path.

        Args:
            current_path: Current page path

        Returns:
            List of relevant sidebar navigation items
        """
        # Determine current category from path
        if current_path.startswith("/category/technical"):
            category = CategoryType.TECHNICAL
        elif current_path.startswith("/category/user"):
            category = CategoryType.USER
        elif current_path.startswith("/category/specs"):
            category = CategoryType.SPECS
        elif current_path.startswith("/category/executive"):
            category = CategoryType.EXECUTIVE
        elif current_path.startswith("/category/contributing"):
            category = CategoryType.CONTRIBUTING
        else:
            return []

        # Find matching navigation section
        for nav_item in self.navigation_structure:
            if nav_item.category == category:
                return nav_item.children

        return []

    def generate_category_index(self, category: CategoryType) -> str:
        """
        Gera uma página de índice para uma categoria de documentação.

        Args:
            category: Categoria de documentação

        Returns:
            Conteúdo Markdown para a página de índice
        """
        if self.inventory:
            category_docs = self.inventory.get_documents_by_category(category)
        else:
            category_docs = []

        category_name = category.value.replace("_", " ").title()

        content = f"# Documentação {category_name}\n\n"

        # Add category description
        descriptions = {
            CategoryType.TECHNICAL: "Documentação técnica incluindo referências de API, guias de arquitetura e detalhes de implementação.",
            CategoryType.USER: "Documentação focada no usuário com guias, tutoriais e informações de solução de problemas.",
            CategoryType.SPECS: "Especificações do projeto incluindo requisitos, documentos de design e listas de tarefas.",
            CategoryType.EXECUTIVE: "Documentação de nível executivo com relatórios, resumos e roadmaps.",
            CategoryType.CONTRIBUTING: "Informações para contribuidores incluindo diretrizes, templates e processos.",
        }

        content += f"{descriptions.get(category, 'Documentação para esta categoria.')}\n\n"

        if not category_docs:
            content += "Nenhum documento encontrado nesta categoria.\n"
            return content

        # Group documents by type
        docs_by_type = {}
        for doc in category_docs:
            doc_type = doc.doc_type
            if doc_type not in docs_by_type:
                docs_by_type[doc_type] = []
            docs_by_type[doc_type].append(doc)

        # Generate sections for each document type
        for doc_type, docs in docs_by_type.items():
            type_name = doc_type.value.replace("_", " ").title()
            content += f"## {type_name}\n\n"

            for doc in sorted(docs, key=lambda d: d.title):
                # Create relative link using /document/ route
                rel_path = doc.path.replace("\\", "/").replace("docs/", "")
                content += f"- [{doc.title}](/document/{rel_path})\n"

            content += "\n"

        return content

    def generate_main_index(self) -> str:
        """
        Gera a página de índice principal do portal.

        Returns:
            Conteúdo Markdown para a página de índice principal
        """
        content = "# Documentação Agent Tools Toolkit\n\n"
        content += (
            "Bem-vindo ao portal abrangente de documentação do projeto Agent Tools Toolkit.\n\n"
        )

        # Add overview statistics
        if self.inventory:
            total_docs = self.inventory.total_files
            total_size_mb = self.inventory.total_size / (1024 * 1024)
        else:
            total_docs = 0
            total_size_mb = 0

        content += f"## Visão Geral\n\n"
        content += f"- **Total de Documentos:** {total_docs}\n"
        content += f"- **Tamanho Total:** {total_size_mb:.1f} MB\n"
        content += f"- **Última Atualização:** {datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n"

        # Add navigation sections
        content += "## Categorias de Documentação\n\n"

        for nav_item in self.navigation_structure:
            content += f"### {nav_item.icon} [{nav_item.title}]({nav_item.path})\n\n"
            content += f"{nav_item.description}\n\n"

            # Add subsection links
            if nav_item.children:
                for child in nav_item.children:
                    content += f"- [{child.title}]({child.path}) - {child.description}\n"
                content += "\n"

        # Add quick links section
        content += "## Links Rápidos\n\n"
        content += "- [Buscar Documentação](/search) - Encontre informações específicas em todos os documentos\n"
        content += (
            "- [Atualizações Recentes](/recent) - Visualize documentos modificados recentemente\n"
        )
        content += "- [Mapa do Site](/sitemap) - Visão completa de toda a documentação\n\n"

        return content

    def create_portal_structure(self) -> Dict[str, str]:
        """
        Create the complete portal structure with all index pages.

        Returns:
            Dictionary mapping file paths to content
        """
        portal_files = {}

        # Main index
        portal_files["index.md"] = self.generate_main_index()

        # Category indices
        for category in CategoryType:
            if category != CategoryType.MISC:
                category_path = f"{category.value}/index.md"
                portal_files[category_path] = self.generate_category_index(category)

        return portal_files

    def initialize_cross_references(self) -> Dict[str, Any]:
        """
        Initialize cross-reference analysis for all documents.

        Returns:
            Analysis report with cross-reference statistics
        """
        return self.cross_ref_system.analyze_all_documents()

    def get_document_relationships(self, document_path: str) -> Dict[str, Any]:
        """
        Get all relationship information for a document.

        Args:
            document_path: Path to the document

        Returns:
            Dictionary with cross-references, backlinks, and related documents
        """
        return {
            "cross_references": [
                ref.to_dict() for ref in self.cross_ref_system.get_cross_references(document_path)
            ],
            "backlinks": [
                bl.to_dict() for bl in self.cross_ref_system.get_backlinks(document_path)
            ],
            "related_documents": [
                rel.to_dict() for rel in self.cross_ref_system.get_related_documents(document_path)
            ],
        }

    def generate_sitemap_with_references(self) -> str:
        """
        Generate a sitemap that includes cross-reference information.

        Returns:
            Markdown content for enhanced sitemap
        """
        content = "# Documentation Sitemap\n\n"
        content += "Complete overview of all documentation with cross-references.\n\n"

        # Initialize cross-references if not done
        if not self.cross_ref_system.cross_references:
            self.initialize_cross_references()

        for category in CategoryType:
            if category == CategoryType.MISC:
                continue

            category_docs = self.inventory.get_documents_by_category(category)
            if not category_docs:
                continue

            category_name = category.value.replace("_", " ").title()
            content += f"## {category_name}\n\n"

            for doc in sorted(category_docs, key=lambda d: d.title):
                rel_path = os.path.relpath(doc.path, self.base_path)
                content += f"### [{doc.title}](/document/{rel_path})\n\n"

                # Add cross-reference summary
                refs = self.cross_ref_system.get_cross_references(doc.path)
                backlinks = self.cross_ref_system.get_backlinks(doc.path)
                related = self.cross_ref_system.get_related_documents(doc.path)

                if refs or backlinks or related:
                    content += "**Connections:**\n"
                    if refs:
                        content += f"- References {len(refs)} documents\n"
                    if backlinks:
                        content += f"- Referenced by {len(backlinks)} documents\n"
                    if related:
                        content += f"- {len(related)} related documents\n"
                    content += "\n"

        return content

    def get_navigation_json(self) -> str:
        """
        Get navigation structure as JSON for web interfaces.

        Returns:
            JSON string representation of navigation structure
        """
        import json

        nav_data = [item.to_dict() for item in self.navigation_structure]
        return json.dumps(nav_data, indent=2)

    def create_page(self, path: str, title: str, content: str) -> PortalPage:
        """
        Create a complete portal page with navigation context.

        Args:
            path: Page path
            title: Page title
            content: Page content

        Returns:
            Complete portal page with navigation
        """
        breadcrumbs = self.generate_breadcrumbs(path)
        sidebar_items = self.get_sidebar_navigation(path)

        # Add cross-references to content if it's a document page
        if path and not path.endswith("/"):
            cross_ref_content = self.cross_ref_system.generate_cross_reference_markdown(path)
            if cross_ref_content:
                content += cross_ref_content

        return PortalPage(
            title=title,
            content=content,
            breadcrumbs=breadcrumbs,
            navigation=self.navigation_structure,
            sidebar_items=sidebar_items,
            metadata={
                "generated_at": datetime.now().isoformat(),
                "path": path,
                "cross_references": self.cross_ref_system.get_cross_references(path)
                if path
                else [],
                "backlinks": self.cross_ref_system.get_backlinks(path) if path else [],
                "related_documents": self.cross_ref_system.get_related_documents(path)
                if path
                else [],
            },
        )

    def get_document_content_and_metadata(self, path: str) -> Dict[str, Any]:
        """
        Obtém o conteúdo e metadados de um documento específico.

        Args:
            path: Caminho relativo do documento

        Returns:
            Dicionário com 'title', 'content' e outros metadados

        Raises:
            FileNotFoundError: Se o documento não for encontrado
        """
        # Buscar documento no inventário primeiro
        doc_info = None
        if self.inventory:
            for doc in self.inventory.get_all_documents():
                if doc.path.replace("\\", "/").endswith(path.replace("\\", "/")):
                    doc_info = doc
                    break

        if doc_info:
            # Usar caminho do inventário
            full_path = Path(doc_info.path)
        else:
            # Fallback para caminho relativo
            full_path = self.base_path / path

        if not full_path.exists():
            raise FileNotFoundError(f"Documento não encontrado: {path}")

        # Ler conteúdo do arquivo
        try:
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            try:
                with open(full_path, "r", encoding="latin-1") as f:
                    content = f.read()
            except Exception as e:
                raise Exception(f"Erro ao ler arquivo {path}: {e}")

        # Usar título do inventário ou extrair do conteúdo
        if doc_info:
            title = doc_info.title
        else:
            title = self._extract_title_from_content(content, path)

        return {
            "title": title,
            "content": content,
            "path": path,
            "full_path": str(full_path),
            "size": full_path.stat().st_size if full_path.exists() else 0,
            "last_modified": datetime.fromtimestamp(full_path.stat().st_mtime)
            if full_path.exists()
            else None,
            "category": doc_info.category.value if doc_info else "misc",
            "doc_type": doc_info.doc_type.value if doc_info else "unknown",
            "relationships": {},
        }

    def _extract_title_from_content(self, content: str, path: str) -> str:
        """
        Extrai o título do conteúdo do documento.

        Args:
            content: Conteúdo do documento
            path: Caminho do documento (usado como fallback)

        Returns:
            Título extraído ou nome do arquivo
        """
        # Procurar por header H1 no início do arquivo
        lines = content.split("\n")
        for line in lines[:10]:  # Verificar apenas as primeiras 10 linhas
            line = line.strip()
            if line.startswith("# "):
                return line[2:].strip()

        # Se não encontrar H1, usar o nome do arquivo sem extensão
        return Path(path).stem.replace("-", " ").replace("_", " ").title()

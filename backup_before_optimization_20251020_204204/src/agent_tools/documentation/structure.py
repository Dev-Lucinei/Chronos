"""
Documentation structure management for creating and maintaining the hierarchical organization.

This module provides functionality to create the documentation directory structure,
generate index files, and establish naming conventions.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from .template_engine import TemplateEngine
from .models import DocumentType


class DocumentationStructure:
    """Manages the hierarchical documentation structure."""
    
    def __init__(self, project_root: str):
        """Initialize with project root directory."""
        self.project_root = Path(project_root)
        self.docs_root = self.project_root / "docs"
        self.template_engine = TemplateEngine()
        
        # Define the standard structure
        self.structure = {
            "tecnica": {
                "description": "Documentação técnica para desenvolvedores e administradores de sistema",
                "subdirs": ["api", "arquitetura", "implementacao"],
                "index_template": "technical_index"
            },
            "usuario": {
                "description": "Documentação para usuários finais e desenvolvedores que utilizam o toolkit",
                "subdirs": ["guias", "tutoriais", "solucao-problemas"],
                "index_template": "user_index"
            },
            "especificacoes": {
                "description": "Especificações e requisitos do projeto",
                "subdirs": ["requisitos", "design", "tarefas"],
                "index_template": "specs_index"
            },
            "executivo": {
                "description": "Relatórios executivos e informações de alto nível do projeto",
                "subdirs": ["relatorios", "resumos", "roadmap"],
                "index_template": "executive_index"
            },
            "contribuicao": {
                "description": "Diretrizes e recursos para contribuidores do projeto",
                "subdirs": ["diretrizes", "templates", "processos"],
                "index_template": "contributing_index"
            }
        }
    
    def create_structure(self, force: bool = False) -> Dict[str, List[str]]:
        """Create the complete documentation structure."""
        created_dirs = []
        created_files = []
        
        # Create main docs directory
        self.docs_root.mkdir(exist_ok=True)
        if not (self.docs_root / ".gitkeep").exists():
            created_dirs.append(str(self.docs_root))
        
        # Create main index file
        main_index_path = self.docs_root / "index.md"
        if force or not main_index_path.exists():
            self._create_main_index(main_index_path)
            created_files.append(str(main_index_path))
        
        # Create category directories and index files
        for category, config in self.structure.items():
            category_dir = self.docs_root / category
            category_dir.mkdir(exist_ok=True)
            
            if not (category_dir / ".gitkeep").exists():
                created_dirs.append(str(category_dir))
            
            # Create subdirectories
            for subdir in config["subdirs"]:
                sub_path = category_dir / subdir
                sub_path.mkdir(exist_ok=True)
                
                if not (sub_path / ".gitkeep").exists():
                    created_dirs.append(str(sub_path))
                
                # Create .gitkeep file to ensure directory is tracked
                gitkeep_path = sub_path / ".gitkeep"
                if not gitkeep_path.exists():
                    gitkeep_path.touch()
            
            # Create category index file
            index_path = category_dir / "index.md"
            if force or not index_path.exists():
                self._create_category_index(category, config, index_path)
                created_files.append(str(index_path))
        
        # Create misc directory for uncategorized documents
        misc_dir = self.docs_root / "misc"
        misc_dir.mkdir(exist_ok=True)
        if not (misc_dir / ".gitkeep").exists():
            created_dirs.append(str(misc_dir))
            (misc_dir / ".gitkeep").touch()
        
        return {
            "directories": created_dirs,
            "files": created_files
        }
    
    def _create_main_index(self, index_path: Path):
        """Create the main documentation portal index."""
        template = self.template_engine.get_template(DocumentType.README)
        if not template:
            # Fallback content if template not available
            content = self._get_fallback_main_index()
        else:
            content = template.render(
                title="Agent Tools Toolkit - Portal de Documentação",
                description="Bem-vindo ao portal abrangente de documentação do Agent Tools Toolkit. Este portal fornece acesso organizado a toda documentação do projeto incluindo referências técnicas, guias de usuário, especificações e relatórios executivos.",
                last_updated=datetime.now().strftime("%d/%m/%Y"),
                total_docs="Calculando..."
            )
        
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _create_category_index(self, category: str, config: Dict, index_path: Path):
        """Create index file for a documentation category."""
        template = self.template_engine.get_template_by_name(config.get("index_template", ""))
        
        if not template:
            # Create custom content for each category
            content = self._get_category_index_content(category, config)
        else:
            # Use template with category-specific data
            template_data = self._get_category_template_data(category, config)
            content = template.render(**template_data)
        
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _get_fallback_main_index(self) -> str:
        """Get fallback content for main index if template is not available."""
        return """# Agent Tools Toolkit - Portal de Documentação

Bem-vindo ao portal abrangente de documentação do Agent Tools Toolkit. Este portal fornece acesso organizado a toda documentação do projeto incluindo referências técnicas, guias de usuário, especificações e relatórios executivos.

## Navegação

### 📚 [Documentação Técnica](tecnica/)
Documentação técnica para desenvolvedores e administradores de sistema
- [Referência da API](tecnica/api/)
- [Documentação de Arquitetura](tecnica/arquitetura/)
- [Detalhes de Implementação](tecnica/implementacao/)

### 👥 [Documentação do Usuário](usuario/)
Documentação para usuários finais e desenvolvedores que utilizam o toolkit
- [Guias do Usuário](usuario/guias/)
- [Tutoriais](usuario/tutoriais/)
- [Solução de Problemas](usuario/solucao-problemas/)

### 📋 [Especificações](especificacoes/)
Especificações e requisitos do projeto
- [Requisitos](especificacoes/requisitos/)
- [Documentos de Design](especificacoes/design/)
- [Lista de Tarefas](especificacoes/tarefas/)

### 📊 [Documentação Executiva](executivo/)
Relatórios executivos e informações de alto nível do projeto
- [Relatórios de Status](executivo/relatorios/)
- [Resumos Executivos](executivo/resumos/)
- [Roadmap do Projeto](executivo/roadmap/)

### 🤝 [Contribuição](contribuicao/)
Diretrizes e recursos para contribuidores do projeto
- [Diretrizes de Contribuição](contribuicao/diretrizes/)
- [Templates de Documentos](contribuicao/templates/)
- [Processos de Desenvolvimento](contribuicao/processos/)

## Links Rápidos

- [README do Projeto](../README.md)
- [Guia de Início Rápido](usuario/guias/)
- [Documentação da API](tecnica/api/)
- [Diretrizes de Contribuição](contribuicao/diretrizes/)

## Estatísticas da Documentação

- **Total de Categorias**: 5
- **Última Atualização**: """ + datetime.now().strftime("%d/%m/%Y") + """
- **Manutenção**: Automatizada via sistema de documentação

---

*Este portal de documentação é mantido automaticamente pelo sistema de documentação do Agent Tools Toolkit.*
"""
    
    def _get_category_index_content(self, category: str, config: Dict) -> str:
        """Get content for category index files."""
        category_titles = {
            "tecnica": "Documentação Técnica",
            "usuario": "Documentação do Usuário", 
            "especificacoes": "Especificações",
            "executivo": "Documentação Executiva",
            "contribuicao": "Diretrizes de Contribuição"
        }
        
        subdir_translations = {
            "api": "API",
            "arquitetura": "Arquitetura",
            "implementacao": "Implementação",
            "guias": "Guias",
            "tutoriais": "Tutoriais",
            "solucao-problemas": "Solução de Problemas",
            "requisitos": "Requisitos",
            "design": "Design",
            "tarefas": "Tarefas",
            "relatorios": "Relatórios",
            "resumos": "Resumos",
            "roadmap": "Roadmap",
            "diretrizes": "Diretrizes",
            "templates": "Templates",
            "processos": "Processos"
        }
        
        title = category_titles.get(category, category.title())
        description = config["description"]
        
        content = f"""# {title}

{description}

## Seções

"""
        
        # Add sections for each subdirectory
        for subdir in config["subdirs"]:
            subdir_title = subdir_translations.get(subdir, subdir.replace('-', ' ').title())
            content += f"### [{subdir_title}]({subdir}/)\n"
            content += f"Documentação relacionada a {subdir_title.lower()}\n\n"
        
        content += """## Navegação

- [← Voltar ao Portal Principal](../index.md)
"""
        
        # Add links to other categories
        other_categories = [cat for cat in self.structure.keys() if cat != category]
        for other_cat in other_categories:
            other_title = category_titles.get(other_cat, other_cat.replace('_', ' ').title())
            content += f"- [{other_title}](../{other_cat}/)\n"
        
        content += f"""
---

*Última atualização: {datetime.now().strftime("%d/%m/%Y")}*
"""
        
        return content
    
    def _get_category_template_data(self, category: str, config: Dict) -> Dict:
        """Get template data for category index files."""
        # This would be used if we had specific templates for each category
        base_data = {
            "last_updated": datetime.now().strftime("%Y-%m-%d"),
            "category": category,
            "description": config["description"]
        }
        
        if category == "tecnica":
            base_data.update({
                "api_docs": self._get_section_links("tecnica/api"),
                "architecture_docs": self._get_section_links("tecnica/arquitetura"),
                "implementation_docs": self._get_section_links("tecnica/implementacao")
            })
        
        return base_data
    
    def _get_section_links(self, section_path: str) -> str:
        """Get formatted links for a section."""
        section_dir = self.docs_root / section_path
        if not section_dir.exists():
            return "- Nenhum documento disponível ainda"
        
        links = []
        for file_path in section_dir.glob("*.md"):
            if file_path.name != "index.md":
                title = file_path.stem.replace('_', ' ').replace('-', ' ').title()
                relative_path = file_path.relative_to(self.docs_root)
                links.append(f"- [{title}]({relative_path})")
        
        return '\n'.join(links) if links else "- Nenhum documento disponível ainda"
    
    def get_naming_conventions(self) -> Dict[str, str]:
        """Get documentation naming conventions."""
        return {
            "arquivos": {
                "formato": "minúsculas com hífens",
                "exemplos": ["guia-usuario.md", "referencia-api.md", "guia-solucao-problemas.md"],
                "evitar": ["espaços", "underscores em nomes de arquivo", "caracteres especiais"]
            },
            "diretorios": {
                "formato": "substantivos singulares em minúsculas",
                "exemplos": ["api", "guia", "tutorial", "especificacao"],
                "evitar": ["formas plurais", "maiúsculas e minúsculas misturadas", "caracteres especiais"]
            },
            "titulos": {
                "formato": "Primeira Letra Maiúscula com nomes descritivos",
                "exemplos": ["Guia de Autenticação do Usuário", "Referência da API", "Arquitetura do Sistema"],
                "estrutura": "# Título Principal\n## Cabeçalhos de Seção\n### Cabeçalhos de Subseção"
            },
            "links": {
                "internos": "Use caminhos relativos: [Texto do Link](../outra-secao/documento.md)",
                "externos": "Use URLs completas: [Texto do Link](https://exemplo.com)",
                "ancoras": "Use minúsculas com hífens: [Link](#nome-da-secao)"
            }
        }
    
    def validate_structure(self) -> Dict[str, List[str]]:
        """Validate the current documentation structure."""
        issues = []
        suggestions = []
        
        # Check if main docs directory exists
        if not self.docs_root.exists():
            issues.append("Main docs/ directory does not exist")
            return {"issues": issues, "suggestions": ["Run create_structure() to initialize"]}
        
        # Check main index
        main_index = self.docs_root / "index.md"
        if not main_index.exists():
            issues.append("Main documentation index (docs/index.md) is missing")
        
        # Check category directories and indexes
        for category, config in self.structure.items():
            category_dir = self.docs_root / category
            
            if not category_dir.exists():
                issues.append(f"Category directory '{category}' is missing")
                continue
            
            # Check category index
            category_index = category_dir / "index.md"
            if not category_index.exists():
                issues.append(f"Category index '{category}/index.md' is missing")
            
            # Check subdirectories
            for subdir in config["subdirs"]:
                sub_path = category_dir / subdir
                if not sub_path.exists():
                    issues.append(f"Subdirectory '{category}/{subdir}' is missing")
        
        # Check for orphaned files (files not following structure)
        if self.docs_root.exists():
            for file_path in self.docs_root.rglob("*.md"):
                relative_path = file_path.relative_to(self.docs_root)
                path_parts = relative_path.parts
                
                if len(path_parts) == 1 and file_path.name != "index.md":
                    suggestions.append(f"Consider moving '{relative_path}' to appropriate category")
        
        return {
            "issues": issues,
            "suggestions": suggestions
        }
    
    def get_structure_info(self) -> Dict:
        """Get information about the documentation structure."""
        return {
            "docs_root": str(self.docs_root),
            "categories": list(self.structure.keys()),
            "total_subdirectories": sum(len(config["subdirs"]) for config in self.structure.values()),
            "naming_conventions": self.get_naming_conventions(),
            "structure_definition": self.structure
        }
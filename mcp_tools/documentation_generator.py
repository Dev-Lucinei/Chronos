"""
Ferramenta de geração de documentação.
"""

from pathlib import Path
import json

def generate_project_documentation(path: str) -> str:
    """
    Gera documentação abrangente para um projeto de software.
    
    Args:
        path: Caminho do diretório raiz do projeto
        
    Returns:
        Estrutura de documentação gerada
    """
    try:
        project_path = Path(path)
        if not project_path.exists():
            return f"❌ Erro: Diretório não encontrado: {path}"
        
        # Analisa estrutura do projeto
        analysis = _analyze_project_structure(project_path)
        
        # Gera documentação baseada na análise
        return _generate_documentation_structure(project_path, analysis)
        
    except Exception as e:
        return f"❌ Erro na geração de documentação: {str(e)}"

def create_readme_template(project_name: str, description: str = "") -> str:
    """
    Cria template de README.md para um projeto.
    
    Args:
        project_name: Nome do projeto
        description: Descrição opcional do projeto
        
    Returns:
        Template de README.md
    """
    try:
        template = f"""# {project_name}

{description or 'Descrição do projeto'}

## 📋 Índice

- [Sobre](#sobre)
- [Instalação](#instalação)
- [Uso](#uso)
- [Contribuição](#contribuição)
- [Licença](#licença)

## 🎯 Sobre

{description or 'Adicione aqui uma descrição detalhada do projeto, seus objetivos e funcionalidades principais.'}

## 🚀 Instalação

```bash
# Clone o repositório
git clone <url-do-repositorio>

# Entre no diretório
cd {project_name.lower().replace(' ', '-')}

# Instale as dependências
npm install  # ou pip install -r requirements.txt
```

## 💻 Uso

```bash
# Exemplo de uso básico
npm start  # ou python main.py
```

## 🤝 Contribuição

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

Desenvolvido com ❤️ por [Seu Nome]
"""
        return f"📝 Template de README.md criado:\n\n{template}"
        
    except Exception as e:
        return f"❌ Erro ao criar template: {str(e)}"

def _analyze_project_structure(project_path: Path) -> dict:
    """Analisa a estrutura do projeto."""
    analysis = {
        "python_files": list(project_path.rglob("*.py")),
        "js_files": list(project_path.rglob("*.js")),
        "ts_files": list(project_path.rglob("*.ts")),
        "md_files": list(project_path.rglob("*.md")),
        "config_files": [],
        "directories": [d for d in project_path.rglob("*") if d.is_dir()],
        "has_tests": False,
        "has_docs": False
    }
    
    # Procura arquivos de configuração
    config_patterns = ["*.json", "*.yaml", "*.yml", "*.toml", "*.ini", "*.cfg"]
    for pattern in config_patterns:
        analysis["config_files"].extend(project_path.glob(pattern))
    
    # Verifica se tem testes
    test_dirs = ["test", "tests", "__tests__"]
    analysis["has_tests"] = any(
        d.name.lower() in test_dirs for d in analysis["directories"]
    ) or any("test" in f.name.lower() for f in analysis["python_files"])
    
    # Verifica se tem documentação
    doc_dirs = ["doc", "docs", "documentation"]
    analysis["has_docs"] = any(
        d.name.lower() in doc_dirs for d in analysis["directories"]
    ) or len(analysis["md_files"]) > 0
    
    return analysis

def _generate_documentation_structure(project_path: Path, analysis: dict) -> str:
    """Gera estrutura de documentação baseada na análise."""
    
    sections = []
    
    # Seção de visão geral
    sections.append("## 📋 Estrutura de Documentação Gerada")
    
    # Análise de arquivos
    sections.append(f"""
### 📊 Análise do Projeto:
- **Arquivos Python**: {len(analysis['python_files'])}
- **Arquivos JavaScript**: {len(analysis['js_files'])}
- **Arquivos TypeScript**: {len(analysis['ts_files'])}
- **Documentos Markdown**: {len(analysis['md_files'])}
- **Arquivos de configuração**: {len(analysis['config_files'])}
- **Diretórios**: {len(analysis['directories'])}
- **Tem testes**: {'✅ Sim' if analysis['has_tests'] else '❌ Não'}
- **Tem documentação**: {'✅ Sim' if analysis['has_docs'] else '❌ Não'}
""")
    
    # Seções de documentação recomendadas
    sections.append("""
### 📚 Seções de Documentação Recomendadas:

#### 1. **README.md Principal**
- Visão geral do projeto
- Instruções de instalação
- Guia de início rápido
- Exemplos de uso básico

#### 2. **Documentação Técnica** (`docs/`)
- Arquitetura do sistema
- API Reference
- Diagramas de componentes
- Especificações técnicas

#### 3. **Guias do Usuário** (`docs/user/`)
- Tutorial passo a passo
- Casos de uso comuns
- FAQ e troubleshooting
- Glossário de termos

#### 4. **Documentação do Desenvolvedor** (`docs/dev/`)
- Guia de contribuição
- Padrões de código
- Processo de desenvolvimento
- Setup do ambiente de dev

#### 5. **Deployment e Operações** (`docs/ops/`)
- Guia de instalação
- Configuração de ambiente
- Monitoramento e logs
- Backup e recuperação
""")
    
    # Recomendações específicas
    recommendations = []
    
    if not analysis['has_tests']:
        recommendations.append("- Implementar testes automatizados")
    
    if not analysis['has_docs']:
        recommendations.append("- Criar diretório de documentação")
    
    if len(analysis['config_files']) == 0:
        recommendations.append("- Adicionar arquivos de configuração")
    
    if len(analysis['md_files']) == 0:
        recommendations.append("- Criar README.md principal")
    
    if recommendations:
        sections.append(f"""
### ✅ Próximos Passos Recomendados:
{chr(10).join(recommendations)}
- Configurar documentação automática (Sphinx, JSDoc)
- Implementar versionamento de documentação
- Adicionar diagramas e imagens explicativas
""")
    
    # Ferramentas sugeridas
    sections.append("""
### 🛠️ Ferramentas de Documentação Sugeridas:
- **Python**: Sphinx, MkDocs, pdoc
- **JavaScript/TypeScript**: JSDoc, TypeDoc, Docusaurus
- **Geral**: GitBook, Notion, Confluence
- **Diagramas**: Mermaid, PlantUML, Draw.io
""")
    
    result = f"""📚 Documentação Gerada - {project_path.name}

📁 **Projeto**: {project_path.absolute()}

{chr(10).join(sections)}

---
✅ **Documentação estruturada criada com sucesso!**
Revise e personalize o conteúdo conforme necessário.
"""
    
    return result
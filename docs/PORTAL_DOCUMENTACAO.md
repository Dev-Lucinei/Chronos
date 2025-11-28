# Portal de Documentação - Agent Tools Toolkit

## 🎯 Visão Geral

O Portal de Documentação é uma interface web centralizada que permite navegar, pesquisar e explorar toda a documentação do projeto Agent Tools Toolkit de forma intuitiva e organizada.

## ✨ Funcionalidades

### 🧭 Navegação Hierárquica
- **Documentação Técnica**: APIs, arquitetura, implementação
- **Documentação do Usuário**: Guias, tutoriais, solução de problemas
- **Especificações**: Requisitos, design, tarefas
- **Documentação Executiva**: Relatórios, resumos, roadmaps
- **Contribuição**: Diretrizes, templates, processos

### 🔍 Sistema de Busca Avançado
- Busca full-text em toda a documentação
- Filtros por categoria e tipo de documento
- Sugestões automáticas de busca
- Resultados com pontuação de relevância

### 🔗 Cross-References Automáticos
- Links automáticos entre documentos relacionados
- Referências bidirecionais (backlinks)
- Sugestões de documentos relacionados
- Mapa do site com conexões

### 📱 Interface Responsiva
- Design adaptável para desktop e mobile
- Navegação por breadcrumbs
- Sidebar contextual
- Tema moderno e limpo

## 🚀 Como Usar

### Opção 1: Script de Inicialização Rápida

```bash
python start_documentation_portal.py
```

### Opção 2: Usando o Código Diretamente

```python
from src.agent_tools.documentation.web_portal import create_documentation_web_portal
import uvicorn

# Criar aplicação
app = create_documentation_web_portal("docs")

# Iniciar servidor
uvicorn.run(app, host="127.0.0.1", port=8080)
```

### Opção 3: CLI Personalizado

```python
from src.agent_tools.documentation.cli import main
import sys

# Configurar argumentos
sys.argv = ['cli.py', '--docs-path', 'docs', '--port', '8080']
main()
```

## 🌐 Acessando o Portal

Após iniciar o servidor, acesse:
- **URL**: http://127.0.0.1:8080
- **Página Principal**: Visão geral de todas as categorias
- **Busca**: http://127.0.0.1:8080/search
- **Documentos Recentes**: http://127.0.0.1:8080/recent
- **Mapa do Site**: http://127.0.0.1:8080/sitemap

## 📁 Estrutura de Diretórios

O portal organiza automaticamente a documentação nas seguintes categorias:

```
docs/
├── technical/          # Documentação técnica
│   ├── api/           # Referências de API
│   ├── architecture/  # Arquitetura do sistema
│   └── implementation/ # Guias de implementação
├── user/              # Documentação do usuário
│   ├── guides/        # Guias de início
│   ├── tutorials/     # Tutoriais passo a passo
│   └── troubleshooting/ # Solução de problemas
├── specs/             # Especificações
│   ├── requirements/  # Requisitos
│   ├── design/        # Documentos de design
│   └── tasks/         # Listas de tarefas
├── executive/         # Documentação executiva
│   ├── reports/       # Relatórios
│   ├── summaries/     # Resumos
│   └── roadmap/       # Roadmap do projeto
└── contributing/      # Informações para contribuidores
    ├── guidelines/    # Diretrizes
    ├── templates/     # Templates
    └── processes/     # Processos
```

## 🔧 Configuração

### Variáveis de Ambiente

```bash
# Opcional: configurar porta
export DOCS_PORT=8080

# Opcional: configurar host
export DOCS_HOST=127.0.0.1

# Opcional: caminho da documentação
export DOCS_PATH=docs
```

### Personalização

O portal pode ser personalizado editando:
- **CSS**: `src/agent_tools/documentation/static/style.css`
- **JavaScript**: `src/agent_tools/documentation/static/script.js`
- **Templates**: Métodos em `DocumentationWebPortal`

## 📊 APIs Disponíveis

### Endpoints REST

- `GET /` - Página principal
- `GET /category/{category}` - Página de categoria
- `GET /search?q={query}` - Página de busca
- `GET /sitemap` - Mapa do site
- `GET /recent` - Documentos recentes

### APIs JSON

- `GET /api/search?q={query}` - Busca via API
- `GET /api/navigation` - Estrutura de navegação
- `GET /api/document/{path}/relationships` - Relacionamentos

## 🧪 Testando

```bash
# Testar funcionalidades básicas
python test_portal_portugues.py

# Testar com documentação de exemplo
python -c "from src.agent_tools.documentation.demo import run_documentation_portal_demo; run_documentation_portal_demo()"
```

## 🛠️ Desenvolvimento

### Estrutura do Código

- **`web_portal.py`**: Interface web FastAPI
- **`portal.py`**: Lógica central do portal
- **`search.py`**: Sistema de busca
- **`cli.py`**: Interface de linha de comando
- **`demo.py`**: Demonstrações e exemplos

### Adicionando Funcionalidades

1. **Nova Rota**: Adicione em `_setup_routes()` no `DocumentationWebPortal`
2. **Novo Tipo de Documento**: Atualize `CategoryType` e `DocumentType`
3. **Personalizar Busca**: Modifique `DocumentationSearchEngine`
4. **Novo Template**: Adicione método em `_generate_*_content()`

## 📝 Exemplos de Uso

### Busca Programática

```python
from src.agent_tools.documentation.search import DocumentationSearchEngine

engine = DocumentationSearchEngine("docs")
results = engine.search("API documentation")
print(f"Encontrados {results.total_matches} resultados")
```

### Geração de Conteúdo

```python
from src.agent_tools.documentation.portal import DocumentationPortal

portal = DocumentationPortal("docs")
index_content = portal.generate_main_index()
sitemap = portal.generate_sitemap_with_references()
```

### Cross-References

```python
relationships = portal.get_document_relationships("README.md")
print(f"Cross-references: {len(relationships['cross_references'])}")
print(f"Backlinks: {len(relationships['backlinks'])}")
```

## 🎉 Conclusão

O Portal de Documentação oferece uma solução completa para organizar, navegar e pesquisar documentação de projetos. Com interface em português, busca avançada e cross-references automáticos, facilita o acesso à informação e melhora a experiência do usuário.

Para mais informações, consulte a documentação técnica ou execute os exemplos fornecidos.

"""
Portal Web para Documentação - Interface web baseada em FastAPI.

Este módulo fornece uma interface web para o DocumentationPortal,
permitindo aos usuários navegar, pesquisar e explorar a documentação
através de uma interface web responsiva.
"""

import re
from pathlib import Path
from typing import Optional, List, Dict

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from .portal import DocumentationPortal
from .search import DocumentationSearchEngine
from .models import DocumentationInventory, CategoryType

try:
    import uvicorn
except ImportError:
    uvicorn = None


class DocumentationWebPortal:
    """
    Interface web para o Portal de Documentação.

    Fornece endpoints HTTP para navegar, pesquisar e explorar
    documentação através de uma interface web responsiva.
    """

    def __init__(self, base_path: str = "docs",
                 inventory: Optional[DocumentationInventory] = None):
        """
        Inicializa o portal web.

        Args:
            base_path: Diretório base para documentação
            inventory: Inventário da documentação
        """
        self.base_path = Path(base_path)
        self.portal = DocumentationPortal(base_path, inventory)
        self.search_engine = DocumentationSearchEngine(base_path, inventory)
        self.app = FastAPI(
            title="Portal de Documentação",
            description="Portal centralizado de documentação com busca e navegação",
            version="1.0.0"
        )

        # Setup static files directory
        self.static_dir = Path(__file__).parent / "static"
        self.static_dir.mkdir(exist_ok=True)

        # Setup routes
        self._setup_routes()
        self._create_static_files()
    def _setup_routes(self):
        """Configura as rotas FastAPI para o portal web."""

        @self.app.get("/", response_class=HTMLResponse)
        async def home():
            """Página inicial do portal."""
            main_content = self.portal.generate_main_index()
            navigation = self.portal.navigation_structure
            breadcrumbs = self.portal.generate_breadcrumbs("/")

            html_content = self._generate_html_page(
                title="Portal de Documentação",
                content=main_content,
                navigation=navigation,
                breadcrumbs=breadcrumbs,
                sidebar_items=[]
            )

            return HTMLResponse(content=html_content)
        
        @self.app.get("/category/{category}", response_class=HTMLResponse)
        async def category_page(category: str):
            """Página de índice da categoria."""
            try:
                category_type = CategoryType(category.upper())
            except ValueError as exc:
                raise HTTPException(
                    status_code=404,
                    detail=f"Categoria '{category}' não encontrada"
                ) from exc

            content = self.portal.generate_category_index(category_type)
            navigation = self.portal.navigation_structure
            
            path = f"/category/{category}"
            breadcrumbs = self.portal.generate_breadcrumbs(path)
            sidebar_items = self.portal.get_sidebar_navigation(path)

            html_content = self._generate_html_page(
                title=f"Documentação {category.title()}",
                content=content,
                navigation=navigation,
                breadcrumbs=breadcrumbs,
                sidebar_items=sidebar_items
            )

            return HTMLResponse(content=html_content)
        
        @self.app.get("/category/{category}/{subcategory}", response_class=HTMLResponse)
        async def subcategory_page(category: str, subcategory: str):
            """Página de subcategoria."""
            try:
                category_type = CategoryType(category.upper())
            except ValueError as exc:
                raise HTTPException(
                    status_code=404,
                    detail=f"Categoria '{category}' não encontrada"
                ) from exc

            content = self.portal.generate_category_index(category_type)
            navigation = self.portal.navigation_structure
            
            path = f"/category/{category}/{subcategory}"
            breadcrumbs = self.portal.generate_breadcrumbs(path)
            sidebar_items = self.portal.get_sidebar_navigation(path)

            html_content = self._generate_html_page(
                title=f"Documentação {category.title()} - {subcategory.title()}",
                content=content,
                navigation=navigation,
                breadcrumbs=breadcrumbs,
                sidebar_items=sidebar_items
            )

            return HTMLResponse(content=html_content)

        @self.app.get("/document/{path:path}", response_class=HTMLResponse)
        async def document_page(path: str):
            """Página para visualizar um documento individual."""
            try:
                # Assumindo que DocumentationPortal tem um método para obter
                # conteúdo e metadados e que retorna um dict com 'title' e 'content'
                doc_data = self.portal.get_document_content_and_metadata(path)

                title = doc_data.get('title', 'Documento Sem Título')
                content = doc_data.get('content', '# Documento Não Encontrado')

                # O sidebar pode ser o índice do documento (TOC) ou documentos relacionados
                sidebar_items = self.portal.get_sidebar_navigation(f"/{path}")

                html_content = self._generate_html_page(
                    title=title,
                    content=content,
                    navigation=self.portal.navigation_structure,
                    breadcrumbs=self.portal.generate_breadcrumbs(f"/{path}"),
                    sidebar_items=sidebar_items
                )

                return HTMLResponse(content=html_content)
            except FileNotFoundError as exc:
                raise HTTPException(
                    status_code=404,
                    detail=f"Documento '{path}' não encontrado"
                ) from exc
            except Exception as exc:
                # Captura outros potenciais erros de análise/carregamento de conteúdo
                raise HTTPException(
                    status_code=500,
                    detail=f"Erro ao carregar o documento: {exc}"
                ) from exc
        
        @self.app.get("/search", response_class=HTMLResponse)
        async def search_page(q: Optional[str] = Query(None)):
            """Página de busca com resultados."""
            results = None
            if q:
                search_results = self.search_engine.search(q)
                results = search_results.to_dict()

            content = self._generate_search_content(q or "", results)

            html_content = self._generate_html_page(
                title="Buscar Documentação",
                content=content,
                navigation=self.portal.navigation_structure,
                breadcrumbs=self.portal.generate_breadcrumbs("/search"),
                sidebar_items=[]
            )

            return HTMLResponse(content=html_content)
        
        @self.app.get("/api/search")
        async def api_search(
            q: str = Query(..., description="Consulta de busca"),
            categories: Optional[List[str]] = Query(None),
            document_types: Optional[List[str]] = Query(None),
            max_results: int = Query(50, ge=1, le=100)
        ):
            """Endpoint da API para funcionalidade de busca."""
            filters = {
                'max_results': max_results
            }

            if categories:
                filters['categories'] = categories
            if document_types:
                filters['document_types'] = document_types

            results = self.search_engine.search(q, **filters)
            return results.to_dict()
        
        @self.app.get("/api/navigation")
        async def api_navigation():
            """Endpoint da API para estrutura de navegação."""
            return {
                "navigation": [item.to_dict() for item in self.portal.navigation_structure]
            }

        @self.app.get("/api/document/{path:path}/relationships")
        async def api_document_relationships(path: str):
            """Endpoint da API para relacionamentos de documentos."""
            relationships = self.portal.get_document_relationships(path)
            return relationships
        
        @self.app.get("/sitemap", response_class=HTMLResponse)
        async def sitemap_page():
            """Mapa completo do site com cross-references."""
            content = self.portal.generate_sitemap_with_references()

            html_content = self._generate_html_page(
                title="Mapa do Site",
                content=content,
                navigation=self.portal.navigation_structure,
                breadcrumbs=self.portal.generate_breadcrumbs("/sitemap"),
                sidebar_items=[]
            )

            return HTMLResponse(content=html_content)
        
        @self.app.get("/recent", response_class=HTMLResponse)
        async def recent_page():
            """Página de documentos recentes."""
            recent_docs = self.search_engine.index.get_recent_documents()
            content = self._generate_recent_content(recent_docs)

            html_content = self._generate_html_page(
                title="Atualizações Recentes",
                content=content,
                navigation=self.portal.navigation_structure,
                breadcrumbs=self.portal.generate_breadcrumbs("/recent"),
                sidebar_items=[]
            )

            return HTMLResponse(content=html_content)

        # Mount static files
        self.app.mount("/static", StaticFiles(directory=str(self.static_dir)), name="static")
    
    def _generate_html_page(
        self,
        title: str,
        content: str,
        navigation: List,
        breadcrumbs: List,
        sidebar_items: Optional[List] = None
    ) -> str:
        """Gera uma página HTML completa."""
        nav_html = ""
        for nav_item in navigation:
            nav_html += (f'<a href="{nav_item.path}" class="nav-item">'
                        f'{nav_item.icon} {nav_item.title}</a>')

        breadcrumb_html = ""
        for crumb in breadcrumbs:
            if crumb.is_current:
                # Não exibe o separador após o item atual
                breadcrumb_html += f'<span class="current">{crumb.title}</span>'
            else:
                breadcrumb_html += (f'<a href="{crumb.path}">{crumb.title}</a>'
                                  f'<span class="separator">›</span>')

        # Remove o separador final se houver
        separator_span = '<span class="separator">›</span>'
        if breadcrumb_html.endswith(separator_span):
            breadcrumb_html = breadcrumb_html[:-len(separator_span)]

        sidebar_html = ""
        if sidebar_items:
            # Garante que o container de conteúdo se ajuste quando sidebar presente
            wrapper_class = "content-wrapper"
            sidebar_html = '<aside class="sidebar"><h3>Nesta Seção</h3><ul>'
            for item in sidebar_items:
                # Assumindo que os itens do sidebar têm 'path' e 'title'
                sidebar_html += f'<li><a href="{item.path}">{item.title}</a></li>'
            sidebar_html += '</ul></aside>'
        else:
            # Ajusta o container para largura total se não houver sidebar
            wrapper_class = "content-wrapper no-sidebar"

        # Converte conteúdo markdown para HTML (conversão simples)
        html_content = self._markdown_to_html(content)
        return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} - Portal de Documentação</title>
    <link href="/static/style.css" rel="stylesheet">
    <script src="/static/script.js"></script>
</head>
<body>
    <header class="header">
        <div class="container">
            <h1><a href="/">📚 Portal de Documentação</a></h1>
            <nav class="main-nav">{nav_html}</nav>
            <div class="search-box">
                <form action="/search" method="get">
                    <input type="text" name="q" placeholder="Buscar documentação...">
                    <button type="submit">🔍</button>
                </form>
            </div>
        </div>
    </header>
    
    <main class="main">
        <div class="container">
            <nav class="breadcrumbs">{breadcrumb_html}</nav>
            <div class="{wrapper_class}">
                {sidebar_html}
                <div class="content">
                    <div class="markdown-content">{html_content}</div>
                </div>
            </div>
        </div>
    </main>

    <footer class="footer">
        <div class="container">
            <p>&copy; 2024 Portal de Documentação Agent Tools Toolkit</p>
        </div>
    </footer>
</body>
</html>'''

    def _markdown_to_html(self, markdown_text: str) -> str:
        """Conversão simples de markdown para HTML com suporte a code blocks."""
        html = markdown_text

        # 1. Block-level parsing for code blocks (requires state machine)
        lines = html.split('\n')
        processed_lines = []
        in_code_block = False

        for line in lines:
            line_stripped = line.strip()

            if line_stripped.startswith('```'):
                if in_code_block:
                    processed_lines.append('</code></pre>\n')
                    in_code_block = False
                else:
                    # Captura a linguagem (ex: python, javascript) após ```
                    lang = line_stripped[3:].strip()
                    processed_lines.append(
                        f'\n<pre><code class="language-{lang}">\n')
                    in_code_block = True
                continue

            if in_code_block:
                # Preserva a indentação original dentro dos blocos de código
                processed_lines.append(line)
                continue

            processed_lines.append(line)

        html = '\n'.join(processed_lines)

        # 2. Line-level/Inline parsing (using regex)

        # Headers (H1-H3)
        html = re.sub(r'^\s*#\s+(.+)', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^\s*##\s+(.+)', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^\s*###\s+(.+)', r'<h3>\1</h3>', html, flags=re.MULTILINE)

        # Lists (simples não ordenadas)
        # O re.sub aqui é falho para listas aninhadas, mas mantém estilo original.
        # Em um ambiente real, seria recomendado usar uma biblioteca de Markdown.
        html = re.sub(r'^\s*-\s+(.+)', r'<li>\1</li>', html, flags=re.MULTILINE)
        # Envolve blocos de <li> em <ul>
        # (Este regex é simplificado e pode quebrar com outros blocos entre <li>s)
        html = re.sub(r'(<li>.+?</li>)', r'<ul>\1</ul>', html, flags=re.DOTALL)

        # Links
        html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)

        # Negrito
        html = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', html)

        # Código Inline
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)

        # Adiciona tags <p> (muito simplificado)
        # Converte novas linhas duplas em fechamento/abertura de parágrafo
        html = f'<p>{html.strip()}</p>'
        html = html.replace('\n\n', '</p><p>')

        # Limpa tags <p> indesejadas ao redor de blocos (H1, UL, PRE)
        html = re.sub(r'<p>(<h1>|<h2>|<h3>|<ul>|<pre)', r'\1', html)
        html = re.sub(r'(</h1>|</h2>|</h3>|</ul>|</pre>)</p>', r'\1', html)
        html = re.sub(r'(</h1>|</h2>|</h3>|</ul>|</pre>)\n', r'\1', html)
        html = re.sub(r'\n(<h1>|<h2>|<h3>|<ul>|<pre)', r'\1', html)

        return html
    def _generate_search_content(self, query: str, results: Optional[Dict]) -> str:
        """Gera conteúdo dos resultados de busca."""
        if not results:
            return f"""# Buscar Documentação

Digite um termo para encontrar documentação relevante.

<form action="/search" method="get" style="margin: 20px 0;">
    <input type="text" name="q" value="{query}" placeholder="Buscar documentação..." style="padding: 10px; width: 300px;">
    <button type="submit" style="padding: 10px 20px;">Buscar</button>
</form>"""

        content = f"""# Resultados da Busca

Encontrados {results['total_matches']} resultados em {results['search_time_ms']:.2f}ms para "{query}"

"""

        if results['results']:
            for result in results['results']:
                doc = result['document']
                # Ajuste no link para usar a nova rota /document/{path}
                content += f"""## [{doc['title']}](/document/{doc['path']})

**Categoria:** {doc['category']} | **Tipo:** {doc['doc_type']} | **Pontuação:** {result['relevance_score']:.2f}

"""
                if result['matched_snippets']:
                    for snippet in result['matched_snippets']:
                        content += f"> {snippet}\n\n"

        if results.get('suggestions'):
            content += "\n## Você quis dizer?\n\n"
            for suggestion in results['suggestions']:
                content += f"- [{suggestion}](/search?q={suggestion})\n"

        return content
    def _generate_recent_content(self, recent_docs: List) -> str:
        """Gera conteúdo de documentos recentes."""
        content = "# Documentos Atualizados Recentemente\n\n"

        if not recent_docs:
            content += "Nenhum documento recente encontrado.\n"
            return content

        for doc in recent_docs:
            # Ajuste no link para usar a nova rota /document/{path}
            content += f"""## [{doc.title}](/document/{doc.path})

**Categoria:** {doc.category.value} | **Tipo:** {doc.doc_type.value} | **Modificado:** {doc.last_modified}

"""

        return content

    def _create_static_files(self):
        """Cria arquivos CSS e JavaScript para o portal web."""

        # CSS styles
        css_content = '''
/* Estilos do Portal de Documentação */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f8f9fa;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

/* Header */
.header {
    background: #2c3e50;
    color: white;
    padding: 1rem 0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header h1 a {
    color: white;
    text-decoration: none;
    font-size: 1.5rem;
}

.header .container {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
}

.main-nav {
    display: flex;
    gap: 1rem;
    flex-wrap: wrap;
}

.nav-item {
    color: #ecf0f1;
    text-decoration: none;
    padding: 0.5rem 1rem;
    border-radius: 4px;
    transition: background-color 0.3s;
}

.nav-item:hover {
    background-color: #34495e;
    color: white;
}

.search-box {
    display: flex;
    gap: 0.5rem;
}

.search-box input {
    padding: 0.5rem;
    border: none;
    border-radius: 4px;
    min-width: 200px;
}

.search-box button {
    padding: 0.5rem 1rem;
    background: #3498db;
    color: white;
    border: none;
    border-radius: 4px;
    cursor: pointer;
}

/* Main content */
.main {
    min-height: calc(100vh - 120px);
    padding: 2rem 0;
}

.breadcrumbs {
    margin-bottom: 1rem;
    padding: 0.5rem 0;
    border-bottom: 1px solid #dee2e6;
}

.breadcrumbs a {
    color: #3498db;
    text-decoration: none;
}

.breadcrumbs .separator {
    margin: 0 0.5rem;
    color: #6c757d;
}

.breadcrumbs .current {
    color: #6c757d;
    font-weight: 500;
}

.content-wrapper {
    display: grid;
    grid-template-columns: 250px 1fr;
    gap: 2rem;
}

.content-wrapper.no-sidebar {
    grid-template-columns: 1fr;
}

/* Sidebar */
.sidebar {
    background: white;
    padding: 1.5rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    height: fit-content;
    position: sticky; /* Mantém sidebar visível ao rolar */
    top: 20px;
}

.sidebar h3 {
    margin-bottom: 1rem;
    color: #2c3e50;
}

.sidebar ul {
    list-style: none;
}

.sidebar li {
    margin-bottom: 0.5rem;
}

.sidebar a {
    color: #3498db;
    text-decoration: none;
    padding: 0.25rem 0;
    display: block;
}

.sidebar a:hover {
    color: #2980b9;
}

/* Content */
.content {
    background: white;
    padding: 2rem;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.markdown-content h1,
.markdown-content h2,
.markdown-content h3,
.markdown-content h4,
.markdown-content h5,
.markdown-content h6 {
    margin-top: 2rem;
    margin-bottom: 1rem;
    color: #2c3e50;
}

.markdown-content h1 {
    margin-top: 0;
    border-bottom: 2px solid #3498db;
    padding-bottom: 0.5rem;
}

.markdown-content p {
    margin-bottom: 1rem;
}

.markdown-content ul,
.markdown-content ol {
    margin-bottom: 1rem;
    padding-left: 2rem;
}

.markdown-content li {
    margin-bottom: 0.5rem;
}

.markdown-content a {
    color: #3498db;
    text-decoration: none;
}

.markdown-content a:hover {
    text-decoration: underline;
}

.markdown-content code {
    background: #f8f9fa;
    padding: 0.2rem 0.4rem;
    border-radius: 3px;
    font-family: 'Monaco', 'Consolas', monospace;
}

.markdown-content pre {
    background: #272822; /* Fundo escuro para código */
    color: #f8f8f2;
    padding: 1rem;
    border-radius: 4px;
    overflow-x: auto;
    margin-bottom: 1rem;
}

/* Destaque de busca */
mark {
    background-color: #ffeb3b;
    padding: 0 2px;
}

/* Search results */
.search-result {
    border-bottom: 1px solid #dee2e6;
    padding: 1rem 0;
}

.search-result:last-child {
    border-bottom: none;
}

.search-result h3 {
    margin-bottom: 0.5rem;
}

.search-result h3 a {
    color: #3498db;
    text-decoration: none;
}

.result-meta {
    color: #6c757d;
    font-size: 0.9rem;
    margin-bottom: 0.5rem;
}

.snippet {
    background: #f8f9fa;
    padding: 0.5rem;
    border-left: 3px solid #3498db;
    margin: 0.5rem 0;
    font-size: 0.9rem;
}

.suggestions {
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid #dee2e6;
}

.suggestion {
    display: inline-block;
    background: #e9ecef;
    padding: 0.25rem 0.5rem;
    margin: 0.25rem;
    border-radius: 4px;
    color: #495057;
    text-decoration: none;
}

.suggestion:hover {
    background: #dee2e6;
}

/* Recent docs */
.recent-doc {
    border-bottom: 1px solid #dee2e6;
    padding: 1rem 0;
}

.recent-doc:last-child {
    border-bottom: none;
}

.doc-meta {
    color: #6c757d;
    font-size: 0.9rem;
}

/* Footer */
.footer {
    background: #2c3e50;
    color: #ecf0f1;
    text-align: center;
    padding: 1rem 0;
    margin-top: 2rem;
}

/* Responsive design */
@media (max-width: 768px) {
    .header .container {
        flex-direction: column;
        gap: 1rem;
    }
    
    .content-wrapper {
        grid-template-columns: 1fr;
    }
    
    .sidebar {
        order: 2;
        position: static; /* Remove sticky em mobile */
    }
    
    .search-box input {
        min-width: 150px;
    }
}
'''

        # JavaScript
        js_content = '''
// Documentation Portal JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Search functionality
    const searchInput = document.querySelector('.search-box input[name="q"]');
    
    // Auto-focus search on '/' key
    document.addEventListener('keydown', function(e) {
        // Verifica se a tecla é '/' e se o foco não está em um campo de formulário
        if (e.key === '/' && !e.ctrlKey && !e.metaKey && 
            document.activeElement.tagName !== 'INPUT' && 
            document.activeElement.tagName !== 'TEXTAREA' &&
            document.activeElement.tagName !== 'SELECT'
            ) {
            e.preventDefault();
            searchInput.focus();
        }
    });
    
    // Highlight search terms in results (simplified)
    const urlParams = new URLSearchParams(window.location.search);
    const searchQuery = urlParams.get('q');
    
    if (searchQuery && window.location.pathname === '/search') {
        highlightSearchTerms(searchQuery);
    }
    // Smooth scrolling for anchor links (useful for TOC)
    document.querySelectorAll('.sidebar a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

function highlightSearchTerms(query) {
    // Escapa caracteres especiais e divide a query em termos
    const terms = query.toLowerCase().split(/\\s+/).filter(t => t.length > 2);
    
    if (terms.length === 0) return;

    // Seleciona o conteúdo que deve ser destacado
    const content = document.querySelector('.content');
    if (!content) return;

    // Cria TreeWalker para percorrer apenas nós de texto, evitando script/estilo
    const walker = document.createTreeWalker(
        content,
        NodeFilter.SHOW_TEXT,
        // Filtra nós de texto que não estejam dentro de tags não modificáveis
        { acceptNode: (node) => {
            const parentTagName = node.parentNode.tagName;
            // Não modifica texto dentro de <code> ou <mark> (se já destacado)
            if (parentTagName === 'CODE' || parentTagName === 'MARK' ||
                parentTagName === 'STYLE' || parentTagName === 'SCRIPT') {
                return NodeFilter.FILTER_REJECT;
            }
            return NodeFilter.FILTER_ACCEPT;
        }},
        false
    );
    const textNodes = [];
    let node;

    while (node = walker.nextNode()) {
        textNodes.push(node);
    }
    
    textNodes.forEach(textNode => {
        let text = textNode.textContent;
        let highlightedText = text;
        
        terms.forEach(term => {
            // Cria regex para substituir o termo, ignorando caso
            const regex = new RegExp(`(${term.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\$&')})`, 'gi');
            highlightedText = highlightedText.replace(regex, '<mark>$1</mark>');
        });
        if (highlightedText !== text) {
            // Se houve substituição, substitui nó de texto por span com HTML destacado
            const span = document.createElement('span');
            span.innerHTML = highlightedText;
            textNode.parentNode.replaceChild(span, textNode);
        }
    });
}
'''
        # Write static files
        (self.static_dir / "style.css").write_text(css_content)
        (self.static_dir / "script.js").write_text(js_content)

    def get_app(self) -> FastAPI:
        """Get the FastAPI application instance."""
        return self.app

    def start_server(self, host: str = "127.0.0.1", port: int = 8000):
        """Start the documentation web portal server."""
        if uvicorn is None:
            raise ImportError(
                "uvicorn é necessário para executar o servidor web. "
                "Instale com: pip install uvicorn[standard]"
            )
        uvicorn.run(self.app, host=host, port=port)


def create_documentation_web_portal(
    base_path: str = "docs",
    inventory: Optional[DocumentationInventory] = None
) -> FastAPI:
    """
    Cria e configura um portal web de documentação.

    Args:
        base_path: Diretório base para documentação
        inventory: Inventário da documentação

    Returns:
        Aplicação FastAPI configurada
    """
    portal = DocumentationWebPortal(base_path, inventory)
    return portal.get_app()

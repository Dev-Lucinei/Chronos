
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
    const terms = query.toLowerCase().split(/\s+/).filter(t => t.length > 2);
    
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
            const regex = new RegExp(`(${term.replace(/[.*+?^${}()|[\]\\]/g, '\$&')})`, 'gi');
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

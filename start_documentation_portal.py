"""
Script para iniciar o Portal de Documentação.

Este script facilita o acesso ao portal web da documentação.
"""

import uvicorn
import sys
from pathlib import Path

# Adicionar o diretório src ao path para importações
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.web_portal import create_documentation_web_portal
from agent_tools.documentation.organizer import ContentOrganizer

def start_portal():
    """Inicia o portal de documentação."""
    print("🚀 Iniciando Portal de Documentação...")
    print("=" * 50)
    
    # Configurações
    docs_path = "docs"
    host = "127.0.0.1"
    port = 8080
    
    # Verificar se o diretório docs existe
    docs_dir = Path(docs_path)
    if not docs_dir.exists():
        print(f"📁 Criando diretório de documentação: {docs_path}")
        docs_dir.mkdir(parents=True, exist_ok=True)
        
        # Criar arquivo README básico
        readme_path = docs_dir / "README.md"
        readme_content = """# Documentação do Projeto

Bem-vindo ao portal de documentação!

## Categorias Disponíveis

- **Técnica**: Documentação técnica, APIs, arquitetura
- **Usuário**: Guias do usuário, tutoriais
- **Especificações**: Requisitos, design, tarefas
- **Executiva**: Relatórios, resumos
- **Contribuição**: Diretrizes para contribuidores

## Como Usar

1. Navegue pelas categorias usando o menu superior
2. Use a busca para encontrar conteúdo específico
3. Explore os links relacionados em cada documento
"""
        readme_path.write_text(readme_content, encoding='utf-8')
        print(f"   ✅ Arquivo README.md criado")
    
    # Analisar documentação existente
    print(f"📊 Analisando documentação em: {docs_path}")
    try:
        organizer = ContentOrganizer(docs_path)
        inventory = organizer.analyze_existing_docs()
        print(f"   ✅ Encontrados {inventory.total_files} documentos")
    except Exception as e:
        print(f"   ⚠️  Aviso: {e}")
        inventory = None
    
    # Criar aplicação web
    print("🌐 Criando aplicação web...")
    app = create_documentation_web_portal(docs_path, inventory)
    
    # Informações de acesso
    print(f"\n🎯 Portal de Documentação iniciado!")
    print(f"   📁 Diretório: {Path(docs_path).absolute()}")
    print(f"   🌐 URL: http://{host}:{port}")
    print(f"   📚 Documentos: {inventory.total_files if inventory else 'N/A'}")
    print(f"\n🔍 Funcionalidades disponíveis:")
    print(f"   • Navegação hierárquica")
    print(f"   • Busca full-text")
    print(f"   • Cross-references automáticos")
    print(f"   • Interface responsiva")
    print(f"\n⌨️  Pressione Ctrl+C para parar o servidor")
    print("=" * 50)
    
    try:
        # Iniciar servidor
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n👋 Portal de documentação parado")
    except Exception as e:
        print(f"\n❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_portal()
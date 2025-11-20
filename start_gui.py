"""
Script para iniciar a interface gráfica do Agent Tools Toolkit.

Este script inicia um servidor web Flask que fornece uma interface
gráfica moderna para gerenciar e executar todas as ferramentas.
"""

import sys
import os
from pathlib import Path
import webbrowser
import time
import threading

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.gui.app import create_app


def open_browser(port=5000):
    """Abre o navegador após um pequeno delay."""
    time.sleep(1.5)
    webbrowser.open(f'http://localhost:{port}')


def main():
    """Função principal."""
    print("=" * 80)
    print("AGENT TOOLS TOOLKIT - INTERFACE GRAFICA")
    print("=" * 80)
    print()
    print("Inicializando servidor web...")
    print()
    
    # Criar aplicação Flask
    app = create_app()
    
    # Configurações
    port = 5000
    host = '0.0.0.0'
    
    print(f"Servidor iniciado com sucesso!")
    print()
    print(f"Acesse a interface em: http://localhost:{port}")
    print()
    print("Estatisticas:")
    print("   - 14 ferramentas disponiveis")
    print("   - 6 ferramentas basicas")
    print("   - 8 ferramentas metodologicas")
    print()
    print("Dica: Pressione Ctrl+C para encerrar o servidor")
    print("=" * 80)
    print()
    
    # Abrir navegador em thread separada
    threading.Thread(target=open_browser, args=(port,), daemon=True).start()
    
    # Iniciar servidor
    try:
        app.run(
            host=host,
            port=port,
            debug=False,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n" + "=" * 80)
        print("Servidor encerrado pelo usuario")
        print("=" * 80)
        sys.exit(0)


if __name__ == '__main__':
    main()

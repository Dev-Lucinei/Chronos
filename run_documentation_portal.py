#!/usr/bin/env python3
"""
Script para executar o portal de documentação.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.web_portal import DocumentationWebPortal

def main():
    """Executa o portal de documentação."""
    print("Iniciando portal de documentação...")
    
    try:
        # Criar portal
        portal = DocumentationWebPortal(
            base_path="docs"
        )
        
        print("Iniciando servidor web...")
        print("Portal disponível em: http://localhost:8001")
        print("Pressione Ctrl+C para parar o servidor")
        
        # Iniciar servidor
        portal.start_server(host="127.0.0.1", port=8001)
        
    except KeyboardInterrupt:
        print("\nServidor parado pelo usuário")
        return 0
    except Exception as e:
        print(f"Erro ao iniciar portal: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""
Servidor MCP simplificado para Agent Tools Toolkit.

Este é um wrapper que utiliza o servidor MCP principal com correções
para os problemas identificados no projeto.
"""

import sys
import os
from pathlib import Path

# Adiciona o diretório src ao path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Importa e executa o servidor principal
if __name__ == "__main__":
    try:
        # Tenta importar o servidor MCP principal
        import mcp_server

        mcp_server.main()
    except ImportError:
        # Fallback para o servidor HTTP se MCP não estiver disponível
        print("MCP não disponível, iniciando servidor HTTP...")
        try:
            import start_mcp_server

            start_mcp_server.main()
        except ImportError:
            print("Erro: Nenhum servidor disponível")
            print("Instale as dependências: pip install -r requirements.txt")
            sys.exit(1)

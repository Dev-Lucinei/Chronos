#!/usr/bin/env python3
"""
Script para corrigir imports e iniciar o servidor MCP.
"""

import uvicorn
import sys
import os

def setup_python_path():
    """Configura o PYTHONPATH para resolver imports relativos."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    src_path = os.path.join(current_dir, 'src')
    
    # Adiciona os caminhos necessários
    paths_to_add = [
        current_dir,  # Diretório raiz
        src_path,     # Diretório src
        os.path.join(src_path, 'agent_tools'),  # Diretório agent_tools
    ]
    
    for path in paths_to_add:
        if os.path.exists(path) and path not in sys.path:
            sys.path.insert(0, path)
    
    # Define PYTHONPATH também como variável de ambiente
    current_pythonpath = os.environ.get('PYTHONPATH', '')
    new_pythonpath = os.pathsep.join(paths_to_add)
    
    if current_pythonpath:
        os.environ['PYTHONPATH'] = f"{new_pythonpath}{os.pathsep}{current_pythonpath}"
    else:
        os.environ['PYTHONPATH'] = new_pythonpath
    
    print(f"PYTHONPATH configurado: {os.environ['PYTHONPATH']}")

if __name__ == "__main__":
    print("Configurando ambiente Python...")
    setup_python_path()
    
    print("Iniciando servidor MCP na porta 8000...")
    print("Endpoints disponíveis:")
    print("   GET  / - Lista todas as ferramentas")
    print("   POST /tools/{tool_name} - Executa uma ferramenta")
    print("   GET  /docs - Documentação interativa da API")
    print()
    
    try:
        uvicorn.run(
            "mcp_server.main:app",
            host="127.0.0.1",
            port=8000,
            reload=True,
            app_dir="src"
        )
    except Exception as e:
        print(f"Erro ao iniciar servidor: {e}")
        print("Tente executar: python start_mcp_server.py")
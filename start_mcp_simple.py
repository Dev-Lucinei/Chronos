#!/usr/bin/env python3
"""
Script simples para iniciar o servidor MCP no Windows.
"""

import uvicorn
import sys
import os

# Configuração de paths para Windows
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
agent_tools_path = os.path.join(src_path, 'agent_tools')

# Adiciona paths ao sys.path
for path in [current_dir, src_path, agent_tools_path]:
    if os.path.exists(path) and path not in sys.path:
        sys.path.insert(0, path)

# Configura PYTHONPATH
pythonpath_parts = [current_dir, src_path, agent_tools_path]
os.environ['PYTHONPATH'] = ';'.join(pythonpath_parts)

if __name__ == "__main__":
    print("Iniciando servidor MCP na porta 8000...")
    print("Endpoints disponíveis:")
    print("   GET  / - Lista todas as ferramentas")
    print("   POST /tools/{tool_name} - Executa uma ferramenta")
    print("   GET  /docs - Documentação interativa da API")
    print()
    
    uvicorn.run(
        "mcp_server.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        app_dir="src"
    )
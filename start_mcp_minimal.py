#!/usr/bin/env python3
"""
Servidor MCP minimal para evitar problemas de imports circulares.
"""

import uvicorn
import sys
import os
from pathlib import Path

# Configuração de paths
current_dir = Path(__file__).parent.absolute()
src_path = current_dir / 'src'
agent_tools_path = src_path / 'agent_tools'

# Adiciona paths ao sys.path
for path in [str(current_dir), str(src_path), str(agent_tools_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)

# Configura PYTHONPATH
os.environ['PYTHONPATH'] = ';'.join([str(current_dir), str(src_path), str(agent_tools_path)])

if __name__ == "__main__":
    print("Iniciando servidor MCP minimal na porta 8001...")
    print("Modo: Apenas ferramentas funcionais, sem imports problemáticos")
    print()
    
    try:
        uvicorn.run(
            "mcp_server_minimal.main:app",
            host="127.0.0.1",
            port=8001,
            reload=False,  # Desabilita reload para evitar problemas
            app_dir=str(src_path)
        )
    except Exception as e:
        print(f"Erro ao iniciar servidor: {e}")
        print("Verifique se todas as dependências estão instaladas")
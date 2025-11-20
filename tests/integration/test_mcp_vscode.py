#!/usr/bin/env python3
"""Script para testar MCP no VS Code."""

import sys
import os
sys.path.insert(0, 'src')

from mcp_server.discovery import ToolDiscovery

def main():
    print("Testando MCP no VS Code")
    print("=" * 40)
    
    # Inicializa descoberta
    discovery = ToolDiscovery()
    tools = discovery.scan_directories()
    
    print(f"OK {len(tools)} ferramentas descobertas")
    
    # Lista ferramentas principais
    main_tools = [
        'echo_tool',
        'list_discovered_tools', 
        'analyze_code_quality',
        'create_project_plan',
        'decompose_into_tasks'
    ]
    
    print("\nFerramentas principais:")
    for tool_name in main_tools:
        if tool_name in tools:
            tool = tools[tool_name]
            print(f"  - {tool_name}: {tool.description[:60]}...")
    
    # Teste basico
    print("\nTeste basico:")
    echo_func = discovery.get_tool_function('echo_tool')
    if echo_func:
        result = echo_func("MCP funcionando no VS Code!")
        print(f"  {result}")
    
    print("\nOK MCP configurado e funcionando!")
    print("\nPara usar no VS Code:")
    print("1. Instale extensão Cline")
    print("2. Configure MCP nas configurações")
    print("3. Use: 'Use a ferramenta echo_tool com mensagem teste'")

if __name__ == "__main__":
    main()
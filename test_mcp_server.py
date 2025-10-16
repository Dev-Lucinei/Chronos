#!/usr/bin/env python3
"""
Script para testar o servidor MCP localmente.
"""

import requests
import json

def test_server():
    """Testa o servidor MCP."""
    base_url = "http://127.0.0.1:8000"
    
    print("Testando servidor MCP...")
    
    # Teste 1: Listar ferramentas
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            tools = response.json()
            print(f"✓ Servidor respondeu com {len(tools)} ferramentas")
            
            # Mostra as primeiras 3 ferramentas
            for i, tool in enumerate(tools[:3]):
                print(f"  - {tool['name']}: {tool['description'][:50]}...")
        else:
            print(f"✗ Erro ao listar ferramentas: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Erro de conexão: {e}")
        return False
    
    # Teste 2: Testar ferramenta echo
    try:
        payload = {
            "args": {
                "text": "Teste de conexão MCP"
            }
        }
        
        response = requests.post(
            f"{base_url}/tools/echo_tool",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Echo funcionou: {result}")
        else:
            print(f"✗ Erro no echo: {response.status_code}")
            print(f"  Resposta: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Erro no teste echo: {e}")
        return False
    
    # Teste 3: Testar uma ferramenta real
    try:
        # Procura por uma ferramenta de planejamento
        planning_tools = [t for t in tools if 'plan' in t['name'].lower()]
        if planning_tools:
            tool_name = planning_tools[0]['name']
            print(f"Testando ferramenta: {tool_name}")
            
            payload = {
                "args": {
                    "task_description": "Criar um sistema de blog simples",
                    "project_path": "."
                }
            }
            
            response = requests.post(
                f"{base_url}/tools/{tool_name}",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ Ferramenta {tool_name} funcionou")
                print(f"  Resultado: {str(result)[:100]}...")
            else:
                print(f"✗ Erro na ferramenta {tool_name}: {response.status_code}")
                print(f"  Resposta: {response.text[:200]}...")
        else:
            print("! Nenhuma ferramenta de planejamento encontrada para teste")
    except Exception as e:
        print(f"✗ Erro no teste de ferramenta: {e}")
    
    print("\nTeste concluído!")
    return True

if __name__ == "__main__":
    test_server()
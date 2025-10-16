#!/usr/bin/env python3
"""
Script de teste para validar a funcionalidade do servidor MCP.
"""

import sys
import os
import json
from fastapi.testclient import TestClient

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from mcp_server.main import app

def test_mcp_server():
    """Testa a funcionalidade básica do servidor MCP."""
    client = TestClient(app)
    
    print("🧪 Testando servidor MCP...")
    print("=" * 50)
    
    # Teste 1: Listar ferramentas
    print("📋 Teste 1: Listando ferramentas disponíveis")
    response = client.get("/")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        tools = response.json()
        print(f"✅ Ferramentas encontradas: {len(tools)}")
        for tool in tools:
            print(f"   - {tool['name']}: {tool['description']}")
    else:
        print(f"❌ Erro ao listar ferramentas: {response.text}")
        return False
    
    print()
    
    # Teste 2: Executar ferramenta echo
    print("🔧 Teste 2: Executando ferramenta echo_tool")
    test_payload = {
        "args": {
            "text": "Hello, MCP Server!"
        }
    }
    
    response = client.post("/tools/echo_tool", json=test_payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Resultado: {result['result']}")
    else:
        print(f"❌ Erro ao executar ferramenta: {response.text}")
        return False
    
    print()
    
    # Teste 3: Testar ferramenta inexistente
    print("🚫 Teste 3: Testando ferramenta inexistente")
    response = client.post("/tools/nonexistent_tool", json=test_payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 404:
        print("✅ Erro 404 retornado corretamente para ferramenta inexistente")
    else:
        print(f"❌ Status inesperado: {response.status_code}")
        return False
    
    print()
    
    # Teste 4: Testar argumentos inválidos
    print("⚠️  Teste 4: Testando argumentos inválidos")
    invalid_payload = {
        "args": {
            "wrong_param": "test"
        }
    }
    
    response = client.post("/tools/echo_tool", json=invalid_payload)
    print(f"Status: {response.status_code}")
    
    if response.status_code == 400:
        print("✅ Erro 400 retornado corretamente para argumentos inválidos")
    else:
        print(f"❌ Status inesperado: {response.status_code}")
        return False
    
    print()
    print("🎉 Todos os testes passaram! Servidor MCP está funcionando corretamente.")
    return True

if __name__ == "__main__":
    try:
        success = test_mcp_server()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ Erro durante os testes: {e}")
        sys.exit(1)
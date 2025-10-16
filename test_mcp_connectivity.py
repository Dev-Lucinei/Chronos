#!/usr/bin/env python3
"""
Script para testar a conectividade entre Gemini CLI e servidor MCP.

Este script valida se a configuração está correta e se os endpoints
estão funcionando adequadamente.
"""

import json
import requests
import sys
from pathlib import Path
from typing import Dict, Any, Optional

def load_gemini_config() -> Optional[Dict[str, Any]]:
    """Carrega a configuração do Gemini CLI."""
    # Tenta primeiro o diretório local do projeto
    local_settings = Path('.gemini/settings.json')
    if local_settings.exists():
        config_path = local_settings
    else:
        # Tenta o diretório home do usuário
        home_settings = Path.home() / '.gemini' / 'settings.json'
        if home_settings.exists():
            config_path = home_settings
        else:
            print("❌ Arquivo de configuração do Gemini CLI não encontrado")
            return None
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        print(f"✅ Configuração carregada de: {config_path}")
        return config
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao ler configuração: {e}")
        return None

def validate_mcp_servers_config(config: Dict[str, Any]) -> bool:
    """Valida a configuração dos servidores MCP."""
    if 'mcpServers' not in config:
        print("❌ Seção 'mcpServers' não encontrada na configuração")
        return False
    
    mcp_servers = config['mcpServers']
    if not mcp_servers:
        print("❌ Nenhum servidor MCP configurado")
        return False
    
    print(f"✅ Encontrados {len(mcp_servers)} servidor(es) MCP:")
    
    valid_servers = 0
    for server_name, server_config in mcp_servers.items():
        print(f"   📡 {server_name}")
        
        if 'httpUrl' not in server_config:
            print(f"      ❌ URL não configurada")
            continue
        
        url = server_config['httpUrl']
        print(f"      🔗 URL: {url}")
        
        # Verifica se a URL não tem endpoints incorretos
        if url.endswith('/mcp'):
            print(f"      ⚠️  URL contém endpoint '/mcp' incorreto")
            print(f"      💡 Deveria ser: {url.replace('/mcp', '')}")
            continue
        
        valid_servers += 1
        print(f"      ✅ Configuração válida")
    
    return valid_servers > 0

def test_server_endpoints(base_url: str) -> bool:
    """Testa os endpoints do servidor MCP."""
    print(f"\n🔍 Testando endpoints do servidor: {base_url}")
    
    # Teste 1: Health check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print("✅ /health - OK")
            print(f"   Status: {health_data.get('status', 'N/A')}")
            print(f"   Versão: {health_data.get('server_version', 'N/A')}")
            print(f"   Ferramentas: {health_data.get('tools_discovered', 0)}")
        else:
            print(f"❌ /health - Erro {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ /health - Erro de conexão: {e}")
        return False
    
    # Teste 2: Listagem de ferramentas (endpoint raiz)
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            tools = response.json()
            print(f"✅ / - OK ({len(tools)} ferramentas disponíveis)")
            
            # Lista algumas ferramentas
            if tools:
                print("   Ferramentas encontradas:")
                for i, tool in enumerate(tools[:5]):  # Mostra apenas as primeiras 5
                    print(f"     • {tool.get('name', 'N/A')}: {tool.get('description', 'N/A')[:60]}...")
                if len(tools) > 5:
                    print(f"     ... e mais {len(tools) - 5} ferramentas")
            else:
                print("   ⚠️  Nenhuma ferramenta descoberta")
        else:
            print(f"❌ / - Erro {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ / - Erro de conexão: {e}")
        return False
    
    # Teste 3: Endpoint de execução (se houver ferramentas)
    if tools:
        tool_name = tools[0]['name']
        try:
            # Faz uma requisição de teste (esperamos erro 400/422 por parâmetros inválidos)
            response = requests.post(f"{base_url}/tools/{tool_name}", 
                                   json={"args": {}}, timeout=5)
            if response.status_code in [200, 400, 422]:
                print(f"✅ /tools/{{tool_name}} - OK (endpoint acessível)")
            else:
                print(f"❌ /tools/{{tool_name}} - Erro {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ /tools/{{tool_name}} - Erro de conexão: {e}")
            return False
    
    # Teste 4: Verifica se endpoint incorreto /mcp retorna 404
    try:
        response = requests.get(f"{base_url}/mcp", timeout=5)
        if response.status_code == 404:
            print("✅ /mcp - Corretamente retorna 404 (endpoint não existe)")
        else:
            print(f"⚠️  /mcp - Retorna {response.status_code} (deveria ser 404)")
    except requests.exceptions.RequestException:
        print("✅ /mcp - Endpoint não existe (como esperado)")
    
    return True

def main():
    """Função principal do script de teste."""
    print("🧪 Teste de Conectividade MCP - Agent Tools")
    print("=" * 50)
    
    # Carrega configuração do Gemini CLI
    config = load_gemini_config()
    if not config:
        sys.exit(1)
    
    # Valida configuração dos servidores MCP
    if not validate_mcp_servers_config(config):
        print("\n❌ Configuração inválida")
        sys.exit(1)
    
    # Testa cada servidor configurado
    all_tests_passed = True
    for server_name, server_config in config['mcpServers'].items():
        if 'httpUrl' not in server_config:
            continue
        
        base_url = server_config['httpUrl']
        print(f"\n🧪 Testando servidor: {server_name}")
        
        if not test_server_endpoints(base_url):
            print(f"❌ Falha nos testes para {server_name}")
            all_tests_passed = False
        else:
            print(f"✅ Todos os testes passaram para {server_name}")
    
    # Resultado final
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("🎉 Todos os testes de conectividade passaram!")
        print("\n💡 Próximos passos:")
        print("   1. O servidor MCP está funcionando corretamente")
        print("   2. A configuração do Gemini CLI está válida")
        print("   3. Você pode usar o Gemini CLI para acessar as ferramentas")
        print("\n📖 Exemplo de uso no Gemini CLI:")
        print("   gemini tools list")
        print("   gemini tools run <nome_da_ferramenta>")
    else:
        print("❌ Alguns testes falharam")
        print("\n🔧 Possíveis soluções:")
        print("   1. Verifique se o servidor MCP está rodando:")
        print("      python start_mcp_server.py")
        print("   2. Verifique a configuração em ~/.gemini/settings.json")
        print("   3. Certifique-se de que não há firewall bloqueando a porta 8000")
        sys.exit(1)

if __name__ == "__main__":
    main()
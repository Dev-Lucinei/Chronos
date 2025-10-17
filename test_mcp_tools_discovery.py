#!/usr/bin/env python3
"""
Script para descobrir ferramentas MCP disponíveis em todos os ambientes.
"""

import requests
import json
import subprocess
import sys
from pathlib import Path

def test_http_server():
    """Testa servidor HTTP (se disponível)."""
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        if response.status_code == 200:
            tools = response.json()
            print(f"🌐 Servidor HTTP (porta 8000): {len(tools)} ferramentas")
            for tool in tools[:5]:  # Mostra primeiras 5
                print(f"   - {tool['name']}: {tool['description'][:50]}...")
            return True
    except Exception as e:
        print(f"❌ Servidor HTTP não disponível: {e}")
        return False

def test_mcp_real_server():
    """Testa servidor MCP real via script de teste."""
    try:
        result = subprocess.run([
            sys.executable, "test_mcp_server.py"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            for line in lines:
                if "ferramentas" in line and "✓" in line:
                    print(f"🎯 Servidor MCP Real: {line.strip()}")
                elif "funcionou" in line and "✓" in line:
                    print(f"   ✅ {line.strip()}")
            return True
        else:
            print(f"❌ Erro no servidor MCP: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Não foi possível testar servidor MCP: {e}")
        return False

def check_kiro_config():
    """Verifica configuração do Kiro IDE."""
    kiro_config = Path(".kiro/settings/mcp.json")
    if kiro_config.exists():
        try:
            with open(kiro_config, 'r') as f:
                config = json.load(f)
            
            servers = config.get("mcpServers", {})
            print(f"🎨 Kiro IDE: {len(servers)} servidor(es) configurado(s)")
            
            for name, server in servers.items():
                auto_approve = server.get("autoApprove", [])
                print(f"   - {name}: {len(auto_approve)} ferramentas auto-aprovadas")
                for tool in auto_approve:
                    print(f"     ✅ {tool}")
            return True
        except Exception as e:
            print(f"❌ Erro ao ler configuração Kiro: {e}")
            return False
    else:
        print("❌ Configuração Kiro não encontrada")
        return False

def check_vscode_config():
    """Verifica configuração do VS Code."""
    vscode_config = Path(".vscode/mcp.json")
    if vscode_config.exists():
        try:
            with open(vscode_config, 'r') as f:
                config = json.load(f)
            
            servers = config.get("mcpServers", {})
            print(f"💻 VS Code: {len(servers)} servidor(es) configurado(s)")
            
            for name, server in servers.items():
                command = server.get("command", "N/A")
                args = server.get("args", [])
                print(f"   - {name}: {command} {' '.join(args)}")
            return True
        except Exception as e:
            print(f"❌ Erro ao ler configuração VS Code: {e}")
            return False
    else:
        print("❌ Configuração VS Code não encontrada")
        return False

def check_gemini_config():
    """Verifica configuração do Gemini CLI."""
    gemini_config = Path(".gemini/settings.json")
    if gemini_config.exists():
        try:
            with open(gemini_config, 'r') as f:
                config = json.load(f)
            
            servers = config.get("mcpServers", {})
            print(f"🌟 Gemini CLI: {len(servers)} servidor(es) configurado(s)")
            
            for name, server in servers.items():
                if "httpUrl" in server:
                    print(f"   - {name}: HTTP {server['httpUrl']}")
                elif "command" in server:
                    print(f"   - {name}: Comando {server['command']}")
            return True
        except Exception as e:
            print(f"❌ Erro ao ler configuração Gemini: {e}")
            return False
    else:
        print("❌ Configuração Gemini não encontrada")
        return False

def main():
    """Função principal."""
    print("🔍 Descobrindo Ferramentas MCP Disponíveis\n")
    print("=" * 50)
    
    # Testa configurações
    print("\n📋 CONFIGURAÇÕES:")
    kiro_ok = check_kiro_config()
    vscode_ok = check_vscode_config()
    gemini_ok = check_gemini_config()
    
    # Testa servidores
    print("\n🔧 SERVIDORES:")
    http_ok = test_http_server()
    mcp_ok = test_mcp_real_server()
    
    # Resumo
    print("\n📊 RESUMO:")
    print(f"   Kiro IDE: {'✅' if kiro_ok else '❌'}")
    print(f"   VS Code: {'✅' if vscode_ok else '❌'}")
    print(f"   Gemini CLI: {'✅' if gemini_ok else '❌'}")
    print(f"   Servidor HTTP: {'✅' if http_ok else '❌'}")
    print(f"   Servidor MCP: {'✅' if mcp_ok else '❌'}")
    
    # Ferramentas disponíveis
    print(f"\n🎯 FERRAMENTAS PRINCIPAIS:")
    print("   - echo_tool: Teste de conectividade")
    print("   - analyze_quality: Análise de qualidade de código")
    print("   - generate_documentation: Geração de documentação")
    
    print(f"\n💡 COMO USAR:")
    if kiro_ok:
        print("   Kiro IDE: Use no chat ou MCP Server View")
    if vscode_ok:
        print("   VS Code: Use via Google Gemini Extension ou MCP Gallery")
    if gemini_ok:
        print("   Gemini CLI: Use 'gemini mcp tools agent-tools-toolkit'")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Script de configuração automática para MCP (Model Context Protocol).

Este script configura automaticamente o projeto para usar MCP com diferentes clientes.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional

def get_project_root() -> Path:
    """Retorna o diretório raiz do projeto."""
    return Path(__file__).parent

def create_env_file():
    """Cria arquivo .env com configurações padrão."""
    project_root = get_project_root()
    env_file = project_root / ".env"
    
    if env_file.exists():
        print(f"Arquivo .env já existe: {env_file}")
        return
    
    env_content = """# API Keys
GEMINI_API_KEY=sua_chave_api_aqui

# MCP Configuration
FASTMCP_LOG_LEVEL=INFO
PYTHONPATH=src;src/agent_tools;.

# Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# Development
DEBUG=false
"""
    
    with open(env_file, 'w', encoding='utf-8') as f:
        f.write(env_content)
    
    print(f"Arquivo .env criado: {env_file}")
    print("IMPORTANTE: Edite o arquivo .env e adicione sua GEMINI_API_KEY")

def update_kiro_mcp_config():
    """Atualiza a configuração MCP do Kiro."""
    project_root = get_project_root()
    kiro_mcp_file = project_root / ".kiro" / "settings" / "mcp.json"
    
    # Cria diretório se não existir
    kiro_mcp_file.parent.mkdir(parents=True, exist_ok=True)
    
    config = {
        "mcpServers": {
            "agent-tools-toolkit": {
                "command": "python",
                "args": ["mcp_server_fixed_issues.py"],
                "env": {
                    "GEMINI_API_KEY": "${GEMINI_API_KEY}",
                    "FASTMCP_LOG_LEVEL": "INFO",
                    "PYTHONPATH": "src;src/agent_tools;."
                },
                "disabled": False,
                "autoApprove": [
                    "echo_tool",
                    "list_discovered_tools",
                    "diagnose_discovery_issues",
                    "quality_analyzer",
                    "project_planner",
                    "documentation_generator"
                ]
            }
        }
    }
    
    with open(kiro_mcp_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"Configuração Kiro MCP atualizada: {kiro_mcp_file}")

def create_claude_config():
    """Cria configuração para Claude Desktop."""
    project_root = get_project_root()
    
    config = {
        "mcpServers": {
            "agent-tools-toolkit": {
                "command": "python",
                "args": [str(project_root / "mcp_server_fixed_issues.py")],
                "env": {
                    "GEMINI_API_KEY": "sua_chave_api_aqui",
                    "PYTHONPATH": str(project_root / "src")
                }
            }
        }
    }
    
    # Salva no diretório do projeto para referência
    claude_config_file = project_root / "claude_desktop_config.json"
    with open(claude_config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"Configuração Claude Desktop criada: {claude_config_file}")
    print("Para usar com Claude Desktop, copie este arquivo para:")
    print("  Windows: %APPDATA%\\Claude\\claude_desktop_config.json")
    print("  macOS: ~/Library/Application Support/Claude/claude_desktop_config.json")
    print("  Linux: ~/.config/Claude/claude_desktop_config.json")

def create_cline_config():
    """Cria configuração para Cline (VS Code)."""
    project_root = get_project_root()
    
    config = {
        "mcpServers": {
            "agent-tools-toolkit": {
                "command": "python",
                "args": ["mcp_server_fixed_issues.py"],
                "cwd": str(project_root),
                "env": {
                    "GEMINI_API_KEY": "${GEMINI_API_KEY}",
                    "PYTHONPATH": "src"
                }
            }
        }
    }
    
    # Salva no diretório do projeto para referência
    cline_config_file = project_root / "cline_mcp_config.json"
    with open(cline_config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    
    print(f"Configuração Cline criada: {cline_config_file}")
    print("Para usar com Cline, adicione esta configuração nas configurações da extensão")

def verify_dependencies():
    """Verifica se as dependências necessárias estão instaladas."""
    required_packages = [
        'mcp',
        'fastapi',
        'uvicorn',
        'requests',
        'psutil'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("AVISO: Dependências faltando:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nPara instalar:")
        print("  pip install -r requirements.txt")
        return False
    
    print("Todas as dependências estão instaladas ✓")
    return True

def verify_project_structure():
    """Verifica se a estrutura do projeto está correta."""
    project_root = get_project_root()
    
    required_paths = [
        "src/agent_tools",
        "src/agent_tools/tools",
        "src/agent_tools/methodology",
        "src/agent_tools/documentation",
        "mcp_server.py",
        "start_mcp_server.py"
    ]
    
    missing_paths = []
    for path in required_paths:
        if not (project_root / path).exists():
            missing_paths.append(path)
    
    if missing_paths:
        print("AVISO: Estrutura do projeto incompleta:")
        for path in missing_paths:
            print(f"  - {path}")
        return False
    
    print("Estrutura do projeto está correta ✓")
    return True

def test_mcp_server():
    """Testa se o servidor MCP pode ser iniciado."""
    project_root = get_project_root()
    
    # Adiciona src ao path
    sys.path.insert(0, str(project_root / "src"))
    
    try:
        # Tenta importar o servidor
        import mcp_server_fixed_issues
        print("Servidor MCP pode ser importado ✓")
        return True
    except ImportError as e:
        print(f"ERRO: Não foi possível importar o servidor MCP: {e}")
        return False

def list_available_tools():
    """Lista as ferramentas disponíveis no projeto."""
    project_root = get_project_root()
    tools_found = []
    
    # Procura por ferramentas nos diretórios principais
    search_dirs = [
        "src/agent_tools/tools",
        "src/agent_tools/methodology",
        "src/agent_tools/documentation",
        "mcp_tools"
    ]
    
    for search_dir in search_dirs:
        dir_path = project_root / search_dir
        if dir_path.exists():
            for py_file in dir_path.glob("*.py"):
                if py_file.name != "__init__.py":
                    tools_found.append(f"{search_dir}/{py_file.name}")
    
    if tools_found:
        print(f"\nFerramentas encontradas ({len(tools_found)}):")
        for tool in sorted(tools_found):
            print(f"  - {tool}")
    else:
        print("Nenhuma ferramenta encontrada")
    
    return tools_found

def main():
    """Função principal do configurador."""
    print("Configurador MCP - Agent Tools Toolkit")
    print("=" * 50)
    
    # Verificações iniciais
    print("\n1. Verificando estrutura do projeto...")
    structure_ok = verify_project_structure()
    
    print("\n2. Verificando dependências...")
    deps_ok = verify_dependencies()
    
    print("\n3. Testando servidor MCP...")
    server_ok = test_mcp_server()
    
    print("\n4. Listando ferramentas disponíveis...")
    tools = list_available_tools()
    
    # Configurações
    print("\n5. Criando configurações...")
    create_env_file()
    update_kiro_mcp_config()
    create_claude_config()
    create_cline_config()
    
    # Resumo
    print("\n" + "=" * 50)
    print("RESUMO DA CONFIGURAÇÃO")
    print("=" * 50)
    
    status_items = [
        ("Estrutura do projeto", structure_ok),
        ("Dependências", deps_ok),
        ("Servidor MCP", server_ok),
        ("Ferramentas encontradas", len(tools) > 0)
    ]
    
    for item, status in status_items:
        status_text = "✓" if status else "✗"
        print(f"{item}: {status_text}")
    
    print(f"\nFerramentas disponíveis: {len(tools)}")
    
    if all(status for _, status in status_items):
        print("\n🎉 Configuração concluída com sucesso!")
        print("\nPróximos passos:")
        print("1. Edite o arquivo .env e adicione sua GEMINI_API_KEY")
        print("2. Teste o servidor: python mcp_server_fixed_issues.py")
        print("3. Configure seu cliente MCP usando os arquivos de configuração criados")
    else:
        print("\n⚠️  Configuração concluída com avisos")
        print("Verifique os itens marcados com ✗ acima")
    
    print(f"\nPara mais informações, consulte: GUIA_CONFIGURACAO_MCP.md")

if __name__ == "__main__":
    main()
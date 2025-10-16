#!/usr/bin/env python3
"""
Script de inicialização do servidor MCP (Model Context Protocol).

Este script facilita a inicialização do servidor MCP com validação de configuração
e conectividade com o Gemini CLI.
"""

import os
import sys
import json
import time
import requests
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

def check_python_version():
    """Verifica se a versão do Python é compatível."""
    if sys.version_info < (3, 8):
        print("❌ Erro: Python 3.8+ é necessário")
        print(f"   Versão atual: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} - OK")

def check_dependencies():
    """Verifica se as dependências necessárias estão instaladas."""
    required_packages = [
        'fastapi',
        'uvicorn',
        'requests',
        'psutil'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} - OK")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - FALTANDO")
    
    if missing_packages:
        print(f"\n❌ Dependências faltando: {', '.join(missing_packages)}")
        print("   Execute: pip install -r requirements.txt")
        sys.exit(1)

def validate_project_structure():
    """Valida se a estrutura do projeto está correta."""
    required_paths = [
        'src/agent_tools',
        'src/mcp_server',
        'src/mcp_server/main.py',
        'src/mcp_server/tool_registry.py',
        'src/mcp_server/tool_executor.py'
    ]
    
    for path in required_paths:
        if not Path(path).exists():
            print(f"❌ Estrutura do projeto: {path} não encontrado")
            sys.exit(1)
    
    print("✅ Estrutura do projeto - OK")

def get_gemini_settings_path() -> Optional[Path]:
    """Encontra o arquivo de configuração do Gemini CLI."""
    # Tenta primeiro o diretório local do projeto
    local_settings = Path('.gemini/settings.json')
    if local_settings.exists():
        return local_settings
    
    # Tenta o diretório home do usuário
    home_settings = Path.home() / '.gemini' / 'settings.json'
    if home_settings.exists():
        return home_settings
    
    return None

def validate_gemini_config() -> Dict[str, Any]:
    """Valida e otimiza a configuração do Gemini CLI."""
    settings_path = get_gemini_settings_path()
    
    if not settings_path:
        print("⚠️  Arquivo de configuração do Gemini CLI não encontrado")
        print("   Criando configuração padrão...")
        
        # Cria diretório .gemini se não existir
        gemini_dir = Path.home() / '.gemini'
        gemini_dir.mkdir(exist_ok=True)
        
        # Configuração padrão
        default_config = {
            "mcpServers": {
                "agent-tools-mcp": {
                    "httpUrl": "http://localhost:8000"
                }
            }
        }
        
        settings_path = gemini_dir / 'settings.json'
        with open(settings_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Configuração criada em: {settings_path}")
        return default_config
    
    # Lê configuração existente
    try:
        with open(settings_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao ler configuração do Gemini: {e}")
        sys.exit(1)
    
    # Valida e corrige configuração MCP
    if 'mcpServers' not in config:
        config['mcpServers'] = {}
    
    # Procura por configurações incorretas
    needs_update = False
    for server_name, server_config in config['mcpServers'].items():
        if 'httpUrl' in server_config:
            url = server_config['httpUrl']
            # Corrige URLs incorretas
            if url.endswith('/mcp'):
                print(f"⚠️  Corrigindo URL incorreta para servidor '{server_name}'")
                print(f"   De: {url}")
                server_config['httpUrl'] = url.replace('/mcp', '')
                print(f"   Para: {server_config['httpUrl']}")
                needs_update = True
    
    # Adiciona configuração do agent-tools se não existir
    if 'agent-tools-mcp' not in config['mcpServers']:
        config['mcpServers']['agent-tools-mcp'] = {
            "httpUrl": "http://localhost:8000"
        }
        needs_update = True
        print("✅ Adicionada configuração do servidor agent-tools-mcp")
    
    # Salva configuração atualizada se necessário
    if needs_update:
        try:
            with open(settings_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"✅ Configuração atualizada em: {settings_path}")
        except Exception as e:
            print(f"❌ Erro ao salvar configuração: {e}")
            sys.exit(1)
    else:
        print(f"✅ Configuração do Gemini CLI - OK ({settings_path})")
    
    return config

def test_server_connectivity(host: str = "localhost", port: int = 8000, timeout: int = 30):
    """Testa a conectividade com o servidor MCP."""
    base_url = f"http://{host}:{port}"
    
    print(f"🔍 Testando conectividade com {base_url}...")
    
    # Aguarda o servidor ficar disponível
    for attempt in range(timeout):
        try:
            response = requests.get(f"{base_url}/health", timeout=2)
            if response.status_code == 200:
                health_data = response.json()
                print("✅ Servidor MCP está respondendo")
                print(f"   Versão: {health_data.get('server_version', 'N/A')}")
                print(f"   Ferramentas descobertas: {health_data.get('tools_discovered', 0)}")
                print(f"   Status: {health_data.get('status', 'N/A')}")
                return True
        except requests.exceptions.RequestException:
            pass
        
        if attempt < timeout - 1:
            print(f"   Tentativa {attempt + 1}/{timeout} - aguardando...")
            time.sleep(1)
    
    print(f"❌ Servidor não está respondendo após {timeout} segundos")
    return False

def test_endpoints(host: str = "localhost", port: int = 8000):
    """Testa os endpoints principais do servidor."""
    base_url = f"http://{host}:{port}"
    
    print("🔍 Testando endpoints principais...")
    
    # Testa endpoint de listagem de ferramentas
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            tools = response.json()
            print(f"✅ Endpoint '/' - OK ({len(tools)} ferramentas)")
        else:
            print(f"❌ Endpoint '/' - Erro {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Endpoint '/' - Erro: {e}")
        return False
    
    # Testa endpoint de execução (se houver ferramentas)
    if tools:
        tool_name = tools[0]['name']
        try:
            # Faz uma requisição de teste (pode falhar por parâmetros, mas deve retornar 400, não 404)
            response = requests.post(f"{base_url}/tools/{tool_name}", 
                                   json={"args": {}}, timeout=5)
            if response.status_code in [200, 400, 422]:  # 400/422 são esperados sem parâmetros corretos
                print(f"✅ Endpoint '/tools/{{tool_name}}' - OK")
            else:
                print(f"❌ Endpoint '/tools/{{tool_name}}' - Erro {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Endpoint '/tools/{{tool_name}}' - Erro: {e}")
            return False
    
    return True

def start_server(host: str = "localhost", port: int = 8000, reload: bool = False):
    """Inicia o servidor MCP usando uvicorn."""
    print(f"🚀 Iniciando servidor MCP em {host}:{port}...")
    
    # Adiciona o diretório src ao PYTHONPATH
    env = os.environ.copy()
    current_dir = Path.cwd()
    src_dir = current_dir / 'src'
    
    if 'PYTHONPATH' in env:
        env['PYTHONPATH'] = f"{src_dir}{os.pathsep}{env['PYTHONPATH']}"
    else:
        env['PYTHONPATH'] = str(src_dir)
    
    # Comando uvicorn
    cmd = [
        sys.executable, '-m', 'uvicorn',
        'mcp_server.main:app',
        '--host', host,
        '--port', str(port)
    ]
    
    if reload:
        cmd.append('--reload')
    
    print(f"   Comando: {' '.join(cmd)}")
    print(f"   PYTHONPATH: {env.get('PYTHONPATH', 'N/A')}")
    
    try:
        # Inicia o servidor
        process = subprocess.Popen(cmd, env=env)
        
        # Aguarda um pouco para o servidor inicializar
        time.sleep(3)
        
        # Testa conectividade
        if test_server_connectivity(host, port):
            if test_endpoints(host, port):
                print("\n🎉 Servidor MCP iniciado com sucesso!")
                print(f"   URL: http://{host}:{port}")
                print(f"   Health Check: http://{host}:{port}/health")
                print(f"   Ferramentas: http://{host}:{port}/")
                print("\n   Para parar o servidor, pressione Ctrl+C")
                
                # Aguarda o processo terminar
                try:
                    process.wait()
                except KeyboardInterrupt:
                    print("\n🛑 Parando servidor...")
                    process.terminate()
                    process.wait()
                    print("✅ Servidor parado")
            else:
                print("❌ Falha nos testes de endpoint")
                process.terminate()
                sys.exit(1)
        else:
            print("❌ Falha na conectividade")
            process.terminate()
            sys.exit(1)
            
    except FileNotFoundError:
        print("❌ uvicorn não encontrado. Execute: pip install uvicorn")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        sys.exit(1)

def main():
    """Função principal do script."""
    print("🔧 Inicializador do Servidor MCP - Agent Tools")
    print("=" * 50)
    
    # Validações iniciais
    check_python_version()
    check_dependencies()
    validate_project_structure()
    
    # Configuração do Gemini CLI
    print("\n📋 Validando configuração do Gemini CLI...")
    gemini_config = validate_gemini_config()
    
    # Opções de linha de comando
    import argparse
    parser = argparse.ArgumentParser(description='Inicializa o servidor MCP')
    parser.add_argument('--host', default='localhost', help='Host do servidor (padrão: localhost)')
    parser.add_argument('--port', type=int, default=8000, help='Porta do servidor (padrão: 8000)')
    parser.add_argument('--reload', action='store_true', help='Habilita reload automático para desenvolvimento')
    parser.add_argument('--test-only', action='store_true', help='Apenas testa a configuração sem iniciar o servidor')
    
    args = parser.parse_args()
    
    if args.test_only:
        print("\n🧪 Modo de teste - verificando configuração...")
        print("✅ Todas as validações passaram!")
        print("\nPara iniciar o servidor, execute:")
        print(f"   python {sys.argv[0]} --host {args.host} --port {args.port}")
        return
    
    # Inicia o servidor
    print(f"\n🚀 Iniciando servidor...")
    start_server(args.host, args.port, args.reload)

if __name__ == "__main__":
    main()
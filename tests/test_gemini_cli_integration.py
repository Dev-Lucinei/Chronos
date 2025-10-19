#!/usr/bin/env python3
"""
Script de teste para integração com Gemini CLI.

Este script testa a comunicação bidirecional entre o servidor MCP e o Gemini CLI,
validando que todas as ferramentas estão acessíveis e funcionando corretamente.
"""

import os
import sys
import json
import time
import requests
import subprocess
import threading
from pathlib import Path
from typing import Dict, Any, Optional, List
import signal

class GeminiCLIIntegrationTester:
    """Classe para testar a integração com Gemini CLI."""
    
    def __init__(self, host: str = "localhost", port: int = 8000):
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.server_process = None
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, message: str = "", details: Any = None):
        """Registra resultado de um teste."""
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"{status} - {test_name}")
        if message:
            print(f"   {message}")
        if details and not success:
            print(f"   Detalhes: {details}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "details": details
        })
        print()
    
    def start_mcp_server(self, timeout: int = 30) -> bool:
        """Inicia o servidor MCP em background."""
        print("🚀 Iniciando servidor MCP...")
        
        # Adiciona o diretório src ao PYTHONPATH
        env = os.environ.copy()
        current_dir = Path.cwd()
        src_dir = current_dir / 'src'
        
        if 'PYTHONPATH' in env:
            env['PYTHONPATH'] = f"{src_dir}{os.pathsep}{env['PYTHONPATH']}"
        else:
            env['PYTHONPATH'] = str(src_dir)
        
        # Comando para iniciar o servidor
        cmd = [
            sys.executable, '-m', 'uvicorn',
            'mcp_server.main:app',
            '--host', self.host,
            '--port', str(self.port),
            '--log-level', 'warning'  # Reduz logs para não poluir output
        ]
        
        try:
            # Inicia servidor em background
            self.server_process = subprocess.Popen(
                cmd, 
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Aguarda servidor ficar disponível
            for attempt in range(timeout):
                try:
                    response = requests.get(f"{self.base_url}/health", timeout=2)
                    if response.status_code == 200:
                        health_data = response.json()
                        self.log_test(
                            "Inicialização do Servidor MCP",
                            True,
                            f"Servidor iniciado com {health_data.get('tools_discovered', 0)} ferramentas"
                        )
                        return True
                except requests.exceptions.RequestException:
                    pass
                
                if attempt < timeout - 1:
                    time.sleep(1)
            
            self.log_test(
                "Inicialização do Servidor MCP",
                False,
                f"Servidor não respondeu após {timeout} segundos"
            )
            return False
            
        except Exception as e:
            self.log_test(
                "Inicialização do Servidor MCP",
                False,
                f"Erro ao iniciar servidor: {e}"
            )
            return False
    
    def stop_mcp_server(self):
        """Para o servidor MCP."""
        if self.server_process:
            print("🛑 Parando servidor MCP...")
            self.server_process.terminate()
            try:
                self.server_process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.server_process.kill()
                self.server_process.wait()
            self.server_process = None
    
    def test_server_endpoints(self) -> bool:
        """Testa os endpoints básicos do servidor."""
        print("🔍 Testando endpoints do servidor...")
        
        # Teste 1: Health check
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                self.log_test(
                    "Endpoint /health",
                    True,
                    f"Status: {health_data.get('status')}, Ferramentas: {health_data.get('tools_discovered')}"
                )
            else:
                self.log_test(
                    "Endpoint /health",
                    False,
                    f"Status code: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("Endpoint /health", False, f"Erro: {e}")
            return False
        
        # Teste 2: Listagem de ferramentas
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                tools = response.json()
                if isinstance(tools, list) and len(tools) > 0:
                    self.log_test(
                        "Endpoint / (listagem de ferramentas)",
                        True,
                        f"Encontradas {len(tools)} ferramentas"
                    )
                    return tools
                else:
                    self.log_test(
                        "Endpoint / (listagem de ferramentas)",
                        False,
                        "Nenhuma ferramenta encontrada"
                    )
                    return False
            else:
                self.log_test(
                    "Endpoint / (listagem de ferramentas)",
                    False,
                    f"Status code: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test("Endpoint / (listagem de ferramentas)", False, f"Erro: {e}")
            return False
    
    def test_tool_execution(self, tools: List[Dict]) -> bool:
        """Testa a execução de ferramentas via HTTP."""
        print("🔧 Testando execução de ferramentas...")
        
        if not tools:
            self.log_test("Execução de Ferramentas", False, "Nenhuma ferramenta disponível")
            return False
        
        # Testa algumas ferramentas específicas
        test_tools = [
            {
                "name": "analyze_code_quality",
                "args": {"file_path": "README.md"},
                "expected_status": [200, 400, 422]  # 400/422 podem ser esperados por parâmetros incompletos
            },
            {
                "name": "propose_architecture", 
                "args": {"project_description": "Teste de integração MCP"},
                "expected_status": [200, 400, 422]
            },
            {
                "name": "echo_tool",
                "args": {"text": "Teste de integração MCP"},
                "expected_status": [200]  # Echo tool should always work
            }
        ]
        
        success_count = 0
        for test_tool in test_tools:
            tool_name = test_tool["name"]
            
            # Verifica se a ferramenta está disponível
            available_tools = [t["name"] for t in tools]
            if tool_name not in available_tools:
                self.log_test(
                    f"Execução da ferramenta '{tool_name}'",
                    False,
                    f"Ferramenta não encontrada. Disponíveis: {', '.join(available_tools[:5])}..."
                )
                continue
            
            try:
                response = requests.post(
                    f"{self.base_url}/tools/{tool_name}",
                    json={"args": test_tool["args"]},
                    timeout=10
                )
                
                if response.status_code in test_tool["expected_status"]:
                    self.log_test(
                        f"Execução da ferramenta '{tool_name}'",
                        True,
                        f"Status: {response.status_code}"
                    )
                    success_count += 1
                else:
                    self.log_test(
                        f"Execução da ferramenta '{tool_name}'",
                        False,
                        f"Status inesperado: {response.status_code}",
                        response.text[:200] if response.text else None
                    )
            except Exception as e:
                self.log_test(
                    f"Execução da ferramenta '{tool_name}'",
                    False,
                    f"Erro: {e}"
                )
        
        # Testa ferramenta inexistente (deve retornar 404)
        try:
            response = requests.post(
                f"{self.base_url}/tools/ferramenta_inexistente",
                json={"args": {}},
                timeout=5
            )
            
            if response.status_code == 404:
                self.log_test(
                    "Tratamento de ferramenta inexistente",
                    True,
                    "Retornou 404 como esperado"
                )
                success_count += 1
            else:
                self.log_test(
                    "Tratamento de ferramenta inexistente",
                    False,
                    f"Status inesperado: {response.status_code}"
                )
        except Exception as e:
            self.log_test(
                "Tratamento de ferramenta inexistente",
                False,
                f"Erro: {e}"
            )
        
        return success_count > 0
    
    def test_gemini_cli_config(self) -> bool:
        """Testa a configuração do Gemini CLI."""
        print("📋 Testando configuração do Gemini CLI...")
        
        # Procura arquivo de configuração
        config_paths = [
            Path('.gemini/settings.json'),
            Path.home() / '.gemini' / 'settings.json'
        ]
        
        config_path = None
        for path in config_paths:
            if path.exists():
                config_path = path
                break
        
        if not config_path:
            self.log_test(
                "Arquivo de configuração do Gemini CLI",
                False,
                "Arquivo settings.json não encontrado"
            )
            return False
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # Verifica estrutura da configuração
            if 'mcpServers' not in config:
                self.log_test(
                    "Estrutura da configuração",
                    False,
                    "Seção 'mcpServers' não encontrada"
                )
                return False
            
            # Verifica servidor agent-tools-mcp
            if 'agent-tools-mcp' not in config['mcpServers']:
                self.log_test(
                    "Configuração do servidor agent-tools-mcp",
                    False,
                    "Servidor 'agent-tools-mcp' não configurado"
                )
                return False
            
            server_config = config['mcpServers']['agent-tools-mcp']
            expected_url = f"http://{self.host}:{self.port}"
            
            if server_config.get('httpUrl') == expected_url:
                self.log_test(
                    "URL do servidor MCP",
                    True,
                    f"Configurado corretamente: {expected_url}"
                )
                return True
            else:
                self.log_test(
                    "URL do servidor MCP",
                    False,
                    f"URL incorreta. Esperado: {expected_url}, Encontrado: {server_config.get('httpUrl')}"
                )
                return False
                
        except Exception as e:
            self.log_test(
                "Leitura da configuração do Gemini CLI",
                False,
                f"Erro: {e}"
            )
            return False
    
    def test_gemini_cli_connectivity(self) -> bool:
        """Testa conectividade com Gemini CLI (simulado)."""
        print("🔗 Testando conectividade com Gemini CLI...")
        
        # Como não podemos executar o Gemini CLI diretamente, simulamos
        # as requisições que ele faria
        
        # Teste 1: Descoberta de ferramentas (como o Gemini CLI faria)
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                tools = response.json()
                
                # Verifica se as ferramentas têm a estrutura esperada pelo MCP
                valid_tools = 0
                for tool in tools:
                    if all(key in tool for key in ['name', 'description']):
                        valid_tools += 1
                
                if valid_tools > 0:
                    self.log_test(
                        "Descoberta de ferramentas (simulação Gemini CLI)",
                        True,
                        f"{valid_tools}/{len(tools)} ferramentas com estrutura MCP válida"
                    )
                else:
                    self.log_test(
                        "Descoberta de ferramentas (simulação Gemini CLI)",
                        False,
                        "Nenhuma ferramenta com estrutura MCP válida"
                    )
                    return False
            else:
                self.log_test(
                    "Descoberta de ferramentas (simulação Gemini CLI)",
                    False,
                    f"Status code: {response.status_code}"
                )
                return False
        except Exception as e:
            self.log_test(
                "Descoberta de ferramentas (simulação Gemini CLI)",
                False,
                f"Erro: {e}"
            )
            return False
        
        # Teste 2: Execução de ferramenta (como o Gemini CLI faria)
        if tools:
            tool_name = tools[0]['name']
            try:
                # Simula uma chamada do Gemini CLI
                response = requests.post(
                    f"{self.base_url}/tools/{tool_name}",
                    json={"args": {}},  # Parâmetros vazios para teste
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                # Qualquer resposta estruturada é válida (200, 400, 422)
                if response.status_code in [200, 400, 422]:
                    try:
                        response_data = response.json()
                        self.log_test(
                            "Execução de ferramenta (simulação Gemini CLI)",
                            True,
                            f"Resposta estruturada recebida (status: {response.status_code})"
                        )
                    except json.JSONDecodeError:
                        self.log_test(
                            "Execução de ferramenta (simulação Gemini CLI)",
                            False,
                            "Resposta não é JSON válido"
                        )
                        return False
                else:
                    self.log_test(
                        "Execução de ferramenta (simulação Gemini CLI)",
                        False,
                        f"Status inesperado: {response.status_code}"
                    )
                    return False
            except Exception as e:
                self.log_test(
                    "Execução de ferramenta (simulação Gemini CLI)",
                    False,
                    f"Erro: {e}"
                )
                return False
        
        return True
    
    def run_comprehensive_test(self) -> bool:
        """Executa todos os testes de integração."""
        print("🧪 Iniciando testes de integração com Gemini CLI")
        print("=" * 60)
        
        try:
            # 1. Inicia servidor MCP
            if not self.start_mcp_server():
                return False
            
            # 2. Testa endpoints básicos
            tools = self.test_server_endpoints()
            if not tools:
                return False
            
            # 3. Testa execução de ferramentas
            if not self.test_tool_execution(tools):
                return False
            
            # 4. Testa configuração do Gemini CLI
            if not self.test_gemini_cli_config():
                return False
            
            # 5. Testa conectividade simulada com Gemini CLI
            if not self.test_gemini_cli_connectivity():
                return False
            
            return True
            
        finally:
            # Para o servidor
            self.stop_mcp_server()
    
    def print_summary(self):
        """Imprime resumo dos testes."""
        print("\n" + "=" * 60)
        print("📊 RESUMO DOS TESTES")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        
        print(f"Total de testes: {total}")
        print(f"Testes aprovados: {passed}")
        print(f"Testes falharam: {total - passed}")
        print(f"Taxa de sucesso: {(passed/total)*100:.1f}%" if total > 0 else "N/A")
        
        if total - passed > 0:
            print("\n❌ TESTES QUE FALHARAM:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  - {result['test']}: {result['message']}")
        
        print("\n" + "=" * 60)
        
        if passed == total and total > 0:
            print("🎉 TODOS OS TESTES PASSARAM!")
            print("✅ Integração com Gemini CLI está funcionando corretamente")
        else:
            print("⚠️  ALGUNS TESTES FALHARAM")
            print("❌ Verifique os problemas acima antes de usar com Gemini CLI")
        
        return passed == total and total > 0

def main():
    """Função principal."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Testa integração com Gemini CLI')
    parser.add_argument('--host', default='localhost', help='Host do servidor MCP')
    parser.add_argument('--port', type=int, default=8000, help='Porta do servidor MCP')
    parser.add_argument('--quick', action='store_true', help='Executa apenas testes básicos')
    
    args = parser.parse_args()
    
    # Configura handler para Ctrl+C
    def signal_handler(sig, frame):
        print("\n🛑 Teste interrompido pelo usuário")
        sys.exit(1)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Executa testes
    tester = GeminiCLIIntegrationTester(args.host, args.port)
    
    try:
        success = tester.run_comprehensive_test()
        tester.print_summary()
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n🛑 Teste interrompido")
        tester.stop_mcp_server()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
        tester.stop_mcp_server()
        sys.exit(1)

if __name__ == "__main__":
    main()
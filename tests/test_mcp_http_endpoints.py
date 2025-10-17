#!/usr/bin/env python3
"""
Testes de integração para os endpoints HTTP do servidor MCP.

Este módulo utiliza pytest e TestClient para validar:
- Endpoint `/` para listagem de ferramentas
- Endpoint `/tools/{tool_name}` com diferentes ferramentas
- Validação de tratamento de erros, estabilidade e concorrência.
"""

import sys
import os
import json
import time
import pytest
from fastapi.testclient import TestClient
from typing import List, Dict, Any

# Adiciona o diretório 'src' ao sys.path para permitir a importação do 'app'
# de forma mais robusta, com tratamento de erro claro.
try:
    # Tenta importar a partir da estrutura de projeto esperada
    from mcp_server.main import app
except ImportError:
    # Fallback para uma estrutura onde 'src' está um nível acima
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
    try:
        from mcp_server.main import app
    except ImportError:
        sys.exit("ERRO: Não foi possível encontrar o módulo 'mcp_server.main'. Verifique a estrutura do projeto e o PYTHONPATH.")

@pytest.fixture(scope="module")
def client() -> TestClient:
    """Fixture que cria uma instância do TestClient para o app FastAPI."""
    with TestClient(app) as c:
        yield c

@pytest.fixture(scope="module")
def available_tools(client: TestClient) -> List[Dict[str, Any]]:
    """Fixture que obtém a lista de ferramentas disponíveis uma vez por módulo."""
    response = client.get("/")
    assert response.status_code == 200
    tools = response.json()
    assert isinstance(tools, list), "A resposta do endpoint raiz deve ser uma lista de ferramentas."
    assert len(tools) > 0, "Nenhuma ferramenta foi descoberta pelo servidor MCP."
    return tools

class TestMCPHTTPEndpoints:
    """Testes para endpoints HTTP do servidor MCP."""

    def test_list_tools_endpoint(self, available_tools: List[Dict[str, Any]]):
        """
        Valida o endpoint GET / (listagem de ferramentas).
        Verifica a estrutura da resposta e das ferramentas.
        """
        tool_names = [tool['name'] for tool in available_tools]
        assert 'echo_tool' in tool_names, "Ferramenta echo_tool deve estar presente"

        # Verifica a estrutura da primeira ferramenta encontrada
        first_tool = available_tools[0]
        assert 'name' in first_tool
        assert 'description' in first_tool
        assert 'parameters' in first_tool

        for param in first_tool['parameters']:
            assert 'name' in param
            assert 'type' in param
            assert 'description' in param

    def test_execute_echo_tool_success(self, client: TestClient):
        """
        Testa a execução bem-sucedida da ferramenta `echo_tool`.
        """
        test_payload = {"args": {"text": "Hello, MCP Server!"}}
        response = client.post("/tools/echo_tool", json=test_payload)

        assert response.status_code == 200
        result = response.json()
        assert 'result' in result
        assert "Hello, MCP Server!" in str(result['result'])

    def test_execute_nonexistent_tool(self, client: TestClient):
        """
        Testa a execução de uma ferramenta inexistente, esperando um erro 404.
        """
        test_payload = {"args": {"param": "value"}}
        response = client.post("/tools/nonexistent_tool_12345", json=test_payload)

        assert response.status_code == 404
        error_data = response.json()
        assert 'detail' in error_data
        assert 'nonexistent_tool' in error_data['detail']

    def test_execute_tool_invalid_parameters(self, client: TestClient):
        """
        Testa a execução com parâmetros inválidos, esperando um erro 400 ou 422.
        """
        # Testa sem o parâmetro obrigatório 'text'
        invalid_payload = {"args": {"wrong_param": "test"}}
        response = client.post("/tools/echo_tool", json=invalid_payload)

        assert response.status_code in [400, 422]
        error_data = response.json()
        assert 'detail' in error_data

    def test_execute_tool_malformed_request(self, client: TestClient):
        """
        Testa a execução com um corpo de requisição malformado (sem 'args').
        """
        response = client.post("/tools/echo_tool", json={"invalid": "structure"})

        assert response.status_code == 422
        error_data = response.json()
        assert 'detail' in error_data

    def test_health_endpoint(self, client: TestClient):
        """
        Valida o endpoint de health check (`/health`).
        """
        response = client.get("/health")
        assert response.status_code == 200

        health_data = response.json()
        expected_fields = ['status', 'server_version', 'tools_discovered']
        for field in expected_fields:
            assert field in health_data

        assert health_data['status'] == 'healthy'
        assert health_data['tools_discovered'] > 0

    def test_server_stability_under_load(self, client: TestClient):
        """
        Testa a estabilidade do servidor sob uma carga rápida de requisições sequenciais.
        """
        num_requests = 20
        successful_requests = 0

        for i in range(num_requests):
            test_payload = {"args": {"text": f"Load test request {i}"}}
            response = client.post("/tools/echo_tool", json=test_payload)
            if response.status_code == 200:
                successful_requests += 1

        success_rate = successful_requests / num_requests
        assert success_rate >= 0.9

    def test_multiple_tools_execution(self, client: TestClient, available_tools: List[Dict[str, Any]]):
        """
        Testa a execução de múltiplas ferramentas diferentes para garantir a robustez do roteador.
        """
        successful_executions = 0

        # Testa até 3 ferramentas diferentes para agilidade
        for tool in available_tools[:3]:
            tool_name = tool['name']
            args = {}
            # Prepara argumentos básicos baseados nos parâmetros da ferramenta
            for param in tool['parameters']:
                param_name = param['name']
                param_type = param['type']
                # Fornece valores padrão baseados no tipo
                if 'string' in param_type: args[param_name] = f"test_{param_name}"
                elif 'integer' in param_type: args[param_name] = 42
                elif 'number' in param_type: args[param_name] = 3.14
                elif 'boolean' in param_type: args[param_name] = True
                elif 'array' in param_type: args[param_name] = ["test"]
                elif 'object' in param_type: args[param_name] = {"key": "value"}

            response = client.post(f"/tools/{tool_name}", json={"args": args})

            # Uma ferramenta descoberta deve executar com sucesso (200) ou falhar a validação (400/422).
            # Não deve retornar 404 (não encontrada) ou 500 (erro interno do servidor).
            assert response.status_code != 404
            assert response.status_code != 500

            if response.status_code == 200:
                successful_executions += 1

        assert successful_executions >= 1

    def test_concurrent_tool_execution(self, client: TestClient):
        """
        Testa a execução concorrente de ferramentas usando threads.
        """
        import threading

        results = []
        num_threads = 5

        def worker(text: str):
            """Função alvo para cada thread."""
            try:
                payload = {"args": {"text": text}}
                response = client.post("/tools/echo_tool", json=payload)
                results.append(response.status_code == 200)
            except Exception:
                results.append(False)

        threads = [threading.Thread(target=worker, args=(f"thread-{i}",)) for i in range(num_threads)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=30) # Adiciona timeout para evitar que o teste trave

        assert len(results) == num_threads
        assert all(results)

    def test_error_response_format(self, client: TestClient):
        """
        Verifica se o formato das respostas de erro é consistente.
        """
        # Teste de ferramenta inexistente (espera 404)
        response_404 = client.post("/tools/nonexistent_tool_12345", json={'args': {}})
        assert response_404.status_code == 404
        assert 'detail' in response_404.json()
        assert isinstance(response_404.json()['detail'], str)

        # Teste de validação (espera 422)
        response_422 = client.post("/tools/echo_tool", json={'invalid_payload': {}})
        assert response_422.status_code == 422
        assert 'detail' in response_422.json()
        assert isinstance(response_422.json()['detail'], list) # Erros de validação Pydantic vêm em lista


# Bloco para execução manual, se necessário. A execução via `pytest` é o padrão.
if __name__ == "__main__":
    # Este bloco permite executar os testes como um script Python simples,
    # mas o uso do `pytest` é recomendado para obter relatórios detalhados.
    # Exemplo: `pytest -v tests/test_mcp_http_endpoints.py`
    pytest.main([__file__, '-v'])
            assert 'name' in tool, "Ferramenta deve ter campo 'name'"
            assert 'description' in tool, "Ferramenta deve ter campo 'description'"
            assert 'parameters' in tool, "Ferramenta deve ter campo 'parameters'"
            
            # Verifica estrutura dos parâmetros
            for param in tool['parameters']:
                assert 'name' in param, "Parâmetro deve ter campo 'name'"
                assert 'type' in param, "Parâmetro deve ter campo 'type'"
                assert 'description' in param, "Parâmetro deve ter campo 'description'"
        
 print(f"✅ Endpoint `/` funcionando - {len(tools)} ferramentas encontradas")
    
def test_execute_echo_tool_success(self):
        """
        Testa execução bem-sucedida da ferramenta echo_tool.
        
        Requirements: 2.1, 2.2 - Execução genérica com resultado JSON
        """
        print("🧪 Testando execução bem-sucedida - echo_tool")
        
        test_payload = {
            "args": {
                "text": "Hello, MCP Server!"
            }
        }
        
        response = self.client.post("/tools/echo_tool", json=test_payload)
        
        # Verifica status code
        assert response.status_code == 200, f"Esperado 200, recebido {response.status_code}: {response.text}"
        
        # Verifica estrutura da resposta
        result = response.json()
        assert 'result' in result, "Resposta deve ter campo 'result'"
        
        # Verifica se o resultado contém o texto esperado
        result_data = result['result']
        if isinstance(result_data, dict):
            # Se resultado é estruturado
            assert 'result' in result_data or 'text' in result_data, "Resultado deve conter o texto"
        else:
            # Se resultado é direto
            assert "Hello, MCP Server!" in str(result_data), "Resultado deve conter o texto enviado"
        
        print("✅ Execução bem-sucedida da echo_tool")
    
def test_execute_nonexistent_tool(self):
        """
        Testa execução de ferramenta inexistente.
        
        Requirements: 2.3 - Erro HTTP 404 para ferramenta inexistente
        """
        print("🧪 Testando ferramenta inexistente")
        
        test_payload = {
            "args": {
                "param": "value"
            }
        }
        
        response = self.client.post("/tools/nonexistent_tool", json=test_payload)
        
        # Verifica status code 404
        assert response.status_code == 404, f"Esperado 404, recebido {response.status_code}"
        
        # Verifica mensagem de erro
        error_data = response.json()
        assert 'detail' in error_data, "Resposta de erro deve ter campo 'detail'"
        assert 'nonexistent_tool' in error_data['detail'], "Mensagem deve mencionar a ferramenta"
        
        print("✅ Erro 404 retornado corretamente para ferramenta inexistente")
    
def test_execute_tool_invalid_parameters(self):
        """
        Testa execução com parâmetros inválidos.
        
        Requirements: 2.4 - Erro HTTP 400 para parâmetros inválidos
        """
        print("🧪 Testando parâmetros inválidos")
        
        # Testa sem parâmetros obrigatórios
        invalid_payload = {
            "args": {
                "wrong_param": "test"
            }
        }
        
        response = self.client.post("/tools/echo_tool", json=invalid_payload)
        
        # Deve retornar erro 400 ou 422 (validação)
        assert response.status_code in [400, 422], f"Esperado 400/422, recebido {response.status_code}"
        
        # Verifica mensagem de erro
        error_data = response.json()
        assert 'detail' in error_data, "Resposta de erro deve ter campo 'detail'"
        
        print("✅ Erro de validação retornado corretamente para parâmetros inválidos")
    
def test_execute_tool_malformed_request(self):
        """
        Testa execução com requisição malformada.
        
        Requirements: 2.4 - Tratamento de requisições malformadas
        """
        print("🧪 Testando requisição malformada")
        
        # Testa sem campo 'args'
        response = self.client.post("/tools/echo_tool", json={"invalid": "structure"})
        
        # Deve retornar erro 422 (validação Pydantic)
        assert response.status_code == 422, f"Esperado 422, recebido {response.status_code}"
        
        # Verifica estrutura de erro do Pydantic
        error_data = response.json()
        assert 'detail' in error_data, "Resposta deve ter campo 'detail'"
        
        print("✅ Erro 422 retornado corretamente para requisição malformada")
    
def test_health_endpoint(self):
        """
        Testa endpoint de health check.
        
        Requirements: Verificação de status do servidor
        """
        print("🧪 Testando endpoint de health check")
        
        response = self.client.get("/health")
        
        # Verifica status code
        assert response.status_code == 200, f"Esperado 200, recebido {response.status_code}"
        
        # Verifica estrutura da resposta
        health_data = response.json()
        expected_fields = ['status', 'server_version', 'tools_discovered']
        
        for field in expected_fields:
            assert field in health_data, f"Campo '{field}' deve estar presente no health check"
        
        # Verifica valores
        assert health_data['status'] == 'healthy', "Status deve ser 'healthy'"
        assert isinstance(health_data['tools_discovered'], int), "tools_discovered deve ser um número"
        assert health_data['tools_discovered'] > 0, "Deve ter pelo menos uma ferramenta descoberta"
        
        print("✅ Health check funcionando corretamente")
    
def test_server_stability_under_load(self):
        """
        Testa estabilidade do servidor sob carga.
        
        Requirements: 2.4 - Estabilidade e tratamento de erros
        """
        print("🧪 Testando estabilidade sob carga")
        
        # Testa múltiplas requisições rápidas
        num_requests = 20
        successful_requests = 0
        
        for i in range(num_requests):
            test_payload = {
                "args": {
                    "text": f"Load test request {i}"
                }
            }
            
            try:
                response = self.client.post("/tools/echo_tool", json=test_payload)
                if response.status_code == 200:
                    successful_requests += 1
            except Exception as e:
                print(f"    Erro na requisição {i}: {e}")
        
        success_rate = successful_requests / num_requests
        print(f"  Requisições bem-sucedidas: {successful_requests}/{num_requests}")
        print(f"  Taxa de sucesso: {success_rate*100:.1f}%")
        
        # Deve ter pelo menos 90% de sucesso
        assert success_rate >= 0.9, f"Taxa de sucesso muito baixa: {success_rate*100:.1f}%"
        
        print("✅ Servidor estável sob carga")
    
def test_multiple_tools_execution(self):
    """
        Testa execução de múltiplas ferramentas diferentes.
        
        Requirements: 2.1 - Execução genérica de diferentes ferramentas
        """
     print("🧪 Testando execução de múltiplas ferramentas")
        
        # Primeiro, lista todas as ferramentas disponíveis
        tools_response = self.client.get("/")
        assert tools_response.status_code == 200
        
        tools = tools_response.json()
        successful_executions = 0
        tested_tools = []
        
        # Testa até 3 ferramentas diferentes
        for tool in tools[:3]:
            tool_name = tool['name']
            tested_tools.append(tool_name)
            
            print(f"  Testando ferramenta: {tool_name}")
            
            # Prepara argumentos básicos baseados nos parâmetros
            args = {}
            for param in tool['parameters']:
                param_name = param['name']
                param_type = param['type']
                
                # Fornece valores padrão baseados no tipo
                if param_type == 'string':
                    args[param_name] = f"test_value_for_{param_name}"
                elif param_type == 'integer':
                    args[param_name] = 42
                elif param_type == 'number':
                    args[param_name] = 3.14
                elif param_type == 'boolean':
                    args[param_name] = True
                elif param_type == 'array':
                    args[param_name] = ["test", "array"]
                elif param_type == 'object':
                    args[param_name] = {"test": "object"}
            
            # Executa ferramenta
            test_payload = {"args": args}
            response = self.client.post(f"/tools/{tool_name}", json=test_payload)
            
            # Aceita sucesso (200) ou erros de validação (400/422)
            # Não deve dar 404 (ferramenta não encontrada) ou 500 (erro interno)
            if response.status_code == 200:
                successful_executions += 1
                print(f"    ✅ {tool_name} executada com sucesso")
            elif response.status_code in [400, 422]:
                print(f"    ⚠️  {tool_name} - erro de validação (esperado)")
            else:
                print(f"    ❌ {tool_name} - erro inesperado: {response.status_code}")
                # Para ferramentas descobertas dinamicamente, pode haver erros de import
                # Isso é aceitável desde que não seja 404
                assert response.status_code != 404, f"Ferramenta {tool_name} não deveria retornar 404"
        
        print(f"✅ Testadas {len(tested_tools)} ferramentas, {successful_executions} executadas com sucesso")
        
        # Deve ter pelo menos uma execução bem-sucedida (echo_tool)
        assert successful_executions >= 1, "Pelo menos uma ferramenta deve executar com sucesso"
    
    def test_concurrent_tool_execution(self):
        """
        Testa execução concorrente de ferramentas.
        
        Requirements: 2.1 - Estabilidade sob carga
        """
        print("🧪 Testando execução concorrente")
        
        import threading
        import queue
        
        results_queue = queue.Queue()
        num_threads = 5
        num_requests_per_thread = 3
        
        def execute_tool_multiple_times():
            """Executa a ferramenta echo_tool múltiplas vezes."""
            thread_results = []
            
            for i in range(num_requests_per_thread):
                test_payload = {
                    "args": {
                        "text": f"Concurrent test {threading.current_thread().name} - {i}"
                    }
                }
                
                try:
                    response = self.client.post("/tools/echo_tool", json=test_payload)
                    thread_results.append({
                        'status_code': response.status_code,
                        'success': response.status_code == 200,
                        'thread': threading.current_thread().name,
                        'request': i
                    })
                except Exception as e:
                    thread_results.append({
                        'status_code': None,
                        'success': False,
                        'error': str(e),
                        'thread': threading.current_thread().name,
                        'request': i
                    })
            
            results_queue.put(thread_results)
        
        # Cria e inicia threads
        threads = []
        for i in range(num_threads):
            thread = threading.Thread(target=execute_tool_multiple_times, name=f"TestThread-{i}")
            threads.append(thread)
            thread.start()
        
        # Aguarda todas as threads terminarem
        for thread in threads:
            thread.join(timeout=30)  # Timeout de 30 segundos por thread
        
        # Coleta resultados
        all_results = []
        while not results_queue.empty():
            thread_results = results_queue.get()
            all_results.extend(thread_results)
        
        # Verifica resultados
        total_requests = num_threads * num_requests_per_thread
        successful_requests = sum(1 for r in all_results if r['success'])
        
        print(f"  Total de requisições: {total_requests}")
        print(f"  Requisições bem-sucedidas: {successful_requests}")
        print(f"  Taxa de sucesso: {successful_requests/total_requests*100:.1f}%")
        
        # Deve ter pelo menos 80% de sucesso
        success_rate = successful_requests / total_requests
        assert success_rate >= 0.8, f"Taxa de sucesso muito baixa: {success_rate*100:.1f}%"
        
        print("✅ Execução concorrente funcionando adequadamente")
    
    def test_error_response_format(self):
        """
        Testa formato padronizado das respostas de erro.
        
        Requirements: 2.3, 2.4 - Formato consistente de erros
        """
        print("🧪 Testando formato de respostas de erro")
        
        # Testa diferentes tipos de erro
        error_tests = [
            {
                'name': 'Ferramenta inexistente',
                'url': '/tools/nonexistent_tool',
                'payload': {'args': {}},
                'expected_status': 404
            },
            {
                'name': 'Parâmetros inválidos',
                'url': '/tools/echo_tool',
                'payload': {'args': {'wrong_param': 'value'}},
                'expected_status': [400, 422]
            },
            {
                'name': 'Requisição malformada',
                'url': '/tools/echo_tool',
                'payload': {'invalid': 'structure'},
                'expected_status': 422
            }
        ]
        
        for test in error_tests:
            print(f"  Testando: {test['name']}")
            
            response = self.client.post(test['url'], json=test['payload'])
            
            # Verifica status code
            expected_status = test['expected_status']
            if isinstance(expected_status, list):
                assert response.status_code in expected_status, \
                    f"Status {response.status_code} não está em {expected_status}"
            else:
                assert response.status_code == expected_status, \
                    f"Esperado {expected_status}, recebido {response.status_code}"
            
            # Verifica formato da resposta de erro
            error_data = response.json()
            assert 'detail' in error_data, "Resposta de erro deve ter campo 'detail'"
            
            # O campo 'detail' pode ser string ou lista (Pydantic validation errors)
            detail = error_data['detail']
            if isinstance(detail, list):
                # Para erros de validação do Pydantic, detail é uma lista
                assert len(detail) > 0, "Lista de erros não pode estar vazia"
                for error_item in detail:
                    assert 'msg' in error_item, "Item de erro deve ter campo 'msg'"
            else:
                # Para outros erros, detail é string
                assert isinstance(detail, str), "Campo 'detail' deve ser string ou lista"
                assert len(detail) > 0, "Mensagem de erro não pode estar vazia"
            
            print(f"    ✅ Formato de erro correto para {test['name']}")
        
        print("✅ Formato de respostas de erro padronizado")

def run_http_tests():
    """Executa todos os testes HTTP do servidor MCP."""
    print("🚀 Iniciando testes HTTP do servidor MCP")
    print("=" * 60)
    
    # Cria instância da classe de teste
    test_instance = TestMCPHTTPEndpoints()
    test_instance.setup_class()
    
    # Lista de métodos de teste
    test_methods = [
        'test_list_tools_endpoint',
        'test_execute_echo_tool_success',
        'test_execute_nonexistent_tool',
        'test_execute_tool_invalid_parameters',
        'test_execute_tool_malformed_request',
        'test_health_endpoint',
        'test_multiple_tools_execution',
        'test_concurrent_tool_execution',
        'test_server_stability_under_load',
        'test_error_response_format'
    ]
    
    # Executa cada teste
    passed_tests = 0
    failed_tests = 0
    
    for method_name in test_methods:
        try:
            print(f"\n📋 Executando: {method_name}")
            method = getattr(test_instance, method_name)
            method()
            passed_tests += 1
            print(f"✅ {method_name} - PASSOU")
        except Exception as e:
            failed_tests += 1
            print(f"❌ {method_name} - FALHOU: {e}")
            import traceback
            print(f"   Detalhes: {traceback.format_exc()}")
    
    # Resumo final
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES HTTP")
    print(f"✅ Testes que passaram: {passed_tests}")
    print(f"❌ Testes que falharam: {failed_tests}")
    print(f"📈 Taxa de sucesso: {passed_tests/(passed_tests+failed_tests)*100:.1f}%")
    
    if failed_tests == 0:
        print("🎉 TODOS OS TESTES HTTP PASSARAM!")
        return True
    else:
        print("⚠️  ALGUNS TESTES FALHARAM")
        return False

if __name__ == "__main__":
    success = run_http_tests()
    sys.exit(0 if success else 1)
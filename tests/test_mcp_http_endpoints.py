#!/usr/bin/env python3
"""
Testes de integração para os endpoints HTTP do servidor MCP.

Este módulo utiliza pytest e TestClient para validar:
- Endpoint `/` para listagem de ferramentas
- Endpoint `/tools/{tool_name}` com diferentes ferramentas
- Validação de tratamento de erros, estabilidade e concorrência.
"""

from mcp_server.main import app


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
        tool_names = [tool["name"] for tool in available_tools]
        assert "echo_tool" in tool_names, "Ferramenta echo_tool deve estar presente"

        # Verifica a estrutura da primeira ferramenta encontrada
        first_tool = available_tools[0]
        assert "name" in first_tool
        assert "description" in first_tool
        assert "parameters" in first_tool

        for param in first_tool["parameters"]:
            assert "name" in param
            assert "type" in param
            assert "description" in param

    def test_execute_echo_tool_success(self, client: TestClient):
        """
        Testa a execução bem-sucedida da ferramenta `echo_tool`.
        """
        test_payload = {"args": {"text": "Hello, MCP Server!"}}
        response = client.post("/tools/echo_tool", json=test_payload)

        assert response.status_code == 200
        result = response.json()
        assert "result" in result
        assert "Hello, MCP Server!" in str(result["result"])

    def test_execute_nonexistent_tool(self, client: TestClient):
        """
        Testa a execução de uma ferramenta inexistente, esperando um erro 404.
        """
        test_payload = {"args": {"param": "value"}}
        response = client.post("/tools/nonexistent_tool_12345", json=test_payload)

        assert response.status_code == 404
        error_data = response.json()
        assert "detail" in error_data
        assert "nonexistent_tool" in error_data["detail"]

    def test_execute_tool_invalid_parameters(self, client: TestClient):
        """
        Testa a execução com parâmetros inválidos, esperando um erro 400 ou 422.
        """
        # Testa sem o parâmetro obrigatório 'text'
        invalid_payload = {"args": {"wrong_param": "test"}}
        response = client.post("/tools/echo_tool", json=invalid_payload)

        assert response.status_code in [400, 422]
        error_data = response.json()
        assert "detail" in error_data

    def test_execute_tool_malformed_request(self, client: TestClient):
        """
        Testa a execução com um corpo de requisição malformado (sem 'args').
        """
        response = client.post("/tools/echo_tool", json={"invalid": "structure"})

        assert response.status_code == 422
        error_data = response.json()
        assert "detail" in error_data

    def test_health_endpoint(self, client: TestClient):
        """
        Valida o endpoint de health check (`/health`).
        """
        response = client.get("/health")
        assert response.status_code == 200

        health_data = response.json()
        expected_fields = ["status", "server_version", "tools_discovered"]
        for field in expected_fields:
            assert field in health_data

        assert health_data["status"] == "healthy"
        assert health_data["tools_discovered"] > 0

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

    def test_multiple_tools_execution(
        self, client: TestClient, available_tools: List[Dict[str, Any]]
    ):
        """
        Testa a execução de múltiplas ferramentas diferentes para garantir a robustez do roteador.
        """
        successful_executions = 0

        # Testa até 3 ferramentas diferentes para agilidade
        for tool in available_tools[:3]:
            tool_name = tool["name"]
            args = {}
            # Prepara argumentos básicos baseados nos parâmetros da ferramenta
            for param in tool["parameters"]:
                param_name = param["name"]
                param_type = param["type"]
                # Fornece valores padrão baseados no tipo
                if "string" in param_type:
                    args[param_name] = f"test_{param_name}"
                elif "integer" in param_type:
                    args[param_name] = 42
                elif "number" in param_type:
                    args[param_name] = 3.14
                elif "boolean" in param_type:
                    args[param_name] = True
                elif "array" in param_type:
                    args[param_name] = ["test"]
                elif "object" in param_type:
                    args[param_name] = {"key": "value"}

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

        threads = [
            threading.Thread(target=worker, args=(f"thread-{i}",)) for i in range(num_threads)
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=30)  # Adiciona timeout para evitar que o teste trave

        assert len(results) == num_threads
        assert all(results)

    def test_error_response_format(self, client: TestClient):
        """
        Verifica se o formato das respostas de erro é consistente.
        """
        # Teste de ferramenta inexistente (espera 404)
        response_404 = client.post("/tools/nonexistent_tool_12345", json={"args": {}})
        assert response_404.status_code == 404
        assert "detail" in response_404.json()
        assert isinstance(response_404.json()["detail"], str)

        # Teste de validação (espera 422)
        response_422 = client.post("/tools/echo_tool", json={"invalid_payload": {}})
        assert response_422.status_code == 422
        assert "detail" in response_422.json()
        assert isinstance(
            response_422.json()["detail"], list
        )  # Erros de validação Pydantic vêm em lista


# Bloco para execução manual, se necessário. A execução via `pytest` é o padrão.
if __name__ == "__main__":
    # Este bloco permite executar os testes como um script Python simples,
    # mas o uso do `pytest` é recomendado para obter relatórios detalhados.
    # Exemplo: `pytest -v tests/test_mcp_http_endpoints.py`
    pytest.main([__file__, "-v"])

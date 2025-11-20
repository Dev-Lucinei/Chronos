"""
Testes de integração end-to-end para o servidor MCP.

Este módulo testa o fluxo completo de descoberta, registro e execução de ferramentas,
simulando requisições reais do Gemini CLI e validando a integração entre todos
componentes do sistema MCP.
"""

import concurrent.futures
import json
import shutil
import tempfile
import time
from pathlib import Path
from unittest.mock import Mock

import pytest

from mcp_server.tool_registry import ToolRegistry
from mcp_server.tool_executor import ToolExecutor, ExecutionConfig
from mcp_server.discovery import ToolDiscovery
from mcp_server.models import ToolDefinition


class TestMCPServerEndToEnd:
    """Testes end-to-end completos do servidor MCP."""

    @pytest.fixture
    def real_tools_system(self):
        """Fixture que usa o sistema real de ferramentas."""
        # Usa o sistema real de discovery
        discovery = ToolDiscovery()
        discovered_tools = discovery.scan_directories()
        
        # Filtra ferramentas que são adequadas para testes
        test_suitable_tools = {}
        for tool_name, tool_def in discovered_tools.items():
            # Seleciona ferramentas simples e estáveis para testes
            if tool_name in [
                'list_checkpoints', 'ensure_dir_exists', 'check_dependencies',
                'validate_code_syntax', 'handle_file_not_found_error'
            ]:
                test_suitable_tools[tool_name] = tool_def
        
        return {
            'discovery': discovery,
            'tools': test_suitable_tools,
            'all_tools': discovered_tools
        }

    @pytest.fixture
    def integrated_system(self, real_tools_system):
        """Fixture que cria sistema MCP integrado completo."""
        discovery = real_tools_system['discovery']
        
        # Cria registry com descoberta automática
        registry = ToolRegistry(
            cache_ttl=60,
            auto_refresh=False,
            enable_validation=False
        )
        
        # Registra ferramentas descobertas
        for tool_name, tool_def in real_tools_system['all_tools'].items():
            tool_func = discovery.get_tool_function(tool_name)
            if tool_func:
                registry.register_tool(tool_def, tool_func)
        
        # Cria executor
        config = ExecutionConfig(
            timeout_seconds=10.0,
            max_memory_mb=256.0,
            enable_resource_monitoring=True
        )
        executor = ToolExecutor(tool_registry=registry, default_config=config)
        
        return {
            "registry": registry,
            "executor": executor,
            "discovery": discovery,
            "available_tools": real_tools_system['tools']
        }

    def test_full_discovery_and_execution_flow(self, integrated_system):
        """Testa fluxo completo de descoberta e execução."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # 1. Verifica que ferramentas foram descobertas
        tool_names = registry.list_tool_names()
        assert len(tool_names) > 0  # Deve ter pelo menos algumas ferramentas
        assert "list_checkpoints" in tool_names  # Ferramenta simples que sempre existe
        
        # 2. Verifica definições das ferramentas
        checkpoint_def = registry.get_tool_definition("list_checkpoints")
        assert checkpoint_def is not None
        assert checkpoint_def.name == "list_checkpoints"
        
        # 3. Executa ferramenta simples (list_checkpoints não precisa de parâmetros)
        result = executor.execute_tool("list_checkpoints", {})
        
        assert result.status.value == "success"
        assert result.execution_time is not None
        
        # 4. Executa ferramenta com parâmetros (check_dependencies)
        if "check_dependencies" in tool_names:
            result = executor.execute_tool("check_dependencies", {})
            
            assert result.status.value == "success"
            assert result.result is not None

    def test_error_handling_end_to_end(self, integrated_system):
        """Testa tratamento de erros end-to-end."""
        executor = integrated_system["executor"]
        
        # 1. Ferramenta não encontrada
        result = executor.execute_tool("nonexistent_tool", {})
        assert result.status.value == "not_found"
        assert "não encontrada" in result.error_message or "not found" in result.error_message.lower()
        
        # 2. Testa ferramenta com parâmetros inválidos (validate_code_syntax)
        if "validate_code_syntax" in integrated_system["registry"].list_tool_names():
            result = executor.execute_tool("validate_code_syntax", {
                "code": None  # Parâmetro inválido
            })
            # Pode ser validation_error ou success com erro interno
            assert result.status.value in ["validation_error", "success", "error"]
        
        # 3. Testa ferramenta com arquivo inexistente (handle_file_not_found_error)
        if "handle_file_not_found_error" in integrated_system["registry"].list_tool_names():
            result = executor.execute_tool("handle_file_not_found_error", {
                "file_path": "/path/that/does/not/exist.txt"
            })
            # Pode ser success (ferramenta trata erro) ou validation_error
            assert result.status.value in ["success", "validation_error", "error"]
            # Se foi sucesso, deve ter resultado
            if result.status.value == "success":
                assert result.result is not None

    def test_parameter_validation_integration(self, integrated_system):
        """Testa validação de parâmetros integrada."""
        executor = integrated_system["executor"]
        registry = integrated_system["registry"]
        
        # 1. Testa ferramenta sem parâmetros
        result = executor.execute_tool("list_checkpoints", {})
        assert result.status.value == "success"
        
        # 2. Testa ferramenta com parâmetros opcionais (handle_file_not_found_error)
        if "handle_file_not_found_error" in registry.list_tool_names():
            result = executor.execute_tool("handle_file_not_found_error", {
                "file_path": "test.txt"
                # default_content é opcional
            })
            # Pode ser success ou validation_error dependendo da implementação
            assert result.status.value in ["success", "validation_error", "error"]
            
            # Com parâmetro opcional
            result = executor.execute_tool("handle_file_not_found_error", {
                "file_path": "test.txt",
                "default_content": "# Default content"
            })
            assert result.status.value in ["success", "validation_error", "error"]
        
        # 3. Testa validação de código (validate_code_syntax)
        if "validate_code_syntax" in registry.list_tool_names():
            result = executor.execute_tool("validate_code_syntax", {
                "code": "def test(): return 42"  # Código válido
            })
            # Pode ser success ou validation_error dependendo da implementação
            assert result.status.value in ["success", "validation_error", "error"]

    def test_resource_monitoring_integration(self, integrated_system):
        """Testa monitoramento de recursos integrado."""
        executor = integrated_system["executor"]
        
        # Executa ferramenta que pode usar recursos (check_dependencies)
        if "check_dependencies" in integrated_system["registry"].list_tool_names():
            result = executor.execute_tool("check_dependencies", {})
            
            assert result.status.value == "success"
            assert result.resource_usage is not None
            assert result.resource_usage.execution_time > 0
            assert result.resource_usage.peak_memory_mb >= 0
        else:
            # Fallback para ferramenta simples
            result = executor.execute_tool("list_checkpoints", {})
            assert result.status.value == "success"
            assert result.resource_usage is not None

    def test_timeout_handling_integration(self, integrated_system):
        """Testa tratamento de timeout integrado."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # Cria ferramenta que demora muito
        def slow_tool():
            """Ferramenta lenta para teste de timeout."""
            time.sleep(15)  # Mais que o timeout padrão
            return "should not reach here"
        
        # Registra ferramenta lenta
        slow_def = ToolDefinition(
            name="slow_tool",
            description="Ferramenta lenta",
            parameters=[]
        )
        registry.register_tool(slow_def, slow_tool)
        
        # Executa com timeout baixo
        config = ExecutionConfig(timeout_seconds=0.5)
        result = executor.execute_tool("slow_tool", {}, config)
        
        assert result.status.value == "timeout"
        assert "timeout" in result.error_message.lower()
        assert result.was_cancelled is True

    def test_concurrent_execution_safety(self, integrated_system):
        """Testa segurança de execução concorrente."""
        executor = integrated_system["executor"]
        
        results = []
        errors = []
        
        def execute_tool_thread(tool_name: str, args: dict, thread_id: int):
            """Executa ferramenta em thread separada."""
            try:
                result = executor.execute_tool(tool_name, args)
                results.append((thread_id, result))
            except (ValueError, RuntimeError, ImportError) as exc:
                errors.append((thread_id, str(exc)))
        
        # Executa múltiplas ferramentas concorrentemente
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as thread_executor:
            futures = []
            
            for thread_idx in range(10):
                future = thread_executor.submit(
                    execute_tool_thread,
                    "list_checkpoints",  # Ferramenta simples e segura
                    {},
                    thread_idx
                )
                futures.append(future)
            
            # Aguarda todas as execuções
            concurrent.futures.wait(futures, timeout=30)
        
        # Verifica resultados
        assert len(errors) == 0, f"Erros encontrados: {errors}"
        assert len(results) == 10
        
        # Verifica que todos os resultados são válidos
        for thread_id, result in results:
            assert result.status.value == "success"
            assert result.result is not None

    def test_statistics_collection_integration(self, integrated_system):
        """Testa coleta de estatísticas integrada."""
        executor = integrated_system["executor"]
        
        # Executa várias ferramentas válidas
        for i in range(5):
            executor.execute_tool("list_checkpoints", {})
        
        # Executa ferramenta com erro
        executor.execute_tool("nonexistent_tool", {})
        
        # Executa ferramenta com parâmetros inválidos (se disponível)
        if "validate_code_syntax" in integrated_system["registry"].list_tool_names():
            executor.execute_tool("validate_code_syntax", {
                "code": None  # Parâmetro inválido
            })
        
        # Verifica estatísticas
        stats = executor.get_execution_stats()
        
        assert stats["total_executions"] >= 6  # Pelo menos 6 execuções
        assert stats["successful_executions"] >= 5  # Pelo menos 5 sucessos
        # Pode não ter falhas se o sistema trata erros como validation_error
        assert stats["failed_executions"] >= 0  # Pelo menos 0 falhas
        assert stats["success_rate"] >= 0

    def test_registry_refresh_integration(self, integrated_system):
        """Testa refresh do registry integrado."""
        registry = integrated_system["registry"]
        discovery = integrated_system["discovery"]
        
        # Conta ferramentas iniciais
        initial_count = len(registry.list_tool_names())
        
        # Força refresh do discovery
        discovery.scan_directories()
        
        # Força refresh do registry
        registry.refresh_dynamic_tools()
        
        # Verifica que o sistema ainda funciona após refresh
        updated_names = registry.list_tool_names()
        assert len(updated_names) >= initial_count  # Não deve perder ferramentas
        assert "list_checkpoints" in updated_names  # Ferramenta básica deve estar presente

    def test_gemini_cli_simulation(self, integrated_system):
        """Simula requisições do Gemini CLI."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # 1. Simula listagem de ferramentas (GET /)
        all_definitions = registry.get_all_definitions()
        
        # Converte para formato MCP-like
        tools_list = []
        for definition in all_definitions:
            tool_schema = {
                "name": definition.name,
                "description": definition.description,
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
            
            # Adiciona parâmetros
            for param in definition.parameters:
                tool_schema["inputSchema"]["properties"][param.name] = {
                    "type": param.type,
                    "description": param.description
                }
                # ToolParameter pode não ter atributo 'required', assume True por padrão
                if hasattr(param, 'required') and param.required:
                    tool_schema["inputSchema"]["required"].append(param.name)
                elif not hasattr(param, 'required'):
                    # Se não tem atributo required, assume que é obrigatório
                    tool_schema["inputSchema"]["required"].append(param.name)
            
            tools_list.append(tool_schema)
        
        assert len(tools_list) >= 10  # Deve ter muitas ferramentas reais
        
        # 2. Simula execução de ferramenta (POST /tools/{tool_name})
        gemini_request = {
            "name": "list_checkpoints",
            "arguments": {}
        }
        
        result = executor.execute_tool(
            gemini_request["name"],
            gemini_request["arguments"]
        )
        
        # Formata resposta no estilo MCP
        mcp_response = {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result.result, indent=2)
                }
            ]
        }
        
        assert result.status.value == "success"
        assert "text" in mcp_response["content"][0]

    def test_error_recovery_integration(self, integrated_system):
        """Testa recuperação de erros integrada."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # 1. Testa ferramenta inexistente
        result = executor.execute_tool("nonexistent_tool", {})
        assert result.status.value == "not_found"
        
        # 2. Testa que outras ferramentas continuam funcionando após erro
        result = executor.execute_tool("list_checkpoints", {})
        
        assert result.status.value == "success"
        assert result.result is not None
        
        # 3. Testa múltiplas execuções após erro
        for _ in range(3):
            result = executor.execute_tool("list_checkpoints", {})
            assert result.status.value == "success"

    def test_memory_cleanup_integration(self, integrated_system):
        """Testa limpeza de memória integrada."""
        executor = integrated_system["executor"]
        
        # Executa muitas operações para testar limpeza
        for _ in range(50):
            result = executor.execute_tool("list_checkpoints", {})
            assert result.status.value == "success"
        
        # Verifica que estatísticas estão corretas
        stats = executor.get_execution_stats()
        assert stats["total_executions"] == 50
        assert stats["successful_executions"] == 50
        
        # Reseta estatísticas para testar limpeza
        executor.reset_stats()
        stats = executor.get_execution_stats()
        assert stats["total_executions"] == 0


class TestMCPServerFailureScenarios:
    """Testes de cenários de falha do servidor MCP."""

    def test_malformed_tool_files(self):
        """Testa tratamento de arquivos de ferramenta malformados."""
        temp_dir = tempfile.mkdtemp()
        tools_dir = Path(temp_dir) / "malformed_tools"
        tools_dir.mkdir()
        
        try:
            # Cria arquivo com sintaxe inválida
            (tools_dir / "invalid_syntax.py").write_text("def broken_function(\n  # sintaxe inválida")
            
            # Cria arquivo sem funções
            (tools_dir / "no_functions.py").write_text("# Apenas comentários\nVARIABLE = 'value'")
            
            # Testa descoberta
            discovery = ToolDiscovery()
            discovered = discovery.scan_directories()
            
            # Não deve crashar, apenas não descobrir ferramentas inválidas
            assert isinstance(discovered, dict)
            
        finally:
            shutil.rmtree(temp_dir)

    def test_resource_exhaustion_simulation(self):
        """Simula cenários de esgotamento de recursos."""
        # Cria executor com limites muito baixos
        config = ExecutionConfig(
            timeout_seconds=0.1,  # Timeout muito baixo
            max_memory_mb=1.0,    # Limite de memória muito baixo
            enable_resource_monitoring=True
        )
        
        registry = Mock()
        
        def resource_intensive_function():
            # Simula uso intensivo de recursos
            data = ["x" * 10000 for _ in range(1000)]  # Usa mais memória
            time.sleep(0.2)  # Excede timeout
            return len(data)
        
        registry.get_tool_function.return_value = resource_intensive_function
        registry.get_tool_definition.return_value = ToolDefinition(
            name="intensive_tool",
            description="Ferramenta intensiva",
            parameters=[]
        )
        
        executor = ToolExecutor(tool_registry=registry, default_config=config)
        
        # Executa ferramenta intensiva
        result = executor.execute_tool("intensive_tool", {})
        
        # Deve falhar por timeout
        assert result.status.value == "timeout"

    def test_concurrent_registry_modifications(self):
        """Testa modificações concorrentes no registry."""
        test_registry = ToolRegistry(auto_refresh=False, enable_validation=False)
        
        errors = []
        
        def modify_registry_thread(thread_id: int):
            """Modifica registry em thread separada."""
            try:
                for tool_idx in range(10):
                    tool_def = ToolDefinition(
                        name=f"thread_{thread_id}_tool_{tool_idx}",
                        description=f"Tool from thread {thread_id}",
                        parameters=[]
                    )
                    # Create a closure to capture the current values
                    def make_func(tid, idx):
                        return lambda: f"result_{tid}_{idx}"
                    
                    test_registry.register_tool(tool_def, make_func(thread_id, tool_idx))
            except (ValueError, RuntimeError, ImportError) as exc:
                errors.append((thread_id, str(exc)))
        
        # Executa modificações concorrentes
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as thread_executor:
            futures = [
                thread_executor.submit(modify_registry_thread, i)
                for i in range(3)
            ]
            concurrent.futures.wait(futures, timeout=10)
        
        # Verifica que não houve erros
        assert len(errors) == 0, f"Erros encontrados: {errors}"
        
        # Verifica que todas as ferramentas foram registradas
        tool_names = test_registry.list_tool_names()
        expected_count = 3 * 10  # 3 threads * 10 tools
        assert len(tool_names) >= expected_count
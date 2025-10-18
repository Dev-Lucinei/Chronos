"""
Testes de integração end-to-end para o servidor MCP.

Este módulo testa o fluxo completo de descoberta, registro e execução de ferramentas,
simulando requisições reais do Gemini CLI e validando a integração entre todos os
componentes do sistema MCP.
"""

import pytest
import json
import time
import tempfile
import shutil
import concurrent.futures
from pathlib import Path
from unittest.mock import Mock

from src.mcp_server.tool_registry import ToolRegistry
from src.mcp_server.tool_executor import ToolExecutor, ExecutionConfig
from src.mcp_server.discovery import ToolDiscovery
from src.mcp_server.models import ToolDefinition


class TestMCPServerEndToEnd:
    """Testes end-to-end completos do servidor MCP."""

    @pytest.fixture
    def temp_tools_dir(self):
        """Fixture que cria diretório temporário com ferramentas de teste."""
        temp_dir = tempfile.mkdtemp()
        tools_dir = Path(temp_dir) / "test_tools"
        tools_dir.mkdir()
        
        # Cria arquivo __init__.py
        (tools_dir / "__init__.py").write_text("")
        
        # Cria ferramenta de teste simples
        simple_tool_code = '''
def simple_calculator(operation: str, a: float, b: float) -> dict:
    """
    Calculadora simples que executa operações básicas.
    
    Args:
        operation: Operação a ser executada (add, sub, mul, div)
        a: Primeiro número
        b: Segundo número
        
    Returns:
        Resultado da operação
    """
    operations = {
        "add": a + b,
        "sub": a - b,
        "mul": a * b,
        "div": a / b if b != 0 else None
    }
    
    if operation not in operations:
        return {"error": f"Operação '{operation}' não suportada"}
    
    result = operations[operation]
    if result is None:
        return {"error": "Divisão por zero"}
    
    return {
        "operation": operation,
        "operands": [a, b],
        "result": result
    }
'''
        (tools_dir / "calculator.py").write_text(simple_tool_code)
        
        # Cria ferramenta com erro de import
        error_tool_code = '''
import non_existent_module  # Isso vai causar ImportError

def broken_tool():
    """Ferramenta que não pode ser importada."""
    return "never reached"
'''
        (tools_dir / "broken_tool.py").write_text(error_tool_code)
        
        # Cria ferramenta complexa
        complex_tool_code = '''
import json
from typing import List, Dict, Any

def data_processor(data: List[Dict[str, Any]], operation: str = "count") -> dict:
    """
    Processa uma lista de dados com diferentes operações.
    
    Args:
        data: Lista de dicionários para processar
        operation: Operação a executar (count, sum, filter, transform)
        
    Returns:
        Resultado do processamento
    """
    if not isinstance(data, list):
        return {"error": "Data deve ser uma lista"}
    
    if operation == "count":
        return {"count": len(data), "operation": "count"}
    
    elif operation == "sum":
        total = 0
        for item in data:
            if isinstance(item, dict) and "value" in item:
                total += item.get("value", 0)
        return {"sum": total, "operation": "sum", "items_processed": len(data)}
    
    elif operation == "filter":
        filtered = [item for item in data if isinstance(item, dict) and item.get("active", False)]
        return {"filtered_count": len(filtered), "total_count": len(data), "operation": "filter"}
    
    elif operation == "transform":
        transformed = []
        for i, item in enumerate(data):
            if isinstance(item, dict):
                transformed.append({
                    "index": i,
                    "original": item,
                    "processed": True
                })
        return {"transformed_count": len(transformed), "operation": "transform"}
    
    else:
        return {"error": f"Operação '{operation}' não suportada"}
'''
        (tools_dir / "data_processor.py").write_text(complex_tool_code)
        
        yield tools_dir
        
        # Cleanup
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def integrated_system(self, temp_tools_dir):
        """Fixture que cria sistema MCP integrado completo."""
        # Cria discovery apontando para diretório temporário
        discovery = ToolDiscovery()
        
        # Cria registry com descoberta automática
        registry = ToolRegistry(
            cache_ttl=60,
            auto_refresh=False,
            enable_validation=False
        )
        
        # Força descoberta no diretório temporário
        discovered_tools = discovery.scan_directories([str(temp_tools_dir)])
        
        # Registra ferramentas descobertas
        for tool_name, tool_def in discovered_tools.items():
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
            "tools_dir": temp_tools_dir
        }

    def test_full_discovery_and_execution_flow(self, integrated_system):
        """Testa fluxo completo de descoberta e execução."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # 1. Verifica que ferramentas foram descobertas
        tool_names = registry.list_tool_names()
        assert "simple_calculator" in tool_names
        assert "data_processor" in tool_names
        
        # 2. Verifica definições das ferramentas
        calc_def = registry.get_tool_definition("simple_calculator")
        assert calc_def is not None
        assert calc_def.name == "simple_calculator"
        assert len(calc_def.parameters) == 3  # operation, a, b
        
        # 3. Executa ferramenta simples
        result = executor.execute_tool("simple_calculator", {
            "operation": "add",
            "a": 10.5,
            "b": 5.2
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["result"] == 15.7
        assert result.execution_time is not None
        
        # 4. Executa ferramenta complexa
        test_data = [
            {"value": 10, "active": True},
            {"value": 20, "active": False},
            {"value": 30, "active": True}
        ]
        
        result = executor.execute_tool("data_processor", {
            "data": test_data,
            "operation": "sum"
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["sum"] == 60
        assert result.result["result"]["items_processed"] == 3

    def test_error_handling_end_to_end(self, integrated_system):
        """Testa tratamento de erros end-to-end."""
        executor = integrated_system["executor"]
        
        # 1. Ferramenta não encontrada
        result = executor.execute_tool("nonexistent_tool", {})
        assert result.status.value == "not_found"
        assert "não encontrada" in result.error_message
        
        # 2. Parâmetros inválidos
        result = executor.execute_tool("simple_calculator", {
            "operation": "add",
            "a": "not_a_number",
            "b": 5
        })
        assert result.status.value == "validation_error"
        assert "não pode ser convertido" in result.error_message
        
        # 3. Erro de lógica da ferramenta
        result = executor.execute_tool("simple_calculator", {
            "operation": "div",
            "a": 10,
            "b": 0
        })
        assert result.status.value == "success"  # Ferramenta trata o erro internamente
        assert "Divisão por zero" in result.result["result"]["error"]
        
        # 4. Operação não suportada
        result = executor.execute_tool("simple_calculator", {
            "operation": "invalid_op",
            "a": 10,
            "b": 5
        })
        assert result.status.value == "success"  # Ferramenta trata o erro internamente
        assert "não suportada" in result.result["result"]["error"]

    def test_parameter_validation_integration(self, integrated_system):
        """Testa validação de parâmetros integrada."""
        executor = integrated_system["executor"]
        
        # 1. Conversão automática de tipos
        result = executor.execute_tool("simple_calculator", {
            "operation": "mul",
            "a": "3.5",  # String que deve ser convertida para float
            "b": "2"     # String que deve ser convertida para float
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["result"] == 7.0
        
        # 2. Parâmetros opcionais
        result = executor.execute_tool("data_processor", {
            "data": [{"test": "data"}]
            # operation não fornecido, deve usar padrão "count"
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["operation"] == "count"
        
        # 3. Validação de tipos complexos (array)
        result = executor.execute_tool("data_processor", {
            "data": '[{"value": 100, "active": true}]',  # JSON string
            "operation": "sum"
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["sum"] == 100

    def test_resource_monitoring_integration(self, integrated_system):
        """Testa monitoramento de recursos integrado."""
        executor = integrated_system["executor"]
        
        # Executa ferramenta que processa dados
        large_data = [{"value": i, "active": i % 2 == 0} for i in range(1000)]
        
        result = executor.execute_tool("data_processor", {
            "data": large_data,
            "operation": "transform"
        })
        
        assert result.status.value == "success"
        assert result.resource_usage is not None
        assert result.resource_usage.execution_time > 0
        assert result.resource_usage.peak_memory_mb >= 0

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
        assert result.was_cancelled == True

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
            except Exception as exc:
                errors.append((thread_id, str(exc)))
        
        # Executa múltiplas ferramentas concorrentemente
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as thread_executor:
            futures = []
            
            for i in range(10):
                future = thread_executor.submit(
                    execute_tool_thread,
                    "simple_calculator",
                    {"operation": "add", "a": i, "b": i * 2},
                    i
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
            expected_result = thread_id + (thread_id * 2)
            assert result.result["result"]["result"] == expected_result

    def test_statistics_collection_integration(self, integrated_system):
        """Testa coleta de estatísticas integrada."""
        executor = integrated_system["executor"]
        
        # Executa várias ferramentas
        for i in range(5):
            executor.execute_tool("simple_calculator", {
                "operation": "add",
                "a": i,
                "b": i + 1
            })
        
        # Executa ferramenta com erro
        executor.execute_tool("nonexistent_tool", {})
        
        # Executa ferramenta com erro de validação
        executor.execute_tool("simple_calculator", {
            "operation": "add",
            "a": "invalid",
            "b": 5
        })
        
        # Verifica estatísticas
        stats = executor.get_execution_stats()
        
        assert stats["total_executions"] == 7
        assert stats["successful_executions"] == 5
        assert stats["failed_executions"] == 1  # nonexistent_tool
        assert stats["validation_errors"] == 1  # invalid parameter
        assert stats["success_rate"] > 0

    def test_registry_refresh_integration(self, integrated_system):
        """Testa refresh do registry integrado."""
        registry = integrated_system["registry"]
        tools_dir = integrated_system["tools_dir"]
        
        # Conta ferramentas iniciais
        initial_count = len(registry.list_tool_names())
        
        # Adiciona nova ferramenta ao diretório
        new_tool_code = '''
def new_dynamic_tool(message: str = "hello") -> str:
    """Nova ferramenta adicionada dinamicamente."""
    return f"New tool says: {message}"
'''
        (tools_dir / "new_tool.py").write_text(new_tool_code)
        
        # Força refresh
        registry.refresh_dynamic_tools()
        
        # Verifica que nova ferramenta foi descoberta
        updated_names = registry.list_tool_names()
        assert len(updated_names) > initial_count
        assert "new_dynamic_tool" in updated_names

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
                tool_schema["inputSchema"]["required"].append(param.name)
            
            tools_list.append(tool_schema)
        
        assert len(tools_list) >= 2  # Pelo menos calculator e data_processor
        
        # 2. Simula execução de ferramenta (POST /tools/{tool_name})
        gemini_request = {
            "name": "simple_calculator",
            "arguments": {
                "operation": "mul",
                "a": 7,
                "b": 6
            }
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
        assert "42" in mcp_response["content"][0]["text"]  # 7 * 6 = 42

    def test_error_recovery_integration(self, integrated_system):
        """Testa recuperação de erros integrada."""
        registry = integrated_system["registry"]
        executor = integrated_system["executor"]
        
        # 1. Testa recuperação após erro de import
        # (broken_tool deve ter sido tratada como função de erro)
        tool_names = registry.list_tool_names()
        
        # Se broken_tool foi descoberta, deve ser uma função de erro
        if "broken_tool" in tool_names:
            result = executor.execute_tool("broken_tool", {})
            # Deve retornar erro de import, não crash
            assert result.status.value in ["import_error", "error"]
        
        # 2. Testa que outras ferramentas continuam funcionando após erro
        result = executor.execute_tool("simple_calculator", {
            "operation": "add",
            "a": 1,
            "b": 2
        })
        
        assert result.status.value == "success"
        assert result.result["result"]["result"] == 3

    def test_memory_cleanup_integration(self, integrated_system):
        """Testa limpeza de memória integrada."""
        executor = integrated_system["executor"]
        
        # Executa muitas operações para testar limpeza
        for _ in range(50):
            result = executor.execute_tool("data_processor", {
                "data": [{"value": j} for j in range(100)],
                "operation": "count"
            })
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
            discovered = discovery.scan_directories([str(tools_dir)])
            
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
        registry = ToolRegistry(auto_refresh=False, enable_validation=False)
        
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
                    
                    registry.register_tool(tool_def, make_func(thread_id, tool_idx))
            except Exception as exc:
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
        tool_names = registry.list_tool_names()
        expected_count = 3 * 10 + 1  # 3 threads * 10 tools + echo_tool
        assert len(tool_names) >= expected_count
"""
Testes unitários para o ToolExecutor do servidor MCP.

Este módulo testa as funcionalidades core do ToolExecutor incluindo:
- Execução dinâmica de ferramentas
- Validação de parâmetros
- Controle de timeout e recursos
- Formatação de resultados
- Tratamento de erros
"""

import pytest
import time
import threading
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

from src.mcp_server.tool_executor import (
    ToolExecutor, ExecutionResult, ExecutionStatus, ExecutionConfig,
    ParameterValidator, ResourceMonitor, ExecutionContext
)
from src.mcp_server.models import ToolDefinition, ToolParameter


class TestParameterValidator:
    """Testes unitários para ParameterValidator."""

    @pytest.fixture
    def validator(self):
        """Fixture que cria um ParameterValidator para testes."""
        return ParameterValidator()

    @pytest.fixture
    def sample_tool_definition(self):
        """Fixture com definição de ferramenta de exemplo."""
        return ToolDefinition(
            name="test_tool",
            description="Uma ferramenta de teste",
            parameters=[
                ToolParameter(name="text", type="string", description="Texto de entrada"),
                ToolParameter(name="count", type="integer", description="Número de repetições"),
                ToolParameter(name="enabled", type="boolean", description="Se está habilitado")
            ]
        )

    def test_validate_parameters_valid(self, validator, sample_tool_definition):
        """Testa validação com parâmetros válidos."""
        args = {
            "text": "hello",
            "count": 5,
            "enabled": True
        }
        
        is_valid, errors, converted = validator.validate_parameters(sample_tool_definition, args)
        
        assert is_valid == True
        assert len(errors) == 0
        assert converted["text"] == "hello"
        assert converted["count"] == 5
        assert converted["enabled"] == True

    def test_validate_parameters_type_conversion(self, validator, sample_tool_definition):
        """Testa conversão automática de tipos."""
        args = {
            "text": "hello",
            "count": "5",  # String que deve ser convertida para int
            "enabled": "true"  # String que deve ser convertida para bool
        }
        
        is_valid, errors, converted = validator.validate_parameters(sample_tool_definition, args)
        
        assert is_valid == True
        assert len(errors) == 0
        assert converted["count"] == 5
        assert converted["enabled"] == True

    def test_validate_parameters_missing_required(self, validator, sample_tool_definition):
        """Testa validação com parâmetros obrigatórios faltando."""
        args = {
            "text": "hello"
            # count e enabled faltando
        }
        
        is_valid, errors, converted = validator.validate_parameters(sample_tool_definition, args)
        
        assert is_valid == False
        assert len(errors) == 2
        assert "count" in str(errors)
        assert "enabled" in str(errors)

    def test_validate_parameters_invalid_type(self, validator, sample_tool_definition):
        """Testa validação com tipos inválidos."""
        args = {
            "text": "hello",
            "count": "not_a_number",
            "enabled": True
        }
        
        is_valid, errors, converted = validator.validate_parameters(sample_tool_definition, args)
        
        assert is_valid == False
        assert len(errors) == 1
        assert "count" in str(errors[0])

    def test_validate_parameters_no_definition(self, validator):
        """Testa validação quando não há definição de parâmetros."""
        tool_def = ToolDefinition(name="simple_tool", description="Tool simples", parameters=[])
        args = {"any_param": "any_value"}
        
        is_valid, errors, converted = validator.validate_parameters(tool_def, args)
        
        assert is_valid == True
        assert len(errors) == 0
        assert converted == args

    def test_convert_parameter_boolean_variations(self, validator):
        """Testa conversão de diferentes valores para boolean."""
        param_def = ToolParameter(name="flag", type="boolean", description="Flag")
        
        # Valores que devem ser True
        true_values = ["true", "True", "1", "yes", "on", True, 1]
        for value in true_values:
            result = validator._convert_parameter(value, param_def)
            assert result == True, f"Valor {value} deveria ser True"
        
        # Valores que devem ser False
        false_values = ["false", "False", "0", "no", "off", False, 0]
        for value in false_values:
            result = validator._convert_parameter(value, param_def)
            assert result == False, f"Valor {value} deveria ser False"

    def test_convert_parameter_array_from_json(self, validator):
        """Testa conversão de string JSON para array."""
        param_def = ToolParameter(name="items", type="array", description="Lista de itens")
        
        json_string = '["item1", "item2", "item3"]'
        result = validator._convert_parameter(json_string, param_def)
        
        assert result == ["item1", "item2", "item3"]

    def test_convert_parameter_object_from_json(self, validator):
        """Testa conversão de string JSON para object."""
        param_def = ToolParameter(name="config", type="object", description="Configuração")
        
        json_string = '{"key": "value", "number": 42}'
        result = validator._convert_parameter(json_string, param_def)
        
        assert result == {"key": "value", "number": 42}

    def test_convert_parameter_unsupported_type(self, validator):
        """Testa conversão com tipo não suportado."""
        param_def = ToolParameter(name="custom", type="custom_type", description="Tipo customizado")
        
        with pytest.raises(ValueError, match="tipo 'custom_type' não é suportado"):
            validator._convert_parameter("value", param_def)


class TestResourceMonitor:
    """Testes unitários para ResourceMonitor."""

    @pytest.fixture
    def config(self):
        """Fixture com configuração de execução."""
        return ExecutionConfig(
            timeout_seconds=5.0,
            max_memory_mb=100.0,
            max_cpu_percent=50.0,
            enable_resource_monitoring=True
        )

    @pytest.fixture
    def monitor(self, config):
        """Fixture que cria um ResourceMonitor para testes."""
        return ResourceMonitor(config)

    def test_monitor_initialization(self, monitor, config):
        """Testa inicialização do monitor."""
        assert monitor.config == config
        assert monitor.monitoring == False
        assert monitor.peak_memory == 0.0
        assert monitor.peak_cpu == 0.0

    def test_start_stop_monitoring(self, monitor):
        """Testa início e parada do monitoramento."""
        # Inicia monitoramento
        monitor.start_monitoring()
        assert monitor.monitoring == True
        assert monitor.start_time > 0
        
        # Para monitoramento
        time.sleep(0.1)  # Aguarda um pouco para coletar dados
        usage = monitor.stop_monitoring()
        
        assert monitor.monitoring == False
        assert isinstance(usage.execution_time, float)
        assert usage.execution_time > 0

    def test_monitoring_disabled(self):
        """Testa comportamento quando monitoramento está desabilitado."""
        config = ExecutionConfig(enable_resource_monitoring=False)
        monitor = ResourceMonitor(config)
        
        monitor.start_monitoring()
        assert monitor.monitoring == False
        
        usage = monitor.stop_monitoring()
        assert usage.execution_time == 0.0


class TestExecutionContext:
    """Testes unitários para ExecutionContext."""

    @pytest.fixture
    def config(self):
        """Fixture com configuração de execução."""
        return ExecutionConfig(
            timeout_seconds=1.0,
            enable_resource_monitoring=False  # Desabilita para testes mais rápidos
        )

    @pytest.fixture
    def context(self, config):
        """Fixture que cria um ExecutionContext para testes."""
        return ExecutionContext(config)

    def test_execute_with_timeout_success(self, context):
        """Testa execução bem-sucedida dentro do timeout."""
        def quick_function(value):
            return f"result: {value}"
        
        result, usage, cancelled = context.execute_with_timeout(
            quick_function, 
            {"value": "test"}
        )
        
        assert result == "result: test"
        assert cancelled == False

    def test_execute_with_timeout_timeout(self, context):
        """Testa execução que excede o timeout."""
        def slow_function():
            time.sleep(2.0)  # Mais que o timeout de 1s
            return "should not reach here"
        
        with pytest.raises(TimeoutError):
            context.execute_with_timeout(slow_function, {})

    def test_execute_with_timeout_exception(self, context):
        """Testa execução que gera exceção."""
        def error_function():
            raise ValueError("Test error")
        
        with pytest.raises(ValueError, match="Test error"):
            context.execute_with_timeout(error_function, {})

    def test_context_cleanup(self, context):
        """Testa limpeza de recursos do contexto."""
        # Executa uma função para inicializar o executor
        def simple_func():
            return "test"
        
        context.execute_with_timeout(simple_func, {})
        
        # Limpa recursos
        context.cleanup()
        
        # Verifica que o executor foi finalizado
        assert context.executor._shutdown == True


class TestToolExecutor:
    """Testes unitários para ToolExecutor."""

    @pytest.fixture
    def mock_registry(self):
        """Fixture que cria um mock do registry de ferramentas."""
        registry = Mock()
        
        # Configura ferramenta de teste
        def test_function(text: str = "default"):
            return f"processed: {text}"
        
        registry.get_tool_function.return_value = test_function
        registry.get_tool_definition.return_value = ToolDefinition(
            name="test_tool",
            description="Ferramenta de teste",
            parameters=[
                ToolParameter(name="text", type="string", description="Texto de entrada")
            ]
        )
        
        return registry

    @pytest.fixture
    def executor(self, mock_registry):
        """Fixture que cria um ToolExecutor para testes."""
        config = ExecutionConfig(
            timeout_seconds=5.0,
            enable_resource_monitoring=False  # Desabilita para testes mais rápidos
        )
        return ToolExecutor(tool_registry=mock_registry, default_config=config)

    def test_executor_initialization(self, executor, mock_registry):
        """Testa inicialização do executor."""
        assert executor.tool_registry == mock_registry
        assert isinstance(executor.parameter_validator, ParameterValidator)
        assert isinstance(executor.default_config, ExecutionConfig)

    def test_execute_tool_success(self, executor, mock_registry):
        """Testa execução bem-sucedida de ferramenta."""
        result = executor.execute_tool("test_tool", {"text": "hello"})
        
        assert result.status == ExecutionStatus.SUCCESS
        assert result.result["result"] == "processed: hello"
        assert result.tool_name == "test_tool"
        assert result.execution_time is not None

    def test_execute_tool_not_found(self, executor, mock_registry):
        """Testa execução de ferramenta não encontrada."""
        mock_registry.get_tool_function.return_value = None
        
        result = executor.execute_tool("nonexistent_tool", {})
        
        assert result.status == ExecutionStatus.NOT_FOUND
        assert "não encontrada" in result.error_message
        assert result.tool_name == "nonexistent_tool"

    def test_execute_tool_validation_error(self, executor, mock_registry):
        """Testa execução com erro de validação de parâmetros."""
        # Configura definição que requer parâmetro obrigatório
        mock_registry.get_tool_definition.return_value = ToolDefinition(
            name="strict_tool",
            description="Ferramenta rigorosa",
            parameters=[
                ToolParameter(name="required_param", type="string", description="Parâmetro obrigatório")
            ]
        )
        
        result = executor.execute_tool("strict_tool", {})  # Sem parâmetros obrigatórios
        
        assert result.status == ExecutionStatus.VALIDATION_ERROR
        assert "required_param" in result.error_message
        assert result.validation_issues is not None

    def test_execute_tool_timeout(self, executor, mock_registry):
        """Testa execução que excede timeout."""
        def slow_function(text: str = "default"):
            time.sleep(10.0)  # Mais que o timeout
            return "should not reach here"
        
        mock_registry.get_tool_function.return_value = slow_function
        
        # Configura timeout muito baixo
        config = ExecutionConfig(timeout_seconds=0.1)
        result = executor.execute_tool("slow_tool", {"text": "test"}, config)
        
        assert result.status == ExecutionStatus.TIMEOUT
        assert "timeout" in result.error_message.lower()
        assert result.was_cancelled == True

    def test_execute_tool_function_error(self, executor, mock_registry):
        """Testa execução de ferramenta que gera erro."""
        def error_function(text: str = "default"):
            raise ValueError("Function error")
        
        mock_registry.get_tool_function.return_value = error_function
        
        result = executor.execute_tool("error_tool", {"text": "test"})
        
        assert result.status == ExecutionStatus.ERROR
        assert "Function error" in result.error_message
        assert result.error_type == "ValueError"

    def test_execute_tool_no_registry(self):
        """Testa execução sem registry configurado."""
        executor = ToolExecutor(tool_registry=None)
        
        result = executor.execute_tool("any_tool", {})
        
        assert result.status == ExecutionStatus.ERROR
        assert "Registry de ferramentas não configurado" in result.error_message

    def test_format_result_variations(self, executor):
        """Testa formatação de diferentes tipos de resultado."""
        # Resultado None
        formatted = executor._format_result(None)
        assert formatted == {"status": "completed", "result": None}
        
        # Resultado string
        formatted = executor._format_result("simple string")
        assert formatted == {"status": "completed", "result": "simple string"}
        
        # Resultado dict (já formatado)
        original_dict = {"custom": "result"}
        formatted = executor._format_result(original_dict)
        assert formatted == original_dict
        
        # Resultado lista
        original_list = ["item1", "item2"]
        formatted = executor._format_result(original_list)
        assert formatted == {"status": "completed", "result": original_list}

    def test_execution_stats(self, executor, mock_registry):
        """Testa coleta de estatísticas de execução."""
        # Executa algumas ferramentas
        executor.execute_tool("test_tool", {"text": "test1"})
        executor.execute_tool("test_tool", {"text": "test2"})
        
        # Simula erro
        mock_registry.get_tool_function.return_value = None
        executor.execute_tool("nonexistent", {})
        
        stats = executor.get_execution_stats()
        
        assert stats["total_executions"] == 3
        assert stats["successful_executions"] == 2
        assert stats["failed_executions"] == 1
        assert stats["success_rate"] > 0

    def test_update_default_config(self, executor):
        """Testa atualização da configuração padrão."""
        original_timeout = executor.default_config.timeout_seconds
        
        executor.update_default_config(timeout_seconds=10.0)
        
        assert executor.default_config.timeout_seconds == 10.0
        assert executor.default_config.timeout_seconds != original_timeout

    def test_reset_stats(self, executor, mock_registry):
        """Testa reset das estatísticas."""
        # Executa algumas ferramentas
        executor.execute_tool("test_tool", {"text": "test"})
        
        # Verifica que há estatísticas
        stats = executor.get_execution_stats()
        assert stats["total_executions"] > 0
        
        # Reseta estatísticas
        executor.reset_stats()
        
        # Verifica que foram zeradas
        stats = executor.get_execution_stats()
        assert stats["total_executions"] == 0
        assert stats["successful_executions"] == 0

    def test_is_error_function(self, executor):
        """Testa detecção de funções de erro."""
        # Função normal
        def normal_function():
            return "normal result"
        
        assert executor._is_error_function(normal_function) == False
        
        # Função de erro por nome
        def error_function_test():
            return {"error": "test error"}
        
        assert executor._is_error_function(error_function_test) == True
        
        # Função que retorna erro
        def returns_error():
            return {"error": "some error", "status": "error"}
        
        assert executor._is_error_function(returns_error) == True

    def test_execute_function_safely_signature_matching(self, executor):
        """Testa execução segura com correspondência de assinatura."""
        def function_with_params(param1: str, param2: int = 42):
            return f"{param1}-{param2}"
        
        # Argumentos que correspondem à assinatura
        result = executor._execute_function_safely(
            function_with_params, 
            {"param1": "test", "param2": 100}
        )
        assert result == "test-100"
        
        # Argumentos parciais (usa padrão)
        result = executor._execute_function_safely(
            function_with_params, 
            {"param1": "test"}
        )
        assert result == "test-42"
        
        # Argumentos extras (são filtrados)
        result = executor._execute_function_safely(
            function_with_params, 
            {"param1": "test", "param2": 200, "extra": "ignored"}
        )
        assert result == "test-200"

    def test_execute_function_safely_missing_required(self, executor):
        """Testa execução segura com parâmetros obrigatórios faltando."""
        def function_required_params(required_param: str):
            return f"got: {required_param}"
        
        with pytest.raises(ValueError, match="Parâmetros obrigatórios faltando"):
            executor._execute_function_safely(
                function_required_params, 
                {"wrong_param": "value"}
            )


class TestToolExecutorIntegration:
    """Testes de integração para ToolExecutor com componentes reais."""

    def test_executor_with_real_functions(self):
        """Testa executor com funções reais."""
        # Cria registry mock com função real
        registry = Mock()
        
        def real_echo_function(text: str = ""):
            """Função echo real."""
            return f"Echo: {text}"
        
        registry.get_tool_function.return_value = real_echo_function
        registry.get_tool_definition.return_value = ToolDefinition(
            name="echo",
            description="Echo function",
            parameters=[
                ToolParameter(name="text", type="string", description="Text to echo")
            ]
        )
        
        # Cria executor
        executor = ToolExecutor(tool_registry=registry)
        
        # Executa ferramenta
        result = executor.execute_tool("echo", {"text": "Hello World"})
        
        assert result.status == ExecutionStatus.SUCCESS
        assert result.result["result"] == "Echo: Hello World"

    def test_executor_resource_monitoring_integration(self):
        """Testa integração com monitoramento de recursos."""
        registry = Mock()
        
        def memory_intensive_function():
            """Função que simula uso de memória."""
            # Simula algum processamento
            data = ["x" * 1000 for _ in range(100)]
            return f"Processed {len(data)} items"
        
        registry.get_tool_function.return_value = memory_intensive_function
        registry.get_tool_definition.return_value = ToolDefinition(
            name="memory_test",
            description="Memory test function",
            parameters=[]
        )
        
        # Configura executor com monitoramento habilitado
        config = ExecutionConfig(
            timeout_seconds=5.0,
            enable_resource_monitoring=True,
            max_memory_mb=1000.0  # Limite alto para não falhar
        )
        executor = ToolExecutor(tool_registry=registry, default_config=config)
        
        # Executa ferramenta
        result = executor.execute_tool("memory_test", {})
        
        assert result.status == ExecutionStatus.SUCCESS
        assert result.resource_usage is not None
        assert result.resource_usage.execution_time > 0
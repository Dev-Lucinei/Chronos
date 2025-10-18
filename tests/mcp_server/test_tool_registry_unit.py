"""
Testes unitários para o ToolRegistry do servidor MCP.

Este módulo testa as funcionalidades core do ToolRegistry incluindo:
- Registro manual de ferramentas
- Descoberta dinâmica de ferramentas
- Cache e TTL
- Validação de ferramentas
- Callbacks de refresh
"""

import pytest
import time
import threading
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

from src.mcp_server.tool_registry import ToolRegistry
from src.mcp_server.models import ToolDefinition, ToolParameter


class TestToolRegistry:
    """Testes unitários para ToolRegistry."""

    @pytest.fixture
    def registry(self):
        """Fixture que cria um ToolRegistry para testes."""
        # Desabilita auto-refresh e validação para testes isolados
        return ToolRegistry(cache_ttl=60, auto_refresh=False, enable_validation=False)

    @pytest.fixture
    def sample_tool_definition(self):
        """Fixture com definição de ferramenta de exemplo."""
        return ToolDefinition(
            name="test_tool",
            description="Uma ferramenta de teste",
            parameters=[
                ToolParameter(name="param1", type="string", description="Primeiro parâmetro"),
                ToolParameter(name="param2", type="integer", description="Segundo parâmetro")
            ]
        )

    @pytest.fixture
    def sample_tool_function(self):
        """Fixture com função de ferramenta de exemplo."""
        def test_function(param1: str, param2: int = 42):
            """Função de teste."""
            return {"result": f"param1={param1}, param2={param2}"}
        return test_function

    def test_registry_initialization(self):
        """Testa inicialização do registry."""
        registry = ToolRegistry(cache_ttl=120, auto_refresh=True, enable_validation=True)
        
        assert registry._cache_ttl == 120
        assert registry._auto_refresh == True
        assert registry._enable_validation == True
        assert isinstance(registry._tools, dict)
        assert isinstance(registry._definitions, dict)
        
        # Deve ter pelo menos a ferramenta echo_tool registrada
        assert "echo_tool" in registry._tools
        assert "echo_tool" in registry._definitions

    def test_register_tool_manual(self, registry, sample_tool_definition, sample_tool_function):
        """Testa registro manual de ferramenta."""
        registry.register_tool(sample_tool_definition, sample_tool_function)
        
        # Verifica se foi registrada
        assert sample_tool_definition.name in registry._tools
        assert sample_tool_definition.name in registry._definitions
        
        # Verifica se pode recuperar a função
        retrieved_func = registry.get_tool_function(sample_tool_definition.name)
        assert retrieved_func == sample_tool_function
        
        # Verifica se pode recuperar a definição
        retrieved_def = registry.get_tool_definition(sample_tool_definition.name)
        assert retrieved_def == sample_tool_definition

    def test_get_tool_function_existing(self, registry, sample_tool_definition, sample_tool_function):
        """Testa recuperação de função de ferramenta existente."""
        registry.register_tool(sample_tool_definition, sample_tool_function)
        
        func = registry.get_tool_function(sample_tool_definition.name)
        assert func == sample_tool_function

    def test_get_tool_function_nonexistent(self, registry):
        """Testa recuperação de função de ferramenta inexistente."""
        func = registry.get_tool_function("nonexistent_tool")
        assert func is None

    def test_get_all_definitions(self, registry, sample_tool_definition, sample_tool_function):
        """Testa recuperação de todas as definições."""
        registry.register_tool(sample_tool_definition, sample_tool_function)
        
        definitions = registry.get_all_definitions()
        assert isinstance(definitions, list)
        assert len(definitions) >= 2  # echo_tool + test_tool
        
        # Verifica se nossa ferramenta está na lista
        tool_names = [d.name for d in definitions]
        assert sample_tool_definition.name in tool_names
        assert "echo_tool" in tool_names

    def test_list_tool_names(self, registry, sample_tool_definition, sample_tool_function):
        """Testa listagem de nomes de ferramentas."""
        registry.register_tool(sample_tool_definition, sample_tool_function)
        
        names = registry.list_tool_names()
        assert isinstance(names, list)
        assert sample_tool_definition.name in names
        assert "echo_tool" in names

    def test_cache_ttl_functionality(self):
        """Testa funcionalidade de TTL do cache."""
        # Registry com TTL muito baixo
        registry = ToolRegistry(cache_ttl=1, auto_refresh=False, enable_validation=False)
        
        # Verifica que cache é válido inicialmente
        assert registry._is_cache_valid()
        
        # Aguarda expirar o cache
        time.sleep(1.1)
        
        # Verifica que cache expirou
        assert not registry._is_cache_valid()

    @patch('src.mcp_server.tool_registry.ToolDiscovery')
    def test_refresh_dynamic_tools(self, mock_discovery_class, registry):
        """Testa refresh de ferramentas dinâmicas."""
        # Configura mock do discovery
        mock_discovery = Mock()
        mock_discovery_class.return_value = mock_discovery
        
        # Configura ferramentas descobertas
        mock_tool_def = ToolDefinition(
            name="discovered_tool",
            description="Ferramenta descoberta",
            parameters=[]
        )
        mock_discovery.scan_directories.return_value = {"discovered_tool": mock_tool_def}
        mock_discovery.get_tool_function.return_value = lambda: "test result"
        
        # Executa refresh
        count = registry.refresh_dynamic_tools()
        
        # Verifica resultados
        assert count == 1
        assert "discovered_tool" in registry._definitions
        assert "discovered_tool" in registry._tools

    def test_get_cache_info(self, registry):
        """Testa obtenção de informações do cache."""
        info = registry.get_cache_info()
        
        # Verifica campos obrigatórios
        required_fields = [
            'total_tools', 'total_definitions', 'last_refresh', 
            'cache_ttl', 'cache_valid', 'auto_refresh_enabled', 
            'time_since_refresh'
        ]
        
        for field in required_fields:
            assert field in info
        
        # Verifica tipos
        assert isinstance(info['total_tools'], int)
        assert isinstance(info['total_definitions'], int)
        assert isinstance(info['cache_ttl'], int)
        assert isinstance(info['cache_valid'], bool)
        assert isinstance(info['auto_refresh_enabled'], bool)

    def test_force_refresh(self, registry):
        """Testa refresh forçado."""
        initial_refresh_time = registry._last_refresh
        
        # Força refresh
        count = registry.force_refresh()
        
        # Verifica que o timestamp foi atualizado
        assert registry._last_refresh > initial_refresh_time
        assert isinstance(count, int)

    @patch('src.mcp_server.tool_registry.ToolDiscovery')
    def test_create_error_function(self, mock_discovery_class, registry):
        """Testa criação de função de erro para ferramentas com falha de import."""
        error_func = registry._create_error_function("failed_tool")
        
        # Executa função de erro
        result = error_func()
        
        # Verifica estrutura do resultado
        assert isinstance(result, dict)
        assert "error" in result
        assert "status" in result
        assert "tool_name" in result
        assert result["tool_name"] == "failed_tool"
        assert result["status"] == "import_error"

    def test_registry_thread_safety(self, registry):
        """Testa thread safety do registry."""
        results = []
        errors = []
        
        def register_tools(start_index: int):
            """Registra ferramentas em thread separada."""
            try:
                for i in range(start_index, start_index + 10):
                    tool_def = ToolDefinition(
                        name=f"thread_tool_{i}",
                        description=f"Tool {i}",
                        parameters=[]
                    )
                    registry.register_tool(tool_def, lambda: f"result_{i}")
                    results.append(f"thread_tool_{i}")
            except Exception as e:
                errors.append(str(e))
        
        # Cria múltiplas threads
        threads = []
        for i in range(0, 30, 10):  # 3 threads, cada uma registra 10 ferramentas
            thread = threading.Thread(target=register_tools, args=(i,))
            threads.append(thread)
        
        # Inicia todas as threads
        for thread in threads:
            thread.start()
        
        # Aguarda todas terminarem
        for thread in threads:
            thread.join(timeout=5)
        
        # Verifica resultados
        assert len(errors) == 0, f"Erros encontrados: {errors}"
        assert len(results) == 30
        
        # Verifica se todas as ferramentas foram registradas
        all_names = registry.list_tool_names()
        for tool_name in results:
            assert tool_name in all_names

    def test_registry_with_validation_enabled(self):
        """Testa registry com validação habilitada."""
        with patch('src.mcp_server.tool_registry.ToolValidator') as mock_validator_class:
            mock_validator = Mock()
            mock_validator_class.return_value = mock_validator
            
            # Configura resultado de validação
            mock_validation_result = Mock()
            mock_validation_result.is_valid = True
            mock_validation_result.is_mcp_compatible = True
            mock_validation_result.score = 0.95
            mock_validation_result.issues = []
            
            mock_validator.validate_tools_batch.return_value = {"test_tool": mock_validation_result}
            
            # Cria registry com validação
            registry = ToolRegistry(enable_validation=True, auto_refresh=False)
            
            # Verifica que validador foi criado
            assert registry._validator is not None
            assert registry._enable_validation == True

    def test_registry_cleanup(self, registry):
        """Testa limpeza de recursos do registry."""
        # Simula destruição
        with patch.object(registry, 'stop_watching') as mock_stop:
            registry.__del__()
            mock_stop.assert_called_once()

    def test_get_validation_results_without_validation(self, registry):
        """Testa obtenção de resultados de validação quando validação está desabilitada."""
        results = registry.get_validation_results()
        assert isinstance(results, dict)
        assert len(results) == 0

    def test_get_validation_report_without_validation(self, registry):
        """Testa geração de relatório quando validação está desabilitada."""
        report = registry.get_validation_report()
        assert isinstance(report, str)
        assert "não habilitada" in report.lower()

    def test_validate_tool_manually_without_validator(self, registry, sample_tool_definition, sample_tool_function):
        """Testa validação manual quando validador não está disponível."""
        registry.register_tool(sample_tool_definition, sample_tool_function)
        
        result = registry.validate_tool_manually(sample_tool_definition.name)
        assert result is None

    def test_validate_tool_manually_nonexistent_tool(self, registry):
        """Testa validação manual de ferramenta inexistente."""
        result = registry.validate_tool_manually("nonexistent_tool")
        assert result is None


class TestToolRegistryIntegration:
    """Testes de integração para ToolRegistry com componentes reais."""

    def test_registry_with_real_discovery(self):
        """Testa registry com sistema de descoberta real."""
        # Cria registry que usa descoberta real mas sem auto-refresh
        registry = ToolRegistry(auto_refresh=False, enable_validation=False)
        
        # Força descoberta
        count = registry.refresh_dynamic_tools()
        
        # Deve encontrar pelo menos algumas ferramentas
        assert count >= 0  # Pode ser 0 se não há ferramentas nos diretórios
        
        # Verifica que echo_tool sempre está presente
        assert "echo_tool" in registry.list_tool_names()
        
        # Testa execução da echo_tool
        echo_func = registry.get_tool_function("echo_tool")
        assert echo_func is not None
        
        result = echo_func(text="test")
        assert result == "test"

    def test_registry_cache_expiration_with_refresh(self):
        """Testa expiração de cache com refresh automático."""
        # Registry com TTL muito baixo
        registry = ToolRegistry(cache_ttl=1, auto_refresh=False, enable_validation=False)
        
        # Registra ferramenta
        tool_def = ToolDefinition(name="temp_tool", description="Temp", parameters=[])
        registry.register_tool(tool_def, lambda: "temp")
        
        # Verifica que está presente
        assert "temp_tool" in registry.list_tool_names()
        
        # Aguarda cache expirar
        time.sleep(1.1)
        
        # Acessa ferramenta (deve triggerar refresh)
        func = registry.get_tool_function("temp_tool")
        
        # Ferramenta manual deve ainda estar presente após refresh
        assert func is not None
        assert "temp_tool" in registry.list_tool_names()
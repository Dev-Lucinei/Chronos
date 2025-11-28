"""
Testes para o ToolRegistry.
"""

import pytest

from agent_tools.core.state import ToolRegistry


class TestToolRegistry:
    """Testes para ToolRegistry."""

    @pytest.fixture
    def registry(self):
        """Fixture que cria um ToolRegistry para testes."""
        return ToolRegistry()

    def test_register_tool(self, registry):
        """Testa o registro de uma ferramenta."""
        registry.register_tool("test_intent", "test_tool.py", "test_function")

        info = registry.get_tool_info("test_intent")
        assert info["script"] == "test_tool.py"
        assert info["function"] == "test_function"

    def test_get_tool_info_existing(self, registry):
        """Testa obtenção de informações de ferramenta existente."""
        registry.register_tool("existing_tool", "tool.py", "function")

        info = registry.get_tool_info("existing_tool")
        assert info is not None
        assert info["script"] == "tool.py"
        assert info["function"] == "function"

    def test_get_tool_info_nonexistent(self, registry):
        """Testa obtenção de informações de ferramenta inexistente."""
        info = registry.get_tool_info("nonexistent_tool")
        assert info is None

    def test_list_tools_empty(self, registry):
        """Testa listagem de ferramentas quando registry está vazio."""
        tools = registry.list_tools()
        assert tools == {}

    def test_list_tools_with_tools(self, registry):
        """Testa listagem de ferramentas com ferramentas registradas."""
        registry.register_tool("tool1", "script1.py", "func1")
        registry.register_tool("tool2", "script2.py", "func2")

        tools = registry.list_tools()
        assert len(tools) == 2
        assert "tool1" in tools
        assert "tool2" in tools
        assert tools["tool1"]["script"] == "script1.py"
        assert tools["tool2"]["function"] == "func2"

    def test_register_duplicate_tool(self, registry):
        """Testa registro de ferramenta duplicada (deve sobrescrever)."""
        registry.register_tool("duplicate", "old_script.py", "old_func")
        registry.register_tool("duplicate", "new_script.py", "new_func")

        info = registry.get_tool_info("duplicate")
        assert info["script"] == "new_script.py"
        assert info["function"] == "new_func"

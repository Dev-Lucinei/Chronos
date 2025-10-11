from state import ToolRegistry

def test_tool_registry():
    """
    Testa o registro, obtenção e listagem de ferramentas.
    """
    registry = ToolRegistry()
    
    # Testa o registro
    registry.register_tool("test_intent", "test_tool.py", "test_function")

    # Testa a obtenção
    info = registry.get_tool_info("test_intent")
    assert info["script"] == "test_tool.py"
    assert info["function"] == "test_function"

    # Testa a listagem
    tools = registry.list_tools()
    assert "test_intent" in tools
    assert tools["test_intent"]["script"] == "test_tool.py"
"""
Tests for MCP API Endpoints

Tests the Model Context Protocol endpoints for listing and executing AI tools.
"""

import pytest
from fastapi.testclient import TestClient
from src.backend.main import app

client = TestClient(app)


class TestMCPEndpoints:
    """Test suite for MCP API endpoints"""
    
    def test_list_tools_returns_valid_schema(self):
        """Test that /api/mcp/tools returns valid tool list"""
        response = client.get("/api/mcp/tools")
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify response structure
        assert "tools" in data
        assert "total_count" in data
        assert "categories" in data
        
        # Verify we have the expected tools
        assert data["total_count"] >= 5
        assert isinstance(data["tools"], list)
        assert isinstance(data["categories"], list)
        
        # Verify tool structure
        if len(data["tools"]) > 0:
            tool = data["tools"][0]
            assert "name" in tool
            assert "display_name" in tool
            assert "description" in tool
            assert "category" in tool
            assert "parameters" in tool
    
    def test_execute_tool_explain_code_success(self):
        """Test successful execution of explain_code tool"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "explain_code",
            "parameters": {
                "code": "def hello():\n    print('Hello World')"
            },
            "context": {
                "current_file": "test.py"
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "result" in data
        assert isinstance(data["result"], str)
        assert len(data["result"]) > 0
    
    def test_execute_tool_generate_tests_success(self):
        """Test successful execution of generate_tests tool"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "generate_tests",
            "parameters": {
                "code": "def add(a, b):\n    return a + b"
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "result" in data
    
    def test_execute_tool_refactor_code_success(self):
        """Test successful execution of refactor_code tool"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "refactor_code",
            "parameters": {
                "code": "x=1\ny=2\nz=x+y\nprint(z)"
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
    
    def test_execute_tool_find_bugs_success(self):
        """Test successful execution of find_bugs tool"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "find_bugs",
            "parameters": {
                "code": "def divide(a, b):\n    return a / b"
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
    
    def test_execute_tool_chat_success(self):
        """Test successful execution of chat tool"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "chat",
            "parameters": {
                "message": "Hello, how are you?"
            },
            "context": {
                "current_file": "main.py"
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is True
        assert "result" in data
    
    def test_execute_tool_invalid_tool_name(self):
        """Test execution with invalid tool name"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "nonexistent_tool",
            "parameters": {}
        })
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["success"] is False
        assert "error" in data
        assert "not found" in data["error"].lower()
    
    def test_execute_tool_missing_required_parameters(self):
        """Test execution with missing required parameters"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "chat",
            "parameters": {}  # Missing 'message' parameter
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should fail gracefully
        assert data["success"] is False
        assert "error" in data
    
    def test_execute_tool_with_context(self):
        """Test that context is properly passed to tools"""
        response = client.post("/api/mcp/execute", json={
            "tool_name": "explain_code",
            "parameters": {},
            "context": {
                "current_file": "app.py",
                "selected_code": "print('test')",
                "cursor_position": {"line": 10, "column": 5}
            }
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Should use context.selected_code when parameters.code is not provided
        assert data["success"] is True
    
    def test_mcp_health_check(self):
        """Test MCP health check endpoint"""
        response = client.get("/api/mcp/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "healthy"
        assert data["service"] == "MCP"
        assert "tools_count" in data
        assert data["tools_count"] >= 5
        assert "categories" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

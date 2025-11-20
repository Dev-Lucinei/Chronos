from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict, Any
from src.backend.mcp.adapters import get_available_tools, execute_tool
from src.backend.mcp.schema import ExecutionContext

router = APIRouter(prefix="/api", tags=["Tools"])

@router.get("/tools")
async def list_tools():
    """List all available tools using MCP adapters."""
    try:
        response = get_available_tools()
        # Convert MCPTool objects to dicts for JSON response
        tools_list = [tool.dict() for tool in response.tools]
        return {"tools": tools_list}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/execute/{tool_id}")
async def execute_tool_endpoint(tool_id: str, params: Dict[str, Any] = Body(...)):
    """Execute a specific tool asynchronously."""
    try:
        # Create a basic execution context
        # In a real scenario, this would be populated from the request (e.g. current file, selection)
        # For now, we use defaults or extract from params if available
        context = ExecutionContext(
            workspace_root=".", # Default to current dir, should be improved
            current_file=params.get("file_path") or params.get("path"),
            selected_code=params.get("code")
        )

        result = await execute_tool(tool_id, params, context)
        
        if result.success:
            return {"status": "success", "result": result.result}
        else:
            return {"status": "error", "error": result.error}
            
    except Exception as e:
        return {"status": "error", "error": str(e)}

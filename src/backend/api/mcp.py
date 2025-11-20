"""
MCP API Endpoints

FastAPI router for Model Context Protocol endpoints.
Exposes agent tools via REST API.
"""

import logging
from fastapi import APIRouter, HTTPException
from typing import List

from ..mcp.schema import (
    MCPTool,
    MCPExecutionRequest,
    MCPExecutionResponse,
    MCPToolListResponse
)
from ..mcp.adapters import get_available_tools, execute_tool

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/mcp", tags=["MCP"])


@router.get("/tools", response_model=MCPToolListResponse)
async def list_tools():
    """
    List all available MCP tools
    
    Returns:
        MCPToolListResponse with all registered tools and categories
    """
    try:
        return get_available_tools()
    except Exception as e:
        logger.error(f"Error listing tools: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to list tools: {str(e)}")


@router.post("/execute", response_model=MCPExecutionResponse)
async def execute_mcp_tool(request: MCPExecutionRequest):
    """
    Execute an MCP tool with provided parameters and context
    
    Args:
        request: MCPExecutionRequest with tool_name, parameters, and optional context
    
    Returns:
        MCPExecutionResponse with result or error
    """
    try:
        logger.info(f"Executing MCP tool: {request.tool_name}")
        response = await execute_tool(
            tool_name=request.tool_name,
            parameters=request.parameters,
            context=request.context
        )
        
        if not response.success:
            logger.warning(f"Tool execution failed: {response.error}")
        
        return response
    
    except Exception as e:
        logger.error(f"Error executing tool '{request.tool_name}': {str(e)}", exc_info=True)
        return MCPExecutionResponse(
            success=False,
            error=f"Internal server error: {str(e)}"
        )


@router.get("/health")
async def mcp_health_check():
    """Health check endpoint for MCP service"""
    tools_response = get_available_tools()
    return {
        "status": "healthy",
        "service": "MCP",
        "tools_count": tools_response.total_count,
        "categories": tools_response.categories
    }

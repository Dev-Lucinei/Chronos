"""
MCP (Model Context Protocol) Schema Definitions

This module defines the data structures for the MCP protocol used to
expose agent tools as standardized AI-callable functions.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Literal
from enum import Enum


class ToolCategory(str, Enum):
    """Categories for organizing MCP tools"""

    ANALYSIS = "analysis"
    GENERATION = "generation"
    REFACTORING = "refactoring"
    TESTING = "testing"
    DOCUMENTATION = "documentation"
    DEBUGGING = "debugging"
    PLANNING = "planning"
    DESIGN = "design"


class ParameterSchema(BaseModel):
    """Schema for a tool parameter"""

    name: str
    type: str  # "string", "number", "boolean", "object", "array"
    description: str
    required: bool = True
    default: Optional[Any] = None


class MCPTool(BaseModel):
    """Represents a tool available via MCP"""

    name: str = Field(..., description="Unique identifier for the tool")
    display_name: str = Field(..., description="Human-readable name")
    description: str = Field(..., description="What the tool does")
    category: ToolCategory
    parameters: List[ParameterSchema] = Field(default_factory=list)
    examples: Optional[List[str]] = Field(default=None, description="Usage examples")


class ExecutionContext(BaseModel):
    """Context information for tool execution"""

    current_file: Optional[str] = None
    selected_code: Optional[str] = None
    cursor_position: Optional[Dict[str, int]] = None  # {"line": 10, "column": 5}
    workspace_root: Optional[str] = None
    open_files: Optional[List[str]] = None


class MCPExecutionRequest(BaseModel):
    """Request to execute an MCP tool"""

    tool_name: str = Field(..., description="Name of the tool to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict)
    context: Optional[ExecutionContext] = None


class MCPExecutionResponse(BaseModel):
    """Response from tool execution"""

    success: bool
    result: Any = None
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None  # Execution time, tokens used, etc.


class MCPToolListResponse(BaseModel):
    """Response containing list of available tools"""

    tools: List[MCPTool]
    total_count: int
    categories: List[str]

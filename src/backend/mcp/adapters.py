"""
MCP Adapters - Bridge between existing agent tools and MCP protocol

This module provides adapters that wrap existing agent_tools functionality
into the standardized MCP interface with real AI integration.
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi.concurrency import run_in_threadpool

from .schema import (
    MCPTool,
    MCPToolListResponse,
    MCPExecutionResponse,
    ToolCategory,
    ParameterSchema,
    ExecutionContext,
)

# Import original tools
from ...agent_tools.tools.quality_tool import analyze_code_quality
from ...agent_tools.tools.planning_tool import create_action_plan
from ...agent_tools.tools.docs_tool import generate_project_documentation
from ...agent_tools.tools.requirements_tool import create_requirements_spec
from ...agent_tools.tools.testing_tool import scaffold_test_file
from ...agent_tools.tools.architecture_tool import propose_architecture

# Import methodology tools
from ...agent_tools.methodology.spec_tool import generate_spec
from ...agent_tools.methodology.impact_analysis_tool import analyze_impact
from ...agent_tools.methodology.design_tool import propose_design
from ...agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
from ...agent_tools.methodology.sandbox_executor import execute_safely
from ...agent_tools.methodology.validation_tool import validate_implementation
from ...agent_tools.methodology.self_correction_tool import auto_correct
from ...agent_tools.methodology.conductor import run_development_cycle

logger = logging.getLogger(__name__)


# Tool Registry - Maps tool names to their implementations
TOOL_REGISTRY: Dict[str, MCPTool] = {}


def register_tool(tool: MCPTool):
    """Register a tool in the MCP registry"""
    TOOL_REGISTRY[tool.name] = tool
    logger.info(f"Registered MCP tool: {tool.name}")


def get_available_tools() -> MCPToolListResponse:
    """Get list of all available MCP tools"""
    tools = list(TOOL_REGISTRY.values())
    categories = list(set(tool.category.value for tool in tools))

    return MCPToolListResponse(tools=tools, total_count=len(tools), categories=sorted(categories))


async def execute_tool(
    tool_name: str, parameters: Dict[str, Any], context: Optional[ExecutionContext] = None
) -> MCPExecutionResponse:
    """
    Execute an MCP tool with given parameters and context

    Args:
        tool_name: Name of the tool to execute
        parameters: Tool-specific parameters
        context: Execution context (current file, selected code, etc.)

    Returns:
        MCPExecutionResponse with result or error
    """
    try:
        if tool_name not in TOOL_REGISTRY:
            return MCPExecutionResponse(
                success=False,
                error=f"Tool '{tool_name}' not found. Available tools: {list(TOOL_REGISTRY.keys())}",
            )

        tool = TOOL_REGISTRY[tool_name]

        # Route to appropriate handler based on tool name
        if tool_name == "explain_code":
            result = await _execute_explain_code(parameters, context)
        elif tool_name == "generate_tests":
            result = await _execute_generate_tests(parameters, context)
        elif tool_name == "refactor_code":
            result = await _execute_refactor_code(parameters, context)
        elif tool_name == "find_bugs":
            result = await _execute_find_bugs(parameters, context)
        elif tool_name == "chat":
            result = await _execute_chat(parameters, context)
        # Original Tools Handlers
        elif tool_name == "quality_tool":
            result = await _execute_quality_tool(parameters, context)
        elif tool_name == "planning_tool":
            result = await _execute_planning_tool(parameters, context)
        elif tool_name == "docs_tool":
            result = await _execute_docs_tool(parameters, context)
        elif tool_name == "requirements_tool":
            result = await _execute_requirements_tool(parameters, context)
        elif tool_name == "testing_tool":
            result = await _execute_testing_tool(parameters, context)
        elif tool_name == "architecture_tool":
            result = await _execute_architecture_tool(parameters, context)
        # Methodology Tools Handlers
        elif tool_name == "generate_spec":
            result = await _execute_generate_spec(parameters, context)
        elif tool_name == "analyze_impact":
            result = await _execute_analyze_impact(parameters, context)
        elif tool_name == "propose_design":
            result = await _execute_propose_design(parameters, context)
        elif tool_name == "decompose_tasks":
            result = await _execute_decompose_tasks(parameters, context)
        elif tool_name == "execute_safely":
            result = await _execute_execute_safely(parameters, context)
        elif tool_name == "validate_implementation":
            result = await _execute_validate_implementation(parameters, context)
        elif tool_name == "auto_correct":
            result = await _execute_auto_correct(parameters, context)
        elif tool_name == "run_methodology":
            result = await _execute_run_methodology(parameters, context)
        else:
            return MCPExecutionResponse(
                success=False, error=f"Tool '{tool_name}' is registered but not implemented"
            )

        return MCPExecutionResponse(success=True, result=result, metadata={"tool": tool_name})

    except Exception as e:
        logger.error(f"Error executing tool '{tool_name}': {str(e)}", exc_info=True)
        return MCPExecutionResponse(success=False, error=f"Execution error: {str(e)}")


# Tool Implementation Handlers with AI Integration


async def _execute_explain_code(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Explain selected code using AI"""
    from ..services.ai_service import explain_code

    code = params.get("code") or (context.selected_code if context else None)

    if not code:
        raise ValueError("No code provided to explain")

    # Convert context to dict if present
    context_dict = context.dict() if context else None
    return await explain_code(code, context_dict)


async def _execute_generate_tests(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    """Generate unit tests for code using AI"""
    from ..services.ai_service import generate_tests

    code = params.get("code") or (context.selected_code if context else None)

    if not code:
        raise ValueError("No code provided for test generation")

    context_dict = context.dict() if context else None
    return await generate_tests(code, context_dict)


async def _execute_refactor_code(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    """Refactor code with improvements using AI"""
    from ..services.ai_service import refactor_code

    code = params.get("code") or (context.selected_code if context else None)

    if not code:
        raise ValueError("No code provided for refactoring")

    context_dict = context.dict() if context else None
    return await refactor_code(code, context_dict)


async def _execute_find_bugs(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Find potential bugs in code using AI"""
    from ..services.ai_service import find_bugs

    code = params.get("code") or (context.selected_code if context else None)

    if not code:
        raise ValueError("No code provided for bug detection")

    context_dict = context.dict() if context else None
    return await find_bugs(code, context_dict)


async def _execute_chat(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Handle chat messages with context awareness using AI"""
    from ..services.ai_service import chat_with_context

    message = params.get("message")

    if not message:
        raise ValueError("No message provided")

    context_dict = context.dict() if context else None
    return await chat_with_context(message, context_dict)


# Original Tools Handlers (Async Wrappers)


async def _execute_quality_tool(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Execute Quality Tool"""
    path = params.get("path") or (context.workspace_root if context else ".")
    return await run_in_threadpool(analyze_code_quality, path)


async def _execute_planning_tool(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    """Execute Planning Tool"""
    task = params.get("task_description")
    project_path = params.get("project_path") or (context.workspace_root if context else None)
    return await run_in_threadpool(
        create_action_plan, task_description=task, project_path=project_path
    )


async def _execute_docs_tool(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Execute Docs Tool"""
    project_path = params.get("project_path") or (context.workspace_root if context else ".")
    return await run_in_threadpool(generate_project_documentation, project_path)


async def _execute_requirements_tool(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    """Execute Requirements Tool"""
    task = params.get("task_description")
    if not task:
        raise ValueError("Task description is required for Requirements Tool")
    return await run_in_threadpool(create_requirements_spec, task)


async def _execute_testing_tool(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    """Execute Testing Tool (Scaffold)"""
    file_path = params.get("file_path") or (context.current_file if context else None)
    if not file_path:
        raise ValueError("File path is required for Testing Tool")
    return await run_in_threadpool(scaffold_test_file, file_path)


async def _execute_architecture_tool(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    """Execute Architecture Tool"""
    reqs = params.get("requirements")
    project_path = params.get("project_path") or (context.workspace_root if context else None)
    return await run_in_threadpool(
        propose_architecture, requirements_spec=reqs, project_path=project_path
    )


# Methodology Tools Handlers (Async Wrappers)


async def _execute_generate_spec(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    description = params.get("description")
    if not description:
        raise ValueError("Description is required")
    result = await run_in_threadpool(generate_spec, description)
    return str(result)


async def _execute_analyze_impact(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    reqs = params.get("requirements_content")
    code_context = params.get("codebase_context")
    if not reqs:
        raise ValueError("Requirements content is required")
    return await run_in_threadpool(analyze_impact, reqs, code_context)


async def _execute_propose_design(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    reqs = params.get("requirements_content")
    impact = params.get("impact_analysis")
    if not reqs:
        raise ValueError("Requirements content is required")
    return await run_in_threadpool(propose_design, reqs, impact)


async def _execute_decompose_tasks(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    design = params.get("design_document")
    if not design:
        raise ValueError("Design document is required")
    result = await run_in_threadpool(decompose_into_tasks, design)
    return str(result)


async def _execute_execute_safely(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    code = params.get("code")
    ctx = params.get("context")
    if not code:
        raise ValueError("Code is required")
    result = await run_in_threadpool(execute_safely, code, ctx)
    return str(result)


async def _execute_validate_implementation(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    task = params.get("task_description")
    code = params.get("implementation_code")
    if not task or not code:
        raise ValueError("Task description and implementation code are required")
    result = await run_in_threadpool(validate_implementation, task, code)
    return str(result)


async def _execute_auto_correct(params: Dict[str, Any], context: Optional[ExecutionContext]) -> str:
    error = params.get("error_info")
    code = params.get("original_code")
    if not error or not code:
        raise ValueError("Error info and original code are required")
    result = await run_in_threadpool(auto_correct, error, code)
    return str(result)


async def _execute_run_methodology(
    params: Dict[str, Any], context: Optional[ExecutionContext]
) -> str:
    request = params.get("initial_request")
    if not request:
        raise ValueError("Initial request is required")
    result = await run_in_threadpool(run_development_cycle, request)
    return str(result)


# Initialize default tools
def initialize_default_tools():
    """Register all default MCP tools"""

    tools = [
        # --- New AI Service Tools ---
        MCPTool(
            name="explain_code",
            display_name="Explain Code",
            description="Provides detailed explanation of selected code using AI",
            category=ToolCategory.ANALYSIS,
            parameters=[
                ParameterSchema(
                    name="code", type="string", description="Code to explain", required=False
                )
            ],
            examples=["Explain what this function does"],
        ),
        MCPTool(
            name="generate_tests",
            display_name="Generate Tests",
            description="Generates unit tests for the selected code using AI",
            category=ToolCategory.TESTING,
            parameters=[
                ParameterSchema(
                    name="code",
                    type="string",
                    description="Code to generate tests for",
                    required=False,
                )
            ],
            examples=["Generate pytest tests for this function"],
        ),
        MCPTool(
            name="refactor_code",
            display_name="Refactor Code",
            description="Suggests refactoring improvements for code quality using AI",
            category=ToolCategory.REFACTORING,
            parameters=[
                ParameterSchema(
                    name="code", type="string", description="Code to refactor", required=False
                )
            ],
            examples=["Refactor this code to be more Pythonic"],
        ),
        MCPTool(
            name="find_bugs",
            display_name="Find Bugs",
            description="Analyzes code for potential bugs and issues using AI",
            category=ToolCategory.DEBUGGING,
            parameters=[
                ParameterSchema(
                    name="code", type="string", description="Code to analyze", required=False
                )
            ],
            examples=["Find potential bugs in this code"],
        ),
        MCPTool(
            name="chat",
            display_name="AI Chat",
            description="Context-aware chat with AI assistant",
            category=ToolCategory.ANALYSIS,
            parameters=[
                ParameterSchema(
                    name="message", type="string", description="User message", required=True
                )
            ],
            examples=["How do I implement authentication?"],
        ),
        # --- Original Project Tools ---
        MCPTool(
            name="quality_tool",
            display_name="Quality Analysis",
            description="Analyzes code quality, readability, and best practices.",
            category=ToolCategory.ANALYSIS,
            parameters=[
                ParameterSchema(
                    name="path", type="string", description="Path to analyze", required=False
                )
            ],
            examples=["Analyze quality of src/backend"],
        ),
        MCPTool(
            name="planning_tool",
            display_name="Project Planning",
            description="Creates detailed action plans and roadmaps.",
            category=ToolCategory.PLANNING,
            parameters=[
                ParameterSchema(
                    name="task_description",
                    type="string",
                    description="Task description",
                    required=False,
                ),
                ParameterSchema(
                    name="project_path", type="string", description="Project path", required=False
                ),
            ],
            examples=["Create a plan for a new login system"],
        ),
        MCPTool(
            name="docs_tool",
            display_name="Documentation Generator",
            description="Generates comprehensive documentation.",
            category=ToolCategory.DOCUMENTATION,
            parameters=[
                ParameterSchema(
                    name="project_path", type="string", description="Project path", required=False
                )
            ],
            examples=["Generate documentation for the current project"],
        ),
        MCPTool(
            name="requirements_tool",
            display_name="Requirements Spec",
            description="Generates structured YAML requirements specifications.",
            category=ToolCategory.PLANNING,
            parameters=[
                ParameterSchema(
                    name="task_description",
                    type="string",
                    description="Task description",
                    required=True,
                )
            ],
            examples=["Create requirements for a CRM system"],
        ),
        MCPTool(
            name="testing_tool",
            display_name="Test Scaffolding",
            description="Generates test file skeletons.",
            category=ToolCategory.TESTING,
            parameters=[
                ParameterSchema(
                    name="file_path", type="string", description="Source file path", required=False
                )
            ],
            examples=["Create test scaffold for src/main.py"],
        ),
        MCPTool(
            name="architecture_tool",
            display_name="Architecture Design",
            description="Proposes high-level software architecture.",
            category=ToolCategory.DESIGN,
            parameters=[
                ParameterSchema(
                    name="requirements",
                    type="string",
                    description="Requirements spec",
                    required=False,
                ),
                ParameterSchema(
                    name="project_path", type="string", description="Project path", required=False
                ),
            ],
            examples=["Propose architecture for a microservices app"],
        ),
        # --- Methodology Tools ---
        MCPTool(
            name="generate_spec",
            display_name="Generate Spec",
            description="Generates structured requirements specification from description.",
            category=ToolCategory.PLANNING,
            parameters=[
                ParameterSchema(
                    name="description",
                    type="string",
                    description="Feature description",
                    required=True,
                )
            ],
            examples=["Generate spec for login feature"],
        ),
        MCPTool(
            name="analyze_impact",
            display_name="Impact Analysis",
            description="Analyzes impact of changes based on requirements.",
            category=ToolCategory.ANALYSIS,
            parameters=[
                ParameterSchema(
                    name="requirements_content",
                    type="string",
                    description="Requirements content",
                    required=True,
                ),
                ParameterSchema(
                    name="codebase_context",
                    type="string",
                    description="Codebase context",
                    required=False,
                ),
            ],
            examples=["Analyze impact of new auth system"],
        ),
        MCPTool(
            name="propose_design",
            display_name="Propose Design",
            description="Generates technical design document.",
            category=ToolCategory.DESIGN,
            parameters=[
                ParameterSchema(
                    name="requirements_content",
                    type="string",
                    description="Requirements content",
                    required=True,
                ),
                ParameterSchema(
                    name="impact_analysis",
                    type="string",
                    description="Impact analysis result",
                    required=False,
                ),
            ],
            examples=["Propose design for auth system"],
        ),
        MCPTool(
            name="decompose_tasks",
            display_name="Decompose Tasks",
            description="Decomposes design into executable tasks.",
            category=ToolCategory.PLANNING,
            parameters=[
                ParameterSchema(
                    name="design_document",
                    type="string",
                    description="Design document",
                    required=True,
                )
            ],
            examples=["Decompose auth system design"],
        ),
        MCPTool(
            name="execute_safely",
            display_name="Safe Execution",
            description="Executes code in a safe sandbox environment.",
            category=ToolCategory.TESTING,
            parameters=[
                ParameterSchema(
                    name="code", type="string", description="Code to execute", required=True
                ),
                ParameterSchema(
                    name="context", type="string", description="Execution context", required=False
                ),
            ],
            examples=["Execute print('hello')"],
        ),
        MCPTool(
            name="validate_implementation",
            display_name="Validate Implementation",
            description="Validates implementation against requirements.",
            category=ToolCategory.TESTING,
            parameters=[
                ParameterSchema(
                    name="task_description",
                    type="string",
                    description="Task description",
                    required=True,
                ),
                ParameterSchema(
                    name="implementation_code",
                    type="string",
                    description="Code to validate",
                    required=True,
                ),
            ],
            examples=["Validate login implementation"],
        ),
        MCPTool(
            name="auto_correct",
            display_name="Auto Correct",
            description="Automatically corrects code errors.",
            category=ToolCategory.REFACTORING,
            parameters=[
                ParameterSchema(
                    name="error_info", type="string", description="Error information", required=True
                ),
                ParameterSchema(
                    name="original_code", type="string", description="Original code", required=True
                ),
            ],
            examples=["Fix ZeroDivisionError"],
        ),
        MCPTool(
            name="run_methodology",
            display_name="Run Methodology",
            description="Runs the full development methodology cycle.",
            category=ToolCategory.PLANNING,
            parameters=[
                ParameterSchema(
                    name="initial_request",
                    type="string",
                    description="Initial request",
                    required=True,
                )
            ],
            examples=["Run full cycle for new feature"],
        ),
    ]

    for tool in tools:
        register_tool(tool)

    logger.info(f"Initialized {len(tools)} default MCP tools with AI integration")


# Auto-initialize on import
initialize_default_tools()

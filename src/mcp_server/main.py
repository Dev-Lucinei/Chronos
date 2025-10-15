"""
Servidor MCP (Model Context Protocol) usando FastAPI.

Este servidor expõe dinamicamente as ferramentas registradas para serem
consumidas pelo Gemini CLI.
"""

from fastapi import FastAPI, HTTPException
from typing import List

from .models import (
    ToolDefinition,
    ToolCallRequest,
    ToolExecutionResponse,
)
from .tool_registry import tool_registry

app = FastAPI(
    title="Agent Tools MCP Server",
    description="Expõe as ferramentas do `agent_tools` via Model Context Protocol.",
    version="0.2.0", # Versão incrementada para refletir a refatoração
)

@app.get("/", response_model=List[ToolDefinition])
async def list_tools():
    """Endpoint raiz que lista as ferramentas disponíveis (MCP)."""
    return tool_registry.get_all_definitions()

@app.post("/tools/{tool_name}", response_model=ToolExecutionResponse)
async def execute_tool(tool_name: str, request: ToolCallRequest):
    """Endpoint genérico para executar qualquer ferramenta registrada."""
    tool_function = tool_registry.get_tool_function(tool_name)

    if not tool_function:
        raise HTTPException(status_code=404, detail=f"Ferramenta '{tool_name}' não encontrada.")
    
    try:
        # Passa os argumentos da requisição diretamente para a função da ferramenta
        result = tool_function(**request.args)
        return ToolExecutionResponse(result=result)
    except TypeError as e:
        # Captura erros se os argumentos não corresponderem à assinatura da função
        raise HTTPException(status_code=400, detail=f"Argumentos inválidos para a ferramenta '{tool_name}': {e}") from e
    except Exception as e:
        # Captura outras exceções durante a execução da ferramenta
        raise HTTPException(status_code=500, detail=f"Erro ao executar a ferramenta '{tool_name}': {e}") from e
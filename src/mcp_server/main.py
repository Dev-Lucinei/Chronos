"""Servidor HTTP MCP usando FastAPI."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any, List
import uvicorn
from .discovery import ToolDiscovery

app = FastAPI(title="Agent Tools MCP Server", version="1.0.0")
discovery = ToolDiscovery()


@app.on_event("startup")
async def startup_event():
    """Inicializa o servidor."""
    discovery.scan_directories()


@app.get("/")
async def list_tools():
    """Lista todas as ferramentas disponíveis."""
    tools = []
    for name, tool_def in discovery.tools.items():
        tools.append(
            {
                "name": name,
                "description": tool_def.description,
                "parameters": [
                    {
                        "name": p.name,
                        "type": p.type,
                        "description": p.description,
                        "required": p.required,
                    }
                    for p in tool_def.parameters
                ],
            }
        )
    return tools


@app.get("/health")
async def health_check():
    """Verifica a saúde do servidor."""
    return {
        "status": "healthy",
        "server_version": "1.0.0",
        "tools_discovered": len(discovery.tools),
    }


@app.post("/tools/{tool_name}")
async def execute_tool(tool_name: str, args: Dict[str, Any]):
    """Executa uma ferramenta específica."""
    if tool_name not in discovery.functions:
        raise HTTPException(status_code=404, detail=f"Ferramenta '{tool_name}' não encontrada")

    try:
        func = discovery.functions[tool_name]
        result = func(**args)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

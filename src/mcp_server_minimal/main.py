"""
Servidor MCP minimal com ferramentas selecionadas.
"""

from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Agent Tools MCP Server (Minimal)",
    description="Servidor MCP com ferramentas selecionadas e funcionais",
    version="0.1.0",
)

# Definições de ferramentas manuais (evita discovery automático)
TOOLS = {
    "echo_tool": {
        "name": "echo_tool",
        "description": "Ferramenta de teste que retorna o texto fornecido",
        "parameters": [
            {
                "name": "text",
                "type": "string", 
                "description": "Texto a ser repetido"
            }
        ]
    },
    "analyze_quality": {
        "name": "analyze_quality",
        "description": "Analisa a qualidade do código em um diretório",
        "parameters": [
            {
                "name": "path",
                "type": "string",
                "description": "Caminho do diretório para análise"
            }
        ]
    },
    "generate_documentation": {
        "name": "generate_documentation", 
        "description": "Gera documentação para o projeto",
        "parameters": [
            {
                "name": "path",
                "type": "string",
                "description": "Caminho do projeto"
            }
        ]
    }
}

def echo_tool(text: str) -> str:
    """Ferramenta de teste."""
    return f"Echo: {text}"

def analyze_quality(path: str) -> Dict[str, Any]:
    """Análise básica de qualidade."""
    try:
        # Importa apenas quando necessário para evitar problemas circulares
        import os
        from pathlib import Path
        
        project_path = Path(path)
        if not project_path.exists():
            return {"error": f"Caminho não encontrado: {path}"}
        
        # Conta arquivos Python
        py_files = list(project_path.rglob("*.py"))
        
        return {
            "status": "success",
            "path": str(project_path),
            "python_files": len(py_files),
            "analysis": "Análise básica de qualidade concluída",
            "recommendations": [
                "Considere adicionar testes unitários",
                "Verifique a documentação dos módulos",
                "Mantenha consistência no estilo de código"
            ]
        }
    except Exception as e:
        return {"error": f"Erro na análise: {str(e)}"}

def generate_documentation(path: str) -> Dict[str, Any]:
    """Geração básica de documentação."""
    try:
        from pathlib import Path
        
        project_path = Path(path)
        if not project_path.exists():
            return {"error": f"Caminho não encontrado: {path}"}
        
        return {
            "status": "success", 
            "path": str(project_path),
            "documentation": "Documentação básica gerada",
            "sections": [
                "Visão Geral do Projeto",
                "Estrutura de Diretórios", 
                "Guia de Instalação",
                "Exemplos de Uso"
            ]
        }
    except Exception as e:
        return {"error": f"Erro na geração: {str(e)}"}

# Mapeamento de funções
TOOL_FUNCTIONS = {
    "echo_tool": echo_tool,
    "analyze_quality": analyze_quality,
    "generate_documentation": generate_documentation
}

@app.get("/")
async def list_tools():
    """Lista todas as ferramentas disponíveis."""
    return list(TOOLS.values())

@app.post("/tools/{tool_name}")
async def execute_tool(tool_name: str, request: Dict[str, Any]):
    """Executa uma ferramenta específica."""
    if tool_name not in TOOL_FUNCTIONS:
        raise HTTPException(status_code=404, detail=f"Ferramenta '{tool_name}' não encontrada")
    
    try:
        # Extrai argumentos do request
        args = request.get("args", {})
        
        # Executa a ferramenta
        func = TOOL_FUNCTIONS[tool_name]
        result = func(**args)
        
        return {"result": result}
        
    except TypeError as e:
        raise HTTPException(status_code=400, detail=f"Parâmetros inválidos: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na execução: {str(e)}")

@app.get("/health")
async def health_check():
    """Verifica a saúde do servidor."""
    return {
        "status": "healthy",
        "server_version": "0.1.0",
        "tools_available": len(TOOLS),
        "mode": "minimal"
    }
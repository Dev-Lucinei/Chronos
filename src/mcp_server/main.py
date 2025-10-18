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
from .tool_executor import get_tool_executor, ExecutionStatus, ExecutionConfig
from .tool_descriptions import validate_tool_parameters, generate_tool_help

app = FastAPI(
    title="Agent Tools MCP Server",
    description="Expõe as ferramentas do `agent_tools` via Model Context Protocol com execução dinâmica e controle de recursos.",
    version="0.4.0", # Versão incrementada para incluir ToolExecutor com timeout e recursos
)

@app.get("/", response_model=List[ToolDefinition])
async def list_tools():
    """Endpoint raiz que lista as ferramentas disponíveis (MCP)."""
    return tool_registry.get_all_definitions()

@app.get("/tools/enhanced")
async def list_enhanced_tools():
    """Endpoint que lista ferramentas com descrições aprimoradas e exemplos."""
    from .tool_descriptions import get_all_enhanced_tools, get_tool_usage_examples, get_tool_return_format
    
    enhanced_tools = []
    all_tools = tool_registry.get_all_definitions()
    
    for tool_def in all_tools:
        tool_info = {
            "name": tool_def.name,
            "description": tool_def.description,
            "parameters": [
                {
                    "name": param.name,
                    "type": param.type,
                    "description": param.description
                }
                for param in tool_def.parameters
            ],
            "is_enhanced": tool_def.name in get_all_enhanced_tools(),
            "examples": get_tool_usage_examples(tool_def.name),
            "return_format": get_tool_return_format(tool_def.name)
        }
        enhanced_tools.append(tool_info)
    
    return {
        "tools": enhanced_tools,
        "total_tools": len(enhanced_tools),
        "enhanced_count": len([t for t in enhanced_tools if t["is_enhanced"]])
    }

@app.post("/tools/{tool_name}", response_model=ToolExecutionResponse)
async def execute_tool(tool_name: str, request: ToolCallRequest):
    """Endpoint genérico para executar qualquer ferramenta registrada usando ToolExecutor."""
    executor = get_tool_executor()
    
    if not executor:
        raise HTTPException(status_code=500, detail="Executor de ferramentas não configurado.")
    
    # Validar parâmetros se a ferramenta tem descrição aprimorada
    is_valid, validation_errors = validate_tool_parameters(tool_name, request.args)
    if not is_valid:
        raise HTTPException(
            status_code=400,
            detail=f"Parâmetros inválidos para '{tool_name}': {'; '.join(validation_errors)}"
        )
    
    # Executa ferramenta usando o executor
    execution_result = executor.execute_tool(tool_name, request.args)
    
    # Mapeia status de execução para códigos HTTP
    if execution_result.status == ExecutionStatus.SUCCESS:
        return ToolExecutionResponse(result=execution_result.result)
    
    elif execution_result.status == ExecutionStatus.NOT_FOUND:
        raise HTTPException(status_code=404, detail=execution_result.error_message)
    
    elif execution_result.status == ExecutionStatus.VALIDATION_ERROR:
        raise HTTPException(
            status_code=400, 
            detail=f"{execution_result.error_message}. Problemas: {execution_result.validation_issues}"
        )
    
    elif execution_result.status in [ExecutionStatus.IMPORT_ERROR, ExecutionStatus.ERROR]:
        # Para erros de import, retorna 503 (Service Unavailable)
        # Para outros erros, retorna 500 (Internal Server Error)
        status_code = 503 if execution_result.status == ExecutionStatus.IMPORT_ERROR else 500
        
        raise HTTPException(
            status_code=status_code,
            detail=f"Erro ao executar ferramenta '{tool_name}': {execution_result.error_message}"
        )
    
    else:
        # Status desconhecido
        raise HTTPException(
            status_code=500,
            detail=f"Status de execução desconhecido: {execution_result.status}"
        )

@app.get("/health")
async def health_check():
    """Endpoint de health check com informações do sistema."""
    cache_info = tool_registry.get_cache_info()
    
    # Informações do executor
    executor_info = {}
    executor = get_tool_executor()
    if executor:
        stats = executor.get_execution_stats()
        config = executor.get_config()
        executor_info = {
            "executor_configured": True,
            "total_executions": stats.get("total_executions", 0),
            "success_rate": stats.get("success_rate", 0),
            "timeout_rate": stats.get("timeout_rate", 0),
            "timeout_seconds": config.timeout_seconds,
            "resource_monitoring": config.enable_resource_monitoring
        }
    else:
        executor_info = {"executor_configured": False}
    
    return {
        "status": "healthy",
        "server_version": "0.4.0",
        "tools_discovered": cache_info.get("total_tools", 0),
        "cache_valid": cache_info.get("cache_valid", False),
        "validation_enabled": cache_info.get("validation_enabled", False),
        "last_refresh": cache_info.get("last_refresh", 0),
        **executor_info
    }

@app.get("/validation/report")
async def get_validation_report():
    """Endpoint para obter relatório de validação das ferramentas."""
    try:
        report = tool_registry.get_validation_report()
        return {"report": report}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar relatório de validação: {e}")

@app.get("/validation/results")
async def get_validation_results():
    """Endpoint para obter resultados detalhados de validação."""
    try:
        results = tool_registry.get_validation_results()
        
        # Converte para formato JSON serializável
        serializable_results = {}
        for tool_name, result in results.items():
            serializable_results[tool_name] = {
                "tool_name": result.tool_name,
                "is_valid": result.is_valid,
                "is_mcp_compatible": result.is_mcp_compatible,
                "score": result.score,
                "issues": [
                    {
                        "severity": issue.severity.value,
                        "code": issue.code,
                        "message": issue.message,
                        "field": issue.field,
                        "suggestion": issue.suggestion
                    }
                    for issue in result.issues
                ]
            }
        
        return {"validation_results": serializable_results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter resultados de validação: {e}")

@app.post("/validation/validate/{tool_name}")
async def validate_tool_manually(tool_name: str):
    """Endpoint para validar uma ferramenta específica manualmente."""
    try:
        result = tool_registry.validate_tool_manually(tool_name)
        
        if not result:
            raise HTTPException(status_code=404, detail=f"Ferramenta '{tool_name}' não encontrada ou validação não habilitada.")
        
        return {
            "tool_name": result.tool_name,
            "is_valid": result.is_valid,
            "is_mcp_compatible": result.is_mcp_compatible,
            "score": result.score,
            "issues": [
                {
                    "severity": issue.severity.value,
                    "code": issue.code,
                    "message": issue.message,
                    "field": issue.field,
                    "suggestion": issue.suggestion
                }
                for issue in result.issues
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao validar ferramenta: {e}")

@app.get("/execution/stats")
async def get_execution_stats():
    """Endpoint para obter estatísticas de execução de ferramentas."""
    try:
        executor = get_tool_executor()
        
        if not executor:
            raise HTTPException(status_code=500, detail="Executor de ferramentas não configurado.")
        
        stats = executor.get_execution_stats()
        return {"execution_stats": stats}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter estatísticas: {e}")

@app.post("/execution/reset-stats")
async def reset_execution_stats():
    """Endpoint para resetar estatísticas de execução."""
    try:
        executor = get_tool_executor()
        
        if not executor:
            raise HTTPException(status_code=500, detail="Executor de ferramentas não configurado.")
        
        executor.reset_stats()
        return {"message": "Estatísticas de execução resetadas com sucesso"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao resetar estatísticas: {e}")

@app.get("/tools/{tool_name}/help")
async def get_tool_help(tool_name: str):
    """Endpoint para obter ajuda detalhada sobre uma ferramenta específica."""
    try:
        # Verificar se a ferramenta existe
        tool_def = tool_registry.get_tool_definition(tool_name)
        if not tool_def:
            raise HTTPException(status_code=404, detail=f"Ferramenta '{tool_name}' não encontrada.")
        
        # Gerar ajuda detalhada
        help_content = generate_tool_help(tool_name)
        
        return {
            "tool_name": tool_name,
            "help_content": help_content,
            "basic_description": tool_def.description,
            "parameters": [
                {
                    "name": param.name,
                    "type": param.type,
                    "description": param.description
                }
                for param in tool_def.parameters
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao gerar ajuda: {e}")

@app.get("/execution/config")
async def get_execution_config():
    """Endpoint para obter configuração atual de execução."""
    try:
        executor = get_tool_executor()
        
        if not executor:
            raise HTTPException(status_code=500, detail="Executor de ferramentas não configurado.")
        
        config = executor.get_config()
        return {
            "execution_config": {
                "timeout_seconds": config.timeout_seconds,
                "max_memory_mb": config.max_memory_mb,
                "max_cpu_percent": config.max_cpu_percent,
                "enable_resource_monitoring": config.enable_resource_monitoring,
                "kill_on_timeout": config.kill_on_timeout
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao obter configuração: {e}")

@app.post("/execution/config")
async def update_execution_config(config_update: dict):
    """Endpoint para atualizar configuração de execução."""
    try:
        executor = get_tool_executor()
        
        if not executor:
            raise HTTPException(status_code=500, detail="Executor de ferramentas não configurado.")
        
        # Valida parâmetros de configuração
        valid_params = {
            'timeout_seconds', 'max_memory_mb', 'max_cpu_percent', 
            'enable_resource_monitoring', 'kill_on_timeout'
        }
        
        filtered_config = {k: v for k, v in config_update.items() if k in valid_params}
        
        if not filtered_config:
            raise HTTPException(status_code=400, detail="Nenhum parâmetro válido fornecido")
        
        # Validações específicas
        if 'timeout_seconds' in filtered_config:
            if not isinstance(filtered_config['timeout_seconds'], (int, float)) or filtered_config['timeout_seconds'] <= 0:
                raise HTTPException(status_code=400, detail="timeout_seconds deve ser um número positivo")
        
        if 'max_memory_mb' in filtered_config:
            if not isinstance(filtered_config['max_memory_mb'], (int, float)) or filtered_config['max_memory_mb'] <= 0:
                raise HTTPException(status_code=400, detail="max_memory_mb deve ser um número positivo")
        
        if 'max_cpu_percent' in filtered_config:
            if not isinstance(filtered_config['max_cpu_percent'], (int, float)) or not (0 < filtered_config['max_cpu_percent'] <= 100):
                raise HTTPException(status_code=400, detail="max_cpu_percent deve ser entre 0 e 100")
        
        # Atualiza configuração
        executor.update_default_config(**filtered_config)
        
        # Retorna configuração atualizada
        updated_config = executor.get_config()
        return {
            "message": "Configuração atualizada com sucesso",
            "updated_config": {
                "timeout_seconds": updated_config.timeout_seconds,
                "max_memory_mb": updated_config.max_memory_mb,
                "max_cpu_percent": updated_config.max_cpu_percent,
                "enable_resource_monitoring": updated_config.enable_resource_monitoring,
                "kill_on_timeout": updated_config.kill_on_timeout
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro ao atualizar configuração: {e}")
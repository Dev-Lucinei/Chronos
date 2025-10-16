#!/usr/bin/env python3
"""
Servidor MCP real usando o protocolo Model Context Protocol.
Integra-se dinamicamente com as ferramentas do agent_tools.
"""

import asyncio
import sys
import os
from pathlib import Path

def _setup_paths():
    """Configura os caminhos do projeto para garantir que os módulos sejam encontrados."""
    current_dir = Path(__file__).parent.absolute()
    # Assume que o script está na raiz ou em um subdiretório do projeto
    project_root = current_dir if (current_dir / 'src').exists() else current_dir.parent
    src_path = project_root / 'src'

    # Adiciona o diretório 'src' ao sys.path para permitir imports como 'agent_tools.tools'
    if str(src_path) not in sys.path:
        sys.path.insert(0, str(src_path))

_setup_paths()
# Importações das ferramentas reais
from agent_tools.tools.quality_tool import analyze_code_quality
from agent_tools.tools.docs_tool import generate_project_documentation
from agent_tools.tools.self_correction_tool import auto_correct

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Cria o servidor MCP
server = Server("agent-tools-toolkit")

# --- Definições das Ferramentas ---

TOOLS_AVAILABLE = {
    "echo_tool": {
        "function": lambda args: f"Echo: {args.get('text', '')}",
        "schema": Tool(
            name="echo_tool",
            description="Ferramenta de teste que retorna o texto fornecido.",
            inputSchema={
                "type": "object",
                "properties": {"text": {"type": "string", "description": "Texto a ser repetido."}},
                "required": ["text"],
            },
        ),
    },
    "analyze_quality": {
        "function": lambda args: analyze_code_quality(args.get("path", ".")),
        "schema": Tool(
            name="analyze_quality",
            description="Executa uma análise de qualidade de código em um arquivo ou diretório.",
            inputSchema={
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Caminho do arquivo ou diretório para análise."}},
                "required": ["path"],
            },
        ),
    },
    "generate_documentation": {
        "function": lambda args: generate_project_documentation(args.get("path", ".")),
        "schema": Tool(
            name="generate_documentation",
            description="Gera documentação abrangente para um projeto de software.",
            inputSchema={
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Caminho do diretório raiz do projeto."}},
                "required": ["path"],
            },
        ),
    },
    "self_correction_tool": {
        "function": lambda args: auto_correct(
            file_path=args.get("file_path"),
            error_context=args.get("error_context")
        ),
        "schema": Tool(
            name="self_correction_tool",
            description="Aplica auto-correção em um arquivo de código com base em um erro detectado.",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {"type": "string", "description": "Caminho do arquivo a ser corrigido."},
                    "error_context": {"type": "string", "description": "Contexto do erro ou descrição do problema a ser corrigido."}
                },
                "required": ["file_path"],
            },
        ),
    },
}

@server.list_tools()
async def list_tools() -> list[Tool]:
    """Lista as ferramentas disponíveis a partir do registro."""
    return [tool["schema"] for tool in TOOLS_AVAILABLE.values()]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Executa uma ferramenta usando um padrão de despacho."""
    tool_definition = TOOLS_AVAILABLE.get(name)

    if not tool_definition:
        return [TextContent(type="text", text=f"Ferramenta desconhecida: {name}")]

    # Adiciona logs para depuração
    print(f"Executing tool: {name} with args: {arguments}", file=sys.stderr)

    # Validação de caminho para ferramentas que precisam (fail-fast)
    if name in ["analyze_quality", "generate_documentation", "self_correction_tool"]:
        path = arguments.get("path", ".")
        if not Path(path).exists():
            result = f"Erro: O caminho '{path}' não foi encontrado."
            return [TextContent(type="text", text=result)]

    try:
        # Executa a função real associada à ferramenta
        tool_function = tool_definition["function"]

        result = tool_function(arguments)
        
        print(f"Tool {name} executed successfully.", file=sys.stderr)
        return [TextContent(type="text", text=str(result))]

    except Exception as e:
        error_message = f"Erro ao executar a ferramenta '{name}': {e}"
        print(error_message, file=sys.stderr)
        try:
            # Tenta obter o traceback para uma depuração mais rica
            import traceback
            tb_str = traceback.format_exc()
            print(tb_str, file=sys.stderr)
        except ImportError:
            pass # Módulo traceback não disponível por algum motivo
        return [TextContent(type="text", text=error_message)]

async def main():
    """Função principal do servidor."""
    print("🚀 Iniciando servidor MCP para o agent-tools-toolkit...", file=sys.stderr)
    # Executa o servidor via stdio
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    # O loop de eventos asyncio é gerenciado pela biblioteca mcp/stdio,
    # então basta chamar a função main.
    asyncio.run(main())
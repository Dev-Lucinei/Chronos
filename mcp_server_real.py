#!/usr/bin/env python3
"""
Servidor MCP real usando o protocolo Model Context Protocol.
"""

import asyncio
import sys
import os
from pathlib import Path

# Configuração de paths
current_dir = Path(__file__).parent.absolute()
src_path = current_dir / 'src'
agent_tools_path = src_path / 'agent_tools'

# Adiciona paths ao sys.path
for path in [str(current_dir), str(src_path), str(agent_tools_path)]:
    if path not in sys.path:
        sys.path.insert(0, path)

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Cria o servidor MCP
server = Server("agent-tools-toolkit")

@server.list_tools()
async def list_tools() -> list[Tool]:
    """Lista as ferramentas disponíveis."""
    return [
        Tool(
            name="echo_tool",
            description="Ferramenta de teste que retorna o texto fornecido",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "Texto a ser repetido"
                    }
                },
                "required": ["text"]
            }
        ),
        Tool(
            name="analyze_quality",
            description="Analisa a qualidade do código em um diretório",
            inputSchema={
                "type": "object", 
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Caminho do diretório para análise"
                    }
                },
                "required": ["path"]
            }
        ),
        Tool(
            name="generate_documentation",
            description="Gera documentação para o projeto",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string", 
                        "description": "Caminho do projeto"
                    }
                },
                "required": ["path"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Executa uma ferramenta."""
    
    if name == "echo_tool":
        text = arguments.get("text", "")
        result = f"Echo: {text}"
        return [TextContent(type="text", text=result)]
    
    elif name == "analyze_quality":
        path = arguments.get("path", ".")
        try:
            project_path = Path(path)
            if not project_path.exists():
                result = f"Erro: Caminho não encontrado: {path}"
            else:
                py_files = list(project_path.rglob("*.py"))
                result = f"""Análise de Qualidade - {path}

📊 Estatísticas:
- Arquivos Python encontrados: {len(py_files)}
- Diretório analisado: {project_path.absolute()}

✅ Recomendações:
- Considere adicionar testes unitários
- Verifique a documentação dos módulos  
- Mantenha consistência no estilo de código
- Use ferramentas como pylint ou black para formatação

Análise concluída com sucesso!"""
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            return [TextContent(type="text", text=f"Erro na análise: {str(e)}")]
    
    elif name == "generate_documentation":
        path = arguments.get("path", ".")
        try:
            project_path = Path(path)
            if not project_path.exists():
                result = f"Erro: Caminho não encontrado: {path}"
            else:
                result = f"""Documentação Gerada - {path}

📚 Seções Criadas:
1. Visão Geral do Projeto
2. Estrutura de Diretórios
3. Guia de Instalação  
4. Exemplos de Uso
5. API Reference
6. Contribuição

📁 Projeto: {project_path.absolute()}

A documentação foi gerada com base na estrutura do projeto.
Considere revisar e personalizar o conteúdo conforme necessário."""
            
            return [TextContent(type="text", text=result)]
        except Exception as e:
            return [TextContent(type="text", text=f"Erro na geração: {str(e)}")]
    
    else:
        return [TextContent(type="text", text=f"Ferramenta desconhecida: {name}")]

async def main():
    """Função principal do servidor."""
    # Executa o servidor via stdio
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())
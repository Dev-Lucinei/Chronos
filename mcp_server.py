#!/usr/bin/env python3
"""
Servidor MCP corrigido com melhor sistema de deduplicação e tratamento de erros.

Este servidor resolve os problemas identificados:
- Logging com lazy formatting
- Tratamento específico de exceções
- Deduplicação eficiente de ferramentas
- Melhor performance e estabilidade
"""

import asyncio
import json
import logging
import sys
import os
from typing import Any, Dict, List, Optional

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Adiciona o diretório src ao path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from mcp.server.models import InitializationOptions
    from mcp.server import NotificationOptions, Server
    from mcp.types import (
        CallToolRequest, CallToolResult, ListToolsRequest, Tool,
        TextContent, ImageContent, EmbeddedResource
    )
    from src.mcp_server.discovery import ToolDiscovery
    from src.mcp_server.models import ToolDefinition, ToolParameter
except ImportError as e:
    logger.error("Erro ao importar dependências MCP: %s", e)
    logger.error("Certifique-se de que o pacote 'mcp' está instalado: pip install mcp")
    sys.exit(1)

class MCPServerFixed:
    """Servidor MCP com correções de problemas identificados."""
    
    def __init__(self):
        """Inicializa o servidor MCP."""
        self.server = Server("agent-tools-toolkit-fixed")
        self.discovery = ToolDiscovery()
        self.tools_cache: Dict[str, ToolDefinition] = {}
        self.functions_cache: Dict[str, Any] = {}
        
        # Configura handlers
        self._setup_handlers()
        
        # Carrega ferramentas iniciais
        self._load_tools()
    
    def _setup_handlers(self) -> None:
        """Configura os handlers do servidor MCP."""
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """Lista todas as ferramentas disponíveis."""
            tools = []
            
            for tool_name, tool_def in self.tools_cache.items():
                try:
                    # Converte ToolParameter para formato MCP
                    properties = {}
                    required = []
                    
                    for param in tool_def.parameters:
                        properties[param.name] = {
                            "type": param.type,
                            "description": param.description
                        }
                        if param.required:
                            required.append(param.name)
                    
                    # Cria schema de parâmetros
                    input_schema = {
                        "type": "object",
                        "properties": properties,
                        "required": required
                    }
                    
                    tools.append(Tool(
                        name=tool_name,
                        description=tool_def.description,
                        inputSchema=input_schema
                    ))
                    
                except (KeyError, AttributeError) as e:
                    logger.error("Erro ao processar ferramenta %s: %s", tool_name, e)
                    continue
            
            logger.info("Listando %d ferramentas disponíveis", len(tools))
            return tools
        
        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Optional[Dict[str, Any]] = None) -> List[TextContent | ImageContent | EmbeddedResource]:
            """Executa uma ferramenta específica."""
            if arguments is None:
                arguments = {}
            
            logger.info("Executando ferramenta: %s com argumentos: %s", name, arguments)
            
            # Verifica se a ferramenta existe
            if name not in self.functions_cache:
                error_msg = f"Ferramenta '{name}' não encontrada"
                logger.error(error_msg)
                return [TextContent(type="text", text=f"Erro: {error_msg}")]
            
            try:
                # Obtém a função da ferramenta
                tool_function = self.functions_cache[name]
                
                if tool_function is None:
                    error_msg = f"Função da ferramenta '{name}' não está disponível"
                    logger.error(error_msg)
                    return [TextContent(type="text", text=f"Erro: {error_msg}")]
                
                # Executa a ferramenta
                result = tool_function(**arguments)
                
                # Converte resultado para string se necessário
                if isinstance(result, (dict, list)):
                    result_text = json.dumps(result, ensure_ascii=False, indent=2)
                else:
                    result_text = str(result)
                
                logger.info("Ferramenta %s executada com sucesso", name)
                return [TextContent(type="text", text=result_text)]
                
            except TypeError as e:
                error_msg = f"Erro de argumentos na ferramenta '{name}': {e}"
                logger.error(error_msg)
                return [TextContent(type="text", text=f"Erro: {error_msg}")]
            
            except Exception as e:
                error_msg = f"Erro ao executar ferramenta '{name}': {e}"
                logger.error(error_msg)
                return [TextContent(type="text", text=f"Erro: {error_msg}")]
    
    def _load_tools(self) -> None:
        """Carrega e deduplica ferramentas descobertas."""
        logger.info("Iniciando descoberta de ferramentas...")
        
        try:
            # Descobre ferramentas
            discovered_tools = self.discovery.scan_directories()
            
            # Limpa caches
            self.tools_cache.clear()
            self.functions_cache.clear()
            
            # Processa ferramentas descobertas com deduplicação
            processed_names = set()
            
            for tool_name, tool_def in discovered_tools.items():
                # Deduplicação: ignora se já processamos esta ferramenta
                if tool_name in processed_names:
                    logger.warning("Ferramenta duplicada ignorada: %s", tool_name)
                    continue
                
                # Adiciona aos caches
                self.tools_cache[tool_name] = tool_def
                self.functions_cache[tool_name] = self.discovery.get_tool_function(tool_name)
                processed_names.add(tool_name)
                
                logger.debug("Ferramenta carregada: %s", tool_name)
            
            logger.info("Carregadas %d ferramentas únicas", len(self.tools_cache))
            
            # Log das ferramentas carregadas
            if self.tools_cache:
                logger.info("Ferramentas disponíveis:")
                for i, tool_name in enumerate(sorted(self.tools_cache.keys()), 1):
                    logger.info("  %d. %s", i, tool_name)
            else:
                logger.warning("Nenhuma ferramenta foi descoberta")
                
        except Exception as e:
            logger.error("Erro ao carregar ferramentas: %s", e)
    
    def refresh_tools(self) -> None:
        """Atualiza a lista de ferramentas."""
        logger.info("Atualizando lista de ferramentas...")
        self._load_tools()
    
    async def run(self) -> None:
        """Executa o servidor MCP."""
        logger.info("Iniciando servidor MCP Agent Tools Toolkit (Versão Corrigida)...")
        
        # Configura callback para refresh automático
        self.discovery.add_refresh_callback(self.refresh_tools)
        
        # Inicia monitoramento de arquivos se disponível
        try:
            self.discovery.start_watching()
        except Exception as e:
            logger.warning("Não foi possível iniciar monitoramento de arquivos: %s", e)
        
        try:
            # Executa servidor
            from mcp.server.stdio import stdio_server
            
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="agent-tools-toolkit-fixed",
                        server_version="2.1.0",
                        capabilities=self.server.get_capabilities(
                            notification_options=NotificationOptions(),
                            experimental_capabilities={}
                        )
                    )
                )
        except KeyboardInterrupt:
            logger.info("Servidor interrompido pelo usuário")
        except Exception as e:
            logger.error("Erro no servidor: %s", e)
        finally:
            # Para monitoramento
            try:
                self.discovery.stop_watching()
            except Exception as e:
                logger.warning("Erro ao parar monitoramento: %s", e)

def main():
    """Função principal."""
    try:
        server = MCPServerFixed()
        asyncio.run(server.run())
    except Exception as e:
        logger.error("Erro fatal: %s", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
import sys
import os
from pathlib import Path

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.methodology.spec_tool import generate_spec

description = """Implementar a integração das ferramentas Python do projeto `agent_tools` com o Gemini-CLI, utilizando Servidores Model Context Protocol (MCP). Isso inclui a criação de um servidor MCP em Python, a exposição das ferramentas do `agent_tools` através deste servidor, e a configuração do Gemini-CLI para descobrir e utilizar essas ferramentas. O objetivo é garantir uma integração funcional, robusta e alinhada com a arquitetura oficial do Gemini CLI."""

try:
    spec_output = generate_spec(description)
    print(spec_output.get("requirements_content", "Erro: Conteúdo da especificação não encontrado."))
except Exception as e:
    print(f"Erro ao gerar especificação: {e}")
import sys
import os
import json
from pathlib import Path

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.tools.planning_tool import create_action_plan

# Ler o conteúdo da especificação e da análise de impacto
try:
    requirements_content = Path("requirements_mcp_implementation.md").read_text(encoding='utf-8', errors='ignore')
    impact_analysis_content = Path("impact_analysis_mcp_implementation.json").read_text(encoding='utf-8', errors='ignore')
except Exception as e:
    print(f"Erro ao ler arquivos de contexto: {e}")
    sys.exit(1)

task_description = "Implementar a integração das ferramentas do projeto agent_tools com o Gemini-CLI via Servidores Model Context Protocol (MCP)."
context_content = f"Especificação de Requisitos:\n{requirements_content}\n\nAnálise de Impacto:\n{impact_analysis_content}"

try:
    action_plan = create_action_plan(task_description=task_description, context_content=context_content, project_path=os.getcwd())
    print(action_plan)
except Exception as e:
    print(f"Erro ao criar plano de ação: {e}")

import sys
import os
import json
from pathlib import Path

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.methodology.impact_analysis_tool import analyze_impact

# Ler o conteúdo da nova especificação
try:
    requirements_content = Path("requirements_mcp_implementation.md").read_text(encoding='utf-8', errors='ignore')
except Exception as e:
    print(f"Erro ao ler requirements_mcp_implementation.md: {e}")
    sys.exit(1)

# Contexto do código-fonte focado na implementação MCP
codebase_context = """O projeto agent_tools possui uma estrutura de módulos Python em src/agent_tools/tools/ e src/agent_tools/methodology/. A implementação MCP envolverá a criação de um novo arquivo src/agent_tools/mcp_server.py, a modificação de ~/.gemini/settings.json e a possível criação de um schema de ferramentas em JSON para o servidor MCP. Será necessário adaptar as ferramentas existentes para serem chamadas via um servidor HTTP."""

try:
    impact_analysis_result = analyze_impact(requirements_content, codebase_context)
    print(json.dumps(impact_analysis_result, indent=2, ensure_ascii=False))
except Exception as e:
    print(f"Erro ao analisar impacto: {e}")

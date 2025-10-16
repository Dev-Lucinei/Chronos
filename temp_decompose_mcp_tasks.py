
import sys
import os
from pathlib import Path

# Adiciona o diretório pai ao path para permitir a importação de gemini_api
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from agent_tools.methodology.task_decomposition_tool import decompose_into_tasks

# Ler o conteúdo do plano de ação
try:
    design_document = Path("action_plan_mcp_implementation.yaml").read_text(encoding='utf-8', errors='ignore')
except Exception as e:
    print(f"Erro ao ler action_plan_mcp_implementation.yaml: {e}")
    sys.exit(1)

try:
    decomposed_tasks = decompose_into_tasks(design_document)
    print(decomposed_tasks)
except Exception as e:
    print(f"Erro ao decompor tarefas: {e}")

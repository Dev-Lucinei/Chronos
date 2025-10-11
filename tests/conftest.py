import sys
import os

# Adiciona o diretório raiz do projeto (agent_tools) ao sys.path
# para que os módulos possam ser importados corretamente nos testes.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

if project_root not in sys.path:
    sys.path.insert(0, project_root)
    # Usando print para stderr para debug, pode ser convertido para logging se preferir
    print(f"DEBUG: Adicionado ao sys.path para testes: {project_root}", file=sys.stderr)
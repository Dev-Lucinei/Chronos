import sys
import os

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import AgentPresenter
from view import ConsoleView
from state import ApplicationState

if __name__ == "__main__":
    # Monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    
    # Inicia o agente
    presenter.run()

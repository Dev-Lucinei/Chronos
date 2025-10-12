# Este script é o ponto de entrada para executar o agente.
import sys
import os

# Adiciona o diretório pai ao path para permitir importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent_tools.core import AgentPresenter
from agent_tools.view import ConsoleView
from agent_tools.state import ApplicationState

if __name__ == "__main__":
    # Monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)

    # Inicia o agente
    presenter.run()

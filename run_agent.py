# Este script é o ponto de entrada para executar o agente.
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

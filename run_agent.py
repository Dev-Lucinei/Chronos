# Este script é o ponto de entrada para executar o agente.
# Ele deve ser executado como um módulo para que as importações relativas funcionem.
# Exemplo: python -m agent_tools.run_agent
from .core import AgentPresenter
from .view import ConsoleView
from .state import ApplicationState

if __name__ == "__main__":
    # Monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    
    # Inicia o agente
    presenter.run()

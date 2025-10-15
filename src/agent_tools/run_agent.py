# Este script é o ponto de entrada para executar o agente.
from .core.agent_presenter import AgentPresenter
from .core.view import ConsoleView
from .core.state import ApplicationState


def main():
    """Função principal para executar o agente."""
    # Monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    
    # Inicia o agente
    presenter.run()


if __name__ == "__main__":
    main()

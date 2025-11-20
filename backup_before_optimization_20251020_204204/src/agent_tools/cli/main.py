#!/usr/bin/env python3
"""
Ponto de entrada principal do Agent Tools Toolkit.

Este script inicializa e executa o agente principal seguindo o padrão MVP.
"""

import sys
import os
from pathlib import Path

# Adicionar src ao path para importações
src_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(src_path))

from agent_tools.core import AgentPresenter, ApplicationState, ConsoleView

def main():
    """Função principal que inicializa e executa o agente."""
    try:
        # Monta a arquitetura MVP
        app_state = ApplicationState()
        app_view = ConsoleView()
        presenter = AgentPresenter(model=app_state, view=app_view)

        # Inicia o agente
        presenter.run()
        
    except KeyboardInterrupt:
        print("\n👋 Até logo!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Ponto de entrada principal para o Agent Tools Toolkit.
Este script facilita a execução da aplicação após a reorganização.
"""

import sys
import os

# Adicionar src ao path para permitir imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

if __name__ == "__main__":
    try:
        from src.agent_tools.run_agent import main

        main()
    except ImportError as e:
        print(f"Erro ao importar módulos: {e}")
        print("Certifique-se de que a estrutura do projeto está correta.")
        sys.exit(1)

import sys
import os

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import AgentCore

if __name__ == "__main__":
    agent = AgentCore()
    agent.run()

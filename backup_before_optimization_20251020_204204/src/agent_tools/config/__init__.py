"""
Configurações do Agent Tools Toolkit.

Este módulo contém todas as configurações do sistema:
- settings: Configurações gerais
- tools.json: Configuração das ferramentas
- optimization.json: Configuração do sistema de otimização
- prompts/: Templates de prompts para IA
"""

import json
import os
from pathlib import Path

def load_config(config_name: str) -> dict:
    """Carrega um arquivo de configuração JSON."""
    config_path = Path(__file__).parent / f"{config_name}.json"
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_prompt(prompt_name: str) -> str:
    """Carrega um template de prompt."""
    prompt_path = Path(__file__).parent / "prompts" / f"{prompt_name}.txt"
    with open(prompt_path, 'r', encoding='utf-8') as f:
        return f.read()

__all__ = [
    'load_config',
    'load_prompt'
]

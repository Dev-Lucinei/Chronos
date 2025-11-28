import argparse
import json
import os
from datetime import datetime

CHECKPOINT_DIR = ".checkpoints"


def ensure_dir_exists():
    """Garante que o diretório de checkpoints exista."""
    if not os.path.exists(CHECKPOINT_DIR):
        os.makedirs(CHECKPOINT_DIR)
        print(f"Diretório de checkpoints criado: {CHECKPOINT_DIR}")


def save_checkpoint(name: str, files_modified: list, plan_status: dict, history: list):
    """Salva o estado atual em um arquivo de checkpoint."""
    ensure_dir_exists()
    timestamp = datetime.now().isoformat()
    state = {
        "name": name,
        "timestamp": timestamp,
        "files_modified": files_modified,
        "plan_status": plan_status,
        "command_history": history,
    }
    filepath = os.path.join(CHECKPOINT_DIR, f"{name}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)
    print(f"Checkpoint '{name}' salvo em {filepath}")


def load_checkpoint(name: str) -> dict:
    """Carrega um estado a partir de um arquivo de checkpoint."""
    filepath = os.path.join(CHECKPOINT_DIR, f"{name}.json")
    if not os.path.exists(filepath):
        print(f"Erro: Checkpoint '{name}' não encontrado.")
        return {}
    with open(filepath, "r", encoding="utf-8") as f:
        state = json.load(f)
    print(f"Checkpoint '{name}' carregado.")
    return state


def list_checkpoints() -> list:
    """Lista todos os checkpoints disponíveis."""
    if not os.path.exists(CHECKPOINT_DIR):
        return []
    files = [f.replace(".json", "") for f in os.listdir(CHECKPOINT_DIR) if f.endswith(".json")]
    return files

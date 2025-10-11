import os
import json
from context_tool import save_checkpoint, load_checkpoint, list_checkpoints

def test_save_load_list_checkpoint(monkeypatch, tmp_path):
    """
    Testa o ciclo completo de salvar, listar e carregar um checkpoint.
    """
    # Usa monkeypatch para alterar o diretório de checkpoints para um temporário
    checkpoint_dir = tmp_path / ".checkpoints"
    monkeypatch.setattr('context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

    checkpoint_name = "test_run"
    dummy_state = {
        "files_modified": ["src/main.py"],
        "plan_status": {"step1": "done"},
        "history": ["ls"],
    }

    # 1. Testa o salvamento
    save_checkpoint(checkpoint_name, **dummy_state)
    checkpoint_file = checkpoint_dir / f"{checkpoint_name}.json"
    assert checkpoint_file.exists()

    # 2. Testa a listagem
    checkpoints = list_checkpoints()
    assert checkpoint_name in checkpoints

    # 3. Testa o carregamento
    loaded_state = load_checkpoint(checkpoint_name)
    assert loaded_state["name"] == checkpoint_name
    assert loaded_state["files_modified"] == dummy_state["files_modified"]
    assert loaded_state["plan_status"] == dummy_state["plan_status"]
    assert loaded_state["history"] == dummy_state["history"]
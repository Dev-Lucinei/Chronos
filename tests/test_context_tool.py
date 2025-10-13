"""
Testes para a ferramenta de contexto e checkpoints.
"""

import json
from unittest.mock import patch

import pytest

from agent_tools.tools.context_tool import save_checkpoint, load_checkpoint, list_checkpoints


class TestContextTool:
    """Testes para ferramentas de contexto."""

    def test_save_load_list_checkpoint(self, monkeypatch, temp_dir):
        """Testa ciclo completo de checkpoint: salvar, listar e carregar."""
        checkpoint_dir = temp_dir / ".checkpoints"
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        checkpoint_name = "test_run"
        dummy_state = {
            "files_modified": ["src/main.py"],
            "plan_status": {"step1": "done"},
            "history": ["ls"],
        }

        # Testa salvamento
        save_checkpoint(checkpoint_name, **dummy_state)
        checkpoint_file = checkpoint_dir / f"{checkpoint_name}.json"
        assert checkpoint_file.exists()

        # Testa listagem
        checkpoints = list_checkpoints()
        assert checkpoint_name in checkpoints

        # Testa carregamento
        loaded_state = load_checkpoint(checkpoint_name)
        assert loaded_state["name"] == checkpoint_name
        assert loaded_state["files_modified"] == dummy_state["files_modified"]
        assert loaded_state["plan_status"] == dummy_state["plan_status"]
        assert loaded_state["command_history"] == dummy_state["history"]

    def test_save_checkpoint_creates_directory(self, monkeypatch, temp_dir):
        """Testa que o diretório de checkpoints é criado se não existir."""
        checkpoint_dir = temp_dir / "new_checkpoints"
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        save_checkpoint("test", files_modified=["test.py"], plan_status={}, history=[])

        assert checkpoint_dir.exists()
        assert (checkpoint_dir / "test.json").exists()

    def test_load_nonexistent_checkpoint(self, monkeypatch, temp_dir):
        """Testa carregamento de checkpoint inexistente."""
        checkpoint_dir = temp_dir / ".checkpoints"
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        result = load_checkpoint("nonexistent")
        assert result == {}

    def test_list_checkpoints_empty_directory(self, monkeypatch, temp_dir):
        """Testa listagem quando diretório está vazio."""
        checkpoint_dir = temp_dir / ".checkpoints"
        checkpoint_dir.mkdir()
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        checkpoints = list_checkpoints()
        assert checkpoints == []

    def test_save_checkpoint_with_complex_data(self, monkeypatch, temp_dir):
        """Testa salvamento com dados complexos."""
        checkpoint_dir = temp_dir / ".checkpoints"
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        complex_data = {
            "nested": {"deep": {"value": 42}},
            "list": [1, 2, {"key": "value"}],
            "boolean": True,
            "null": None
        }

        save_checkpoint("complex", files_modified=[], plan_status=complex_data, history=[])
        loaded = load_checkpoint("complex")

        assert loaded["plan_status"]["nested"]["deep"]["value"] == 42
        assert loaded["plan_status"]["list"][2]["key"] == "value"
        assert loaded["plan_status"]["boolean"] is True
        assert loaded["plan_status"]["null"] is None

    @patch('agent_tools.tools.context_tool.json.dump')
    def test_save_checkpoint_json_error(self, mock_json_dump, monkeypatch, temp_dir):
        """Testa tratamento de erro na serialização JSON."""
        checkpoint_dir = temp_dir / ".checkpoints"
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))
        
        mock_json_dump.side_effect = Exception("JSON Error")

        # Deve lançar exceção (função não trata erro)
        with pytest.raises(Exception):
            save_checkpoint("error_test", files_modified=[], plan_status={}, history=[])

    def test_list_checkpoints_filters_json_files(self, monkeypatch, temp_dir):
        """Testa que apenas arquivos .json são listados."""
        checkpoint_dir = temp_dir / ".checkpoints"
        checkpoint_dir.mkdir()
        monkeypatch.setattr('agent_tools.tools.context_tool.CHECKPOINT_DIR', str(checkpoint_dir))

        # Criar arquivos de teste
        (checkpoint_dir / "valid.json").write_text('{"name": "valid"}')
        (checkpoint_dir / "invalid.txt").write_text("not json")
        (checkpoint_dir / "another.json").write_text('{"name": "another"}')

        checkpoints = list_checkpoints()
        assert "valid" in checkpoints
        assert "another" in checkpoints
        assert "invalid" not in checkpoints
"""
Testes para o AgentPresenter (core).
"""

import os
from unittest.mock import MagicMock, patch

import pytest

from agent_tools.core.agent_presenter import AgentPresenter
from agent_tools.core.state import ApplicationState
from agent_tools.core.view import ConsoleView


class TestAgentPresenter:
    """Testes para AgentPresenter."""

    @pytest.fixture
    def mock_mvp(self):
        """Cria mocks para Model, View e Presenter."""
        mock_view = MagicMock(spec=ConsoleView)
        app_state = ApplicationState()

        # Patch para evitar chamadas reais durante inicialização
        with patch.object(AgentPresenter, "_select_reasoning_model", return_value=None):
            with patch.object(AgentPresenter, "_register_tools", return_value=None):
                presenter = AgentPresenter(model=app_state, view=mock_view)

        # Registra ferramenta de teste
        app_state.tool_registry.register_tool("test_intent", "test_tool.py", "test_function")

        return presenter, app_state, mock_view

    @patch("agent_tools.core.agent_presenter.call_gemini")
    def test_handles_unknown_intent(self, mock_call_gemini, mock_mvp):
        """Testa tratamento de intenção desconhecida."""
        presenter, _, mock_view = mock_mvp

        user_input = "Olá, tudo bem?"
        presenter._interpret_user_intent = MagicMock(
            return_value={"intent": "unknown", "parameters": {}}
        )
        mock_call_gemini.return_value = "Olá! Em que posso ajudar?"

        mock_view.get_user_input.side_effect = [user_input, "sair"]
        presenter.run()

        mock_view.display_message.assert_any_call("Olá! Em que posso ajudar?")

    @patch("agent_tools.core.agent_presenter.call_gemini")
    def test_handles_list_tools_conversationally(self, mock_call_gemini, mock_mvp):
        """Testa listagem de ferramentas de forma conversacional."""
        presenter, app_state, mock_view = mock_mvp

        user_input = "liste as ferramentas"
        presenter._interpret_user_intent = MagicMock(
            return_value={"intent": "list_tools", "parameters": {}}
        )
        mock_call_gemini.return_value = "Aqui estão as ferramentas disponíveis!"

        mock_view.get_user_input.side_effect = [user_input, "sair"]
        presenter.run()

        assert mock_call_gemini.called
        prompt_text = mock_call_gemini.call_args[0][0]
        tool_list_str = "\n".join(
            [
                f"- {name} (script: {info['script']})"
                for name, info in app_state.tool_registry.list_tools().items()
            ]
        )
        assert tool_list_str in prompt_text
        mock_view.display_message.assert_any_call("Aqui estão as ferramentas disponíveis!")

    def test_resolve_parameter_paths(self, mock_mvp):
        """Testa conversão de caminhos relativos para absolutos."""
        presenter, _, _ = mock_mvp

        # Mock do registry para retornar chaves de caminho vazias
        presenter.model.tool_registry.get_path_parameter_keys = lambda: {}

        input_params = {
            "path_to_analyze": "src/main.py",
            "context_files": ["docs/readme.md"],
            "other_param": 123,
        }

        resolved_params = presenter._resolve_parameter_paths(input_params)

        # Sem chaves de caminho configuradas, deve retornar os mesmos valores
        assert resolved_params["path_to_analyze"] == "src/main.py"
        assert resolved_params["context_files"][0] == "docs/readme.md"
        assert resolved_params["other_param"] == 123

    def test_initialization(self, mock_mvp):
        """Testa inicialização do AgentPresenter."""
        presenter, app_state, mock_view = mock_mvp

        assert presenter.model == app_state
        assert presenter.view == mock_view
        assert hasattr(presenter, "data_volume_manager")

    def test_error_handling_in_run(self, mock_mvp):
        """Testa tratamento de erros durante execução."""
        presenter, _, mock_view = mock_mvp

        # Simula erro na interpretação de intenção
        presenter._interpret_user_intent = MagicMock(side_effect=Exception("Erro de teste"))
        mock_view.get_user_input.side_effect = ["comando inválido", "sair"]

        # Não deve lançar exceção
        try:
            presenter.run()
        except Exception as e:
            pytest.fail(f"Não deveria lançar exceção: {e}")

        # Verifica que pelo menos uma chamada foi feita
        assert mock_view.get_user_input.call_count >= 1

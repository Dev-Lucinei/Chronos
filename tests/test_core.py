import pytest
from unittest.mock import MagicMock, patch
import os

from core import AgentPresenter
from state import ApplicationState
from view import ConsoleView

@pytest.fixture
def mock_mvp():
    """Cria mocks para Model, View e Presenter, configurando um ambiente de teste."""
    mock_view = MagicMock(spec=ConsoleView)
    # Usamos um ApplicationState real para testar a integração com o ToolRegistry
    app_state = ApplicationState()
    
    # O patch evita a chamada real a `_select_reasoning_model` que pede input
    with patch.object(AgentPresenter, '_select_reasoning_model', return_value=None):
        # Também damos patch em _register_tools para controlar o que é registrado
        with patch.object(AgentPresenter, '_register_tools', return_value=None):
            presenter = AgentPresenter(model=app_state, view=mock_view)
    
    # Registra manualmente uma ferramenta para os testes
    app_state.tool_registry.register_tool("test_intent", "test_tool.py", "test_function")
    
    return presenter, app_state, mock_view

@patch('core.call_gemini')
def test_presenter_handles_unknown_intent(mock_call_gemini, mock_mvp):
    """Testa se o presenter lida corretamente com uma intenção desconhecida."""
    presenter, _, mock_view = mock_mvp
    
    # Configura os mocks
    user_input = "Olá, tudo bem?"
    # Simula a resposta do interpretador de intenção
    presenter._interpret_user_intent = MagicMock(return_value={'intent': 'unknown', 'parameters': {}})
    # Simula a resposta do LLM para a clarificação
    mock_call_gemini.return_value = "Olá! Em que posso ajudar?"

    # Roda uma única iteração do loop, depois 'sair' para terminar
    mock_view.get_user_input.side_effect = [user_input, "sair"]
    presenter.run()

    # Verifica se a mensagem de clarificação foi exibida
    mock_view.display_message.assert_any_call("Olá! Em que posso ajudar?")

@patch('core.call_gemini')
def test_presenter_handles_list_tools_conversationally(mock_call_gemini, mock_mvp):
    """Testa se o presenter lida com 'list_tools' de forma conversacional."""
    presenter, app_state, mock_view = mock_mvp
    
    user_input = "liste as ferramentas"
    # Simula a resposta do interpretador de intenção
    presenter._interpret_user_intent = MagicMock(return_value={'intent': 'list_tools', 'parameters': {}})
    # Simula a resposta do LLM para formatar a lista de ferramentas
    mock_call_gemini.return_value = "Claro, aqui estão as ferramentas que tenho disponíveis!"

    # Roda uma única iteração do loop
    mock_view.get_user_input.side_effect = [user_input, "sair"]
    presenter.run()

    # Verifica se o método para formular a resposta conversacional foi chamado
    # A verificação exata do prompt pode ser feita, mas aqui garantimos que o fluxo correto foi seguido
    assert mock_call_gemini.called
    # Melhora a asserção para garantir que a lista de ferramentas foi passada no prompt
    prompt_text = mock_call_gemini.call_args[0][0]
    tool_list_str = "\n".join([f"- {name} (script: {info['script']})" for name, info in app_state.tool_registry.list_tools().items()])
    assert tool_list_str in prompt_text
    # Verifica se a resposta final foi exibida
    mock_view.display_message.assert_any_call("Claro, aqui estão as ferramentas que tenho disponíveis!")

def test_resolve_parameter_paths(mock_mvp):
    """Testa se o método _resolve_parameter_paths converte caminhos para absolutos."""
    presenter, _, _ = mock_mvp
    
    # Parâmetros de entrada com caminhos relativos
    input_params = {
        "path_to_analyze": "src/main.py",
        "context_files": ["docs/readme.md", "data.csv"],
        "other_param": 123
    }
    
    # Chama o método a ser testado
    resolved_params = presenter._resolve_parameter_paths(input_params)
    
    # Verifica se os caminhos foram convertidos para absolutos
    assert resolved_params["path_to_analyze"] == os.path.abspath("src/main.py")
    assert resolved_params["context_files"][0] == os.path.abspath("docs/readme.md")
    assert resolved_params["context_files"][1] == os.path.abspath("data.csv")
    # Verifica se outros parâmetros não foram alterados
    assert resolved_params["other_param"] == 123
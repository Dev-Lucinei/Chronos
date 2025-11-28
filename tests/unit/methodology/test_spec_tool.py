"""
Testes unitários para a spec_tool.
"""

"""
Testes unitários para a spec_tool.
"""

import pytest
from unittest.mock import patch
from agent_tools.methodology.spec_tool import generate_spec


@patch("agent_tools.methodology.spec_tool.call_gemini")
def test_generate_spec_success(mock_call_gemini):
    """
    Testa a geração de especificações bem-sucedida.
    """
    # Arrange
    mock_response = "# Requisitos: Login\n- User Story: ..."
    mock_call_gemini.return_value = mock_response
    description = "um sistema de login"

    # Act
    result = generate_spec(description)

    # Assert
    mock_call_gemini.assert_called_once()
    assert "requirements_content" in result
    assert result["requirements_content"] == mock_response


def test_generate_spec_empty_description():
    """
    Testa se a função levanta um ValueError para uma descrição vazia.
    """
    # Arrange
    description = ""

    # Act & Assert
    with pytest.raises(ValueError, match="A descrição da funcionalidade não pode ser vazia."):
        generate_spec(description)


@patch("agent_tools.methodology.spec_tool.call_gemini", side_effect=Exception("API Error"))
def test_generate_spec_api_error(mock_call_gemini):
    """
    Testa o tratamento de erro quando a chamada da API falha.
    """
    # Arrange
    description = "um sistema de login"

    # Act & Assert
    with pytest.raises(
        RuntimeError, match="Erro ao chamar a API Gemini para gerar especificações: API Error"
    ):
        generate_spec(description)

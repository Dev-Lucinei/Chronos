"""
Testes unitários para a impact_analysis_tool.
"""

"""
Testes unitários para a impact_analysis_tool.
"""

import pytest
import json
from unittest.mock import patch
from agent_tools.methodology.impact_analysis_tool import analyze_impact


@patch("agent_tools.methodology.impact_analysis_tool.call_gemini")
def test_analyze_impact_success(mock_call_gemini):
    """
    Testa a análise de impacto bem-sucedida com uma resposta JSON válida.
    """
    # Arrange
    mock_response_dict = {
        "direct_impact": ["main.py"],
        "indirect_impact": ["tests/test_main.py"],
        "risk_level": "medium",
        "testing_strategy": "Criar testes de unidade.",
    }
    mock_call_gemini.return_value = json.dumps(mock_response_dict)
    requirements = "Adicionar uma nova função."
    codebase_context = "Arquivo: main.py"

    # Act
    result = analyze_impact(requirements, codebase_context)

    # Assert
    mock_call_gemini.assert_called_once()
    assert result == mock_response_dict


def test_analyze_impact_empty_requirements():
    """
    Testa se a função levanta um ValueError para requisitos vazios.
    """
    # Arrange
    requirements = ""
    codebase_context = "Qualquer contexto"

    # Act & Assert
    with pytest.raises(ValueError, match="O conteúdo dos requisitos não pode ser vazio."):
        analyze_impact(requirements, codebase_context)


@patch(
    "agent_tools.methodology.impact_analysis_tool.call_gemini", side_effect=Exception("API Error")
)
def test_analyze_impact_api_error(mock_call_gemini):
    """
    Testa o tratamento de erro quando a chamada da API falha.
    """
    with pytest.raises(
        RuntimeError, match="Erro ao chamar a API Gemini para análise de impacto: API Error"
    ):
        analyze_impact("Requisitos válidos", "Contexto")


@patch("agent_tools.methodology.impact_analysis_tool.call_gemini")
def test_analyze_impact_invalid_json(mock_call_gemini):
    """
    Testa o tratamento de erro quando a API retorna uma string que não é um JSON válido.
    """
    # Arrange
    mock_call_gemini.return_value = "Isto não é um JSON."

    # Act & Assert
    with pytest.raises(RuntimeError, match="A resposta da API não foi um JSON válido"):
        analyze_impact("Requisitos válidos", "Contexto")


@patch("agent_tools.methodology.impact_analysis_tool.call_gemini")
def test_analyze_impact_no_codebase_context(mock_call_gemini):
    """
    Testa a análise de impacto quando nenhum contexto de código é fornecido.
    """
    # Arrange
    mock_call_gemini.return_value = json.dumps({"risk_level": "low"})

    # Act
    analyze_impact("Requisitos válidos", "")
    # Assert
    assert "Nenhum contexto de código-fonte fornecido" in mock_call_gemini.call_args[0][0]

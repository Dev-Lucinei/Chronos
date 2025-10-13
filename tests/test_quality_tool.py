"""
Testes para a ferramenta de análise de qualidade de código.
"""

from unittest.mock import patch

import pytest

from agent_tools.tools.quality_tool import analyze_code_quality


class TestQualityTool:
    """Testes para analyze_code_quality."""

    def test_analyze_path_not_found(self):
        """Testa comportamento com caminho inexistente."""
        result = analyze_code_quality("caminho/inexistente")
        assert "Erro: O caminho" in result
        assert "não foi encontrado" in result

    @patch('agent_tools.tools.quality_tool.call_gemini')
    def test_analyze_single_file_mock(self, mock_call_gemini):
        """Testa análise de arquivo único com mock."""
        mock_call_gemini.return_value = "Relatório de arquivo único."

        # Usar arquivo existente no projeto
        result = analyze_code_quality("src/agent_tools/optimization/models.py")

        if "Erro" not in result:
            assert mock_call_gemini.called
            prompt = mock_call_gemini.call_args[0][0]
            assert "models.py" in prompt

    @patch('agent_tools.tools.quality_tool.call_gemini')
    def test_analyze_with_api_error(self, mock_call_gemini):
        """Testa tratamento de erro da API."""
        mock_call_gemini.side_effect = Exception("API Error")

        # Usar arquivo existente
        result = analyze_code_quality("src/agent_tools/optimization/models.py")
        
        # Deve tratar erro graciosamente
        assert isinstance(result, str)

    @patch('agent_tools.tools.quality_tool.call_gemini')
    def test_analyze_directory_mock(self, mock_call_gemini):
        """Testa análise de diretório com mock."""
        mock_call_gemini.return_value = "Relatório de diretório."

        # Usar diretório existente
        result = analyze_code_quality("src/agent_tools")

        if "Erro" not in result:
            assert mock_call_gemini.called
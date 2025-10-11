import pytest
from unittest.mock import patch, call
from quality_tool import analyze_code_quality, TOKEN_LIMIT_THRESHOLD

@patch('quality_tool.call_gemini')
def test_analyze_quality_single_file(mock_call_gemini, tmp_path):
    """Testa a análise de um único arquivo."""
    mock_call_gemini.return_value = "Relatório de arquivo único."

    file_path = tmp_path / "test.py"
    file_content = "def hello(): pass"
    file_path.write_text(file_content)

    result = analyze_code_quality(str(file_path))

    assert result == "Relatório de arquivo único."
    mock_call_gemini.assert_called_once()
    prompt = mock_call_gemini.call_args[0][0]
    assert file_content in prompt
    assert "test.py" in prompt

@patch('quality_tool.call_gemini')
def test_analyze_quality_small_directory(mock_call_gemini, tmp_path):
    """Testa a análise de um diretório pequeno (análise única)."""
    mock_call_gemini.return_value = "Relatório de diretório pequeno."

    dir_path = tmp_path / "project"
    dir_path.mkdir()
    (dir_path / "main.py").write_text("import os")
    (dir_path / "utils.py").write_text("def helper(): pass")

    result = analyze_code_quality(str(dir_path))

    assert "Relatório de diretório pequeno." in result
    mock_call_gemini.assert_called_once()
    prompt = mock_call_gemini.call_args[0][0]
    assert "import os" in prompt
    assert "def helper(): pass" in prompt

@patch('quality_tool.call_gemini')
def test_analyze_quality_large_directory_batching(mock_call_gemini, tmp_path):
    """Testa a análise de um diretório grande para acionar a lógica de lotes."""
    # Simula duas chamadas: uma para o arquivo e uma para a síntese
    mock_call_gemini.side_effect = ["Relatório do arquivo 1.", "Relatório de síntese final."]

    dir_path = tmp_path / "large_project"
    dir_path.mkdir()
    # Cria um arquivo grande o suficiente para exceder o limite
    large_content = "a" * (TOKEN_LIMIT_THRESHOLD + 1)
    (dir_path / "large_file.py").write_text(large_content)

    result = analyze_code_quality(str(dir_path))

    assert "Relatório de Síntese do Projeto" in result
    assert "Relatório de síntese final." in result
    # Verifica se a API foi chamada duas vezes (uma para o arquivo, uma para a síntese)
    assert mock_call_gemini.call_count == 2

def test_analyze_quality_path_not_found():
    """Testa o comportamento quando o caminho não existe."""
    result = analyze_code_quality("caminho/inexistente")
    assert "Erro: O caminho" in result
    assert "não foi encontrado" in result
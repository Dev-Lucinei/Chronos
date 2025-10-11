import pytest
from unittest.mock import patch
from planning_tool import create_action_plan

@patch('planning_tool.call_gemini')
def test_create_action_plan_success(mock_call_gemini, tmp_path):
    """
    Testa se a função create_action_plan chama a API com o conteúdo do arquivo e a descrição da tarefa.
    """
    # Define o retorno simulado da API
    mock_call_gemini.return_value = "## Plano de Ação Gerado ##"

    # Cria um arquivo de contexto temporário
    context_file = tmp_path / "readme.md"
    file_content = "Conteúdo do README."
    context_file.write_text(file_content, encoding="utf-8")
    
    task_desc = "Descrição da tarefa de teste."

    # Executa a função
    result = create_action_plan(task_description=task_desc, context_files=[str(context_file)])

    # Verifica se a API foi chamada
    mock_call_gemini.assert_called_once()
    
    # Verifica se o conteúdo do arquivo e a descrição estão no prompt enviado à API
    prompt_text = mock_call_gemini.call_args[0][0]
    assert file_content in prompt_text
    assert task_desc in prompt_text
    
    # Verifica se o conteúdo do arquivo está no prompt enviado à API
    # Verifica se o resultado é o esperado
    assert result == "## Plano de Ação Gerado ##"

def test_create_action_plan_file_not_found():
    """
    Testa se a função retorna uma mensagem de erro quando o arquivo não é encontrado.
    """
    result = create_action_plan(context_files=["caminho/para/arquivo/inexistente.md"])
    assert "Erro: O arquivo de contexto" in result
    assert "não foi encontrado" in result

def test_create_action_plan_no_input():
    """Testa se a função retorna erro quando nenhum input é fornecido."""
    result = create_action_plan()
    assert "Erro: É necessário fornecer uma descrição da tarefa ou arquivos de contexto" in result
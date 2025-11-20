"""
Testes para a ferramenta de planejamento.
"""

from unittest.mock import patch

import pytest

from agent_tools.tools.planning_tool import create_action_plan


class TestPlanningTool:
    """Testes para create_action_plan."""

    @patch('agent_tools.tools.planning_tool.Path.write_text')
    @patch('agent_tools.tools.planning_tool.call_gemini')
    def test_create_action_plan_success(self, mock_call_gemini, mock_write_text):
        """Testa criação bem-sucedida de plano de ação."""
        mock_api_response = "project_plan: Plano detalhado..."
        mock_call_gemini.return_value = mock_api_response

        file_content = "Conteúdo do README."
        task_desc = "Descrição da tarefa de teste."

        result = create_action_plan(
            task_description=task_desc,
            context_content=file_content
        )

        # Verifica chamada da API
        mock_call_gemini.assert_called_once()

        # Verifica conteúdo do prompt
        prompt_text = mock_call_gemini.call_args[0][0]
        assert file_content in prompt_text
        assert task_desc in prompt_text

        # Verifica salvamento do arquivo
        mock_write_text.assert_called_once_with(
            mock_api_response,
            encoding="utf-8"
        )

        # Verifica resultado
        assert "Plano de ação gerado com sucesso" in result
        assert mock_api_response in result

    def test_create_action_plan_no_input(self):
        """Testa erro quando nenhum input é fornecido."""
        result = create_action_plan()
        assert "Erro: É necessário fornecer descrição da tarefa, contexto ou caminho do projeto" in result

    @patch('agent_tools.tools.planning_tool.call_gemini')
    def test_create_action_plan_only_task_description(self, mock_call_gemini):
        """Testa criação de plano apenas com descrição da tarefa."""
        mock_call_gemini.return_value = "Plano baseado apenas na descrição."
        
        result = create_action_plan(task_description="Criar uma API REST")
        
        mock_call_gemini.assert_called_once()
        prompt = mock_call_gemini.call_args[0][0]
        assert "Criar uma API REST" in prompt

    @patch('agent_tools.tools.planning_tool.call_gemini')
    def test_create_action_plan_only_context(self, mock_call_gemini):
        """Testa criação de plano apenas com contexto."""
        mock_call_gemini.return_value = "Plano baseado no contexto."
        
        result = create_action_plan(context_content="Código existente...")
        
        mock_call_gemini.assert_called_once()
        prompt = mock_call_gemini.call_args[0][0]
        assert "Código existente..." in prompt

    @patch('agent_tools.tools.planning_tool.Path.write_text')
    @patch('agent_tools.tools.planning_tool.call_gemini')
    def test_create_action_plan_api_error(self, mock_call_gemini, mock_write_text):
        """Testa tratamento de erro da API."""
        mock_call_gemini.side_effect = Exception("API Error")
        
        result = create_action_plan(task_description="Teste")
        
        # Deve retornar mensagem de erro
        assert "Erro" in result
        # Não deve tentar salvar arquivo
        mock_write_text.assert_not_called()

    @patch('agent_tools.tools.planning_tool.Path.write_text')
    @patch('agent_tools.tools.planning_tool.call_gemini')
    def test_create_action_plan_file_write_error(self, mock_call_gemini, mock_write_text):
        """Testa tratamento de erro na escrita do arquivo."""
        mock_call_gemini.return_value = "Plano válido"
        mock_write_text.side_effect = Exception("Write Error")
        
        result = create_action_plan(task_description="Teste")
        
        # Deve ainda retornar o plano mesmo com erro de escrita
        assert "Plano válido" in result
"""
Testes unitários para ConsoleView.

Valida: Requisitos 1.5
"""
import sys
import pytest
from unittest.mock import patch, MagicMock, call
from io import StringIO

from src.agent_tools.core.view import ConsoleView


class TestConsoleView:
    """Testes para o componente ConsoleView."""

    @pytest.fixture
    def view(self):
        """Fixture que cria uma instância de ConsoleView."""
        return ConsoleView()

    def test_safe_print_stdout(self, view):
        """
        Testa impressão segura em stdout.
        
        Verifica que _safe_print imprime corretamente em stdout
        com encoding apropriado.
        """
        with patch('sys.stdout', new_callable=StringIO) as mock_stdout:
            view._safe_print("Test message")
            output = mock_stdout.getvalue()
            assert "Test message" in output

    def test_safe_print_stderr(self, view):
        """
        Testa impressão segura em stderr.
        
        Verifica que _safe_print imprime corretamente em stderr
        quando especificado.
        """
        with patch('sys.stderr', new_callable=StringIO) as mock_stderr:
            view._safe_print("Error message", file=sys.stderr)
            output = mock_stderr.getvalue()
            assert "Error message" in output

    def test_safe_print_with_encoding_issues(self, view):
        """
        Testa fallback de _safe_print quando há problemas de encoding.
        
        Verifica que o método lida graciosamente com erros de encoding.
        """
        # Simula um arquivo com encoding problemático
        mock_file = MagicMock()
        mock_file.encoding = 'ascii'
        
        with patch('builtins.print') as mock_print:
            # Mensagem com caracteres especiais
            view._safe_print("Mensagem com acentuação: café", file=mock_file)
            # Verifica que print foi chamado
            assert mock_print.called

    def test_safe_print_handles_exception(self, view):
        """
        Testa que _safe_print lida com exceções críticas.
        
        Verifica que o fallback para stderr funciona quando
        ocorre uma exceção inesperada.
        """
        # Simula um arquivo que causa erro ao tentar print
        mock_file = MagicMock()
        mock_file.encoding = 'utf-8'
        
        # Configura o mock para lançar exceção quando print é chamado
        with patch('builtins.print') as mock_print:
            # Primeira chamada lança exceção, segunda (fallback) funciona
            mock_print.side_effect = [Exception("Print error"), None]
            
            with patch('sys.stderr', new_callable=StringIO):
                # Não deve lançar exceção - deve usar fallback
                view._safe_print("Test message", file=mock_file)
                # Verifica que print foi chamado duas vezes (tentativa + fallback)
                assert mock_print.call_count == 2

    def test_display_message_uses_safe_print(self, view):
        """
        Verifica que display_message usa _safe_print.
        
        Valida que o método display_message delega a impressão
        para o helper centralizado _safe_print.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_message("Test message")
            mock_safe_print.assert_called_once()
            # Verifica que a mensagem contém o prefixo correto
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente:" in call_args
            assert "Test message" in call_args

    def test_display_message_without_agent_prefix(self, view):
        """
        Verifica que display_message pode omitir o prefixo do agente.
        
        Testa o parâmetro is_agent=False.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_message("Test message", is_agent=False)
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente:" not in call_args
            assert "Test message" in call_args

    def test_display_error_uses_safe_print(self, view):
        """
        Verifica que display_error usa _safe_print.
        
        Valida que o método display_error delega a impressão
        para o helper centralizado _safe_print com stderr.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_error("Error message")
            mock_safe_print.assert_called_once()
            # Verifica que foi chamado com stderr como segundo argumento
            call_args = mock_safe_print.call_args
            assert call_args[0][0].startswith("ERRO:")
            assert "Error message" in call_args[0][0]
            # Verifica que stderr foi passado como segundo argumento posicional
            assert len(call_args[0]) == 2
            assert call_args[0][1] == sys.stderr

    def test_display_progress_uses_safe_print(self, view):
        """
        Verifica que display_progress usa _safe_print.
        
        Valida que o método display_progress delega a impressão
        para o helper centralizado _safe_print.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_progress("Processing", step=1, total=5)
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "[1/5]" in call_args
            assert "Processing" in call_args

    def test_display_progress_without_steps(self, view):
        """
        Verifica display_progress sem informação de passos.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_progress("Processing")
            call_args = mock_safe_print.call_args[0][0]
            assert "Processing" in call_args
            assert "[" not in call_args  # Não deve ter [x/y]

    def test_display_optimization_info_uses_safe_print(self, view):
        """
        Verifica que display_optimization_info usa _safe_print.
        
        Valida que o método display_optimization_info delega a impressão
        para o helper centralizado _safe_print.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.display_optimization_info("BATCH", "Processing 100 files")
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "BATCH" in call_args
            assert "Processing 100 files" in call_args

    def test_display_performance_metrics_uses_safe_print(self, view):
        """
        Verifica que display_performance_metrics usa _safe_print.
        
        Valida que o método display_performance_metrics delega a impressão
        para o helper centralizado _safe_print através de display_message.
        """
        metrics = {
            "duration": 1.5,
            "files_processed": 10,
            "cache_hits": 5
        }
        
        with patch.object(view, 'display_message') as mock_display:
            view.display_performance_metrics(metrics)
            # Verifica que display_message foi chamado múltiplas vezes
            assert mock_display.call_count > 0
            # Verifica que as métricas foram formatadas
            calls_str = str(mock_display.call_args_list)
            assert "duration" in calls_str
            assert "1.50" in calls_str  # Float formatado

    def test_show_startup_message_uses_safe_print(self, view):
        """
        Verifica que show_startup_message usa _safe_print.
        
        Valida que o método show_startup_message delega a impressão
        para o helper centralizado _safe_print.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.show_startup_message()
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente de Codificação Iniciado" in call_args

    def test_show_shutdown_message_uses_safe_print(self, view):
        """
        Verifica que show_shutdown_message usa _safe_print.
        
        Valida que o método show_shutdown_message delega a impressão
        para o helper centralizado _safe_print.
        """
        with patch.object(view, '_safe_print') as mock_safe_print:
            view.show_shutdown_message()
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "Sessão do Agente encerrada" in call_args

    def test_get_user_input(self, view):
        """
        Testa captura de entrada do usuário.
        
        Verifica que get_user_input captura corretamente a entrada.
        """
        with patch('builtins.input', return_value="test input"):
            result = view.get_user_input()
            assert result == "test input"

    def test_display_tool_list(self, view):
        """
        Testa exibição de lista de ferramentas.
        
        Verifica que display_tool_list formata e exibe corretamente
        a lista de ferramentas disponíveis.
        """
        tools = {
            "quality": "quality_tool.py",
            "docs": "docs_tool.py"
        }
        
        with patch.object(view, 'display_message') as mock_display:
            view.display_tool_list(tools)
            # Verifica que display_message foi chamado
            assert mock_display.call_count > 0
            calls_str = str(mock_display.call_args_list)
            assert "quality" in calls_str
            assert "docs" in calls_str

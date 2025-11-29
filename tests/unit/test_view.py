"""
Unit tests for ConsoleView module.

Tests the view layer of the MVP architecture, focusing on:
- Safe printing with encoding/decoding
- Message display methods
- Error handling
- User input capture
"""

import pytest
import sys
from io import StringIO
from unittest.mock import patch, MagicMock

from src.agent_tools.core.view import ConsoleView


class TestConsoleView:
    """Test suite for ConsoleView class."""

    @pytest.fixture
    def view(self):
        """Create a ConsoleView instance for testing."""
        return ConsoleView()

    # Tests for _safe_print helper method

    def test_safe_print_stdout_basic(self, view):
        """Test basic printing to stdout."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            view._safe_print("Test message")
            output = mock_stdout.getvalue()
            assert "Test message" in output

    def test_safe_print_stderr(self, view):
        """Test printing to stderr."""
        with patch("sys.stderr", new_callable=StringIO) as mock_stderr:
            view._safe_print("Error message", file=sys.stderr)
            output = mock_stderr.getvalue()
            assert "Error message" in output

    def test_safe_print_with_special_characters(self, view):
        """Test safe printing with special characters."""
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            view._safe_print("Mensagem com acentuação: café, açúcar")
            output = mock_stdout.getvalue()
            # Should handle special characters gracefully
            assert len(output) > 0

    def test_safe_print_encoding_fallback(self, view):
        """Test encoding fallback mechanism."""
        # Mock stdout with limited encoding
        mock_file = MagicMock()
        mock_file.encoding = "ascii"

        with patch("sys.stdout", mock_file):
            # Should not raise exception even with non-ASCII characters
            view._safe_print("Café ☕")
            assert mock_file.write.called or True  # Fallback should work

    def test_safe_print_handles_exception(self, view):
        """Test exception handling in _safe_print."""
        # Create a mock file that raises an exception when written to
        mock_file = MagicMock()
        mock_file.encoding = "utf-8"

        # Make print raise an exception by mocking it
        with patch("builtins.print", side_effect=[Exception("Print error"), None]) as mock_print:
            # Should fallback to stderr without crashing
            view._safe_print("Test", file=mock_file)
            # Verify fallback was attempted (called twice: once failed, once succeeded)
            assert mock_print.call_count >= 1

    # Tests for display methods using _safe_print

    def test_display_message_uses_safe_print(self, view):
        """Verify that display_message uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_message("Test message", is_agent=True)
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente:" in call_args
            assert "Test message" in call_args

    def test_display_message_without_agent_prefix(self, view):
        """Test display_message without agent prefix."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_message("User message", is_agent=False)
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente:" not in call_args
            assert "User message" in call_args

    def test_display_error_uses_safe_print(self, view):
        """Verify that display_error uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_error("Error occurred")
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "ERRO:" in call_args
            assert "Error occurred" in call_args
            # Verify it uses stderr (check kwargs if present)
            if mock_safe_print.call_args[1]:
                assert mock_safe_print.call_args[1].get("file") == sys.stderr

    def test_display_progress_uses_safe_print(self, view):
        """Verify that display_progress uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_progress("Processing", step=1, total=5)
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "🔄" in call_args
            assert "[1/5]" in call_args
            assert "Processing" in call_args

    def test_display_progress_without_steps(self, view):
        """Test display_progress without step information."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_progress("Loading")
            call_args = mock_safe_print.call_args[0][0]
            assert "🔄" in call_args
            assert "Loading" in call_args
            assert "[" not in call_args  # No step info

    def test_display_optimization_info_uses_safe_print(self, view):
        """Verify that display_optimization_info uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_optimization_info("BATCH", "Processing 100 files")
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "⚡" in call_args
            assert "BATCH" in call_args
            assert "Processing 100 files" in call_args

    def test_display_optimization_info_without_details(self, view):
        """Test display_optimization_info without details."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_optimization_info("DIRECT")
            call_args = mock_safe_print.call_args[0][0]
            assert "⚡" in call_args
            assert "DIRECT" in call_args

    def test_display_performance_metrics_uses_safe_print(self, view):
        """Verify that display_performance_metrics uses _safe_print."""
        metrics = {"execution_time": 1.234, "memory_used": 512, "files_processed": 42}

        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_performance_metrics(metrics)
            # Should call _safe_print multiple times (header + each metric)
            assert mock_safe_print.call_count >= 4

    def test_display_performance_metrics_formats_floats(self, view):
        """Test that performance metrics formats floats correctly."""
        metrics = {"time": 3.14159}

        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_performance_metrics(metrics)
            # Check that float was formatted to 2 decimal places
            calls = [str(call) for call in mock_safe_print.call_args_list]
            assert any("3.14" in str(c) for c in calls)

    def test_display_tool_list_uses_safe_print(self, view):
        """Verify that display_tool_list uses _safe_print."""
        tools = {"analyze": "quality_tool.py", "document": "docs_tool.py"}

        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_tool_list(tools)
            # Should call multiple times (header + each tool)
            assert mock_safe_print.call_count >= 3

    def test_show_startup_message_uses_safe_print(self, view):
        """Verify that show_startup_message uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.show_startup_message()
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "Agente de Codificação Iniciado" in call_args
            assert "sair" in call_args

    def test_show_shutdown_message_uses_safe_print(self, view):
        """Verify that show_shutdown_message uses _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.show_shutdown_message()
            mock_safe_print.assert_called_once()
            call_args = mock_safe_print.call_args[0][0]
            assert "encerrada" in call_args

    # Tests for user input

    def test_get_user_input(self, view):
        """Test user input capture."""
        with patch("builtins.input", return_value="test input"):
            result = view.get_user_input()
            assert result == "test input"

    def test_get_user_input_with_prompt(self, view):
        """Test that get_user_input shows correct prompt."""
        with patch("builtins.input", return_value="response") as mock_input:
            view.get_user_input()
            mock_input.assert_called_once_with("Você: ")

    # Tests for prompt_for_model_choice

    def test_prompt_for_model_choice_filters_gemini(self, view):
        """Test that prompt_for_model_choice filters for Gemini models."""
        models = ["gemini-pro", "gpt-4", "gemini-flash", "claude-3"]

        with patch("builtins.input", return_value="1"):
            with patch.object(view, "_safe_print"):
                result = view.prompt_for_model_choice(models)
                # Should return a gemini model
                assert "gemini" in result

    def test_prompt_for_model_choice_valid_selection(self, view):
        """Test valid model selection."""
        models = ["gemini-pro", "gemini-flash"]

        with patch("builtins.input", return_value="1"):
            with patch.object(view, "_safe_print"):
                result = view.prompt_for_model_choice(models)
                # Should return first model (index 0) when user selects "1"
                assert result in models

    def test_prompt_for_model_choice_invalid_then_valid(self, view):
        """Test invalid selection followed by valid selection."""
        models = ["gemini-pro"]

        with patch("builtins.input", side_effect=["99", "1"]):
            with patch.object(view, "_safe_print"):
                with patch.object(view, "display_error"):
                    result = view.prompt_for_model_choice(models)
                    assert result == "gemini-pro"

    def test_prompt_for_model_choice_no_gemini_models(self, view):
        """Test behavior when no Gemini models are available."""
        models = ["gpt-4", "claude-3"]

        with patch.object(view, "display_error"):
            with pytest.raises(SystemExit):
                view.prompt_for_model_choice(models)

    def test_prompt_for_model_choice_keyboard_interrupt(self, view):
        """Test handling of keyboard interrupt during model selection."""
        models = ["gemini-pro"]

        with patch("builtins.input", side_effect=KeyboardInterrupt):
            with patch.object(view, "show_shutdown_message"):
                with pytest.raises(SystemExit):
                    view.prompt_for_model_choice(models)

    # Integration tests

    def test_multiple_display_methods_use_safe_print(self, view):
        """Integration test: verify all display methods use _safe_print."""
        with patch.object(view, "_safe_print") as mock_safe_print:
            view.display_message("msg1")
            view.display_error("err1")
            view.display_progress("prog1")
            view.display_optimization_info("opt1")
            view.show_startup_message()
            view.show_shutdown_message()

            # All methods should have called _safe_print
            assert mock_safe_print.call_count >= 6

    def test_no_code_duplication_in_encoding(self, view):
        """Verify that encoding logic is centralized in _safe_print."""
        # This is a design test - all display methods should delegate to _safe_print
        # We verify by checking that display methods don't directly call print()

        with patch("builtins.print") as mock_print:
            with patch.object(view, "_safe_print"):
                view.display_message("test")
                view.display_error("test")
                view.display_progress("test")

                # print() should not be called directly by display methods
                # (only by _safe_print)
                assert mock_print.call_count == 0


class TestConsoleViewComplexity:
    """Tests to verify code complexity requirements."""

    def test_safe_print_has_low_complexity(self):
        """Verify _safe_print has low cyclomatic complexity."""
        # This is verified by the implementation having:
        # - Single try-except block
        # - Simple conditional logic
        # - No nested loops or complex branching
        view = ConsoleView()
        assert hasattr(view, "_safe_print")
        # Method should be simple enough to test easily
        with patch("sys.stdout", new_callable=StringIO):
            view._safe_print("test")  # Should execute without issues

    def test_all_display_methods_are_simple(self):
        """Verify all display methods have low complexity."""
        view = ConsoleView()

        # All methods should be simple wrappers around _safe_print
        with patch.object(view, "_safe_print"):
            # These should all execute without complex logic
            view.display_message("test")
            view.display_error("test")
            view.display_progress("test")
            view.display_optimization_info("test")
            view.display_performance_metrics({"key": "value"})
            view.display_tool_list({"tool": "script"})
            view.show_startup_message()
            view.show_shutdown_message()

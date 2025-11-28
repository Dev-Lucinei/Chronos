# test_auto_correction_v2.py
import pytest
import subprocess
import sys
import os

# Adiciona o diretório 'src' ao path para permitir a importação do módulo 'auto_correction'
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))
from agent_tools.methodology import auto_correct


def test_auto_correction_with_forbidden_library():
    """Testa se a função auto_correct corrige o uso de bibliotecas proibidas."""
    code_with_error = """
    import os
    def hello():
        print("hello")
    """
    corrected_code = auto_correct(
        error_info="ImportError: No module named 'os'", original_code=code_with_error
    ).corrected_code

    assert "import os" not in corrected_code
    assert "def hello():" in corrected_code


def test_auto_correction_removes_print_statements():
    """Testa se a função auto_correct remove instruções print."""
    code_with_print = """
    def my_function():
        print("Debug message")
        return 10
    """
    corrected_code = auto_correct(
        error_info="Simulated error for print removal", original_code=code_with_print
    ).corrected_code

    assert "print(" not in corrected_code
    assert "return 10" in corrected_code


def test_auto_correction_empty_code():
    """Testa a função auto_correct com código vazio."""
    empty_code = ""
    corrected_code = auto_correct(
        error_info="No error for empty code", original_code=empty_code
    ).corrected_code

    assert corrected_code == ""


def test_auto_correction_no_errors():
    """Testa a função auto_correct com código sem erros."""
    good_code = """
def add(a, b):
  return a + b
"""
    corrected_code = auto_correct(
        error_info="No error for good code", original_code=good_code
    ).corrected_code
    assert corrected_code == good_code


if __name__ == "__main__":
    pytest.main([__file__])

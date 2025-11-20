"""
Testes para ErrorDetector - Detecção de Erros de Runtime
"""

import pytest
import tempfile
from pathlib import Path
from src.agent_tools.script_testing import (
    ErrorDetector,
    RuntimeErrorResult,
    ErrorType
)


@pytest.fixture
def error_detector():
    """Fixture que cria uma instância do ErrorDetector."""
    return ErrorDetector(timeout=5)


@pytest.fixture
def temp_script_dir():
    """Fixture que cria um diretório temporário para scripts de teste."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


def test_error_detector_initialization():
    """Testa inicialização do ErrorDetector."""
    detector = ErrorDetector()
    assert detector.timeout == ErrorDetector.DEFAULT_TIMEOUT

    detector_custom = ErrorDetector(timeout=10)
    assert detector_custom.timeout == 10


def test_successful_script_execution(error_detector, temp_script_dir):
    """Testa execução bem-sucedida de script simples."""
    # Criar script que executa com sucesso
    script_path = temp_script_dir / "success.py"
    script_path.write_text("print('Hello, World!')")

    result = error_detector.detect_runtime_errors(script_path)

    assert isinstance(result, RuntimeErrorResult)
    assert result.success is True
    assert result.exit_code == 0
    assert result.timed_out is False
    assert len(result.errors) == 0
    assert "Hello, World!" in result.stdout


def test_script_with_runtime_error(error_detector, temp_script_dir):
    """Testa detecção de erro de runtime."""
    # Criar script com erro de runtime
    script_path = temp_script_dir / "runtime_error.py"
    script_path.write_text("x = 1 / 0  # ZeroDivisionError")

    result = error_detector.detect_runtime_errors(script_path)

    assert result.success is False
    assert result.exit_code != 0
    assert len(result.errors) > 0
    assert result.errors[0].error_type == ErrorType.RUNTIME_ERROR
    assert "ZeroDivisionError" in result.errors[0].exception_type


def test_script_with_import_error(error_detector, temp_script_dir):
    """Testa detecção de erro de import."""
    # Criar script com import inexistente
    script_path = temp_script_dir / "import_error.py"
    script_path.write_text("import nonexistent_module")

    result = error_detector.detect_runtime_errors(script_path)

    assert result.success is False
    assert len(result.errors) > 0
    assert result.errors[0].error_type == ErrorType.IMPORT_ERROR


def test_script_with_syntax_error(error_detector, temp_script_dir):
    """Testa detecção de erro de sintaxe durante execução."""
    # Criar script com erro de sintaxe
    script_path = temp_script_dir / "syntax_error.py"
    script_path.write_text("def func(\n  pass")  # Sintaxe inválida

    result = error_detector.detect_runtime_errors(script_path)

    assert result.success is False
    assert len(result.errors) > 0
    assert result.errors[0].error_type == ErrorType.SYNTAX_ERROR


def test_script_timeout(error_detector, temp_script_dir):
    """Testa timeout de execução."""
    # Criar script que demora muito (loop infinito)
    script_path = temp_script_dir / "timeout.py"
    script_path.write_text("import time\nwhile True:\n    time.sleep(1)")

    # Usar timeout curto
    detector = ErrorDetector(timeout=2)
    result = detector.detect_runtime_errors(script_path)

    assert result.success is False
    assert result.timed_out is True
    assert len(result.errors) > 0
    assert result.errors[0].error_type == ErrorType.TIMEOUT


def test_file_not_found(error_detector):
    """Testa comportamento quando arquivo não existe."""
    with pytest.raises(FileNotFoundError):
        error_detector.detect_runtime_errors("nonexistent_file.py")


def test_detect_multiple_scripts(error_detector, temp_script_dir):
    """Testa detecção em múltiplos scripts."""
    # Criar scripts de teste
    success_script = temp_script_dir / "success.py"
    success_script.write_text("print('OK')")

    error_script = temp_script_dir / "error.py"
    error_script.write_text("raise ValueError('Test error')")

    scripts = [success_script, error_script]
    results = error_detector.detect_multiple(scripts)

    assert len(results) == 2
    assert results[0].success is True
    assert results[1].success is False


def test_get_failed_scripts(error_detector, temp_script_dir):
    """Testa filtragem de scripts que falharam."""
    # Criar scripts
    success_script = temp_script_dir / "success.py"
    success_script.write_text("print('OK')")

    error_script = temp_script_dir / "error.py"
    error_script.write_text("raise ValueError('Test error')")

    results = error_detector.detect_multiple([success_script, error_script])
    failed = error_detector.get_failed_scripts(results)

    assert len(failed) == 1
    assert failed[0] == error_script


def test_get_successful_scripts(error_detector, temp_script_dir):
    """Testa filtragem de scripts bem-sucedidos."""
    # Criar scripts
    success_script = temp_script_dir / "success.py"
    success_script.write_text("print('OK')")

    error_script = temp_script_dir / "error.py"
    error_script.write_text("raise ValueError('Test error')")

    results = error_detector.detect_multiple([success_script, error_script])
    successful = error_detector.get_successful_scripts(results)

    assert len(successful) == 1
    assert successful[0] == success_script


def test_get_errors_by_type(error_detector, temp_script_dir):
    """Testa agrupamento de erros por tipo."""
    # Criar scripts com diferentes tipos de erro
    import_error_script = temp_script_dir / "import_error.py"
    import_error_script.write_text("import nonexistent_module")

    runtime_error_script = temp_script_dir / "runtime_error.py"
    runtime_error_script.write_text("x = 1 / 0")

    scripts = [import_error_script, runtime_error_script]
    results = error_detector.detect_multiple(scripts)
    errors_by_type = error_detector.get_errors_by_type(results)

    assert ErrorType.IMPORT_ERROR in errors_by_type
    assert ErrorType.RUNTIME_ERROR in errors_by_type
    assert len(errors_by_type[ErrorType.IMPORT_ERROR]) == 1
    assert len(errors_by_type[ErrorType.RUNTIME_ERROR]) == 1


def test_custom_timeout(temp_script_dir):
    """Testa uso de timeout customizado."""
    script_path = temp_script_dir / "sleep.py"
    script_path.write_text("import time\ntime.sleep(3)")

    # Timeout curto - deve falhar
    detector_short = ErrorDetector(timeout=1)
    result_short = detector_short.detect_runtime_errors(script_path)
    assert result_short.timed_out is True

    # Timeout longo - deve passar
    detector_long = ErrorDetector(timeout=5)
    result_long = detector_long.detect_runtime_errors(script_path)
    assert result_long.success is True
    assert result_long.timed_out is False


def test_stdout_stderr_capture(error_detector, temp_script_dir):
    """Testa captura de stdout e stderr."""
    script_path = temp_script_dir / "output.py"
    script_path.write_text("""
import sys
print('This is stdout')
print('This is stderr', file=sys.stderr)
""")

    result = error_detector.detect_runtime_errors(script_path)

    assert result.success is True
    assert "This is stdout" in result.stdout
    assert "This is stderr" in result.stderr


def test_execution_time_measurement(error_detector, temp_script_dir):
    """Testa medição de tempo de execução."""
    script_path = temp_script_dir / "timed.py"
    script_path.write_text("import time\ntime.sleep(0.1)")

    result = error_detector.detect_runtime_errors(script_path)

    assert result.success is True
    assert result.execution_time >= 0.1
    assert result.execution_time < 1.0  # Deve ser rápido


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

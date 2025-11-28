"""
Script de validação para ErrorDetector
"""

import sys
import tempfile
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, "src")

from agent_tools.script_testing import ErrorDetector, ErrorType


def test_basic_functionality():
    """Testa funcionalidade básica do ErrorDetector."""
    print("=" * 60)
    print("Testando ErrorDetector - Detecção de Erros de Runtime")
    print("=" * 60)

    # Criar detector
    detector = ErrorDetector(timeout=5)
    print(f"\n✓ ErrorDetector criado com timeout de {detector.timeout}s")

    # Criar diretório temporário para testes
    with tempfile.TemporaryDirectory() as tmpdir:
        temp_dir = Path(tmpdir)

        # Teste 1: Script bem-sucedido
        print("\n[Teste 1] Script bem-sucedido:")
        success_script = temp_dir / "success.py"
        success_script.write_text("print('Hello, World!')")

        result = detector.detect_runtime_errors(success_script)
        print(f"  Path: {result.path.name}")
        print(f"  Sucesso: {result.success}")
        print(f"  Exit code: {result.exit_code}")
        print(f"  Tempo: {result.execution_time:.3f}s")
        print(f"  Stdout: {result.stdout.strip()}")
        assert result.success is True, "Script deveria ter sucesso"
        print("  ✓ Teste passou")

        # Teste 2: Script com erro de runtime
        print("\n[Teste 2] Script com erro de runtime:")
        error_script = temp_dir / "runtime_error.py"
        error_script.write_text("x = 1 / 0  # ZeroDivisionError")

        result = detector.detect_runtime_errors(error_script)
        print(f"  Path: {result.path.name}")
        print(f"  Sucesso: {result.success}")
        print(f"  Exit code: {result.exit_code}")
        print(f"  Erros detectados: {len(result.errors)}")
        if result.errors:
            print(f"  Tipo de erro: {result.errors[0].error_type.value}")
            print(f"  Exceção: {result.errors[0].exception_type}")
            print(f"  Mensagem: {result.errors[0].error_message}")
        assert result.success is False, "Script deveria falhar"
        assert len(result.errors) > 0, "Deveria detectar erros"
        assert result.errors[0].error_type == ErrorType.RUNTIME_ERROR
        print("  ✓ Teste passou")

        # Teste 3: Script com import error
        print("\n[Teste 3] Script com erro de import:")
        import_error_script = temp_dir / "import_error.py"
        import_error_script.write_text("import nonexistent_module_xyz")

        result = detector.detect_runtime_errors(import_error_script)
        print(f"  Path: {result.path.name}")
        print(f"  Sucesso: {result.success}")
        print(f"  Erros detectados: {len(result.errors)}")
        if result.errors:
            print(f"  Tipo de erro: {result.errors[0].error_type.value}")
            print(f"  Exceção: {result.errors[0].exception_type}")
        assert result.success is False, "Script deveria falhar"
        assert result.errors[0].error_type == ErrorType.IMPORT_ERROR
        print("  ✓ Teste passou")

        # Teste 4: Timeout
        print("\n[Teste 4] Script com timeout:")
        timeout_script = temp_dir / "timeout.py"
        timeout_script.write_text("import time\nwhile True:\n    time.sleep(1)")

        detector_short = ErrorDetector(timeout=2)
        result = detector_short.detect_runtime_errors(timeout_script)
        print(f"  Path: {result.path.name}")
        print(f"  Sucesso: {result.success}")
        print(f"  Timeout: {result.timed_out}")
        print(f"  Tempo de execução: {result.execution_time:.3f}s")
        if result.errors:
            print(f"  Tipo de erro: {result.errors[0].error_type.value}")
        assert result.timed_out is True, "Script deveria ter timeout"
        assert result.errors[0].error_type == ErrorType.TIMEOUT
        print("  ✓ Teste passou")

        # Teste 5: Múltiplos scripts
        print("\n[Teste 5] Detecção em múltiplos scripts:")
        scripts = [success_script, error_script, import_error_script]
        results = detector.detect_multiple(scripts)
        print(f"  Total de scripts: {len(results)}")
        print(f"  Scripts bem-sucedidos: {len(detector.get_successful_scripts(results))}")
        print(f"  Scripts com falha: {len(detector.get_failed_scripts(results))}")
        assert len(results) == 3, "Deveria processar 3 scripts"
        assert len(detector.get_successful_scripts(results)) == 1
        assert len(detector.get_failed_scripts(results)) == 2
        print("  ✓ Teste passou")

        # Teste 6: Agrupamento por tipo de erro
        print("\n[Teste 6] Agrupamento de erros por tipo:")
        errors_by_type = detector.get_errors_by_type(results)
        print(f"  Tipos de erro encontrados: {len(errors_by_type)}")
        for error_type, error_results in errors_by_type.items():
            print(f"    - {error_type.value}: {len(error_results)} script(s)")
        assert ErrorType.RUNTIME_ERROR in errors_by_type
        assert ErrorType.IMPORT_ERROR in errors_by_type
        print("  ✓ Teste passou")

    print("\n" + "=" * 60)
    print("✓ Todos os testes passaram com sucesso!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_basic_functionality()
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Erro durante validação: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)

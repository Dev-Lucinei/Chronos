"""
Demonstração do ErrorDetector - Detecção de Erros de Runtime

Este exemplo demonstra como usar o ErrorDetector para detectar erros
de runtime em scripts Python através de execução isolada com timeout.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, 'src')

from agent_tools.script_testing import ErrorDetector, ErrorType


def main():
    """Demonstra uso do ErrorDetector."""
    print("=" * 70)
    print("Demonstração: ErrorDetector - Detecção de Erros de Runtime")
    print("=" * 70)

    # Criar detector com timeout de 30 segundos
    detector = ErrorDetector(timeout=30)
    print(f"\n✓ ErrorDetector criado com timeout de {detector.timeout}s")

    # Descobrir scripts no diretório de testes
    test_scripts_dir = Path("tests")
    if not test_scripts_dir.exists():
        print(f"\n⚠ Diretório {test_scripts_dir} não encontrado")
        return

    # Encontrar alguns scripts de teste
    test_scripts = list(test_scripts_dir.glob("test_*.py"))[:3]  # Primeiros 3

    if not test_scripts:
        print("\n⚠ Nenhum script de teste encontrado")
        return

    print(f"\n📁 Analisando {len(test_scripts)} script(s) de teste...")

    # Executar detecção de erros
    results = detector.detect_multiple(test_scripts)

    # Exibir resultados
    print("\n" + "=" * 70)
    print("Resultados da Detecção de Erros")
    print("=" * 70)

    for i, result in enumerate(results, 1):
        print(f"\n[{i}] {result.path.name}")
        print(f"    Status: {'✓ Sucesso' if result.success else '✗ Falha'}")
        print(f"    Exit Code: {result.exit_code}")
        print(f"    Tempo de Execução: {result.execution_time:.3f}s")

        if result.timed_out:
            print(f"    ⚠ TIMEOUT: Execução excedeu {detector.timeout}s")

        if result.errors:
            print(f"    Erros Detectados: {len(result.errors)}")
            for j, error in enumerate(result.errors, 1):
                print(f"      [{j}] {error.error_type.value}")
                print(f"          Tipo: {error.exception_type}")
                print(f"          Mensagem: {error.error_message[:100]}")
                if error.line_number:
                    print(f"          Linha: {error.line_number}")

        if result.stdout and len(result.stdout) > 0:
            stdout_preview = result.stdout[:100].replace('\n', ' ')
            print(f"    Stdout: {stdout_preview}...")

    # Estatísticas
    print("\n" + "=" * 70)
    print("Estatísticas")
    print("=" * 70)

    successful = detector.get_successful_scripts(results)
    failed = detector.get_failed_scripts(results)
    timed_out = detector.get_timed_out_scripts(results)

    print(f"\n✓ Scripts bem-sucedidos: {len(successful)}")
    print(f"✗ Scripts com falha: {len(failed)}")
    print(f"⏱ Scripts com timeout: {len(timed_out)}")

    # Erros por tipo
    errors_by_type = detector.get_errors_by_type(results)
    if errors_by_type:
        print("\nErros por Tipo:")
        for error_type, error_results in errors_by_type.items():
            print(f"  - {error_type.value}: {len(error_results)} script(s)")

    print("\n" + "=" * 70)
    print("Demonstração concluída!")
    print("=" * 70)


if __name__ == "__main__":
    main()

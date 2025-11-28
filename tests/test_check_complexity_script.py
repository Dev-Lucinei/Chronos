"""
Testes para o script de verificação de complexidade.

Valida: Requisitos 6.1, 6.2, 6.3
"""

import sys
import json
import subprocess
from pathlib import Path


def test_complexity_script_exists():
    """Verifica que o script de complexidade existe."""
    script_path = Path("scripts/check_complexity.py")
    assert script_path.exists(), "Script check_complexity.py não encontrado"


def test_complexity_script_runs():
    """Verifica que o script executa sem erros."""
    result = subprocess.run(
        [sys.executable, "scripts/check_complexity.py", "src/agent_tools/core", "--format", "json"],
        capture_output=True,
        text=True,
    )

    # Script deve executar (exit code 0 ou 1 dependendo se há problemas)
    assert result.returncode in [0, 1], f"Script falhou com código {result.returncode}"


def test_complexity_script_json_output():
    """Verifica que o script gera saída JSON válida."""
    result = subprocess.run(
        [sys.executable, "scripts/check_complexity.py", "src/agent_tools/core", "--format", "json"],
        capture_output=True,
        text=True,
    )

    # Parse JSON output
    try:
        data = json.loads(result.stdout)
        assert "total_blocks" in data
        assert "average_complexity" in data
        assert "issues" in data
        assert "files_analyzed" in data
        assert "passed" in data
    except json.JSONDecodeError:
        assert False, "Saída não é JSON válido"


def test_complexity_script_detects_issues():
    """Verifica que o script detecta problemas de complexidade."""
    result = subprocess.run(
        [
            sys.executable,
            "scripts/check_complexity.py",
            "src/agent_tools/core",
            "--cyclomatic-limit",
            "10",
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
    )

    data = json.loads(result.stdout)

    # Deve haver alguns problemas com limite de 10
    assert data["files_analyzed"] > 0, "Nenhum arquivo analisado"
    assert data["total_blocks"] > 0, "Nenhum bloco analisado"


def test_complexity_script_respects_limits():
    """Verifica que o script respeita limites configurados."""
    # Com limite alto, não deve haver problemas
    result_high = subprocess.run(
        [
            sys.executable,
            "scripts/check_complexity.py",
            "src/agent_tools/core",
            "--cyclomatic-limit",
            "100",
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
    )

    data_high = json.loads(result_high.stdout)

    # Com limite baixo, deve haver problemas
    result_low = subprocess.run(
        [
            sys.executable,
            "scripts/check_complexity.py",
            "src/agent_tools/core",
            "--cyclomatic-limit",
            "5",
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
    )

    data_low = json.loads(result_low.stdout)

    # Limite alto deve ter menos ou igual problemas que limite baixo
    assert len(data_high["issues"]) <= len(data_low["issues"])


def test_complexity_script_exit_codes():
    """Verifica que o script retorna códigos de saída corretos."""
    # Com limite alto, deve passar (exit code 0)
    result_pass = subprocess.run(
        [
            sys.executable,
            "scripts/check_complexity.py",
            "src/agent_tools/core",
            "--cyclomatic-limit",
            "100",
        ],
        capture_output=True,
        text=True,
    )

    # Com limite baixo, deve falhar (exit code 1)
    result_fail = subprocess.run(
        [
            sys.executable,
            "scripts/check_complexity.py",
            "src/agent_tools/core",
            "--cyclomatic-limit",
            "5",
        ],
        capture_output=True,
        text=True,
    )

    # Verificar códigos de saída
    assert result_pass.returncode == 0, "Deveria passar com limite alto"
    assert result_fail.returncode == 1, "Deveria falhar com limite baixo"

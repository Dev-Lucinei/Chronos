"""
Testes para PathValidator - Validação de Paths e Referências
"""

import pytest
from pathlib import Path
from src.agent_tools.script_testing import (
    PathValidator,
    PathValidationResult,
    PathReference,
    PathIssue,
)


@pytest.fixture
def path_validator():
    """Fixture que retorna uma instância de PathValidator."""
    return PathValidator()


@pytest.fixture
def temp_test_file(tmp_path):
    """Fixture que cria um arquivo de teste temporário."""
    test_file = tmp_path / "test_script.py"
    test_file.write_text(
        """
import os
from pathlib import Path

# Path absoluto
config_file = "/etc/config.json"

# Path relativo
data_file = "./data/input.csv"

# Path com open()
with open("output.txt", "w") as f:
    f.write("test")

# Path com Path()
log_path = Path("logs/app.log")

# Path Windows
windows_path = "C:\\\\Users\\\\test\\\\file.txt"

# Path com separadores mistos
mixed_path = "data/files\\\\test.txt"

# String normal (não é path)
message = "Hello, World!"
""",
        encoding="utf-8",
    )
    return test_file


def test_path_validator_initialization(path_validator):
    """Testa inicialização do PathValidator."""
    assert path_validator is not None
    assert len(path_validator.compiled_patterns) > 0
    assert len(path_validator.PATH_FUNCTIONS) > 0


def test_validate_paths_basic(path_validator, temp_test_file):
    """Testa validação básica de paths."""
    result = path_validator.validate_paths(temp_test_file)

    assert isinstance(result, PathValidationResult)
    assert result.path == temp_test_file.resolve()
    assert len(result.path_references) > 0


def test_identify_absolute_paths(path_validator, temp_test_file):
    """Testa identificação de paths absolutos."""
    result = path_validator.validate_paths(temp_test_file)

    # Deve detectar paths absolutos
    assert len(result.absolute_paths) > 0

    # Verificar se detectou o path Unix absoluto
    assert any("/etc/config.json" in p for p in result.absolute_paths)


def test_identify_relative_paths(path_validator, temp_test_file):
    """Testa identificação de paths relativos."""
    result = path_validator.validate_paths(temp_test_file)

    # Deve ter referências a paths relativos
    relative_refs = [ref for ref in result.path_references if not ref.is_absolute]
    assert len(relative_refs) > 0


def test_detect_broken_references(path_validator, temp_test_file):
    """Testa detecção de referências quebradas."""
    result = path_validator.validate_paths(temp_test_file)

    # A maioria dos paths no arquivo de teste não existem
    assert len(result.broken_references) > 0


def test_detect_portability_issues(path_validator, temp_test_file):
    """Testa detecção de problemas de portabilidade."""
    result = path_validator.validate_paths(temp_test_file)

    # Deve detectar problemas de portabilidade
    portability_issues = [issue for issue in result.issues if issue.issue_type == "portability"]
    assert len(portability_issues) > 0


def test_detect_inconsistent_separators(path_validator, temp_test_file):
    """Testa detecção de separadores inconsistentes."""
    result = path_validator.validate_paths(temp_test_file)

    # Deve detectar separadores inconsistentes
    assert len(result.inconsistent_separators) > 0


def test_extract_from_function_calls(path_validator, tmp_path):
    """Testa extração de paths de chamadas de função."""
    test_file = tmp_path / "test_functions.py"
    test_file.write_text(
        """
import os
from pathlib import Path

# Deve detectar estes paths
with open("file1.txt") as f:
    pass

Path("file2.txt").exists()
os.path.exists("file3.txt")
""",
        encoding="utf-8",
    )

    result = path_validator.validate_paths(test_file)

    # Deve ter detectado paths em chamadas de função
    function_refs = [
        ref
        for ref in result.path_references
        if "open()" in ref.context or "Path()" in ref.context or "exists()" in ref.context
    ]
    assert len(function_refs) >= 2


def test_validate_multiple_scripts(path_validator, tmp_path):
    """Testa validação de múltiplos scripts."""
    # Criar múltiplos arquivos de teste
    files = []
    for i in range(3):
        test_file = tmp_path / f"test_{i}.py"
        test_file.write_text(
            f"""
path = "file_{i}.txt"
""",
            encoding="utf-8",
        )
        files.append(test_file)

    results = path_validator.validate_multiple(files)

    assert len(results) == 3
    assert all(isinstance(r, PathValidationResult) for r in results)


def test_get_scripts_with_issues(path_validator, tmp_path):
    """Testa filtragem de scripts com problemas."""
    # Criar arquivo com problemas
    file_with_issues = tmp_path / "with_issues.py"
    file_with_issues.write_text(
        """
path = "/absolute/path/file.txt"
""",
        encoding="utf-8",
    )

    # Criar arquivo sem problemas (path existente)
    file_without_issues = tmp_path / "without_issues.py"
    file_without_issues.write_text(
        """
# Sem paths
x = 42
""",
        encoding="utf-8",
    )

    results = path_validator.validate_multiple([file_with_issues, file_without_issues])
    scripts_with_issues = path_validator.get_scripts_with_issues(results)

    assert len(scripts_with_issues) >= 1
    assert file_with_issues.resolve() in scripts_with_issues


def test_file_not_found_error(path_validator):
    """Testa erro quando arquivo não existe."""
    with pytest.raises(FileNotFoundError):
        path_validator.validate_paths("nonexistent_file.py")


def test_looks_like_path(path_validator):
    """Testa método _looks_like_path."""
    # Deve identificar como paths
    assert path_validator._looks_like_path("file.txt")
    assert path_validator._looks_like_path("data/file.json")
    assert path_validator._looks_like_path("C:\\\\path\\\\file.py")

    # Não deve identificar como paths
    assert not path_validator._looks_like_path("hello")
    assert not path_validator._looks_like_path("123")


def test_is_absolute_path(path_validator):
    """Testa método _is_absolute_path."""
    # Paths absolutos Unix/Linux
    assert path_validator._is_absolute_path("/etc/config")
    assert path_validator._is_absolute_path("/home/user/file.txt")

    # Paths absolutos Windows
    assert path_validator._is_absolute_path("C:\\\\Users\\\\file.txt")
    assert path_validator._is_absolute_path("D:/data/file.txt")

    # Paths relativos
    assert not path_validator._is_absolute_path("./file.txt")
    assert not path_validator._is_absolute_path("data/file.txt")
    assert not path_validator._is_absolute_path("file.txt")


def test_path_reference_str(path_validator):
    """Testa representação string de PathReference."""
    ref = PathReference(
        path_string="/etc/config.json", line_number=10, is_absolute=True, context="open()"
    )

    str_repr = str(ref)
    assert "Linha 10" in str_repr
    assert "/etc/config.json" in str_repr
    assert "absoluto" in str_repr
    assert "open()" in str_repr


def test_path_issue_str(path_validator):
    """Testa representação string de PathIssue."""
    ref = PathReference(
        path_string="/etc/config.json", line_number=10, is_absolute=True, context="open()"
    )

    issue = PathIssue(
        issue_type="portability",
        path_reference=ref,
        description="Path absoluto detectado",
        suggestion="Usar path relativo",
    )

    str_repr = str(issue)
    assert "portability" in str_repr
    assert "Path absoluto detectado" in str_repr
    assert "Usar path relativo" in str_repr


def test_validation_result_str(path_validator, temp_test_file):
    """Testa representação string de PathValidationResult."""
    result = path_validator.validate_paths(temp_test_file)

    str_repr = str(result)
    assert str(temp_test_file) in str_repr
    assert "Total de referências a paths:" in str_repr
    assert "Paths absolutos:" in str_repr


def test_syntax_error_handling(path_validator, tmp_path):
    """Testa tratamento de erro de sintaxe."""
    # Criar arquivo com erro de sintaxe
    bad_file = tmp_path / "bad_syntax.py"
    bad_file.write_text(
        """
def broken(
    # Sintaxe inválida
""",
        encoding="utf-8",
    )

    # Deve usar regex como fallback
    result = path_validator.validate_paths(bad_file)
    assert isinstance(result, PathValidationResult)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

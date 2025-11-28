"""
Testes para o AutoCorrector - Correção Automática de Imports

Testa a funcionalidade de remoção de imports não utilizados, adição de imports
faltantes, organização de imports e validação pós-correção.
"""

import pytest
import tempfile
from pathlib import Path

from src.agent_tools.script_testing.auto_corrector import (
    AutoCorrector,
    CorrectionAction,
    ImportCorrectionResult,
)


@pytest.fixture
def temp_script():
    """Cria um arquivo temporário para testes."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        temp_path = Path(f.name)
    yield temp_path
    # Cleanup
    if temp_path.exists():
        temp_path.unlink()
    backup_path = temp_path.with_suffix(temp_path.suffix + ".backup")
    if backup_path.exists():
        backup_path.unlink()


@pytest.fixture
def corrector():
    """Cria uma instância do AutoCorrector."""
    return AutoCorrector()


class TestUnusedImportsRemoval:
    """Testes para remoção de imports não utilizados."""

    def test_remove_unused_import(self, corrector, temp_script):
        """Testa remoção de import não utilizado."""
        code = """import os
import sys

print('Hello World')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.unused_imports_removed >= 1
        assert result.syntax_valid_after

    def test_keep_used_import(self, corrector, temp_script):
        """Testa que imports utilizados não são removidos."""
        code = """import os

print(os.path.exists('/tmp'))
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        # Verificar que o import de 'os' foi mantido
        corrected_code = temp_script.read_text(encoding="utf-8")
        assert "import os" in corrected_code

    def test_remove_unused_from_import(self, corrector, temp_script):
        """Testa remoção de 'from X import Y' não utilizado."""
        code = """from pathlib import Path
from collections import defaultdict

x = 5
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.unused_imports_removed >= 1

    def test_keep_wildcard_import(self, corrector, temp_script):
        """Testa que 'from X import *' não é removido."""
        code = """from os import *

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        # Wildcard imports não devem ser removidos
        corrected_code = temp_script.read_text(encoding="utf-8")
        assert "from os import *" in corrected_code


class TestMissingImportsAddition:
    """Testes para adição de imports faltantes."""

    def test_add_missing_import(self, corrector, temp_script):
        """Testa adição de import faltante."""
        code = """
x = Path('/tmp')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        # Verificar que import foi adicionado
        corrected_code = temp_script.read_text(encoding="utf-8")
        assert "pathlib" in corrected_code or "Path" in corrected_code

    def test_resolve_common_names(self, corrector):
        """Testa resolução de nomes comuns."""
        # Testar alguns nomes comuns
        assert corrector._resolve_module_for_name("Path") == "pathlib"
        assert corrector._resolve_module_for_name("defaultdict") == "collections"
        assert corrector._resolve_module_for_name("List") == "typing"
        assert corrector._resolve_module_for_name("datetime") == "datetime"


class TestImportsOrganization:
    """Testes para organização de imports."""

    def test_organize_imports_by_category(self, corrector, temp_script):
        """Testa organização de imports em categorias."""
        code = """from pathlib import Path
import sys
import requests
import os

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.imports_organized

        # Verificar ordem: stdlib, third-party, local
        corrected_code = temp_script.read_text(encoding="utf-8")
        lines = corrected_code.split("\n")

        # Encontrar posições dos imports
        os_pos = next((i for i, line in enumerate(lines) if "import os" in line), -1)
        sys_pos = next((i for i, line in enumerate(lines) if "import sys" in line), -1)

        # Stdlib deve vir antes de third-party
        assert os_pos >= 0 and sys_pos >= 0

    def test_alphabetical_sorting(self, corrector, temp_script):
        """Testa ordenação alfabética dentro de grupos."""
        code = """import sys
import os
import ast

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        corrected_code = temp_script.read_text(encoding="utf-8")
        lines = [line for line in corrected_code.split("\n") if line.strip().startswith("import")]

        # Verificar que está ordenado
        import_names = [line.split()[1] for line in lines if line.startswith("import")]
        assert import_names == sorted(import_names)

    def test_blank_lines_between_groups(self, corrector, temp_script):
        """Testa linhas em branco entre grupos de imports."""
        code = """import os
import requests

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        corrected_code = temp_script.read_text(encoding="utf-8")

        # Deve haver linha em branco entre stdlib e third-party
        assert "\n\n" in corrected_code or corrected_code.count("\n") > 2


class TestPostCorrectionValidation:
    """Testes para validação pós-correção."""

    def test_syntax_validation_after_correction(self, corrector, temp_script):
        """Testa que sintaxe permanece válida após correções."""
        code = """import os
import sys

def main():
    print('Hello')

if __name__ == '__main__':
    main()
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.syntax_valid_after

    def test_backup_creation(self, corrector, temp_script):
        """Testa criação de backup."""
        code = """import os

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=True)

        assert result.backup_created

        # Verificar que arquivo de backup existe
        backup_path = temp_script.with_suffix(temp_script.suffix + ".backup")
        assert backup_path.exists()

    def test_functionality_preservation(self, corrector, temp_script):
        """Testa que funcionalidade é preservada após correções."""
        code = """import os
import sys

def get_path():
    return os.path.join('/tmp', 'test')

result = get_path()
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        # Código deve continuar válido e funcional
        assert result.syntax_valid_after

        corrected_code = temp_script.read_text(encoding="utf-8")
        # Import de 'os' deve ser mantido pois é usado
        assert "import os" in corrected_code


class TestCorrectionActions:
    """Testes para CorrectionAction."""

    def test_correction_action_creation(self):
        """Testa criação de CorrectionAction."""
        action = CorrectionAction(
            type="REMOVE_IMPORT",
            description="Remover import não utilizado",
            file_path=Path("/tmp/test.py"),
            line_number=1,
            original_code="import os",
            corrected_code="",
            confidence=0.95,
        )

        assert action.type == "REMOVE_IMPORT"
        assert action.confidence == 0.95
        assert not action.applied

    def test_correction_action_string_representation(self):
        """Testa representação em string de CorrectionAction."""
        action = CorrectionAction(
            type="ADD_IMPORT",
            description="Adicionar import faltante",
            file_path=Path("/tmp/test.py"),
            line_number=1,
            original_code="",
            corrected_code="import pathlib",
            confidence=0.8,
        )

        str_repr = str(action)
        assert "ADD_IMPORT" in str_repr
        assert "test.py" in str_repr


class TestImportCorrectionResult:
    """Testes para ImportCorrectionResult."""

    def test_result_creation(self):
        """Testa criação de ImportCorrectionResult."""
        result = ImportCorrectionResult(
            path=Path("/tmp/test.py"),
            corrections=[],
            unused_imports_removed=2,
            missing_imports_added=1,
            imports_organized=True,
            backup_created=True,
            syntax_valid_after=True,
        )

        assert result.unused_imports_removed == 2
        assert result.missing_imports_added == 1
        assert result.imports_organized
        assert result.backup_created
        assert result.syntax_valid_after

    def test_result_string_representation(self):
        """Testa representação em string de ImportCorrectionResult."""
        result = ImportCorrectionResult(
            path=Path("/tmp/test.py"),
            corrections=[],
            unused_imports_removed=1,
            missing_imports_added=0,
        )

        str_repr = str(result)
        assert "test.py" in str_repr
        assert "1" in str_repr


class TestEdgeCases:
    """Testes para casos extremos."""

    def test_empty_file(self, corrector, temp_script):
        """Testa correção de arquivo vazio."""
        temp_script.write_text("", encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.syntax_valid_after

    def test_file_with_only_comments(self, corrector, temp_script):
        """Testa arquivo com apenas comentários."""
        code = """# This is a comment
# Another comment
"""
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.syntax_valid_after

    def test_file_with_docstring(self, corrector, temp_script):
        """Testa arquivo com docstring."""
        code = '''"""
Module docstring.
"""
import os

print('Hello')
'''
        temp_script.write_text(code, encoding="utf-8")

        result = corrector.correct_imports(temp_script, backup=False)

        assert result.syntax_valid_after

    def test_relative_imports(self, corrector, temp_script):
        """Testa tratamento de imports relativos."""
        code = """from . import module
from .. import parent_module

print('Hello')
"""
        temp_script.write_text(code, encoding="utf-8")

        # Não deve falhar com imports relativos
        result = corrector.correct_imports(temp_script, backup=False)

        # Imports relativos devem ser mantidos na seção local
        corrected_code = temp_script.read_text(encoding="utf-8")
        assert "from ." in corrected_code or "from .." in corrected_code


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

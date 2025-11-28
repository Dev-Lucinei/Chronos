"""
Testes para PEP8Checker - Verificação de Organização de Imports

Testa a funcionalidade de verificação de organização de imports conforme PEP 8.
"""

import pytest
from pathlib import Path

from src.agent_tools.script_testing.pep8_checker import PEP8Checker, PEP8Violation


class TestPEP8CheckerImports:
    """Testes para verificação de organização de imports do PEP8Checker"""

    def test_valid_import_organization(self, tmp_path):
        """Testa que imports bem organizados não geram violações"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os
import sys

import pytest
import requests

from .local_module import something
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de organização de imports
        assert len(result.import_violations) == 0

    def test_imports_not_alphabetically_ordered_stdlib(self, tmp_path):
        """Testa que imports da stdlib não ordenados alfabeticamente geram violação"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import sys
import os
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de ordenação
        assert len(result.import_violations) > 0
        assert any("ordenados alfabeticamente" in v.message for v in result.import_violations)

    def test_imports_not_alphabetically_ordered_thirdparty(self, tmp_path):
        """Testa que imports de terceiros não ordenados alfabeticamente geram violação"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import requests
import pytest
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de ordenação
        assert len(result.import_violations) > 0
        assert any("ordenados alfabeticamente" in v.message for v in result.import_violations)

    def test_missing_blank_line_between_groups(self, tmp_path):
        """Testa que falta de linha em branco entre grupos gera violação"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os
import pytest
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de separação entre grupos
        assert len(result.import_violations) > 0
        assert any("linha em branco" in v.message for v in result.import_violations)

    def test_imports_wrong_group_order(self, tmp_path):
        """Testa que ordem incorreta de grupos gera violação"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import pytest

import os
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de agrupamento
        assert len(result.import_violations) > 0
        assert any("agrupados" in v.message for v in result.import_violations)

    def test_valid_three_groups(self, tmp_path):
        """Testa organização válida com três grupos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os
import sys

import pytest
import requests

from .local import module
from .another import thing
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações
        assert len(result.import_violations) == 0

    def test_from_imports_ordering(self, tmp_path):
        """Testa ordenação de imports 'from'"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """from pathlib import Path
from os import environ
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de ordenação (os deve vir antes de pathlib)
        assert len(result.import_violations) > 0
        assert any("ordenados alfabeticamente" in v.message for v in result.import_violations)

    def test_mixed_import_and_from(self, tmp_path):
        """Testa mistura de import e from no mesmo grupo"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os
from pathlib import Path
import sys
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de ordenação
        assert len(result.import_violations) > 0

    def test_relative_imports_as_local(self, tmp_path):
        """Testa que imports relativos são tratados como locais"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os

from . import local_module
from .. import parent_module
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações (imports relativos no grupo local)
        assert len(result.import_violations) == 0

    def test_no_imports(self, tmp_path):
        """Testa que arquivo sem imports não gera violações"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
def my_function():
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de imports
        assert len(result.import_violations) == 0

    def test_single_import(self, tmp_path):
        """Testa que um único import não gera violações"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import os
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações
        assert len(result.import_violations) == 0

    def test_violation_details(self, tmp_path):
        """Testa que as violações contêm informações detalhadas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import sys
import os
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        assert len(result.import_violations) > 0
        violation = result.import_violations[0]

        # Verificar que a violação tem todos os campos necessários
        assert violation.line_number > 0
        assert violation.violation_type == "IMPORT_ORDER"
        assert violation.message is not None
        assert violation.severity in ["ERROR", "WARNING", "INFO"]

    def test_complex_import_scenario(self, tmp_path):
        """Testa cenário complexo com múltiplos tipos de imports"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import ast
import os
from pathlib import Path
import sys

import pytest
from requests import get

from .local import module
from ..parent import something
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de linha em branco entre stdlib e third-party
        assert len(result.import_violations) > 0
        assert any("linha em branco" in v.message for v in result.import_violations)

    def test_alphabetical_case_insensitive(self, tmp_path):
        """Testa que ordenação alfabética é case-insensitive"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """import Ast
import os
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violação (Ast e os estão ordenados case-insensitive)
        # Note: Ast não é stdlib real, mas para o teste de ordenação funciona
        import_order_violations = [
            v for v in result.import_violations if "ordenados alfabeticamente" in v.message
        ]
        # Pode haver outras violações, mas não de ordenação alfabética
        assert len(import_order_violations) == 0

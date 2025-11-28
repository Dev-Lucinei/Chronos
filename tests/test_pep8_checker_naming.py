"""
Testes para PEP8Checker - Verificação de Nomenclatura

Testa a funcionalidade de verificação de nomenclatura (snake_case, PascalCase, UPPER_SNAKE_CASE).
"""

import pytest
from pathlib import Path
import tempfile

from src.agent_tools.script_testing.pep8_checker import PEP8Checker, PEP8Violation


class TestPEP8CheckerNaming:
    """Testes para verificação de nomenclatura do PEP8Checker"""

    def test_valid_class_name_pascal_case(self, tmp_path):
        """Testa que nomes de classe em PascalCase são aceitos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
class MyClass:
    pass

class AnotherClass:
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de nomenclatura para classes
        naming_violations = [v for v in result.naming_violations if "classe" in v.message.lower()]
        assert len(naming_violations) == 0

    def test_invalid_class_name_snake_case(self, tmp_path):
        """Testa que nomes de classe em snake_case são rejeitados"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
class my_class:
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de nomenclatura
        assert len(result.naming_violations) > 0
        assert any("my_class" in v.message for v in result.naming_violations)
        assert any("PascalCase" in v.message for v in result.naming_violations)

    def test_valid_function_name_snake_case(self, tmp_path):
        """Testa que nomes de função em snake_case são aceitos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
def my_function():
    pass

def another_function():
    pass

def _private_function():
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de nomenclatura para funções
        naming_violations = [v for v in result.naming_violations if "função" in v.message.lower()]
        assert len(naming_violations) == 0

    def test_invalid_function_name_camel_case(self, tmp_path):
        """Testa que nomes de função em camelCase são rejeitados"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
def myFunction():
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de nomenclatura
        assert len(result.naming_violations) > 0
        assert any("myFunction" in v.message for v in result.naming_violations)
        assert any("snake_case" in v.message for v in result.naming_violations)

    def test_magic_methods_allowed(self, tmp_path):
        """Testa que métodos mágicos são permitidos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
class MyClass:
    def __init__(self):
        pass

    def __str__(self):
        return "test"

    def __repr__(self):
        return "MyClass()"
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações para métodos mágicos
        magic_violations = [
            v
            for v in result.naming_violations
            if "__init__" in v.message or "__str__" in v.message or "__repr__" in v.message
        ]
        assert len(magic_violations) == 0

    def test_valid_constant_upper_snake_case(self, tmp_path):
        """Testa que constantes em UPPER_SNAKE_CASE são aceitas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
MAX_SIZE = 100
DEFAULT_VALUE = "test"
API_KEY = "secret"
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de nomenclatura para constantes
        const_violations = [v for v in result.naming_violations if "constante" in v.message.lower()]
        assert len(const_violations) == 0

    def test_invalid_constant_mixed_case(self, tmp_path):
        """Testa que constantes com case misto são rejeitadas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
MaxSize = 100
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de nomenclatura
        assert len(result.naming_violations) > 0
        assert any("MaxSize" in v.message for v in result.naming_violations)

    def test_valid_variable_snake_case(self, tmp_path):
        """Testa que variáveis em snake_case são aceitas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
my_variable = 10
another_var = "test"
_private_var = True
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações de nomenclatura para variáveis
        var_violations = [v for v in result.naming_violations if "variável" in v.message.lower()]
        assert len(var_violations) == 0

    def test_invalid_variable_camel_case(self, tmp_path):
        """Testa que variáveis em camelCase são rejeitadas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
myVariable = 10
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação de nomenclatura
        assert len(result.naming_violations) > 0
        assert any("myVariable" in v.message for v in result.naming_violations)
        assert any("snake_case" in v.message for v in result.naming_violations)

    def test_async_function_naming(self, tmp_path):
        """Testa nomenclatura de funções assíncronas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
async def valid_async_function():
    pass

async def invalidAsyncFunction():
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação apenas para a segunda função
        assert len(result.naming_violations) > 0
        assert any("invalidAsyncFunction" in v.message for v in result.naming_violations)

    def test_annotated_variable_naming(self, tmp_path):
        """Testa nomenclatura de variáveis com anotação de tipo"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
valid_var: int = 10
VALID_CONST: str = "test"
invalidVar: int = 20
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violação apenas para invalidVar
        assert len(result.naming_violations) > 0
        assert any("invalidVar" in v.message for v in result.naming_violations)

    def test_underscore_names_allowed(self, tmp_path):
        """Testa que nomes com underscore simples são permitidos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
_ = 10
__ = 20
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Não deve haver violações para _ e __
        underscore_violations = [
            v
            for v in result.naming_violations
            if v.message.startswith("Nome de variável '_'")
            or v.message.startswith("Nome de variável '__'")
        ]
        assert len(underscore_violations) == 0

    def test_complex_class_with_methods(self, tmp_path):
        """Testa nomenclatura em classe complexa com múltiplos métodos"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
class ValidClass:
    CONSTANT = 100

    def __init__(self):
        self.valid_attr = 10
        self.invalidAttr = 20

    def valid_method(self):
        pass

    def invalidMethod(self):
        pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        # Deve haver violações para invalidAttr e invalidMethod
        assert len(result.naming_violations) >= 2
        assert any("invalidAttr" in v.message for v in result.naming_violations)
        assert any("invalidMethod" in v.message for v in result.naming_violations)

    def test_violation_details(self, tmp_path):
        """Testa que as violações contêm informações detalhadas"""
        script = tmp_path / "test_script.py"
        script.write_text(
            """
class badClass:
    pass
"""
        )

        checker = PEP8Checker()
        result = checker.check_pep8(script)

        assert len(result.naming_violations) > 0
        violation = result.naming_violations[0]

        # Verificar que a violação tem todos os campos necessários
        assert violation.line_number > 0
        assert violation.violation_type == "NAMING"
        assert violation.message is not None
        assert violation.severity in ["ERROR", "WARNING", "INFO"]

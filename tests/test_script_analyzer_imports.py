"""
Testes para análise de imports do ScriptAnalyzer

Testa a funcionalidade de extração e classificação de imports.
"""

import pytest
from pathlib import Path

from src.agent_tools.script_testing.script_analyzer import (
    ScriptAnalyzer,
    ImportStatement,
    ImportAnalysisResult,
)


class TestImportAnalysis:
    """Testes para análise de imports"""

    def test_extract_simple_imports(self, tmp_path):
        """Testa extração de imports simples"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import sys
import json
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        assert len(result.imports) == 3
        assert all(not imp.is_from_import for imp in result.imports)
        assert all(not imp.is_relative for imp in result.imports)

    def test_extract_from_imports(self, tmp_path):
        """Testa extração de imports 'from X import Y'"""
        script = tmp_path / "test.py"
        script.write_text(
            """
from pathlib import Path
from typing import List, Dict
from collections import defaultdict
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        assert len(result.imports) == 3
        assert all(imp.is_from_import for imp in result.imports)

        # Verificar nomes importados
        path_import = next(imp for imp in result.imports if imp.module == "pathlib")
        assert path_import.names == ["Path"]

        typing_import = next(imp for imp in result.imports if imp.module == "typing")
        assert set(typing_import.names) == {"List", "Dict"}

    def test_extract_relative_imports(self, tmp_path):
        """Testa extração de imports relativos"""
        script = tmp_path / "test.py"
        script.write_text(
            """
from . import local_module
from .. import parent_module
from ...grandparent import something
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        assert len(result.imports) == 3
        assert all(imp.is_relative for imp in result.imports)

        # Verificar níveis
        levels = [imp.level for imp in result.imports]
        assert levels == [1, 2, 3]

    def test_classify_stdlib_imports(self, tmp_path):
        """Testa classificação de imports da biblioteca padrão"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import sys
from pathlib import Path
from typing import List
import json
from collections import defaultdict
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # Todos devem ser classificados como stdlib
        expected_stdlib = {"os", "sys", "pathlib", "typing", "json", "collections"}
        assert result.stdlib_imports == expected_stdlib
        assert len(result.third_party_imports) == 0
        assert len(result.unresolved_imports) == 0

    def test_classify_third_party_imports(self, tmp_path):
        """Testa classificação de imports de terceiros"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import numpy
import pandas
from flask import Flask
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # os deve ser stdlib
        assert "os" in result.stdlib_imports

        # numpy, pandas, flask devem ser third-party ou unresolved
        # (dependendo se estão instalados no ambiente)
        third_party_or_unresolved = result.third_party_imports | {
            imp.module for imp in result.unresolved_imports
        }
        assert "numpy" in third_party_or_unresolved or "pandas" in third_party_or_unresolved

    def test_classify_local_imports(self, tmp_path):
        """Testa classificação de imports locais"""
        # Criar módulo local
        local_module = tmp_path / "local_module.py"
        local_module.write_text("def hello(): pass")

        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import local_module
from local_module import hello
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # os deve ser stdlib
        assert "os" in result.stdlib_imports

        # local_module deve ser local
        assert "local_module" in result.local_imports

    def test_classify_relative_as_local(self, tmp_path):
        """Testa que imports relativos são sempre classificados como locais"""
        script = tmp_path / "test.py"
        script.write_text(
            """
from . import something
from .. import other
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # Imports relativos devem ser locais
        assert len(result.local_imports) == 2
        assert "." in result.local_imports

    def test_detect_unresolved_imports(self, tmp_path):
        """Testa detecção de imports não resolvidos"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import nonexistent_module_xyz
from fake_package import something
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # os deve ser resolvido
        assert "os" in result.stdlib_imports

        # Módulos inexistentes devem estar em unresolved
        unresolved_names = {imp.module for imp in result.unresolved_imports}
        assert "nonexistent_module_xyz" in unresolved_names
        assert "fake_package" in unresolved_names

    def test_import_line_numbers(self, tmp_path):
        """Testa que números de linha são capturados corretamente"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os

import sys

from pathlib import Path
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # Verificar números de linha
        os_import = next(imp for imp in result.imports if imp.module == "os")
        assert os_import.line_number == 2

        sys_import = next(imp for imp in result.imports if imp.module == "sys")
        assert sys_import.line_number == 4

        path_import = next(imp for imp in result.imports if imp.module == "pathlib")
        assert path_import.line_number == 6

    def test_mixed_imports(self, tmp_path):
        """Testa análise de arquivo com vários tipos de imports"""
        script = tmp_path / "test.py"
        script.write_text(
            """
# Standard library
import os
import sys
from pathlib import Path

# Third party (pode não estar instalado)
try:
    import numpy
except ImportError:
    pass

# Relative imports
from . import local
from .. import parent
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # Deve ter encontrado todos os imports
        assert len(result.imports) >= 6

        # Verificar classificações
        assert "os" in result.stdlib_imports
        assert "sys" in result.stdlib_imports
        assert "pathlib" in result.stdlib_imports

    def test_import_statement_str(self):
        """Testa representação string de ImportStatement"""
        # Import simples
        imp1 = ImportStatement(
            module="os", names=[], is_relative=False, line_number=1, is_from_import=False, level=0
        )
        assert "import os" in str(imp1)
        assert "absoluto" in str(imp1)

        # From import
        imp2 = ImportStatement(
            module="pathlib",
            names=["Path"],
            is_relative=False,
            line_number=2,
            is_from_import=True,
            level=0,
        )
        assert "from pathlib import Path" in str(imp2)

        # Relative import
        imp3 = ImportStatement(
            module="",
            names=["local"],
            is_relative=True,
            line_number=3,
            is_from_import=True,
            level=1,
        )
        assert "relativo" in str(imp3)

    def test_import_analysis_result_str(self, tmp_path):
        """Testa representação string de ImportAnalysisResult"""
        script = tmp_path / "test.py"
        script.write_text("import os\nimport sys")

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        result_str = str(result)
        assert str(script) in result_str
        assert "Total de imports" in result_str
        assert "Biblioteca padrão" in result_str

    def test_syntax_error_in_imports(self, tmp_path):
        """Testa que erro de sintaxe é levantado para código inválido"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import os
import sys this is invalid syntax
"""
        )

        analyzer = ScriptAnalyzer()

        with pytest.raises(SyntaxError):
            analyzer.analyze_imports(script)

    def test_file_not_found(self):
        """Testa erro quando arquivo não existe"""
        analyzer = ScriptAnalyzer()

        with pytest.raises(FileNotFoundError):
            analyzer.analyze_imports("/path/that/does/not/exist.py")

    def test_empty_file(self, tmp_path):
        """Testa análise de arquivo vazio"""
        script = tmp_path / "empty.py"
        script.write_text("")

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        assert len(result.imports) == 0
        assert len(result.stdlib_imports) == 0
        assert len(result.third_party_imports) == 0
        assert len(result.local_imports) == 0

    def test_import_with_alias(self, tmp_path):
        """Testa imports com alias"""
        script = tmp_path / "test.py"
        script.write_text(
            """
import numpy as np
from pathlib import Path as P
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        # Deve extrair o nome do módulo, não o alias
        modules = {imp.module for imp in result.imports}
        assert "numpy" in modules or "numpy" in {imp.module for imp in result.unresolved_imports}
        assert "pathlib" in modules

    def test_star_import(self, tmp_path):
        """Testa import com asterisco"""
        script = tmp_path / "test.py"
        script.write_text(
            """
from os import *
from pathlib import *
"""
        )

        analyzer = ScriptAnalyzer()
        result = analyzer.analyze_imports(script)

        assert len(result.imports) == 2

        # Verificar que * foi capturado
        for imp in result.imports:
            assert imp.is_from_import
            assert "*" in imp.names or len(imp.names) == 0

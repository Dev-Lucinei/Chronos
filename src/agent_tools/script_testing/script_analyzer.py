"""
ScriptAnalyzer - Validação de Sintaxe Python

Componente responsável pela análise estática de código Python usando AST.
Detecta erros de sintaxe e valida a estrutura do código.
"""

import ast
import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Set


@dataclass
class SyntaxErrorInfo:
    """
    Representa um erro de sintaxe detectado no código.

    Attributes:
        line_number: Número da linha onde o erro ocorreu
        error_message: Mensagem descritiva do erro
        code_snippet: Trecho de código problemático (se disponível)
    """

    line_number: int
    error_message: str
    code_snippet: Optional[str] = None

    def __str__(self) -> str:
        """Retorna representação legível do erro."""
        result = f"Linha {self.line_number}: {self.error_message}"
        if self.code_snippet:
            result += f"\n  Código: {self.code_snippet}"
        return result


@dataclass
class SyntaxAnalysisResult:
    """
    Resultado da análise de sintaxe de um script Python.

    Attributes:
        path: Caminho do arquivo analisado
        is_valid: True se o script é sintaticamente válido
        errors: Lista de erros de sintaxe encontrados
    """

    path: Path
    is_valid: bool
    errors: List[SyntaxErrorInfo]

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        status = "✓ Válido" if self.is_valid else "✗ Inválido"
        result = f"{self.path}: {status}"

        if not self.is_valid and self.errors:
            result += f"\n  {len(self.errors)} erro(s) encontrado(s):"
            for error in self.errors:
                result += f"\n  - {error}"

        return result


@dataclass
class ImportStatement:
    """
    Representa um statement de import no código.

    Attributes:
        module: Nome do módulo importado
        names: Lista de nomes importados do módulo (vazio para 'import module')
        is_relative: True se é um import relativo (from . import ...)
        line_number: Número da linha onde o import ocorre
        is_from_import: True se é 'from X import Y', False se é 'import X'
        level: Nível de import relativo (0 = absoluto, 1 = '.', 2 = '..', etc)
    """

    module: str
    names: List[str]
    is_relative: bool
    line_number: int
    is_from_import: bool
    level: int = 0

    def __str__(self) -> str:
        """Retorna representação legível do import."""
        import_type = "relativo" if self.is_relative else "absoluto"
        if self.is_from_import:
            names_str = ", ".join(self.names) if self.names else "*"
            return (
                f"Linha {self.line_number}: from {self.module} import {names_str} ({import_type})"
            )
        else:
            return f"Linha {self.line_number}: import {self.module} ({import_type})"


@dataclass
class ImportAnalysisResult:
    """
    Resultado da análise de imports de um script Python.

    Attributes:
        path: Caminho do arquivo analisado
        imports: Lista de todos os imports encontrados
        unresolved_imports: Lista de imports que não puderam ser resolvidos
        stdlib_imports: Set de imports da biblioteca padrão
        third_party_imports: Set de imports de terceiros
        local_imports: Set de imports locais do projeto
    """

    path: Path
    imports: List[ImportStatement]
    unresolved_imports: List[ImportStatement] = field(default_factory=list)
    stdlib_imports: Set[str] = field(default_factory=set)
    third_party_imports: Set[str] = field(default_factory=set)
    local_imports: Set[str] = field(default_factory=set)

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        result = f"{self.path}:\n"
        result += f"  Total de imports: {len(self.imports)}\n"
        result += f"  - Biblioteca padrão: {len(self.stdlib_imports)}\n"
        result += f"  - Terceiros: {len(self.third_party_imports)}\n"
        result += f"  - Locais: {len(self.local_imports)}\n"

        if self.unresolved_imports:
            result += f"  ⚠ Imports não resolvidos: {len(self.unresolved_imports)}\n"
            for imp in self.unresolved_imports:
                result += f"    - {imp}\n"

        return result


class ScriptAnalyzer:
    """
    Analisador de sintaxe para scripts Python usando AST.

    Valida a sintaxe de arquivos Python e captura erros detalhados.
    """

    def __init__(self):
        """Inicializa o ScriptAnalyzer."""
        self.results_cache = {}

    def analyze_syntax(self, script_path: Path | str) -> SyntaxAnalysisResult:
        """
        Analisa a sintaxe de um script Python usando AST.

        Args:
            script_path: Caminho do script Python a analisar

        Returns:
            SyntaxAnalysisResult com o resultado da análise

        Raises:
            FileNotFoundError: Se o arquivo não existe
            PermissionError: Se não há permissão para ler o arquivo
        """
        path = Path(script_path).resolve()

        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        # Verificar se é um arquivo
        if not path.is_file():
            raise ValueError(f"Caminho não é um arquivo: {path}")

        # Tentar ler e fazer parsing do arquivo
        try:
            with open(path, "r", encoding="utf-8") as f:
                source_code = f.read()

            # Tentar fazer parsing com AST
            ast.parse(source_code, filename=str(path))

            # Se chegou aqui, o código é sintaticamente válido
            return SyntaxAnalysisResult(path=path, is_valid=True, errors=[])

        except SyntaxError as e:
            # Capturar erro de sintaxe
            error = self._create_syntax_error(e)

            return SyntaxAnalysisResult(path=path, is_valid=False, errors=[error])

        except UnicodeDecodeError as e:
            # Erro de encoding
            error = SyntaxErrorInfo(
                line_number=0, error_message=f"Erro de encoding: {str(e)}", code_snippet=None
            )

            return SyntaxAnalysisResult(path=path, is_valid=False, errors=[error])

    def _create_syntax_error(self, syntax_error: Exception) -> SyntaxErrorInfo:
        """
        Cria um objeto SyntaxErrorInfo a partir de uma exceção SyntaxError do Python.

        Args:
            syntax_error: Exceção SyntaxError capturada

        Returns:
            Objeto SyntaxErrorInfo com informações detalhadas
        """
        line_number = getattr(syntax_error, "lineno", 0) or 0
        error_message = str(syntax_error.msg) if hasattr(syntax_error, "msg") else str(syntax_error)

        # Tentar extrair o trecho de código problemático
        code_snippet = None
        if hasattr(syntax_error, "text") and syntax_error.text:
            code_snippet = syntax_error.text.strip()

        return SyntaxErrorInfo(
            line_number=line_number, error_message=error_message, code_snippet=code_snippet
        )

    def analyze_multiple(self, script_paths: List[Path | str]) -> List[SyntaxAnalysisResult]:
        """
        Analisa múltiplos scripts Python.

        Args:
            script_paths: Lista de caminhos de scripts a analisar

        Returns:
            Lista de SyntaxAnalysisResult para cada script
        """
        results = []

        for script_path in script_paths:
            try:
                result = self.analyze_syntax(script_path)
                results.append(result)
            except (FileNotFoundError, PermissionError, ValueError) as e:
                # Criar resultado de erro para arquivos inacessíveis
                path = Path(script_path).resolve()
                error = SyntaxErrorInfo(
                    line_number=0,
                    error_message=f"Erro ao acessar arquivo: {str(e)}",
                    code_snippet=None,
                )
                results.append(SyntaxAnalysisResult(path=path, is_valid=False, errors=[error]))

        return results

    def get_valid_scripts(self, results: List[SyntaxAnalysisResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts sintaticamente válidos.

        Args:
            results: Lista de resultados de análise

        Returns:
            Lista de paths de scripts válidos
        """
        return [result.path for result in results if result.is_valid]

    def get_invalid_scripts(self, results: List[SyntaxAnalysisResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts sintaticamente inválidos.

        Args:
            results: Lista de resultados de análise

        Returns:
            Lista de paths de scripts inválidos
        """
        return [result.path for result in results if not result.is_valid]

    def analyze_imports(self, script_path: Path | str) -> ImportAnalysisResult:
        """
        Analisa todos os imports de um script Python.

        Extrai imports usando AST, identifica tipo (absoluto/relativo),
        e verifica disponibilidade dos módulos.

        Args:
            script_path: Caminho do script Python a analisar

        Returns:
            ImportAnalysisResult com todos os imports encontrados

        Raises:
            FileNotFoundError: Se o arquivo não existe
            SyntaxError: Se o arquivo tem erros de sintaxe
        """
        path = Path(script_path).resolve()

        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        # Ler o código fonte
        with open(path, "r", encoding="utf-8") as f:
            source_code = f.read()

        # Fazer parsing do AST
        try:
            tree = ast.parse(source_code, filename=str(path))
        except SyntaxError as e:
            raise SyntaxError(f"Erro de sintaxe em {path}: {e}") from e

        # Extrair imports
        imports = self._extract_imports(tree)

        # Classificar e verificar disponibilidade
        result = ImportAnalysisResult(path=path, imports=imports)

        self._classify_imports(result)

        return result

    def _extract_imports(self, tree: ast.AST) -> List[ImportStatement]:
        """
        Extrai todos os imports de uma árvore AST.

        Percorre o AST buscando nós Import e ImportFrom,
        identificando tipo de import e extraindo informações.

        Args:
            tree: Árvore AST do código Python

        Returns:
            Lista de ImportStatement encontrados
        """
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                # import module [as alias]
                for alias in node.names:
                    imports.append(
                        ImportStatement(
                            module=alias.name,
                            names=[],
                            is_relative=False,
                            line_number=node.lineno,
                            is_from_import=False,
                            level=0,
                        )
                    )

            elif isinstance(node, ast.ImportFrom):
                # from module import name [as alias]
                module = node.module or ""
                level = node.level or 0
                is_relative = level > 0

                # Extrair nomes importados
                names = []
                if node.names:
                    for alias in node.names:
                        names.append(alias.name)

                imports.append(
                    ImportStatement(
                        module=module,
                        names=names,
                        is_relative=is_relative,
                        line_number=node.lineno,
                        is_from_import=True,
                        level=level,
                    )
                )

        return imports

    def _classify_imports(self, result: ImportAnalysisResult) -> None:
        """
        Classifica imports em stdlib, third-party e local, e verifica disponibilidade.

        Usa importlib.util.find_spec() para verificar se módulos estão disponíveis
        e classifica em biblioteca padrão, terceiros ou locais.

        Args:
            result: ImportAnalysisResult a ser atualizado com classificações
        """
        for imp in result.imports:
            module_name = imp.module

            # Imports relativos são sempre locais
            if imp.is_relative:
                result.local_imports.add(module_name if module_name else ".")
                continue

            # Tentar resolver o módulo
            is_resolved = self._is_module_available(module_name)

            if not is_resolved:
                result.unresolved_imports.append(imp)
                continue

            # Classificar o módulo
            if self._is_stdlib_module(module_name):
                result.stdlib_imports.add(module_name)
            elif self._is_local_module(module_name, result.path):
                result.local_imports.add(module_name)
            else:
                result.third_party_imports.add(module_name)

    def _is_module_available(self, module_name: str) -> bool:
        """
        Verifica se um módulo está disponível no ambiente Python.

        Usa importlib.util.find_spec() para verificar disponibilidade.

        Args:
            module_name: Nome do módulo a verificar

        Returns:
            True se o módulo está disponível, False caso contrário
        """
        if not module_name:
            return False

        try:
            # Tentar encontrar o spec do módulo
            spec = importlib.util.find_spec(module_name)
            return spec is not None
        except (ImportError, ModuleNotFoundError, ValueError, AttributeError):
            # Módulo não encontrado ou erro ao buscar
            return False

    def _is_stdlib_module(self, module_name: str) -> bool:
        """
        Verifica se um módulo pertence à biblioteca padrão do Python.

        Args:
            module_name: Nome do módulo a verificar

        Returns:
            True se é módulo da stdlib, False caso contrário
        """
        # Lista de módulos da biblioteca padrão (principais)
        stdlib_modules = {
            "abc",
            "aifc",
            "argparse",
            "array",
            "ast",
            "asynchat",
            "asyncio",
            "asyncore",
            "atexit",
            "audioop",
            "base64",
            "bdb",
            "binascii",
            "binhex",
            "bisect",
            "builtins",
            "bz2",
            "calendar",
            "cgi",
            "cgitb",
            "chunk",
            "cmath",
            "cmd",
            "code",
            "codecs",
            "codeop",
            "collections",
            "colorsys",
            "compileall",
            "concurrent",
            "configparser",
            "contextlib",
            "contextvars",
            "copy",
            "copyreg",
            "cProfile",
            "crypt",
            "csv",
            "ctypes",
            "curses",
            "dataclasses",
            "datetime",
            "dbm",
            "decimal",
            "difflib",
            "dis",
            "distutils",
            "doctest",
            "email",
            "encodings",
            "enum",
            "errno",
            "faulthandler",
            "fcntl",
            "filecmp",
            "fileinput",
            "fnmatch",
            "formatter",
            "fractions",
            "ftplib",
            "functools",
            "gc",
            "getopt",
            "getpass",
            "gettext",
            "glob",
            "graphlib",
            "grp",
            "gzip",
            "hashlib",
            "heapq",
            "hmac",
            "html",
            "http",
            "imaplib",
            "imghdr",
            "imp",
            "importlib",
            "inspect",
            "io",
            "ipaddress",
            "itertools",
            "json",
            "keyword",
            "lib2to3",
            "linecache",
            "locale",
            "logging",
            "lzma",
            "mailbox",
            "mailcap",
            "marshal",
            "math",
            "mimetypes",
            "mmap",
            "modulefinder",
            "msilib",
            "msvcrt",
            "multiprocessing",
            "netrc",
            "nis",
            "nntplib",
            "numbers",
            "operator",
            "optparse",
            "os",
            "ossaudiodev",
            "parser",
            "pathlib",
            "pdb",
            "pickle",
            "pickletools",
            "pipes",
            "pkgutil",
            "platform",
            "plistlib",
            "poplib",
            "posix",
            "posixpath",
            "pprint",
            "profile",
            "pstats",
            "pty",
            "pwd",
            "py_compile",
            "pyclbr",
            "pydoc",
            "queue",
            "quopri",
            "random",
            "re",
            "readline",
            "reprlib",
            "resource",
            "rlcompleter",
            "runpy",
            "sched",
            "secrets",
            "select",
            "selectors",
            "shelve",
            "shlex",
            "shutil",
            "signal",
            "site",
            "smtpd",
            "smtplib",
            "sndhdr",
            "socket",
            "socketserver",
            "spwd",
            "sqlite3",
            "ssl",
            "stat",
            "statistics",
            "string",
            "stringprep",
            "struct",
            "subprocess",
            "sunau",
            "symbol",
            "symtable",
            "sys",
            "sysconfig",
            "syslog",
            "tabnanny",
            "tarfile",
            "telnetlib",
            "tempfile",
            "termios",
            "test",
            "textwrap",
            "threading",
            "time",
            "timeit",
            "tkinter",
            "token",
            "tokenize",
            "trace",
            "traceback",
            "tracemalloc",
            "tty",
            "turtle",
            "turtledemo",
            "types",
            "typing",
            "unicodedata",
            "unittest",
            "urllib",
            "uu",
            "uuid",
            "venv",
            "warnings",
            "wave",
            "weakref",
            "webbrowser",
            "winreg",
            "winsound",
            "wsgiref",
            "xdrlib",
            "xml",
            "xmlrpc",
            "zipapp",
            "zipfile",
            "zipimport",
            "zlib",
            "_thread",
        }

        # Pegar o nome base do módulo (antes do primeiro ponto)
        base_module = module_name.split(".")[0]

        return base_module in stdlib_modules

    def _is_local_module(self, module_name: str, script_path: Path) -> bool:
        """
        Verifica se um módulo é local ao projeto.

        Tenta encontrar o módulo no diretório do projeto.

        Args:
            module_name: Nome do módulo a verificar
            script_path: Caminho do script que importa o módulo

        Returns:
            True se é módulo local, False caso contrário
        """
        # Converter nome do módulo para caminho de arquivo
        module_parts = module_name.split(".")
        module_file = module_parts[0] + ".py"

        # Verificar no diretório do script
        script_dir = script_path.parent
        local_path = script_dir / module_file

        if local_path.exists():
            return True

        # Verificar se é um pacote (diretório com __init__.py)
        package_dir = script_dir / module_parts[0]
        if package_dir.is_dir() and (package_dir / "__init__.py").exists():
            return True

        return False

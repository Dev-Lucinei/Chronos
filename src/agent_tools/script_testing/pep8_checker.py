"""
PEP8Checker - Verificação de Conformidade PEP 8

Componente responsável pela verificação de conformidade com o guia de estilo PEP 8.
Verifica formatação, nomenclatura e organização de código Python.
"""

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional


@dataclass
class PEP8Violation:
    """
    Representa uma violação de PEP 8 detectada no código.

    Attributes:
        line_number: Número da linha onde a violação ocorreu
        column: Coluna onde a violação ocorreu (opcional)
        violation_type: Tipo de violação (LINE_LENGTH, INDENTATION, SPACING, NAMING, IMPORT_ORDER)
        message: Mensagem descritiva da violação
        code_snippet: Trecho de código problemático (opcional)
        severity: Severidade da violação (ERROR, WARNING, INFO)
    """

    line_number: int
    column: Optional[int]
    violation_type: str
    message: str
    code_snippet: Optional[str] = None
    severity: str = "WARNING"

    def __str__(self) -> str:
        """Retorna representação legível da violação."""
        location = f"Linha {self.line_number}"
        if self.column is not None:
            location += f", Coluna {self.column}"

        result = f"[{self.severity}] {location}: {self.message}"
        if self.code_snippet:
            result += f"\n  Código: {self.code_snippet}"
        return result


@dataclass
class PEP8AnalysisResult:
    """
    Resultado da análise PEP 8 de um script Python.

    Attributes:
        path: Caminho do arquivo analisado
        is_compliant: True se o script está em conformidade com PEP 8
        violations: Lista de violações encontradas
        line_length_violations: Violações de comprimento de linha
        indentation_violations: Violações de indentação
        spacing_violations: Violações de espaçamento
        naming_violations: Violações de nomenclatura
        import_violations: Violações de organização de imports
    """

    path: Path
    is_compliant: bool
    violations: List[PEP8Violation] = field(default_factory=list)
    line_length_violations: List[PEP8Violation] = field(default_factory=list)
    indentation_violations: List[PEP8Violation] = field(default_factory=list)
    spacing_violations: List[PEP8Violation] = field(default_factory=list)
    naming_violations: List[PEP8Violation] = field(default_factory=list)
    import_violations: List[PEP8Violation] = field(default_factory=list)

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        status = "✓ Conforme" if self.is_compliant else "✗ Não conforme"
        result = f"{self.path}: {status}"

        if not self.is_compliant and self.violations:
            result += f"\n  {len(self.violations)} violação(ões) encontrada(s):"
            result += f"\n    - Comprimento de linha: {len(self.line_length_violations)}"
            result += f"\n    - Indentação: {len(self.indentation_violations)}"
            result += f"\n    - Espaçamento: {len(self.spacing_violations)}"
            result += f"\n    - Nomenclatura: {len(self.naming_violations)}"
            result += f"\n    - Organização de imports: {len(self.import_violations)}"

        return result


class PEP8Checker:
    """
    Verificador de conformidade PEP 8 para scripts Python.

    Verifica formatação, nomenclatura e organização de código conforme PEP 8.
    """

    # Constantes PEP 8
    MAX_LINE_LENGTH_CODE = 79
    MAX_LINE_LENGTH_DOCSTRING = 72
    INDENTATION_SPACES = 4

    def __init__(
        self,
        max_line_length: int = MAX_LINE_LENGTH_CODE,
        indentation_spaces: int = INDENTATION_SPACES,
    ):
        """
        Inicializa o PEP8Checker.

        Args:
            max_line_length: Comprimento máximo de linha para código
            indentation_spaces: Número de espaços por nível de indentação
        """
        self.max_line_length = max_line_length
        self.indentation_spaces = indentation_spaces

    def check_pep8(self, script_path: Path | str) -> PEP8AnalysisResult:
        """
        Verifica conformidade PEP 8 de um script Python.

        Args:
            script_path: Caminho do script Python a verificar

        Returns:
            PEP8AnalysisResult com todas as violações encontradas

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
            lines = source_code.splitlines()

        # Fazer parsing do AST
        try:
            tree = ast.parse(source_code, filename=str(path))
        except SyntaxError as e:
            raise SyntaxError(f"Erro de sintaxe em {path}: {e}") from e

        # Inicializar resultado
        result = PEP8AnalysisResult(path=path, is_compliant=True)

        # Executar verificações
        self._check_line_length(lines, result)
        self._check_indentation(lines, result)
        self._check_spacing(lines, result)
        self._check_naming(tree, result)
        self._check_imports(tree, lines, result)

        # Consolidar violações
        result.violations = (
            result.line_length_violations
            + result.indentation_violations
            + result.spacing_violations
            + result.naming_violations
            + result.import_violations
        )

        # Determinar conformidade
        result.is_compliant = len(result.violations) == 0

        return result

    def _check_line_length(self, lines: List[str], result: PEP8AnalysisResult) -> None:
        """
        Verifica comprimento máximo de linhas (79 caracteres para código, 72 para docstrings).

        Args:
            lines: Linhas do código fonte
            result: Resultado a ser atualizado com violações
        """
        in_docstring = False
        docstring_quote = None

        for line_num, line in enumerate(lines, start=1):
            # Detectar início/fim de docstring
            stripped = line.strip()

            # Verificar se estamos entrando ou saindo de uma docstring
            if '"""' in stripped or "'''" in stripped:
                if not in_docstring:
                    # Entrando em docstring
                    in_docstring = True
                    docstring_quote = '"""' if '"""' in stripped else "'''"
                    # Verificar se a docstring termina na mesma linha
                    if stripped.count(docstring_quote) >= 2:
                        in_docstring = False
                else:
                    # Saindo de docstring
                    if docstring_quote in stripped:
                        in_docstring = False

            # Determinar limite de comprimento
            max_length = self.MAX_LINE_LENGTH_DOCSTRING if in_docstring else self.max_line_length

            # Verificar comprimento da linha
            line_length = len(line.rstrip())
            if line_length > max_length:
                context = "docstring" if in_docstring else "código"
                violation = PEP8Violation(
                    line_number=line_num,
                    column=max_length + 1,
                    violation_type="LINE_LENGTH",
                    message=f"Linha muito longa ({line_length} > {max_length} caracteres para {context})",
                    code_snippet=line.strip()[:50] + "..."
                    if len(line.strip()) > 50
                    else line.strip(),
                    severity="WARNING",
                )
                result.line_length_violations.append(violation)

    def _check_indentation(self, lines: List[str], result: PEP8AnalysisResult) -> None:
        """
        Verifica indentação (4 espaços por nível).

        Args:
            lines: Linhas do código fonte
            result: Resultado a ser atualizado com violações
        """
        for line_num, line in enumerate(lines, start=1):
            # Ignorar linhas vazias e comentários puros
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Contar espaços de indentação
            indent_spaces = len(line) - len(line.lstrip(" "))

            # Verificar se há tabs
            if "\t" in line[: indent_spaces + 1]:
                violation = PEP8Violation(
                    line_number=line_num,
                    column=line.index("\t") + 1,
                    violation_type="INDENTATION",
                    message="Uso de tabs para indentação (use 4 espaços)",
                    code_snippet=line.strip()[:50] + "..."
                    if len(line.strip()) > 50
                    else line.strip(),
                    severity="ERROR",
                )
                result.indentation_violations.append(violation)
                continue

            # Verificar se a indentação é múltiplo de 4
            if indent_spaces > 0 and indent_spaces % self.indentation_spaces != 0:
                violation = PEP8Violation(
                    line_number=line_num,
                    column=1,
                    violation_type="INDENTATION",
                    message=f"Indentação inconsistente ({indent_spaces} espaços, esperado múltiplo de {self.indentation_spaces})",
                    code_snippet=line.strip()[:50] + "..."
                    if len(line.strip()) > 50
                    else line.strip(),
                    severity="WARNING",
                )
                result.indentation_violations.append(violation)

    def _check_spacing(self, lines: List[str], result: PEP8AnalysisResult) -> None:
        """
        Verifica espaçamento ao redor de operadores e após vírgulas.

        Args:
            lines: Linhas do código fonte
            result: Resultado a ser atualizado com violações
        """
        # Operadores que devem ter espaço ao redor
        binary_operators = [
            "==",
            "!=",
            "<=",
            ">=",
            "<",
            ">",
            "+=",
            "-=",
            "*=",
            "/=",
            "//=",
            "%=",
            "**=",
            "&=",
            "|=",
            "^=",
            ">>=",
            "<<=",
            "+",
            "-",
            "*",
            "/",
            "//",
            "%",
            "**",
            "&",
            "|",
            "^",
            "~",
            "<<",
            ">>",
        ]

        for line_num, line in enumerate(lines, start=1):
            # Ignorar linhas vazias, comentários e strings
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Verificar espaçamento ao redor de operadores
            # (simplificado - não considera strings e comentários)
            for op in binary_operators:
                # Padrão: operador sem espaço antes ou depois
                # Evitar falsos positivos em strings
                if op in line and not self._is_in_string(line, op):
                    # Verificar se há espaço adequado
                    pattern = rf"(?<!\s){re.escape(op)}(?!\s)|(?<!\s){re.escape(op)}(?=\s)|(?<=\s){re.escape(op)}(?!\s)"
                    if re.search(pattern, line):
                        # Encontrar posição aproximada
                        col = line.find(op) + 1
                        violation = PEP8Violation(
                            line_number=line_num,
                            column=col,
                            violation_type="SPACING",
                            message=f"Espaçamento incorreto ao redor do operador '{op}'",
                            code_snippet=line.strip()[:50] + "..."
                            if len(line.strip()) > 50
                            else line.strip(),
                            severity="WARNING",
                        )
                        result.spacing_violations.append(violation)
                        break  # Apenas uma violação por linha para evitar duplicatas

            # Verificar espaçamento após vírgulas
            # Padrão: vírgula não seguida de espaço (exceto no final da linha)
            comma_pattern = r",(?!\s)(?!$)"
            if re.search(comma_pattern, line) and not self._is_in_string(line, ","):
                match = re.search(comma_pattern, line)
                if match:
                    violation = PEP8Violation(
                        line_number=line_num,
                        column=match.start() + 1,
                        violation_type="SPACING",
                        message="Falta espaço após vírgula",
                        code_snippet=line.strip()[:50] + "..."
                        if len(line.strip()) > 50
                        else line.strip(),
                        severity="WARNING",
                    )
                    result.spacing_violations.append(violation)

    def _check_naming(self, tree: ast.AST, result: PEP8AnalysisResult) -> None:
        """
        Verifica nomenclatura de variáveis, funções e classes.

        Valida:
        - snake_case para funções e variáveis
        - PascalCase para classes
        - UPPER_SNAKE_CASE para constantes

        Args:
            tree: AST do código fonte
            result: Resultado a ser atualizado com violações
        """
        # Padrões de nomenclatura
        snake_case_pattern = re.compile(r"^[a-z_][a-z0-9_]*$")
        pascal_case_pattern = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
        upper_snake_case_pattern = re.compile(r"^[A-Z_][A-Z0-9_]*$")

        # Nomes especiais que devem ser ignorados
        special_names = {"_", "__"}
        magic_methods = re.compile(r"^__[a-z_]+__$")

        class NamingVisitor(ast.NodeVisitor):
            """Visitor para verificar nomenclatura no AST."""

            def __init__(self, checker_self):
                self.checker = checker_self
                self.result = result
                self.in_class = False

            def visit_ClassDef(self, node: ast.ClassDef) -> None:
                """Visita definição de classe."""
                # Verificar PascalCase para classes
                if not pascal_case_pattern.match(node.name):
                    violation = PEP8Violation(
                        line_number=node.lineno,
                        column=node.col_offset,
                        violation_type="NAMING",
                        message=f"Nome de classe '{node.name}' deve usar PascalCase",
                        code_snippet=f"class {node.name}",
                        severity="WARNING",
                    )
                    self.result.naming_violations.append(violation)

                # Visitar corpo da classe
                old_in_class = self.in_class
                self.in_class = True
                self.generic_visit(node)
                self.in_class = old_in_class

            def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
                """Visita definição de função."""
                # Ignorar métodos mágicos
                if magic_methods.match(node.name):
                    self.generic_visit(node)
                    return

                # Verificar snake_case para funções
                if not snake_case_pattern.match(node.name):
                    violation = PEP8Violation(
                        line_number=node.lineno,
                        column=node.col_offset,
                        violation_type="NAMING",
                        message=f"Nome de função '{node.name}' deve usar snake_case",
                        code_snippet=f"def {node.name}",
                        severity="WARNING",
                    )
                    self.result.naming_violations.append(violation)

                self.generic_visit(node)

            def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
                """Visita definição de função assíncrona."""
                # Ignorar métodos mágicos
                if magic_methods.match(node.name):
                    self.generic_visit(node)
                    return

                # Verificar snake_case para funções
                if not snake_case_pattern.match(node.name):
                    violation = PEP8Violation(
                        line_number=node.lineno,
                        column=node.col_offset,
                        violation_type="NAMING",
                        message=f"Nome de função assíncrona '{node.name}' deve usar snake_case",
                        code_snippet=f"async def {node.name}",
                        severity="WARNING",
                    )
                    self.result.naming_violations.append(violation)

                self.generic_visit(node)

            def visit_Assign(self, node: ast.Assign) -> None:
                """Visita atribuição de variável."""
                # Verificar cada target da atribuição
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        name = target.id

                        # Ignorar nomes especiais
                        if name in special_names or magic_methods.match(name):
                            continue

                        # Verificar se é constante (UPPER_SNAKE_CASE) ou variável (snake_case)
                        # Constantes são definidas no nível de módulo ou classe
                        is_constant = (
                            name.isupper() or "_" in name and name.replace("_", "").isupper()
                        )

                        if is_constant:
                            # Verificar UPPER_SNAKE_CASE para constantes
                            if not upper_snake_case_pattern.match(name):
                                violation = PEP8Violation(
                                    line_number=node.lineno,
                                    column=target.col_offset,
                                    violation_type="NAMING",
                                    message=f"Nome de constante '{name}' deve usar UPPER_SNAKE_CASE",
                                    code_snippet=f"{name} = ...",
                                    severity="WARNING",
                                )
                                self.result.naming_violations.append(violation)
                        else:
                            # Verificar snake_case para variáveis
                            if not snake_case_pattern.match(name):
                                violation = PEP8Violation(
                                    line_number=node.lineno,
                                    column=target.col_offset,
                                    violation_type="NAMING",
                                    message=f"Nome de variável '{name}' deve usar snake_case",
                                    code_snippet=f"{name} = ...",
                                    severity="WARNING",
                                )
                                self.result.naming_violations.append(violation)

                self.generic_visit(node)

            def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
                """Visita atribuição anotada."""
                if isinstance(node.target, ast.Name):
                    name = node.target.id

                    # Ignorar nomes especiais
                    if name in special_names or magic_methods.match(name):
                        self.generic_visit(node)
                        return

                    # Verificar se é constante ou variável
                    is_constant = name.isupper() or "_" in name and name.replace("_", "").isupper()

                    if is_constant:
                        # Verificar UPPER_SNAKE_CASE para constantes
                        if not upper_snake_case_pattern.match(name):
                            violation = PEP8Violation(
                                line_number=node.lineno,
                                column=node.target.col_offset,
                                violation_type="NAMING",
                                message=f"Nome de constante '{name}' deve usar UPPER_SNAKE_CASE",
                                code_snippet=f"{name}: ... = ...",
                                severity="WARNING",
                            )
                            self.result.naming_violations.append(violation)
                    else:
                        # Verificar snake_case para variáveis
                        if not snake_case_pattern.match(name):
                            violation = PEP8Violation(
                                line_number=node.lineno,
                                column=node.target.col_offset,
                                violation_type="NAMING",
                                message=f"Nome de variável '{name}' deve usar snake_case",
                                code_snippet=f"{name}: ... = ...",
                                severity="WARNING",
                            )
                            self.result.naming_violations.append(violation)

                self.generic_visit(node)

        # Executar visitor
        visitor = NamingVisitor(self)
        visitor.visit(tree)

    def _check_imports(
        self,
        tree: ast.AST,
        lines: List[str],  # pylint: disable=unused-argument
        result: PEP8AnalysisResult,
    ) -> None:
        """
        Verifica organização de imports conforme PEP 8.

        Valida:
        - Agrupamento (stdlib, third-party, local)
        - Ordenação alfabética dentro de grupos
        - Separação por linha em branco entre grupos

        Args:
            tree: AST do código fonte
            lines: Linhas do código fonte
            result: Resultado a ser atualizado com violações
        """
        # Módulos da biblioteca padrão Python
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
        }

        # Coletar todos os imports do AST
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    module_name = alias.name.split(".")[0]
                    imports.append(
                        {
                            "line": node.lineno,
                            "module": alias.name,
                            "base_module": module_name,
                            "type": "import",
                            "is_stdlib": module_name in stdlib_modules,
                            "is_relative": False,
                        }
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    module_name = node.module.split(".")[0]
                    is_relative = node.level > 0
                    imports.append(
                        {
                            "line": node.lineno,
                            "module": node.module,
                            "base_module": module_name if not is_relative else "",
                            "type": "from",
                            "is_stdlib": module_name in stdlib_modules
                            if not is_relative
                            else False,
                            "is_relative": is_relative,
                        }
                    )

        if not imports:
            return  # Sem imports para verificar

        # Ordenar imports por linha
        imports.sort(key=lambda x: x["line"])

        # Classificar imports em grupos
        stdlib_imports = []
        thirdparty_imports = []
        local_imports = []

        for imp in imports:
            if imp["is_relative"]:
                local_imports.append(imp)
            elif imp["is_stdlib"]:
                stdlib_imports.append(imp)
            else:
                thirdparty_imports.append(imp)

        # Verificar ordenação alfabética dentro de cada grupo
        def check_alphabetical_order(group, group_name):
            """Verifica se um grupo está ordenado alfabeticamente."""
            if len(group) <= 1:
                return

            for i in range(len(group) - 1):
                current = group[i]["module"]
                next_imp = group[i + 1]["module"]

                if current.lower() > next_imp.lower():
                    violation = PEP8Violation(
                        line_number=group[i + 1]["line"],
                        column=None,
                        violation_type="IMPORT_ORDER",
                        message=f"Imports {group_name} não estão ordenados alfabeticamente: "
                        f"'{next_imp}' deve vir antes de '{current}'",
                        severity="WARNING",
                    )
                    result.import_violations.append(violation)
                    break  # Apenas uma violação por grupo

        check_alphabetical_order(stdlib_imports, "da biblioteca padrão")
        check_alphabetical_order(thirdparty_imports, "de terceiros")
        check_alphabetical_order(local_imports, "locais")

        # Verificar agrupamento e separação por linhas em branco
        if len(imports) > 1:
            # Verificar se imports estão agrupados corretamente
            expected_order = []
            if stdlib_imports:
                expected_order.append(("stdlib", stdlib_imports))
            if thirdparty_imports:
                expected_order.append(("thirdparty", thirdparty_imports))
            if local_imports:
                expected_order.append(("local", local_imports))

            # Verificar se a ordem dos grupos está correta
            all_imports_ordered = []
            for _, group in expected_order:
                all_imports_ordered.extend(group)

            # Comparar com a ordem real
            for i, imp in enumerate(imports):
                if i < len(all_imports_ordered):
                    expected_imp = all_imports_ordered[i]
                    if imp["line"] != expected_imp["line"]:
                        # Imports não estão na ordem correta de grupos
                        violation = PEP8Violation(
                            line_number=imp["line"],
                            column=None,
                            violation_type="IMPORT_ORDER",
                            message="Imports não estão agrupados corretamente "
                            "(ordem: stdlib, third-party, local)",
                            severity="WARNING",
                        )
                        result.import_violations.append(violation)
                        break

            # Verificar separação por linhas em branco entre grupos
            if len(expected_order) > 1:
                for i in range(len(expected_order) - 1):
                    current_group = expected_order[i][1]
                    next_group = expected_order[i + 1][1]

                    if current_group and next_group:
                        last_line_current = current_group[-1]["line"]
                        first_line_next = next_group[0]["line"]

                        # Verificar se há linha em branco entre grupos
                        # (diferença de linhas deve ser > 1)
                        if first_line_next - last_line_current == 1:
                            violation = PEP8Violation(
                                line_number=first_line_next,
                                column=None,
                                violation_type="IMPORT_ORDER",
                                message=f"Falta linha em branco entre grupos de imports "
                                f"({expected_order[i][0]} e {expected_order[i + 1][0]})",
                                severity="WARNING",
                            )
                            result.import_violations.append(violation)

    def _is_in_string(self, line: str, substring: str) -> bool:
        """
        Verifica se uma substring está dentro de uma string literal.

        Args:
            line: Linha de código
            substring: Substring a verificar

        Returns:
            True se a substring está dentro de uma string, False caso contrário
        """
        # Simplificação: verificar se há aspas antes e depois
        # Não é perfeito, mas funciona para casos comuns
        pos = line.find(substring)
        if pos == -1:
            return False

        # Contar aspas antes da posição
        before = line[:pos]
        single_quotes = before.count("'") - before.count("\\'")
        double_quotes = before.count('"') - before.count('\\"')

        # Se número ímpar de aspas, está dentro de string
        return (single_quotes % 2 == 1) or (double_quotes % 2 == 1)

    def check_multiple(self, script_paths: List[Path | str]) -> List[PEP8AnalysisResult]:
        """
        Verifica conformidade PEP 8 de múltiplos scripts.

        Args:
            script_paths: Lista de caminhos de scripts a verificar

        Returns:
            Lista de PEP8AnalysisResult para cada script
        """
        results = []

        for script_path in script_paths:
            try:
                result = self.check_pep8(script_path)
                results.append(result)
            except (FileNotFoundError, SyntaxError) as e:
                # Criar resultado de erro para arquivos inacessíveis
                path = Path(script_path).resolve()
                violation = PEP8Violation(
                    line_number=0,
                    column=None,
                    violation_type="ERROR",
                    message=f"Erro ao analisar arquivo: {str(e)}",
                    severity="ERROR",
                )
                results.append(
                    PEP8AnalysisResult(path=path, is_compliant=False, violations=[violation])
                )

        return results

    def get_compliant_scripts(self, results: List[PEP8AnalysisResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts em conformidade com PEP 8.

        Args:
            results: Lista de resultados de análise

        Returns:
            Lista de paths de scripts conformes
        """
        return [result.path for result in results if result.is_compliant]

    def get_non_compliant_scripts(self, results: List[PEP8AnalysisResult]) -> List[Path]:
        """
        Filtra e retorna apenas os scripts não conformes com PEP 8.

        Args:
            results: Lista de resultados de análise

        Returns:
            Lista de paths de scripts não conformes
        """
        return [result.path for result in results if not result.is_compliant]

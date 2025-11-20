"""
PathValidator - Validação de Paths e Referências

Componente responsável pela validação de caminhos de arquivos referenciados
no código Python. Identifica strings que representam paths, verifica existência,
e detecta problemas de portabilidade.
"""

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Set, Tuple


@dataclass
class PathReference:
    """
    Representa uma referência a um path encontrada no código.

    Attributes:
        path_string: String do path encontrada
        line_number: Número da linha onde o path foi encontrado
        is_absolute: True se é um path absoluto
        context: Contexto onde o path foi encontrado (ex: 'open()', 'Path()')
        column_offset: Offset da coluna (se disponível)
    """
    path_string: str
    line_number: int
    is_absolute: bool
    context: str
    column_offset: Optional[int] = None

    def __str__(self) -> str:
        """Retorna representação legível da referência."""
        path_type = "absoluto" if self.is_absolute else "relativo"
        return f"Linha {self.line_number}: '{self.path_string}' ({path_type}) em {self.context}"


@dataclass
class PathIssue:
    """
    Representa um problema detectado com um path.

    Attributes:
        issue_type: Tipo do problema ('broken_reference', 'portability', 'inconsistent_separator')
        path_reference: Referência ao path problemático
        description: Descrição do problema
        suggestion: Sugestão de correção (se disponível)
    """
    issue_type: str
    path_reference: PathReference
    description: str
    suggestion: Optional[str] = None

    def __str__(self) -> str:
        """Retorna representação legível do problema."""
        result = f"[{self.issue_type}] {self.path_reference}\n  {self.description}"
        if self.suggestion:
            result += f"\n  Sugestão: {self.suggestion}"
        return result


@dataclass
class PathValidationResult:
    """
    Resultado da validação de paths de um script Python.

    Attributes:
        path: Caminho do script analisado
        path_references: Lista de todas as referências a paths encontradas
        issues: Lista de problemas detectados
        broken_references: Set de paths que não existem
        absolute_paths: Set de paths absolutos hardcoded
        inconsistent_separators: Set de paths com separadores inconsistentes
    """
    path: Path
    path_references: List[PathReference] = field(default_factory=list)
    issues: List[PathIssue] = field(default_factory=list)
    broken_references: Set[str] = field(default_factory=set)
    absolute_paths: Set[str] = field(default_factory=set)
    inconsistent_separators: Set[str] = field(default_factory=set)

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        result = f"{self.path}:\n"
        result += f"  Total de referências a paths: {len(self.path_references)}\n"
        result += f"  - Paths absolutos: {len(self.absolute_paths)}\n"
        result += f"  - Referências quebradas: {len(self.broken_references)}\n"
        result += f"  - Separadores inconsistentes: {len(self.inconsistent_separators)}\n"

        if self.issues:
            result += f"\n  ⚠ {len(self.issues)} problema(s) detectado(s):\n"
            for issue in self.issues[:5]:  # Mostrar apenas os primeiros 5
                result += f"    - {issue.issue_type} na linha {issue.path_reference.line_number}\n"
            if len(self.issues) > 5:
                result += f"    ... e mais {len(self.issues) - 5} problema(s)\n"

        return result


class PathValidator:
    """
    Validador de paths e referências em código Python.

    Identifica strings que representam paths, verifica existência de arquivos/diretórios,
    e detecta problemas de portabilidade como paths absolutos hardcoded e separadores
    inconsistentes.
    """

    # Padrões regex para detectar paths
    PATH_PATTERNS = [
        # Paths Unix/Linux: /path/to/file ou ./relative/path
        r'["\']([/.][\w\-./]+)["\']',
        # Paths Windows: C:\path\to\file ou .\relative\path
        r'["\']([A-Za-z]:\\[\w\-\\]+)["\']',
        r'["\'](\\.[\w\-\\]+)["\']',
        # Paths com extensões comuns
        r'["\']([^"\']+\.(py|txt|json|yaml|yml|xml|csv|log|md|rst|ini|cfg|conf))["\']',
    ]

    # Funções que tipicamente recebem paths como argumentos
    PATH_FUNCTIONS = {
        'open', 'Path', 'read', 'write', 'load', 'save',
        'exists', 'isfile', 'isdir', 'join', 'abspath',
        'relpath', 'dirname', 'basename', 'listdir',
        'makedirs', 'mkdir', 'remove', 'rmdir', 'rename',
        'copy', 'move', 'copyfile', 'copytree'
    }

    def __init__(self):
        """Inicializa o PathValidator."""
        self.compiled_patterns = [re.compile(pattern) for pattern in self.PATH_PATTERNS]

    def validate_paths(self, script_path: Path | str) -> PathValidationResult:
        """
        Valida todos os paths referenciados em um script Python.

        Identifica strings que representam paths, verifica existência,
        e detecta problemas de portabilidade.

        Args:
            script_path: Caminho do script Python a analisar

        Returns:
            PathValidationResult com resultado da validação

        Raises:
            FileNotFoundError: Se o arquivo não existe
            SyntaxError: Se o arquivo tem erros de sintaxe
        """
        path = Path(script_path).resolve()

        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        # Ler o código fonte
        with open(path, 'r', encoding='utf-8') as f:
            source_code = f.read()

        # Criar resultado
        result = PathValidationResult(path=path)

        # Identificar paths no código
        self._identify_paths(source_code, path, result)

        # Verificar existência dos paths
        self._check_path_existence(result, path.parent)

        # Detectar problemas de portabilidade
        self._detect_portability_issues(result)

        return result

    def _identify_paths(
        self,
        source_code: str,
        script_path: Path,
        result: PathValidationResult
    ) -> None:
        """
        Identifica todas as strings que representam paths no código.

        Usa regex para detectar padrões de path, identifica paths absolutos vs relativos,
        e extrai paths de chamadas de funções.

        Args:
            source_code: Código fonte do script
            script_path: Caminho do script sendo analisado
            result: PathValidationResult a ser atualizado
        """
        # Tentar fazer parsing do AST
        try:
            tree = ast.parse(source_code, filename=str(script_path))
            self._extract_paths_from_ast(tree, result)
        except SyntaxError:
            # Se houver erro de sintaxe, usar regex como fallback
            self._extract_paths_with_regex(source_code, result)

    def _extract_paths_from_ast(
        self,
        tree: ast.AST,
        result: PathValidationResult
    ) -> None:
        """
        Extrai paths de uma árvore AST.

        Percorre o AST buscando strings em contextos que tipicamente contêm paths
        (chamadas de funções como open(), Path(), etc).

        Args:
            tree: Árvore AST do código Python
            result: PathValidationResult a ser atualizado
        """
        for node in ast.walk(tree):
            # Procurar por chamadas de função
            if isinstance(node, ast.Call):
                self._extract_from_function_call(node, result)

            # Procurar por strings que parecem paths
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                self._check_string_for_path(node.value, node.lineno, "string literal", result)

    def _extract_from_function_call(
        self,
        node: ast.Call,
        result: PathValidationResult
    ) -> None:
        """
        Extrai paths de uma chamada de função.

        Verifica se a função é uma das funções conhecidas que recebem paths
        e extrai os argumentos string.

        Args:
            node: Nó AST da chamada de função
            result: PathValidationResult a ser atualizado
        """
        # Obter nome da função
        func_name = None
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

        # Verificar se é uma função que recebe paths
        if func_name and func_name in self.PATH_FUNCTIONS:
            context = f"{func_name}()"

            # Extrair argumentos string
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    self._add_path_reference(
                        arg.value,
                        arg.lineno,
                        context,
                        arg.col_offset,
                        result
                    )

    def _check_string_for_path(
        self,
        string_value: str,
        line_number: int,
        context: str,
        result: PathValidationResult
    ) -> None:
        """
        Verifica se uma string parece ser um path.

        Usa padrões regex para identificar strings que parecem paths.

        Args:
            string_value: Valor da string a verificar
            line_number: Número da linha
            context: Contexto onde a string foi encontrada
            result: PathValidationResult a ser atualizado
        """
        # Verificar se a string parece um path
        if self._looks_like_path(string_value):
            self._add_path_reference(
                string_value,
                line_number,
                context,
                None,
                result
            )

    def _looks_like_path(self, string_value: str) -> bool:
        """
        Verifica se uma string parece ser um path.

        Args:
            string_value: String a verificar

        Returns:
            True se parece um path, False caso contrário
        """
        # Verificar se contém separadores de diretório
        if '/' in string_value or '\\' in string_value:
            return True

        # Verificar se tem extensão de arquivo comum
        if '.' in string_value:
            ext = string_value.split('.')[-1].lower()
            common_extensions = {
                'py', 'txt', 'json', 'yaml', 'yml', 'xml', 'csv',
                'log', 'md', 'rst', 'ini', 'cfg', 'conf', 'toml'
            }
            if ext in common_extensions:
                return True

        return False

    def _extract_paths_with_regex(
        self,
        source_code: str,
        result: PathValidationResult
    ) -> None:
        """
        Extrai paths usando regex (fallback quando AST falha).

        Args:
            source_code: Código fonte do script
            result: PathValidationResult a ser atualizado
        """
        lines = source_code.split('\n')

        for line_num, line in enumerate(lines, start=1):
            for pattern in self.compiled_patterns:
                matches = pattern.finditer(line)
                for match in matches:
                    path_string = match.group(1)
                    self._add_path_reference(
                        path_string,
                        line_num,
                        "regex match",
                        match.start(),
                        result
                    )

    def _add_path_reference(
        self,
        path_string: str,
        line_number: int,
        context: str,
        column_offset: Optional[int],
        result: PathValidationResult
    ) -> None:
        """
        Adiciona uma referência de path ao resultado.

        Args:
            path_string: String do path
            line_number: Número da linha
            context: Contexto onde foi encontrado
            column_offset: Offset da coluna
            result: PathValidationResult a ser atualizado
        """
        # Verificar se é path absoluto
        is_absolute = self._is_absolute_path(path_string)

        # Criar referência
        reference = PathReference(
            path_string=path_string,
            line_number=line_number,
            is_absolute=is_absolute,
            context=context,
            column_offset=column_offset
        )

        result.path_references.append(reference)

        # Registrar paths absolutos
        if is_absolute:
            result.absolute_paths.add(path_string)

    def _is_absolute_path(self, path_string: str) -> bool:
        """
        Verifica se um path é absoluto.

        Args:
            path_string: String do path a verificar

        Returns:
            True se é absoluto, False se é relativo
        """
        # Path Unix/Linux absoluto: começa com /
        if path_string.startswith('/'):
            return True

        # Path Windows absoluto: C:\ ou similar
        if len(path_string) >= 3 and path_string[1] == ':' and path_string[2] in ('\\', '/'):
            return True

        return False

    def _check_path_existence(
        self,
        result: PathValidationResult,
        script_dir: Path
    ) -> None:
        """
        Verifica existência de arquivos/diretórios referenciados.

        Verifica existência usando Path.exists(), valida paths relativos
        ao diretório do script, e registra referências quebradas.

        Args:
            result: PathValidationResult a ser atualizado
            script_dir: Diretório do script sendo analisado
        """
        for reference in result.path_references:
            path_string = reference.path_string

            # Tentar resolver o path
            resolved_path = None

            if reference.is_absolute:
                # Path absoluto: verificar diretamente
                resolved_path = Path(path_string)
            else:
                # Path relativo: resolver relativamente ao diretório do script
                resolved_path = script_dir / path_string

            # Verificar se existe
            if resolved_path and not resolved_path.exists():
                # Registrar referência quebrada
                result.broken_references.add(path_string)

                # Criar issue
                issue = PathIssue(
                    issue_type="broken_reference",
                    path_reference=reference,
                    description=f"Path não existe: {resolved_path}",
                    suggestion="Verificar se o path está correto ou se o arquivo foi movido"
                )
                result.issues.append(issue)

    def _detect_portability_issues(self, result: PathValidationResult) -> None:
        """
        Detecta problemas de portabilidade em paths.

        Identifica paths absolutos hardcoded, detecta separadores inconsistentes (/ vs \\),
        e registra como problemas de portabilidade.

        Args:
            result: PathValidationResult a ser atualizado
        """
        for reference in result.path_references:
            path_string = reference.path_string

            # Detectar paths absolutos hardcoded
            if reference.is_absolute:
                issue = PathIssue(
                    issue_type="portability",
                    path_reference=reference,
                    description="Path absoluto hardcoded detectado - pode causar problemas de portabilidade",
                    suggestion="Considerar usar path relativo ou pathlib.Path"
                )
                result.issues.append(issue)

            # Detectar separadores inconsistentes
            has_forward_slash = '/' in path_string
            has_backslash = '\\' in path_string

            if has_forward_slash and has_backslash:
                # Mistura de separadores
                result.inconsistent_separators.add(path_string)

                issue = PathIssue(
                    issue_type="inconsistent_separator",
                    path_reference=reference,
                    description="Path usa separadores inconsistentes (/ e \\)",
                    suggestion="Usar pathlib.Path ou os.path.join para portabilidade"
                )
                result.issues.append(issue)

            elif has_backslash and not reference.is_absolute:
                # Backslash em path relativo (específico do Windows)
                result.inconsistent_separators.add(path_string)

                issue = PathIssue(
                    issue_type="inconsistent_separator",
                    path_reference=reference,
                    description="Path usa backslash (\\) - específico do Windows",
                    suggestion="Usar forward slash (/) ou pathlib.Path para portabilidade"
                )
                result.issues.append(issue)

    def validate_multiple(
        self,
        script_paths: List[Path | str]
    ) -> List[PathValidationResult]:
        """
        Valida paths em múltiplos scripts.

        Args:
            script_paths: Lista de caminhos de scripts a analisar

        Returns:
            Lista de PathValidationResult para cada script
        """
        results = []

        for script_path in script_paths:
            try:
                result = self.validate_paths(script_path)
                results.append(result)
            except (FileNotFoundError, SyntaxError) as e:
                # Criar resultado de erro
                path = Path(script_path).resolve()
                result = PathValidationResult(path=path)
                issue = PathIssue(
                    issue_type="validation_error",
                    path_reference=PathReference(
                        path_string=str(path),
                        line_number=0,
                        is_absolute=True,
                        context="file"
                    ),
                    description=f"Erro ao validar arquivo: {str(e)}",
                    suggestion=None
                )
                result.issues.append(issue)
                results.append(result)

        return results

    def get_scripts_with_issues(
        self,
        results: List[PathValidationResult]
    ) -> List[Path]:
        """
        Filtra e retorna apenas os scripts com problemas de path.

        Args:
            results: Lista de resultados de validação

        Returns:
            Lista de paths de scripts com problemas
        """
        return [result.path for result in results if result.issues]

    def get_scripts_with_broken_references(
        self,
        results: List[PathValidationResult]
    ) -> List[Path]:
        """
        Filtra e retorna apenas os scripts com referências quebradas.

        Args:
            results: Lista de resultados de validação

        Returns:
            Lista de paths de scripts com referências quebradas
        """
        return [result.path for result in results if result.broken_references]

    def get_scripts_with_portability_issues(
        self,
        results: List[PathValidationResult]
    ) -> List[Path]:
        """
        Filtra e retorna apenas os scripts com problemas de portabilidade.

        Args:
            results: Lista de resultados de validação

        Returns:
            Lista de paths de scripts com problemas de portabilidade
        """
        return [
            result.path for result in results
            if result.absolute_paths or result.inconsistent_separators
        ]

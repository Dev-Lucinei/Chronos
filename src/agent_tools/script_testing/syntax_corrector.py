"""
SyntaxCorrector - Correção Automática de Sintaxe e Formatação

Componente responsável pela correção automática de problemas de sintaxe e formatação
em scripts Python. Padroniza indentação, aspas, quebra de linhas longas e espaçamento.
"""

import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from .script_analyzer import ScriptAnalyzer


@dataclass
class SyntaxCorrectionAction:
    """
    Representa uma ação de correção de sintaxe a ser aplicada.

    Attributes:
        type: Tipo de correção (INDENTATION, QUOTES, LINE_LENGTH, SPACING)
        description: Descrição da correção
        file_path: Caminho do arquivo a ser corrigido
        line_number: Número da linha afetada
        original_code: Código original
        corrected_code: Código corrigido
        confidence: Nível de confiança da correção (0.0 a 1.0)
        applied: Se a correção foi aplicada
    """

    type: str
    description: str
    file_path: Path
    line_number: int
    original_code: str
    corrected_code: str
    confidence: float
    applied: bool = False

    def __str__(self) -> str:
        """Retorna representação legível da ação."""
        status = "✓ Aplicada" if self.applied else "○ Pendente"
        return (
            f"{status} [{self.type}] {self.file_path.name}:{self.line_number}\n"
            f"  {self.description}\n"
            f"  Confiança: {self.confidence:.0%}"
        )


@dataclass
class SyntaxCorrectionResult:
    """
    Resultado da correção de sintaxe de um script.

    Attributes:
        path: Caminho do arquivo corrigido
        corrections: Lista de correções aplicadas
        indentation_fixed: Número de linhas com indentação corrigida
        quotes_standardized: Número de strings com aspas padronizadas
        lines_broken: Número de linhas longas quebradas
        spacing_fixed: Número de linhas com espaçamento corrigido
        backup_created: Se um backup foi criado
        syntax_valid_after: Se a sintaxe permanece válida após correções
    """

    path: Path
    corrections: List[SyntaxCorrectionAction]
    indentation_fixed: int = 0
    quotes_standardized: int = 0
    lines_broken: int = 0
    spacing_fixed: int = 0
    backup_created: bool = False
    syntax_valid_after: bool = True

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        result = f"Correção de Sintaxe - {self.path.name}\n"
        result += "=" * 60 + "\n"
        result += f"  Linhas com indentação corrigida: {self.indentation_fixed}\n"
        result += f"  Strings com aspas padronizadas: {self.quotes_standardized}\n"
        result += f"  Linhas longas quebradas: {self.lines_broken}\n"
        result += f"  Linhas com espaçamento corrigido: {self.spacing_fixed}\n"
        result += f"  Backup criado: {'Sim' if self.backup_created else 'Não'}\n"
        result += (
            f"  Sintaxe válida após correções: {'Sim' if self.syntax_valid_after else 'Não'}\n"
        )

        if self.corrections:
            result += f"\nCorreções aplicadas ({len(self.corrections)}):\n"
            for correction in self.corrections:
                result += f"  - {correction.description}\n"

        return result


class SyntaxCorrector:
    """
    Corretor automático de sintaxe e formatação em scripts Python.

    Padroniza indentação (4 espaços), converte tabs para espaços,
    padroniza aspas, quebra linhas longas e ajusta espaçamento.
    """

    def __init__(self):
        """Inicializa o SyntaxCorrector."""
        self.script_analyzer = ScriptAnalyzer()
        self.indent_size = 4  # PEP 8: 4 espaços por nível
        self.max_line_length = 79  # PEP 8: 79 caracteres para código

    def correct_syntax(self, script_path: Path, backup: bool = True) -> SyntaxCorrectionResult:
        """
        Corrige problemas de sintaxe e formatação em um script Python.

        Executa todas as correções: indentação, aspas, linhas longas, espaçamento.

        Args:
            script_path: Caminho do script Python a corrigir
            backup: Se True, cria backup antes de aplicar correções

        Returns:
            SyntaxCorrectionResult com detalhes das correções aplicadas

        Raises:
            FileNotFoundError: Se o arquivo não existe
        """
        path = Path(script_path).resolve()

        # Verificar se o arquivo existe
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {path}")

        # Criar backup se solicitado
        backup_created = False
        if backup:
            backup_created = self._create_backup(path)

        # Ler código fonte
        with open(path, "r", encoding="utf-8") as f:
            original_code = f.read()

        # Lista de correções
        corrections = []
        corrected_code = original_code

        # Contadores
        indentation_fixed = 0
        quotes_standardized = 0
        lines_broken = 0
        spacing_fixed = 0

        # 1. Corrigir indentação
        corrected_code, indent_corrections = self._fix_indentation(path, corrected_code)
        corrections.extend(indent_corrections)
        indentation_fixed = len(indent_corrections)

        # 2. Padronizar aspas
        corrected_code, quote_corrections = self._standardize_quotes(path, corrected_code)
        corrections.extend(quote_corrections)
        quotes_standardized = len(quote_corrections)

        # 3. Quebrar linhas longas
        corrected_code, line_corrections = self._break_long_lines(path, corrected_code)
        corrections.extend(line_corrections)
        lines_broken = len(line_corrections)

        # 4. Ajustar espaçamento
        corrected_code, spacing_corrections = self._fix_spacing(path, corrected_code)
        corrections.extend(spacing_corrections)
        spacing_fixed = len(spacing_corrections)

        # 5. Escrever código corrigido
        with open(path, "w", encoding="utf-8") as f:
            f.write(corrected_code)

        # 6. Validar sintaxe após correções
        syntax_valid = self._validate_syntax(path)

        return SyntaxCorrectionResult(
            path=path,
            corrections=corrections,
            indentation_fixed=indentation_fixed,
            quotes_standardized=quotes_standardized,
            lines_broken=lines_broken,
            spacing_fixed=spacing_fixed,
            backup_created=backup_created,
            syntax_valid_after=syntax_valid,
        )

    def _fix_indentation(
        self, script_path: Path, source_code: str
    ) -> Tuple[str, List[SyntaxCorrectionAction]]:
        """
        Corrige indentação do código.

        Padroniza para 4 espaços por nível, converte tabs para espaços,
        corrige indentação inconsistente.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Tupla (código corrigido, lista de correções)
        """
        corrections = []
        lines = source_code.split("\n")
        corrected_lines = []

        for line_num, line in enumerate(lines, start=1):
            original_line = line

            # Converter tabs para espaços
            if "\t" in line:
                corrected_line = line.replace("\t", " " * self.indent_size)

                if corrected_line != original_line:
                    corrections.append(
                        SyntaxCorrectionAction(
                            type="INDENTATION",
                            description=f"Converter tabs para {self.indent_size} espaços",
                            file_path=script_path,
                            line_number=line_num,
                            original_code=original_line,
                            corrected_code=corrected_line,
                            confidence=1.0,
                            applied=True,
                        )
                    )
                    line = corrected_line

            # Padronizar indentação para múltiplos de 4
            if line and line[0] == " ":
                # Contar espaços no início
                leading_spaces = len(line) - len(line.lstrip(" "))

                # Se não é múltiplo de 4, ajustar
                if leading_spaces % self.indent_size != 0:
                    # Arredondar para o múltiplo de 4 mais próximo
                    correct_indent = (leading_spaces // self.indent_size) * self.indent_size
                    if leading_spaces % self.indent_size >= self.indent_size // 2:
                        correct_indent += self.indent_size

                    corrected_line = " " * correct_indent + line.lstrip(" ")

                    if corrected_line != line:
                        corrections.append(
                            SyntaxCorrectionAction(
                                type="INDENTATION",
                                description=f"Padronizar indentação para {self.indent_size} espaços por nível",
                                file_path=script_path,
                                line_number=line_num,
                                original_code=line,
                                corrected_code=corrected_line,
                                confidence=0.9,
                                applied=True,
                            )
                        )
                        line = corrected_line

            corrected_lines.append(line)

        return "\n".join(corrected_lines), corrections

    def _standardize_quotes(
        self, script_path: Path, source_code: str
    ) -> Tuple[str, List[SyntaxCorrectionAction]]:
        """
        Padroniza aspas no código.

        Padroniza para aspas simples, mantém aspas duplas quando necessário
        (strings com aspas simples, docstrings).

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Tupla (código corrigido, lista de correções)
        """
        corrections = []

        try:
            tree = ast.parse(source_code, filename=str(script_path))
        except SyntaxError:
            # Se há erro de sintaxe, não tentar corrigir aspas
            return source_code, corrections

        lines = source_code.split("\n")
        corrected_lines = lines.copy()

        # Percorrer nós do AST que contêm strings
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                # Pular docstrings (strings que são statements)
                if isinstance(
                    getattr(node, "parent", None), (ast.FunctionDef, ast.ClassDef, ast.Module)
                ):
                    continue

                line_num = node.lineno
                if line_num > len(lines):
                    continue

                line = lines[line_num - 1]
                string_value = node.value

                # Verificar se a string usa aspas duplas e não contém aspas simples
                if '"' in line and "'" not in string_value:
                    # Tentar substituir aspas duplas por simples
                    # Padrão: "string" -> 'string'
                    pattern = r'"([^"]*)"'

                    def replace_quotes(match):
                        content = match.group(1)
                        if "'" not in content:
                            return f"'{content}'"
                        return match.group(0)

                    corrected_line = re.sub(pattern, replace_quotes, line)

                    if corrected_line != line:
                        corrections.append(
                            SyntaxCorrectionAction(
                                type="QUOTES",
                                description="Padronizar para aspas simples",
                                file_path=script_path,
                                line_number=line_num,
                                original_code=line,
                                corrected_code=corrected_line,
                                confidence=0.85,
                                applied=True,
                            )
                        )
                        corrected_lines[line_num - 1] = corrected_line

        return "\n".join(corrected_lines), corrections

    def _break_long_lines(
        self, script_path: Path, source_code: str
    ) -> Tuple[str, List[SyntaxCorrectionAction]]:
        """
        Quebra linhas longas em múltiplas linhas.

        Detecta linhas com mais de 79 caracteres e quebra quando possível,
        mantendo legibilidade.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Tupla (código corrigido, lista de correções)
        """
        corrections = []
        lines = source_code.split("\n")
        corrected_lines = []

        for line_num, line in enumerate(lines, start=1):
            # Pular linhas de comentário e docstrings
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith('"""') or stripped.startswith("'''"):
                corrected_lines.append(line)
                continue

            # Verificar comprimento
            if len(line) > self.max_line_length:
                # Tentar quebrar a linha
                broken_lines = self._try_break_line(line)

                if broken_lines and len(broken_lines) > 1:
                    corrections.append(
                        SyntaxCorrectionAction(
                            type="LINE_LENGTH",
                            description=f"Quebrar linha longa ({len(line)} caracteres)",
                            file_path=script_path,
                            line_number=line_num,
                            original_code=line,
                            corrected_code="\n".join(broken_lines),
                            confidence=0.7,
                            applied=True,
                        )
                    )
                    corrected_lines.extend(broken_lines)
                else:
                    corrected_lines.append(line)
            else:
                corrected_lines.append(line)

        return "\n".join(corrected_lines), corrections

    def _try_break_line(self, line: str) -> Optional[List[str]]:
        """
        Tenta quebrar uma linha longa em múltiplas linhas.

        Args:
            line: Linha a quebrar

        Returns:
            Lista de linhas quebradas, ou None se não conseguir quebrar
        """
        # Obter indentação da linha
        indent = len(line) - len(line.lstrip())
        indent_str = " " * indent

        # Estratégia 1: Quebrar em vírgulas (listas, argumentos de função)
        if "," in line and "(" in line:
            # Encontrar posição do parêntese de abertura
            paren_pos = line.find("(")
            before_paren = line[: paren_pos + 1]
            inside_paren = line[paren_pos + 1 : line.rfind(")")]
            after_paren = line[line.rfind(")") :]

            # Quebrar por vírgulas
            parts = [p.strip() for p in inside_paren.split(",")]

            if len(parts) > 1:
                broken = [before_paren]
                for i, part in enumerate(parts):
                    if i < len(parts) - 1:
                        broken.append(indent_str + " " * 4 + part + ",")
                    else:
                        broken.append(indent_str + " " * 4 + part)
                broken.append(indent_str + after_paren)
                return broken

        # Estratégia 2: Quebrar em operadores lógicos
        for op in [" and ", " or "]:
            if op in line:
                parts = line.split(op)
                if len(parts) == 2:
                    return [
                        parts[0] + " \\",
                        indent_str + " " * 4 + op.strip() + " " + parts[1].strip(),
                    ]

        # Estratégia 3: Quebrar em operadores de comparação
        for op in [" == ", " != ", " <= ", " >= ", " < ", " > "]:
            if op in line:
                parts = line.split(op, 1)
                if len(parts) == 2:
                    return [
                        parts[0] + " \\",
                        indent_str + " " * 4 + op.strip() + " " + parts[1].strip(),
                    ]

        # Não conseguiu quebrar de forma segura
        return None

    def _fix_spacing(
        self, script_path: Path, source_code: str
    ) -> Tuple[str, List[SyntaxCorrectionAction]]:
        """
        Ajusta espaçamento no código.

        Adiciona/remove espaços ao redor de operadores e após vírgulas
        conforme PEP 8.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Tupla (código corrigido, lista de correções)
        """
        corrections = []
        lines = source_code.split("\n")
        corrected_lines = []

        for line_num, line in enumerate(lines, start=1):
            original_line = line
            corrected_line = line

            # Pular linhas de comentário e strings
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith('"""') or stripped.startswith("'''"):
                corrected_lines.append(line)
                continue

            # Regra 1: Espaço ao redor de operadores de atribuição
            # a=1 -> a = 1
            corrected_line = re.sub(r"(\w)=([^\s=])", r"\1 = \2", corrected_line)
            corrected_line = re.sub(r"([^\s=])=(\w)", r"\1 = \2", corrected_line)

            # Regra 2: Espaço ao redor de operadores aritméticos
            # a+b -> a + b (mas não em números como 1e+10)
            for op in ["+", "-", "*", "/", "%", "//"]:
                # Padrão mais abrangente que captura qualquer caractere não-espaço
                pattern = r"(\S)" + re.escape(op) + r"(\S)"
                replacement = r"\1 " + op + r" \2"
                # Aplicar múltiplas vezes para pegar casos como a+b+c
                prev_line = ""
                while prev_line != corrected_line:
                    prev_line = corrected_line
                    corrected_line = re.sub(pattern, replacement, corrected_line)

            # Regra 3: Espaço ao redor de operadores de comparação
            for op in ["==", "!=", "<=", ">=", "<", ">"]:
                pattern = r"(\S)" + re.escape(op) + r"(\S)"
                replacement = r"\1 " + op + r" \2"
                corrected_line = re.sub(pattern, replacement, corrected_line)

            # Regra 4: Espaço após vírgulas
            # a,b -> a, b
            corrected_line = re.sub(r",(\S)", r", \1", corrected_line)

            # Regra 5: Remover espaços múltiplos (exceto indentação)
            # Preservar indentação no início da linha
            indent = len(corrected_line) - len(corrected_line.lstrip())
            content = corrected_line[indent:]
            content = re.sub(r"  +", " ", content)
            corrected_line = corrected_line[:indent] + content

            if corrected_line != original_line:
                corrections.append(
                    SyntaxCorrectionAction(
                        type="SPACING",
                        description="Ajustar espaçamento conforme PEP 8",
                        file_path=script_path,
                        line_number=line_num,
                        original_code=original_line,
                        corrected_code=corrected_line,
                        confidence=0.9,
                        applied=True,
                    )
                )

            corrected_lines.append(corrected_line)

        return "\n".join(corrected_lines), corrections

    def _create_backup(self, file_path: Path) -> bool:
        """
        Cria backup de um arquivo.

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se backup foi criado com sucesso
        """
        try:
            backup_path = file_path.with_suffix(file_path.suffix + ".backup")
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            with open(backup_path, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except (IOError, OSError):
            return False

    def _validate_syntax(self, file_path: Path) -> bool:
        """
        Valida sintaxe de um arquivo Python.

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se sintaxe é válida
        """
        result = self.script_analyzer.analyze_syntax(file_path)
        return result.is_valid

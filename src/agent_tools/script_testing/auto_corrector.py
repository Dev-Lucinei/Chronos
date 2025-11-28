"""
AutoCorrector - Correção Automática de Imports

Componente responsável pela correção automática de problemas de imports em scripts Python.
Remove imports não utilizados, adiciona imports faltantes, organiza e ordena imports.
"""

import ast
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set, Optional, Tuple

from .script_analyzer import ScriptAnalyzer


@dataclass
class CorrectionAction:
    """
    Representa uma ação de correção a ser aplicada.

    Attributes:
        type: Tipo de correção (REMOVE_IMPORT, ADD_IMPORT, ORGANIZE_IMPORTS)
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
class ImportCorrectionResult:
    """
    Resultado da correção de imports de um script.

    Attributes:
        path: Caminho do arquivo corrigido
        corrections: Lista de correções aplicadas
        unused_imports_removed: Número de imports não utilizados removidos
        missing_imports_added: Número de imports faltantes adicionados
        imports_organized: Se os imports foram organizados
        backup_created: Se um backup foi criado
        syntax_valid_after: Se a sintaxe permanece válida após correções
    """

    path: Path
    corrections: List[CorrectionAction]
    unused_imports_removed: int = 0
    missing_imports_added: int = 0
    imports_organized: bool = False
    backup_created: bool = False
    syntax_valid_after: bool = True

    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        result = f"Correção de Imports - {self.path.name}\n"
        result += "=" * 60 + "\n"
        result += f"  Imports não utilizados removidos: {self.unused_imports_removed}\n"
        result += f"  Imports faltantes adicionados: {self.missing_imports_added}\n"
        result += f"  Imports organizados: {'Sim' if self.imports_organized else 'Não'}\n"
        result += f"  Backup criado: {'Sim' if self.backup_created else 'Não'}\n"
        result += (
            f"  Sintaxe válida após correções: {'Sim' if self.syntax_valid_after else 'Não'}\n"
        )

        if self.corrections:
            result += f"\nCorreções aplicadas ({len(self.corrections)}):\n"
            for correction in self.corrections:
                result += f"  - {correction.description}\n"

        return result


class AutoCorrector:
    """
    Corretor automático de imports em scripts Python.

    Analisa código Python, identifica problemas de imports e aplica correções
    automáticas seguindo as melhores práticas (PEP 8).
    """

    def __init__(self):
        """Inicializa o AutoCorrector."""
        self.script_analyzer = ScriptAnalyzer()

    def correct_imports(self, script_path: Path, backup: bool = True) -> ImportCorrectionResult:
        """
        Corrige problemas de imports em um script Python.

        Executa todas as correções: remove imports não utilizados, adiciona imports
        faltantes, organiza e ordena imports.

        Args:
            script_path: Caminho do script Python a corrigir
            backup: Se True, cria backup antes de aplicar correções

        Returns:
            ImportCorrectionResult com detalhes das correções aplicadas

        Raises:
            FileNotFoundError: Se o arquivo não existe
            SyntaxError: Se o arquivo tem erros de sintaxe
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

        # 1. Identificar imports não utilizados
        unused_imports = self._find_unused_imports(path, original_code)
        corrections.extend(unused_imports)

        # 2. Identificar imports faltantes
        missing_imports = self._find_missing_imports(path, original_code)
        corrections.extend(missing_imports)

        # 3. Aplicar correções
        corrected_code = original_code
        unused_removed = 0
        missing_added = 0

        # Remover imports não utilizados
        for correction in unused_imports:
            if correction.confidence >= 0.8:
                corrected_code = corrected_code.replace(
                    correction.original_code, correction.corrected_code
                )
                correction.applied = True
                unused_removed += 1

        # Adicionar imports faltantes
        for correction in missing_imports:
            if correction.confidence >= 0.8:
                corrected_code = self._add_import_to_code(corrected_code, correction.corrected_code)
                correction.applied = True
                missing_added += 1

        # 4. Organizar imports (apenas se houver imports no código)
        organize_correction = self._organize_imports(path, corrected_code)
        imports_organized = False
        if organize_correction:
            corrected_code = organize_correction.corrected_code
            organize_correction.applied = True
            corrections.append(organize_correction)
            imports_organized = True

        # 5. Escrever código corrigido
        with open(path, "w", encoding="utf-8") as f:
            f.write(corrected_code)

        # 6. Validar sintaxe após correções
        syntax_valid = self._validate_syntax(path)

        return ImportCorrectionResult(
            path=path,
            corrections=corrections,
            unused_imports_removed=unused_removed,
            missing_imports_added=missing_added,
            imports_organized=imports_organized,
            backup_created=backup_created,
            syntax_valid_after=syntax_valid,
        )

    def _find_unused_imports(self, script_path: Path, source_code: str) -> List[CorrectionAction]:
        """
        Identifica imports não utilizados no código.

        Analisa o AST para identificar nomes usados no código e compara
        com imports declarados.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Lista de CorrectionAction para remover imports não utilizados
        """
        corrections = []

        try:
            tree = ast.parse(source_code, filename=str(script_path))
        except SyntaxError:
            return corrections

        # Extrair imports
        imports = self._extract_imports_with_lines(tree, source_code)

        # Identificar nomes usados no código
        used_names = self._find_used_names(tree)

        # Verificar cada import
        for imp_info in imports:
            imp_stmt, line_num, line_text = imp_info

            if isinstance(imp_stmt, ast.Import):
                # import module [as alias]
                for alias in imp_stmt.names:
                    name_to_check = alias.asname if alias.asname else alias.name.split(".")[0]

                    if name_to_check not in used_names:
                        corrections.append(
                            CorrectionAction(
                                type="REMOVE_IMPORT",
                                description=f"Remover import não utilizado: {alias.name}",
                                file_path=script_path,
                                line_number=line_num,
                                original_code=line_text,
                                corrected_code="",
                                confidence=0.95,
                            )
                        )

            elif isinstance(imp_stmt, ast.ImportFrom):
                # from module import name [as alias]
                if imp_stmt.names[0].name == "*":
                    # from module import * - não remover (pode ser usado)
                    continue

                unused_names = []
                for alias in imp_stmt.names:
                    name_to_check = alias.asname if alias.asname else alias.name

                    if name_to_check not in used_names:
                        unused_names.append(alias.name)

                if unused_names and len(unused_names) == len(imp_stmt.names):
                    # Todos os nomes não são usados - remover linha inteira
                    corrections.append(
                        CorrectionAction(
                            type="REMOVE_IMPORT",
                            description=f"Remover import não utilizado: from {imp_stmt.module} import {', '.join(unused_names)}",
                            file_path=script_path,
                            line_number=line_num,
                            original_code=line_text,
                            corrected_code="",
                            confidence=0.95,
                        )
                    )

        return corrections

    def _find_missing_imports(self, script_path: Path, source_code: str) -> List[CorrectionAction]:
        """
        Identifica imports faltantes no código.

        Detecta nomes não definidos (NameError potenciais) e resolve
        o módulo correto para cada nome.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            Lista de CorrectionAction para adicionar imports faltantes
        """
        corrections = []

        try:
            tree = ast.parse(source_code, filename=str(script_path))
        except SyntaxError:
            return corrections

        # Identificar nomes usados mas não definidos
        undefined_names = self._find_undefined_names(tree)

        # Tentar resolver módulo para cada nome
        for name in undefined_names:
            module = self._resolve_module_for_name(name)

            if module:
                import_statement = f"import {module}"
                corrections.append(
                    CorrectionAction(
                        type="ADD_IMPORT",
                        description=f"Adicionar import faltante: {import_statement}",
                        file_path=script_path,
                        line_number=1,
                        original_code="",
                        corrected_code=import_statement,
                        confidence=0.7,
                    )
                )

        return corrections

    def _organize_imports(self, script_path: Path, source_code: str) -> Optional[CorrectionAction]:
        """
        Organiza e ordena imports seguindo PEP 8.

        Agrupa imports em: stdlib, third-party, local.
        Ordena alfabeticamente dentro de cada grupo.
        Separa grupos com linha em branco.

        Args:
            script_path: Caminho do script
            source_code: Código fonte do script

        Returns:
            CorrectionAction para organizar imports, ou None se não necessário
        """
        try:
            tree = ast.parse(source_code, filename=str(script_path))
        except SyntaxError:
            return None

        # Extrair imports
        imports = self._extract_imports_with_lines(tree, source_code)

        if not imports:
            return None

        # Classificar imports
        stdlib_imports = []
        third_party_imports = []
        local_imports = []

        for imp_stmt, _line_num, line_text in imports:
            if isinstance(imp_stmt, ast.ImportFrom) and imp_stmt.level > 0:
                # Import relativo - sempre local
                local_imports.append(line_text.strip())
            elif isinstance(imp_stmt, ast.Import):
                module_name = imp_stmt.names[0].name
                if self.script_analyzer._is_stdlib_module(module_name):
                    stdlib_imports.append(line_text.strip())
                elif self.script_analyzer._is_local_module(module_name, script_path):
                    local_imports.append(line_text.strip())
                else:
                    third_party_imports.append(line_text.strip())
            elif isinstance(imp_stmt, ast.ImportFrom):
                module_name = imp_stmt.module or ""
                if self.script_analyzer._is_stdlib_module(module_name):
                    stdlib_imports.append(line_text.strip())
                elif self.script_analyzer._is_local_module(module_name, script_path):
                    local_imports.append(line_text.strip())
                else:
                    third_party_imports.append(line_text.strip())

        # Ordenar cada grupo alfabeticamente
        stdlib_imports.sort()
        third_party_imports.sort()
        local_imports.sort()

        # Construir seção de imports organizada
        organized_imports = []

        if stdlib_imports:
            organized_imports.extend(stdlib_imports)

        if third_party_imports:
            if organized_imports:
                organized_imports.append("")  # Linha em branco
            organized_imports.extend(third_party_imports)

        if local_imports:
            if organized_imports:
                organized_imports.append("")  # Linha em branco
            organized_imports.extend(local_imports)

        # Substituir seção de imports no código
        new_imports_section = "\n".join(organized_imports) + "\n\n"

        # Encontrar onde termina a seção de imports
        lines = source_code.split("\n")
        import_end_line = 0

        for i, line in enumerate(lines):
            stripped = line.strip()
            if (
                stripped
                and not stripped.startswith("#")
                and not stripped.startswith('"""')
                and not stripped.startswith("'''")
            ):
                if not (stripped.startswith("import ") or stripped.startswith("from ")):
                    import_end_line = i
                    break

        # Remover imports antigos e adicionar novos
        original_imports = "\n".join(lines[:import_end_line])

        return CorrectionAction(
            type="ORGANIZE_IMPORTS",
            description="Organizar e ordenar imports (stdlib, third-party, local)",
            file_path=script_path,
            line_number=1,
            original_code=original_imports,
            corrected_code=new_imports_section.rstrip("\n"),
            confidence=0.9,
        )

    def _extract_imports_with_lines(
        self, tree: ast.AST, source_code: str
    ) -> List[Tuple[ast.stmt, int, str]]:
        """
        Extrai imports com números de linha e texto original.

        Args:
            tree: Árvore AST
            source_code: Código fonte

        Returns:
            Lista de tuplas (import_node, line_number, line_text)
        """
        imports = []
        lines = source_code.split("\n")

        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                line_num = node.lineno
                line_text = lines[line_num - 1] if line_num <= len(lines) else ""
                imports.append((node, line_num, line_text))

        return imports

    def _find_used_names(self, tree: ast.AST) -> Set[str]:
        """
        Identifica todos os nomes usados no código.

        Args:
            tree: Árvore AST

        Returns:
            Conjunto de nomes usados
        """
        used_names = set()

        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                # Para atributos como 'module.function', adicionar 'module'
                if isinstance(node.value, ast.Name):
                    used_names.add(node.value.id)

        return used_names

    def _find_undefined_names(self, tree: ast.AST) -> Set[str]:
        """
        Identifica nomes usados mas não definidos no código.

        Args:
            tree: Árvore AST

        Returns:
            Conjunto de nomes não definidos
        """
        used_names = set()
        defined_names = set()

        for node in ast.walk(tree):
            # Nomes usados
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used_names.add(node.id)

            # Nomes definidos
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                defined_names.add(node.id)
            elif isinstance(node, ast.FunctionDef):
                defined_names.add(node.name)
            elif isinstance(node, ast.ClassDef):
                defined_names.add(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name.split(".")[0]
                    defined_names.add(name)
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    name = alias.asname if alias.asname else alias.name
                    defined_names.add(name)

        # Nomes não definidos = usados - definidos - builtins
        builtins = set(dir(__builtins__))
        undefined = used_names - defined_names - builtins

        return undefined

    def _resolve_module_for_name(self, name: str) -> Optional[str]:
        """
        Resolve o módulo correto para um nome não definido.

        Tenta identificar de qual módulo um nome deve ser importado.

        Args:
            name: Nome não definido

        Returns:
            Nome do módulo, ou None se não conseguir resolver
        """
        # Mapeamento de nomes comuns para módulos
        common_imports = {
            "Path": "pathlib",
            "datetime": "datetime",
            "timedelta": "datetime",
            "defaultdict": "collections",
            "Counter": "collections",
            "OrderedDict": "collections",
            "namedtuple": "collections",
            "dataclass": "dataclasses",
            "field": "dataclasses",
            "List": "typing",
            "Dict": "typing",
            "Set": "typing",
            "Tuple": "typing",
            "Optional": "typing",
            "Union": "typing",
            "Any": "typing",
            "Callable": "typing",
            "re": "re",
            "json": "json",
            "os": "os",
            "sys": "sys",
            "subprocess": "subprocess",
            "argparse": "argparse",
        }

        return common_imports.get(name)

    def _add_import_to_code(self, source_code: str, import_statement: str) -> str:
        """
        Adiciona um import ao código na posição apropriada.

        Args:
            source_code: Código fonte
            import_statement: Statement de import a adicionar

        Returns:
            Código com import adicionado
        """
        lines = source_code.split("\n")

        # Encontrar onde adicionar o import (após outros imports ou no início)
        insert_position = 0

        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith("import ") or stripped.startswith("from "):
                insert_position = i + 1
            elif stripped and not stripped.startswith("#"):
                break

        # Inserir import
        lines.insert(insert_position, import_statement)

        return "\n".join(lines)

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

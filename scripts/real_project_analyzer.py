#!/usr/bin/env python3
"""Analisador real de scripts do projeto K@-75 - ignora dependências externas."""

import ast
import sys
import subprocess
import importlib.util
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set, Tuple


class ProjectAnalyzer:
    """Analisador focado apenas nos scripts do projeto."""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.project_files = []
        self.external_deps = set()
        self.internal_modules = set()

        # Diretórios a ignorar
        self.ignore_dirs = {
            "__pycache__",
            ".git",
            ".vscode",
            "node_modules",
            "venv",
            "env",
            ".env",
            "build",
            "dist",
            ".pytest_cache",
            ".kiro",  # Ignorar specs também
        }

        # Bibliotecas padrão do Python (principais)
        self.stdlib_modules = {
            "os",
            "sys",
            "pathlib",
            "datetime",
            "json",
            "ast",
            "collections",
            "typing",
            "dataclasses",
            "enum",
            "tempfile",
            "shutil",
            "unittest",
            "importlib",
            "re",
            "math",
            "time",
            "hashlib",
            "subprocess",
            "argparse",
            "logging",
            "configparser",
            "sqlite3",
            "csv",
            "xml",
            "urllib",
            "http",
            "email",
            "base64",
            "pickle",
            "copy",
            "itertools",
            "functools",
            "operator",
            "random",
            "string",
            "textwrap",
            "io",
            "threading",
            "multiprocessing",
            "concurrent",
            "asyncio",
            "socket",
            "ssl",
        }

    def discover_project_files(self) -> List[Path]:
        """Descobrir apenas arquivos Python do projeto (não dependências)."""
        project_files = []

        for py_file in self.project_root.rglob("*.py"):
            # Verificar se está em diretório ignorado
            if any(ignore_dir in py_file.parts for ignore_dir in self.ignore_dirs):
                continue

            # Verificar se é arquivo do projeto (não biblioteca externa)
            if self._is_project_file(py_file):
                project_files.append(py_file)
                # Registrar como módulo interno
                rel_path = py_file.relative_to(self.project_root)
                module_name = str(rel_path.with_suffix("")).replace("/", ".").replace("\\", ".")
                self.internal_modules.add(module_name)

        self.project_files = project_files
        return project_files

    def _is_project_file(self, file_path: Path) -> bool:
        """Verificar se arquivo é do projeto (não dependência externa)."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Arquivos muito pequenos provavelmente são __init__.py vazios
            if len(content.strip()) < 10:
                return True

            # Verificar se tem características de código do projeto
            project_indicators = [
                "def ",
                "class ",
                "if __name__",
                "#!/usr/bin/env python",
                "# -*- coding:",
                "from pathlib import Path",
                "import os",
            ]

            # Se tem pelo menos um indicador, é provavelmente do projeto
            return any(indicator in content for indicator in project_indicators)

        except Exception:
            return False

    def analyze_file(self, file_path: Path) -> Dict:
        """Analisar um arquivo Python do projeto."""
        result = {
            "path": str(file_path),
            "relative_path": str(file_path.relative_to(self.project_root)),
            "syntax_errors": [],
            "runtime_errors": [],
            "missing_imports": [],
            "unused_imports": [],
            "code_issues": [],
            "metrics": {"lines": 0, "functions": 0, "classes": 0, "complexity": 0},
            "imports": {"stdlib": [], "external": [], "internal": [], "unknown": []},
        }

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Contar linhas de código (não vazias)
            lines = [line for line in content.split("\n") if line.strip()]
            result["metrics"]["lines"] = len(lines)

            # Análise AST
            try:
                tree = ast.parse(content)
                self._analyze_ast(tree, result)

                # Verificar imports
                self._check_imports(tree, result, file_path)

                # Verificar problemas de código
                self._check_code_issues(tree, result, content)

            except SyntaxError as e:
                result["syntax_errors"].append(
                    {
                        "line": e.lineno or 0,
                        "column": e.offset or 0,
                        "message": str(e.msg),
                        "text": e.text or "",
                    }
                )

            # Tentar executar verificações de runtime
            self._check_runtime_issues(file_path, result)

        except Exception as e:
            result["runtime_errors"].append({"type": "file_read_error", "message": str(e)})

        return result

    def _analyze_ast(self, tree: ast.AST, result: Dict):
        """Analisar AST para métricas e estrutura."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                result["metrics"]["functions"] += 1
                # Calcular complexidade ciclomática básica
                complexity = self._calculate_complexity(node)
                result["metrics"]["complexity"] += complexity

            elif isinstance(node, ast.ClassDef):
                result["metrics"]["classes"] += 1

    def _calculate_complexity(self, node: ast.FunctionDef) -> int:
        """Calcular complexidade ciclomática básica."""
        complexity = 1  # Base

        for child in ast.walk(node):
            if isinstance(
                child, (ast.If, ast.While, ast.For, ast.Try, ast.ExceptHandler, ast.With)
            ):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        return complexity

    def _check_imports(self, tree: ast.AST, result: Dict, file_path: Path):
        """Verificar e categorizar imports."""
        imported_names = set()
        used_names = set()

        # Coletar imports
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_names.add(alias.name)
                    self._categorize_import(alias.name, result)

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported_names.add(node.module)
                    self._categorize_import(node.module, result)

                    for alias in node.names:
                        if alias.name != "*":
                            imported_names.add(f"{node.module}.{alias.name}")

            elif isinstance(node, ast.Name):
                used_names.add(node.id)
            elif isinstance(node, ast.Attribute):
                if isinstance(node.value, ast.Name):
                    used_names.add(node.value.id)

        # Verificar imports não utilizados (básico)
        for imp in imported_names:
            base_name = imp.split(".")[0]
            if base_name not in used_names and base_name not in ["os", "sys"]:
                result["unused_imports"].append(imp)

    def _categorize_import(self, module_name: str, result: Dict):
        """Categorizar import como stdlib, externo ou interno."""
        base_module = module_name.split(".")[0]

        if base_module in self.stdlib_modules:
            result["imports"]["stdlib"].append(module_name)
        elif any(module_name.startswith(internal) for internal in self.internal_modules):
            result["imports"]["internal"].append(module_name)
        elif self._is_external_package(base_module):
            result["imports"]["external"].append(module_name)
            self.external_deps.add(base_module)
        else:
            result["imports"]["unknown"].append(module_name)

    def _is_external_package(self, module_name: str) -> bool:
        """Verificar se é pacote externo instalado."""
        try:
            spec = importlib.util.find_spec(module_name)
            if spec and spec.origin:
                # Se está em site-packages, é externo
                return "site-packages" in spec.origin
        except (ImportError, ModuleNotFoundError, ValueError):
            pass
        return False

    def _check_code_issues(self, tree: ast.AST, result: Dict, content: str):
        """Verificar problemas de qualidade de código."""
        lines = content.split("\n")

        for i, line in enumerate(lines, 1):
            # Linhas muito longas
            if len(line) > 120:
                result["code_issues"].append(
                    {
                        "type": "line_too_long",
                        "line": i,
                        "message": f"Linha muito longa ({len(line)} caracteres)",
                    }
                )

            # TODO comments
            if "TODO" in line or "FIXME" in line:
                result["code_issues"].append(
                    {
                        "type": "todo_comment",
                        "line": i,
                        "message": "Comentário TODO/FIXME encontrado",
                    }
                )

        # Verificar funções sem docstring
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not ast.get_docstring(node) and not node.name.startswith("_"):
                    result["code_issues"].append(
                        {
                            "type": "missing_docstring",
                            "line": node.lineno,
                            "message": f"Função {node.name} sem docstring",
                        }
                    )

    def _check_runtime_issues(self, file_path: Path, result: Dict):
        """Verificar problemas de runtime (execução controlada)."""
        try:
            # Tentar compilar o arquivo
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            compile(content, str(file_path), "exec")

        except SyntaxError:
            # Já capturado na análise AST
            pass
        except Exception as e:
            result["runtime_errors"].append({"type": "compilation_error", "message": str(e)})

    def analyze_project(self) -> Dict:
        """Analisar todo o projeto."""
        print("Descobrindo arquivos do projeto...")
        project_files = self.discover_project_files()

        print(f"Encontrados {len(project_files)} arquivos do projeto")
        print("Analisando arquivos...")

        results = []
        for file_path in project_files:
            print(f"  Analisando: {file_path.relative_to(self.project_root)}")
            result = self.analyze_file(file_path)
            results.append(result)

        return self._generate_summary(results)

    def _generate_summary(self, results: List[Dict]) -> Dict:
        """Gerar resumo da análise."""
        summary = {
            "project_info": {
                "root": str(self.project_root),
                "total_files": len(results),
                "analyzed_files": len([r for r in results if not r["syntax_errors"]]),
            },
            "error_summary": {
                "syntax_errors": sum(len(r["syntax_errors"]) for r in results),
                "runtime_errors": sum(len(r["runtime_errors"]) for r in results),
                "code_issues": sum(len(r["code_issues"]) for r in results),
                "files_with_errors": len(
                    [r for r in results if r["syntax_errors"] or r["runtime_errors"]]
                ),
            },
            "code_metrics": {
                "total_lines": sum(r["metrics"]["lines"] for r in results),
                "total_functions": sum(r["metrics"]["functions"] for r in results),
                "total_classes": sum(r["metrics"]["classes"] for r in results),
                "avg_complexity": sum(r["metrics"]["complexity"] for r in results)
                / max(1, sum(r["metrics"]["functions"] for r in results)),
            },
            "dependencies": {
                "external_packages": sorted(list(self.external_deps)),
                "total_external": len(self.external_deps),
            },
            "file_results": results,
        }

        # Calcular score de qualidade
        total_issues = (
            summary["error_summary"]["syntax_errors"] + summary["error_summary"]["runtime_errors"]
        )
        total_files = summary["project_info"]["total_files"]

        if total_files > 0:
            error_rate = total_issues / total_files
            quality_score = max(0, 100 - (error_rate * 20))  # Penalizar erros
            summary["quality_score"] = round(quality_score, 1)
        else:
            summary["quality_score"] = 0

        return summary


def main():
    """Executar análise real do projeto."""
    project_root = Path(__file__).parent

    print("=" * 70)
    print("ANÁLISE REAL DO PROJETO K@-75")
    print("=" * 70)
    print(f"Projeto: {project_root}")
    print("Ignorando dependências externas e bibliotecas...")
    print()

    analyzer = ProjectAnalyzer(str(project_root))
    summary = analyzer.analyze_project()

    # Exibir resultados
    print("\n" + "=" * 70)
    print("RESULTADOS DA ANÁLISE")
    print("=" * 70)

    info = summary["project_info"]
    errors = summary["error_summary"]
    metrics = summary["code_metrics"]
    deps = summary["dependencies"]

    print(f"Arquivos do projeto analisados: {info['total_files']}")
    print(f"Arquivos com análise bem-sucedida: {info['analyzed_files']}")
    print(f"Score de qualidade: {summary['quality_score']}/100")
    print()

    print("ERROS ENCONTRADOS:")
    print(f"  - Erros de sintaxe: {errors['syntax_errors']}")
    print(f"  - Erros de runtime: {errors['runtime_errors']}")
    print(f"  - Problemas de código: {errors['code_issues']}")
    print(f"  - Arquivos com erros: {errors['files_with_errors']}")
    print()

    print("MÉTRICAS DE CÓDIGO:")
    print(f"  - Total de linhas: {metrics['total_lines']}")
    print(f"  - Total de funções: {metrics['total_functions']}")
    print(f"  - Total de classes: {metrics['total_classes']}")
    print(f"  - Complexidade média: {metrics['avg_complexity']:.1f}")
    print()

    if deps["external_packages"]:
        print("DEPENDÊNCIAS EXTERNAS:")
        for dep in deps["external_packages"]:
            print(f"  - {dep}")
        print()

    # Mostrar arquivos com problemas
    problem_files = [
        r for r in summary["file_results"] if r["syntax_errors"] or r["runtime_errors"]
    ]

    if problem_files:
        print("ARQUIVOS COM PROBLEMAS:")
        for result in problem_files:
            print(f"\n  📁 {result['relative_path']}")

            for error in result["syntax_errors"]:
                print(f"    ❌ SINTAXE (linha {error['line']}): {error['message']}")

            for error in result["runtime_errors"]:
                print(f"    ⚠️  RUNTIME: {error['message']}")

    # Salvar relatório detalhado
    report_file = project_root / "real_analysis_report.json"
    try:
        import json

        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(summary, f, indent=2, default=str, ensure_ascii=False)
        print(f"\n📄 Relatório detalhado salvo em: {report_file}")
    except Exception as e:
        print(f"\n⚠️  Erro ao salvar relatório: {e}")

    print("\n✅ Análise real concluída!")

    # Retornar código de saída baseado nos erros
    return 1 if errors["syntax_errors"] > 0 or errors["runtime_errors"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""
Sistema de Análise Arquitetural e Validação de Padrões
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Any, Set
from dataclasses import dataclass


@dataclass
class ArchitectureViolation:
    file_path: str
    line_number: int
    violation_type: str
    description: str
    severity: str  # 'critical', 'warning', 'info'


class ArchitectureAnalyzer:
    """Analisa conformidade com padrões arquiteturais (MVP, Clean Arch)."""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.violations: List[ArchitectureViolation] = []

    def analyze(self) -> Dict[str, Any]:
        """Executa análise arquitetural completa."""
        python_files = list(self.project_root.rglob("*.py"))

        for file_path in python_files:
            if "venv" in str(file_path) or "tests" in str(file_path):
                continue

            self._analyze_file(file_path)

        return self._generate_report()

    def _analyze_file(self, file_path: Path):
        """Analisa um único arquivo em busca de violações."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            tree = ast.parse(content)

            # Identificar camada/componente do arquivo
            component_type = self._identify_component_type(file_path)

            # Verificar importações proibidas
            self._check_imports(file_path, tree, component_type)

            # Verificar violações de SRP (heurística simples)
            self._check_srp(file_path, tree)

        except Exception as e:
            # Silently skip files with parsing errors
            pass

    def _identify_component_type(self, file_path: Path) -> str:
        """Identifica o tipo de componente baseado no caminho."""
        path_str = str(file_path).replace("\\", "/")

        if "core/view" in path_str or "gui/" in path_str:
            return "view"
        elif "core/agent_presenter" in path_str or "presenter" in path_str:
            return "presenter"
        elif "core/state" in path_str or "models" in path_str:
            return "model"
        elif "core/" in path_str:
            return "core"
        elif "tools/" in path_str:
            return "tool"
        elif "api/" in path_str:
            return "infrastructure"

        return "unknown"

    def _check_imports(self, file_path: Path, tree: ast.AST, component_type: str):
        """Verifica regras de importação baseadas no padrão MVP e Clean Arch."""

        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                module_name = ""
                if isinstance(node, ast.Import):
                    for name in node.names:
                        module_name = name.name
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        module_name = node.module

                # Regras MVP
                if component_type == "model":
                    # Model não deve importar View ou Presenter
                    if "view" in module_name or "presenter" in module_name:
                        self.violations.append(
                            ArchitectureViolation(
                                str(file_path),
                                node.lineno,
                                "MVP_VIOLATION",
                                f"Model importando camada superior: {module_name}",
                                "critical",
                            )
                        )

                elif component_type == "view":
                    # View não deve importar Presenter (idealmente) ou Model (dependendo da rigidez)
                    # No MVP passivo, View não conhece Presenter.
                    if "presenter" in module_name:
                        self.violations.append(
                            ArchitectureViolation(
                                str(file_path),
                                node.lineno,
                                "MVP_VIOLATION",
                                f"View importando Presenter diretamente: {module_name}",
                                "warning",
                            )
                        )

                # Regras Clean Architecture / Layering
                if component_type == "core":
                    # Core não deve depender de implementações concretas de ferramentas (DIP)
                    if "tools." in module_name and "interface" not in module_name:
                        self.violations.append(
                            ArchitectureViolation(
                                str(file_path),
                                node.lineno,
                                "DIP_VIOLATION",
                                f"Core dependendo de implementação concreta de ferramenta: {module_name}",
                                "warning",
                            )
                        )

                if component_type == "domain" or component_type == "model":
                    # Domínio não deve depender de Infraestrutura
                    if "api" in module_name or "infrastructure" in module_name:
                        self.violations.append(
                            ArchitectureViolation(
                                str(file_path),
                                node.lineno,
                                "CLEAN_ARCH_VIOLATION",
                                f"Domínio/Model dependendo de Infraestrutura: {module_name}",
                                "critical",
                            )
                        )

    def _check_srp(self, file_path: Path, tree: ast.AST):
        """Verifica violações de Responsabilidade Única (SRP)."""
        # Heurística: Classes com muitos métodos públicos ou misturando responsabilidades

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                public_methods = [m for m in methods if not m.name.startswith("_")]

                if len(public_methods) > 15:
                    self.violations.append(
                        ArchitectureViolation(
                            str(file_path),
                            node.lineno,
                            "SRP_VIOLATION",
                            f"Classe {node.name} tem muitos métodos públicos ({len(public_methods)}). Possível God Class.",
                            "warning",
                        )
                    )

                # Verificar mistura de I/O com Lógica (exemplo simples)
                has_print = False
                has_logic = False

                for method in methods:
                    for subnode in ast.walk(method):
                        if (
                            isinstance(subnode, ast.Call)
                            and isinstance(subnode.func, ast.Name)
                            and subnode.func.id == "print"
                        ):
                            has_print = True
                        if isinstance(subnode, (ast.If, ast.For, ast.While)):
                            has_logic = True

                if has_print and has_logic and len(methods) > 5:
                    self.violations.append(
                        ArchitectureViolation(
                            str(file_path),
                            node.lineno,
                            "SRP_VIOLATION",
                            f"Classe {node.name} parece misturar Lógica de Negócio com I/O (print).",
                            "info",
                        )
                    )

    def _generate_report(self) -> Dict[str, Any]:
        """Gera relatório final."""
        critical = [v for v in self.violations if v.severity == "critical"]
        warning = [v for v in self.violations if v.severity == "warning"]

        score = 100 - (len(critical) * 5) - (len(warning) * 1)
        score = max(0, score)

        return {
            "architecture_score": score,
            "total_violations": len(self.violations),
            "critical_violations": len(critical),
            "warning_violations": len(warning),
            "violations": [vars(v) for v in self.violations],
        }


if __name__ == "__main__":
    analyzer = ArchitectureAnalyzer("src/agent_tools")
    report = analyzer.analyze()
    print(f"Architecture Score: {report['architecture_score']}")
    print(f"Critical Violations: {report['critical_violations']}")

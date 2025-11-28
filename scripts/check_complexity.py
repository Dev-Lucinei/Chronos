#!/usr/bin/env python3
"""
Script de verificação de complexidade de código.

Este script analisa a complexidade ciclomática e cognitiva do código Python,
gerando relatórios e retornando código de erro se os limites forem excedidos.

Limites configurados:
- Complexidade ciclomática: 10
- Complexidade cognitiva: 15 (aproximada pela complexidade ciclomática)
"""

import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, List
from dataclasses import dataclass, asdict


@dataclass
class ComplexityIssue:
    """Representa um problema de complexidade encontrado."""

    file: str
    function: str
    line: int
    complexity: int
    rank: str
    limit_exceeded: str


@dataclass
class ComplexityReport:
    """Relatório de complexidade do projeto."""

    total_blocks: int
    average_complexity: float
    issues: List[ComplexityIssue]
    files_analyzed: int
    passed: bool

    def to_dict(self) -> Dict:
        """Converte o relatório para dicionário."""
        return {
            "total_blocks": self.total_blocks,
            "average_complexity": self.average_complexity,
            "issues": [asdict(issue) for issue in self.issues],
            "files_analyzed": self.files_analyzed,
            "passed": self.passed,
        }


class ComplexityChecker:
    """Verificador de complexidade de código."""

    def __init__(self, cyclomatic_limit: int = 10, cognitive_limit: int = 15):
        """
        Inicializa o verificador de complexidade.

        Args:
            cyclomatic_limit: Limite de complexidade ciclomática
            cognitive_limit: Limite de complexidade cognitiva (aproximado)
        """
        self.cyclomatic_limit = cyclomatic_limit
        self.cognitive_limit = cognitive_limit

    def check_directory(self, directory: str) -> ComplexityReport:
        """
        Verifica a complexidade de todos os arquivos Python em um diretório.

        Args:
            directory: Caminho do diretório a ser analisado

        Returns:
            ComplexityReport com os resultados da análise
        """
        try:
            # Executar radon cc com formato JSON
            result = subprocess.run(
                ["radon", "cc", directory, "-j", "-a"], capture_output=True, text=True, check=False
            )

            if result.returncode != 0 and not result.stdout:
                print(f"Erro ao executar radon: {result.stderr}", file=sys.stderr)
                return ComplexityReport(0, 0.0, [], 0, False)

            # Parse do resultado JSON
            data = json.loads(result.stdout) if result.stdout else {}

            return self._analyze_results(data)

        except FileNotFoundError:
            msg = "Erro: radon não está instalado. Execute: pip install radon"
            print(msg, file=sys.stderr)
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Erro ao parsear resultado do radon: {e}", file=sys.stderr)
            return ComplexityReport(0, 0.0, [], 0, False)

    def _analyze_results(self, data: Dict) -> ComplexityReport:
        """
        Analisa os resultados do radon e identifica problemas.

        Args:
            data: Dados JSON retornados pelo radon

        Returns:
            ComplexityReport com análise completa
        """
        issues = []
        total_blocks = 0
        total_complexity = 0.0
        files_analyzed = len(data)

        for file_path, blocks in data.items():
            if not blocks:
                continue

            for block in blocks:
                total_blocks += 1
                complexity = block.get("complexity", 0)
                total_complexity += complexity

                # Verificar se excede o limite ciclomático
                if complexity > self.cyclomatic_limit:
                    issues.append(
                        ComplexityIssue(
                            file=file_path,
                            function=block.get("name", "unknown"),
                            line=block.get("lineno", 0),
                            complexity=complexity,
                            rank=block.get("rank", "F"),
                            limit_exceeded="cyclomatic",
                        )
                    )
                # Verificar se excede o limite cognitivo (aproximado)
                elif complexity > self.cognitive_limit:
                    issues.append(
                        ComplexityIssue(
                            file=file_path,
                            function=block.get("name", "unknown"),
                            line=block.get("lineno", 0),
                            complexity=complexity,
                            rank=block.get("rank", "F"),
                            limit_exceeded="cognitive",
                        )
                    )

        average_complexity = total_complexity / total_blocks if total_blocks > 0 else 0.0
        passed = len(issues) == 0

        return ComplexityReport(
            total_blocks=total_blocks,
            average_complexity=average_complexity,
            issues=issues,
            files_analyzed=files_analyzed,
            passed=passed,
        )

    def generate_report(self, report: ComplexityReport, output_format: str = "text") -> str:
        """
        Gera relatório formatado.

        Args:
            report: Relatório de complexidade
            output_format: Formato de saída ('text' ou 'json')

        Returns:
            String com o relatório formatado
        """
        if output_format == "json":
            return json.dumps(report.to_dict(), indent=2)

        # Formato texto
        lines = []
        lines.append("=" * 80)
        lines.append("RELATÓRIO DE COMPLEXIDADE DE CÓDIGO")
        lines.append("=" * 80)
        lines.append(f"\nArquivos analisados: {report.files_analyzed}")
        lines.append(f"Total de blocos: {report.total_blocks}")
        lines.append(f"Complexidade média: {report.average_complexity:.2f}")
        status_text = "PASSOU" if report.passed else "FALHOU"
        lines.append(f"\nStatus: {status_text}")

        if report.issues:
            lines.append(f"\n{len(report.issues)} problema(s) encontrado(s):")
            lines.append("-" * 80)

            # Agrupar por arquivo
            issues_by_file: Dict[str, List[ComplexityIssue]] = {}
            for issue in report.issues:
                if issue.file not in issues_by_file:
                    issues_by_file[issue.file] = []
                issues_by_file[issue.file].append(issue)

            for file_path, file_issues in sorted(issues_by_file.items()):
                lines.append(f"\n{file_path}:")
                for issue in sorted(file_issues, key=lambda x: x.line):
                    if issue.limit_exceeded == "cyclomatic":
                        limit_type = "ciclomática"
                    else:
                        limit_type = "cognitiva"
                    msg = (
                        f"  Linha {issue.line}: {issue.function} "
                        f"(complexidade {limit_type}: {issue.complexity}, "
                        f"rank: {issue.rank})"
                    )
                    lines.append(msg)
        else:
            lines.append("\nNenhum problema de complexidade encontrado!")

        lines.append("\n" + "=" * 80)
        return "\n".join(lines)


def main():
    """Função principal do script."""
    import argparse

    parser = argparse.ArgumentParser(description="Verifica a complexidade de código Python")
    parser.add_argument(
        "directory", nargs="?", default="src/", help="Diretório a ser analisado (padrão: src/)"
    )
    parser.add_argument(
        "--cyclomatic-limit",
        type=int,
        default=10,
        help="Limite de complexidade ciclomática (padrão: 10)",
    )
    parser.add_argument(
        "--cognitive-limit",
        type=int,
        default=15,
        help="Limite de complexidade cognitiva (padrão: 15)",
    )
    parser.add_argument(
        "--format", choices=["text", "json"], default="text", help="Formato de saída (padrão: text)"
    )
    parser.add_argument("--output", help="Arquivo de saída (padrão: stdout)")

    args = parser.parse_args()

    # Verificar se o diretório existe
    if not Path(args.directory).exists():
        print(f"Erro: Diretório '{args.directory}' não encontrado", file=sys.stderr)
        sys.exit(1)

    # Executar verificação
    checker = ComplexityChecker(
        cyclomatic_limit=args.cyclomatic_limit, cognitive_limit=args.cognitive_limit
    )

    print(f"Analisando complexidade em: {args.directory}", file=sys.stderr)
    report = checker.check_directory(args.directory)

    # Gerar relatório
    output = checker.generate_report(report, output_format=args.format)

    # Salvar ou imprimir
    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
        print(f"Relatório salvo em: {args.output}", file=sys.stderr)
    else:
        print(output)

    # Retornar código de erro se houver problemas
    sys.exit(0 if report.passed else 1)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Validador para o script run_semantic_analysis.py usando ferramentas do projeto.
"""

import sys
from pathlib import Path
import time
import traceback

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.documentation.validation import ValidationIssue


class SemanticAnalysisValidator:
    """Validador para o script de análise semântica."""

    def __init__(self):
        """Inicializa o validador."""
        self.issues = []
        self.performance_metrics = {}

    def validate_script_performance(self):
        """Valida performance e funcionamento do script."""
        print("🔍 Validando script run_semantic_analysis.py...")
        print("=" * 60)

        # Teste 1: Verificar imports
        self._test_imports()

        # Teste 2: Verificar inicialização do sistema
        self._test_system_initialization()

        # Teste 3: Testar com escopo limitado
        self._test_limited_scope_analysis()

        # Teste 4: Verificar método problemático
        self._test_discover_files_method()

        # Exibir resultados
        self._display_validation_results()

    def _test_imports(self):
        """Testa se os imports funcionam."""
        print("\n📋 Teste 1: Verificando imports...")

        try:
            from agent_tools.documentation.semantic_redundancy_system import (
                SemanticRedundancySystem,
            )

            print("✅ Import SemanticRedundancySystem: OK")
        except Exception as e:
            self.issues.append(
                ValidationIssue(
                    severity="error",
                    message=f"Erro no import SemanticRedundancySystem: {e}",
                    rule="import_validation",
                )
            )
            print(f"❌ Import SemanticRedundancySystem: {e}")

    def _test_system_initialization(self):
        """Testa inicialização do sistema."""
        print("\n📋 Teste 2: Verificando inicialização do sistema...")

        try:
            from agent_tools.documentation.semantic_redundancy_system import (
                SemanticRedundancySystem,
            )

            start_time = time.time()
            system = SemanticRedundancySystem()
            init_time = time.time() - start_time

            self.performance_metrics["initialization_time"] = init_time

            if init_time > 5.0:
                self.issues.append(
                    ValidationIssue(
                        severity="warning",
                        message=f"Inicialização lenta: {init_time:.2f}s",
                        rule="performance_initialization",
                    )
                )
                print(f"⚠️  Inicialização lenta: {init_time:.2f}s")
            else:
                print(f"✅ Inicialização: {init_time:.2f}s")

        except Exception as e:
            self.issues.append(
                ValidationIssue(
                    severity="error",
                    message=f"Erro na inicialização: {e}",
                    rule="initialization_error",
                )
            )
            print(f"❌ Erro na inicialização: {e}")

    def _test_limited_scope_analysis(self):
        """Testa análise com escopo limitado."""
        print("\n📋 Teste 3: Testando análise com escopo limitado...")

        try:
            from agent_tools.documentation.semantic_redundancy_system import (
                SemanticRedundancySystem,
            )

            system = SemanticRedundancySystem()

            # Testar apenas no diretório docs com timeout
            start_time = time.time()

            # Configurar padrões mais restritivos
            include_patterns = ["*.md"]  # Apenas markdown
            exclude_patterns = [
                "*.pyc",
                "__pycache__/*",
                ".git/*",
                ".venv/*",
                "venv/*",
                "node_modules/*",
                ".pytest_cache/*",
                "*.egg-info/*",
                "src/*",
                "tests/*",  # Excluir código
            ]

            print("   📂 Testando análise no diretório docs...")

            # Timeout de 30 segundos
            timeout = 30

            try:
                # Usar um timeout manual
                import signal

                def timeout_handler(signum, frame):
                    raise TimeoutError("Análise excedeu timeout de 30 segundos")

                # Configurar timeout (apenas em sistemas Unix)
                if hasattr(signal, "SIGALRM"):
                    signal.signal(signal.SIGALRM, timeout_handler)
                    signal.alarm(timeout)

                results = system.analyze_project_redundancy(
                    "docs",  # Apenas docs
                    include_patterns=include_patterns,
                    exclude_patterns=exclude_patterns,
                )

                if hasattr(signal, "SIGALRM"):
                    signal.alarm(0)  # Cancelar timeout

                analysis_time = time.time() - start_time
                self.performance_metrics["analysis_time"] = analysis_time

                print(f"✅ Análise concluída em {analysis_time:.2f}s")

                # Validar resultados
                if not results:
                    self.issues.append(
                        ValidationIssue(
                            severity="error",
                            message="Análise retornou resultado vazio",
                            rule="empty_results",
                        )
                    )
                else:
                    print(f"✅ Resultados obtidos: {len(results)} seções")

                if analysis_time > 60:
                    self.issues.append(
                        ValidationIssue(
                            severity="error",
                            message=f"Análise muito lenta: {analysis_time:.2f}s",
                            rule="performance_analysis",
                        )
                    )

            except TimeoutError:
                self.issues.append(
                    ValidationIssue(
                        severity="error",
                        message="Análise excedeu timeout de 30 segundos",
                        rule="timeout_exceeded",
                    )
                )
                print("❌ Timeout excedido (30s)")

        except Exception as e:
            self.issues.append(
                ValidationIssue(
                    severity="error", message=f"Erro durante análise: {e}", rule="analysis_error"
                )
            )
            print(f"❌ Erro durante análise: {e}")

    def _test_discover_files_method(self):
        """Testa especificamente o método _discover_project_files que pode estar causando o problema."""
        print("\n📋 Teste 4: Verificando método _discover_project_files...")

        try:
            from agent_tools.documentation.semantic_redundancy_system import (
                SemanticRedundancySystem,
            )

            system = SemanticRedundancySystem()

            # Testar o método problemático diretamente
            start_time = time.time()

            # Usar padrões mais restritivos
            include_patterns = ["*.md"]
            exclude_patterns = [
                "*.pyc",
                "__pycache__/*",
                ".git/*",
                ".venv/*",
                "venv/*",
                "node_modules/*",
                ".pytest_cache/*",
                "*.egg-info/*",
            ]

            print("   🔍 Testando descoberta de arquivos...")

            # Timeout manual de 10 segundos
            files_info = []
            try:
                files_info = system._discover_project_files(
                    "docs", include_patterns, exclude_patterns
                )
                discovery_time = time.time() - start_time

                self.performance_metrics["file_discovery_time"] = discovery_time

                print(
                    f"✅ Descoberta concluída: {len(files_info)} arquivos em {discovery_time:.2f}s"
                )

                if discovery_time > 10:
                    self.issues.append(
                        ValidationIssue(
                            severity="error",
                            message=f"Descoberta de arquivos muito lenta: {discovery_time:.2f}s",
                            rule="slow_file_discovery",
                        )
                    )

                if len(files_info) > 100:
                    self.issues.append(
                        ValidationIssue(
                            severity="warning",
                            message=f"Muitos arquivos descobertos: {len(files_info)}",
                            rule="too_many_files",
                        )
                    )

            except Exception as e:
                self.issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Erro na descoberta de arquivos: {e}",
                        rule="file_discovery_error",
                    )
                )
                print(f"❌ Erro na descoberta: {e}")

        except Exception as e:
            self.issues.append(
                ValidationIssue(
                    severity="error",
                    message=f"Erro no teste do método: {e}",
                    rule="method_test_error",
                )
            )
            print(f"❌ Erro no teste: {e}")

    def _display_validation_results(self):
        """Exibe resultados da validação."""
        print("\n" + "=" * 60)
        print("RESULTADOS DA VALIDAÇÃO")
        print("=" * 60)

        # Estatísticas
        total_issues = len(self.issues)
        errors = len([i for i in self.issues if i.severity == "error"])
        warnings = len([i for i in self.issues if i.severity == "warning"])

        print(f"📊 Estatísticas:")
        print(f"   • Total de problemas: {total_issues}")
        print(f"   • Erros críticos: {errors}")
        print(f"   • Avisos: {warnings}")

        # Performance
        if self.performance_metrics:
            print(f"\n⚡ Performance:")
            for metric, value in self.performance_metrics.items():
                metric_name = metric.replace("_", " ").title()
                print(f"   • {metric_name}: {value:.2f}s")

        # Problemas encontrados
        if self.issues:
            print(f"\n🚨 Problemas identificados:")

            # Agrupar por severidade
            for severity in ["error", "warning"]:
                severity_issues = [i for i in self.issues if i.severity == severity]
                if severity_issues:
                    severity_name = "Erros Críticos" if severity == "error" else "Avisos"
                    print(f"\n{severity_name}:")
                    for issue in severity_issues:
                        print(f"   • {issue.message}")

        # Recomendações
        print(f"\n💡 Recomendações:")

        if errors > 0:
            print(f"   • 🔧 Corrigir {errors} erros críticos identificados")

        if any("timeout" in i.message.lower() for i in self.issues):
            print(f"   • ⏱️ Implementar timeout e limitação de escopo")

        if any("slow" in i.message.lower() for i in self.issues):
            print(f"   • 🚀 Otimizar performance dos métodos lentos")

        if any("many files" in i.message.lower() for i in self.issues):
            print(f"   • 📂 Limitar número de arquivos processados")

        # Status final
        if errors == 0:
            print(f"\n✅ Script validado com sucesso! Apenas {warnings} avisos encontrados.")
        else:
            print(f"\n❌ Script precisa de correções. {errors} erros críticos encontrados.")


def main():
    """Função principal."""
    try:
        validator = SemanticAnalysisValidator()
        validator.validate_script_performance()
        return 0
    except Exception as e:
        print(f"❌ Erro durante validação: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

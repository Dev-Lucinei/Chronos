#!/usr/bin/env python3
"""
Script para validar e testar a ferramenta de auto correção usando o sistema de validação.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.methodology.self_correction_tool import auto_correct, CorrectionType
from agent_tools.documentation.validation import ValidationSystem, ValidationReport, ValidationIssue
import traceback


class AutoCorrectionValidator:
    """Validador para a ferramenta de auto correção."""

    def __init__(self):
        """Inicializa o validador."""
        self.test_cases = []
        self.results = []

    def add_test_case(self, name: str, error_info: str, code: str, expected_fixes: list = None):
        """Adiciona um caso de teste."""
        self.test_cases.append(
            {
                "name": name,
                "error_info": error_info,
                "code": code,
                "expected_fixes": expected_fixes or [],
            }
        )

    def run_validation_tests(self):
        """Executa todos os testes de validação."""
        print("🔍 Iniciando validação da ferramenta de auto correção...")
        print("=" * 60)

        # Casos de teste básicos
        self._setup_basic_test_cases()

        # Executar cada teste
        for i, test_case in enumerate(self.test_cases, 1):
            print(f"\n📋 Teste {i}: {test_case['name']}")
            print("-" * 40)

            result = self._run_single_test(test_case)
            self.results.append(result)

            self._display_test_result(result)

        # Resumo final
        self._display_summary()

    def _setup_basic_test_cases(self):
        """Configura casos de teste básicos."""

        # Teste 1: Erro de sintaxe simples
        self.add_test_case(
            name="Erro de Sintaxe - Parênteses",
            error_info="SyntaxError: unexpected EOF while parsing",
            code="print('Hello World'",
            expected_fixes=["syntax_fix"],
        )

        # Teste 2: Variável não definida
        self.add_test_case(
            name="NameError - Variável não definida",
            error_info="NameError: name 'x' is not defined",
            code="print(x)",
            expected_fixes=["logic_fix"],
        )

        # Teste 3: Importação faltando
        self.add_test_case(
            name="ImportError - Módulo não importado",
            error_info="NameError: name 'os' is not defined",
            code="path = os.path.join('a', 'b')",
            expected_fixes=["logic_fix"],
        )

        # Teste 4: Código sem erro (deve retornar sem mudanças)
        self.add_test_case(
            name="Código Correto - Sem Erros",
            error_info="",
            code="print('Hello World')",
            expected_fixes=[],
        )

        # Teste 5: Código vazio
        self.add_test_case(name="Código Vazio", error_info="", code="", expected_fixes=[])

        # Teste 6: Indentação incorreta
        self.add_test_case(
            name="IndentationError",
            error_info="IndentationError: expected an indented block",
            code="if True:\nprint('test')",
            expected_fixes=["syntax_fix"],
        )

        # Teste 7: Função sem return
        self.add_test_case(
            name="Função sem Return",
            error_info="",
            code="def calculate(x, y):\n    result = x + y",
            expected_fixes=["logic_fix"],
        )

    def _run_single_test(self, test_case: dict) -> dict:
        """Executa um único teste."""
        result = {
            "name": test_case["name"],
            "success": False,
            "error": None,
            "correction_plan": None,
            "validation_issues": [],
            "performance_metrics": {},
        }

        try:
            import time

            start_time = time.time()

            # Executar auto correção
            correction_plan = auto_correct(
                error_info=test_case["error_info"], original_code=test_case["code"]
            )

            end_time = time.time()

            result["correction_plan"] = correction_plan
            result["performance_metrics"] = {
                "execution_time": end_time - start_time,
                "original_code_length": len(test_case["code"]),
                "corrected_code_length": len(correction_plan.corrected_code)
                if correction_plan.corrected_code
                else 0,
            }

            # Validar o resultado
            validation_issues = self._validate_correction_result(test_case, correction_plan)
            result["validation_issues"] = validation_issues

            # Determinar sucesso
            result["success"] = (
                len([issue for issue in validation_issues if issue.severity == "error"]) == 0
            )

        except Exception as e:
            result["error"] = str(e)
            result["validation_issues"].append(
                ValidationIssue(
                    severity="error",
                    message=f"Exceção durante execução: {e}",
                    rule="execution_safety",
                )
            )

        return result

    def _validate_correction_result(self, test_case: dict, correction_plan) -> list:
        """Valida o resultado da correção."""
        issues = []

        # Validação 1: Verificar se retornou um objeto válido
        if correction_plan is None:
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="auto_correct retornou None",
                    rule="return_value_validation",
                )
            )
            return issues

        # Validação 2: Verificar atributos obrigatórios
        required_attrs = [
            "original_code",
            "corrected_code",
            "suggestions",
            "overall_confidence",
            "summary",
        ]
        for attr in required_attrs:
            if not hasattr(correction_plan, attr):
                issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Atributo obrigatório '{attr}' não encontrado",
                        rule="required_attributes",
                    )
                )

        # Validação 3: Verificar tipos dos atributos
        if hasattr(correction_plan, "original_code") and not isinstance(
            correction_plan.original_code, str
        ):
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="original_code deve ser string",
                    rule="type_validation",
                )
            )

        if hasattr(correction_plan, "corrected_code") and not isinstance(
            correction_plan.corrected_code, str
        ):
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="corrected_code deve ser string",
                    rule="type_validation",
                )
            )

        if hasattr(correction_plan, "suggestions") and not isinstance(
            correction_plan.suggestions, list
        ):
            issues.append(
                ValidationIssue(
                    severity="error", message="suggestions deve ser lista", rule="type_validation"
                )
            )

        if hasattr(correction_plan, "overall_confidence") and not isinstance(
            correction_plan.overall_confidence, (int, float)
        ):
            issues.append(
                ValidationIssue(
                    severity="error",
                    message="overall_confidence deve ser número",
                    rule="type_validation",
                )
            )

        # Validação 4: Verificar se o código original foi preservado
        if hasattr(correction_plan, "original_code"):
            if correction_plan.original_code != test_case["code"]:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        message="Código original foi modificado",
                        rule="original_code_preservation",
                    )
                )

        # Validação 5: Verificar se houve correção quando necessário
        if test_case["error_info"] and hasattr(correction_plan, "corrected_code"):
            if correction_plan.corrected_code == test_case["code"]:
                issues.append(
                    ValidationIssue(
                        severity="warning",
                        message="Nenhuma correção foi aplicada apesar do erro reportado",
                        rule="correction_effectiveness",
                    )
                )

        # Validação 6: Verificar confidence score
        if hasattr(correction_plan, "overall_confidence"):
            if not (0.0 <= correction_plan.overall_confidence <= 1.0):
                issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"overall_confidence deve estar entre 0.0 e 1.0, encontrado: {correction_plan.overall_confidence}",
                        rule="confidence_range",
                    )
                )

        # Validação 7: Verificar se o código corrigido é válido Python (se não vazio)
        if hasattr(correction_plan, "corrected_code") and correction_plan.corrected_code.strip():
            try:
                compile(correction_plan.corrected_code, "<string>", "exec")
            except SyntaxError as e:
                issues.append(
                    ValidationIssue(
                        severity="error",
                        message=f"Código corrigido tem erro de sintaxe: {e}",
                        rule="corrected_code_syntax",
                    )
                )

        return issues

    def _display_test_result(self, result: dict):
        """Exibe o resultado de um teste."""
        status = "✅ PASSOU" if result["success"] else "❌ FALHOU"
        print(f"Status: {status}")

        if result["error"]:
            print(f"❌ Erro: {result['error']}")

        if result["correction_plan"]:
            plan = result["correction_plan"]
            print(f"📊 Métricas:")
            print(f"   • Confiança: {plan.overall_confidence:.2f}")
            print(f"   • Sugestões: {len(plan.suggestions)}")
            print(f"   • Tempo: {result['performance_metrics'].get('execution_time', 0):.3f}s")

        # Exibir problemas de validação
        errors = [issue for issue in result["validation_issues"] if issue.severity == "error"]
        warnings = [issue for issue in result["validation_issues"] if issue.severity == "warning"]

        if errors:
            print(f"🚨 Erros de validação ({len(errors)}):")
            for error in errors:
                print(f"   • {error.message}")

        if warnings:
            print(f"⚠️  Avisos ({len(warnings)}):")
            for warning in warnings:
                print(f"   • {warning.message}")

    def _display_summary(self):
        """Exibe resumo final dos testes."""
        print("\n" + "=" * 60)
        print("RESUMO DA VALIDAÇÃO")
        print("=" * 60)

        total_tests = len(self.results)
        passed_tests = len([r for r in self.results if r["success"]])
        failed_tests = total_tests - passed_tests

        print(f"📊 Estatísticas:")
        print(f"   • Total de testes: {total_tests}")
        print(f"   • Testes aprovados: {passed_tests}")
        print(f"   • Testes falharam: {failed_tests}")
        print(f"   • Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%")

        # Problemas mais comuns
        all_issues = []
        for result in self.results:
            all_issues.extend(result["validation_issues"])

        error_issues = [issue for issue in all_issues if issue.severity == "error"]
        warning_issues = [issue for issue in all_issues if issue.severity == "warning"]

        print(f"\n🚨 Problemas encontrados:")
        print(f"   • Erros críticos: {len(error_issues)}")
        print(f"   • Avisos: {len(warning_issues)}")

        if error_issues:
            print(f"\n🔍 Principais erros:")
            error_counts = {}
            for error in error_issues:
                rule = error.rule or "unknown"
                error_counts[rule] = error_counts.get(rule, 0) + 1

            for rule, count in sorted(error_counts.items(), key=lambda x: x[1], reverse=True):
                print(f"   • {rule}: {count} ocorrências")

        # Recomendações
        print(f"\n💡 Recomendações:")
        if failed_tests > 0:
            print(f"   • Corrigir {failed_tests} testes que falharam")
        if error_issues:
            print(f"   • Resolver {len(error_issues)} erros críticos")
        if warning_issues:
            print(f"   • Revisar {len(warning_issues)} avisos")

        if passed_tests == total_tests:
            print("   • ✅ Todos os testes passaram! Ferramenta está funcionando corretamente.")
        else:
            print("   • ❌ Ferramenta precisa de correções antes de ser considerada confiável.")


def main():
    """Função principal."""
    try:
        validator = AutoCorrectionValidator()
        validator.run_validation_tests()
        return 0
    except Exception as e:
        print(f"❌ Erro durante validação: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())

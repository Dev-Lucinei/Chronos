#!/usr/bin/env python3
"""
Script de validação completa pós-reorganização.
Testa funcionalidades críticas para garantir que nada quebrou.
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime


class ValidationSuite:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0

    def test(self, name, command, cwd=".", expected_return=0, timeout=10):
        """Executa um teste e registra o resultado."""
        print(f"\n{'='*70}")
        print(f"🧪 Testando: {name}")
        print(f"{'='*70}")

        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=timeout, cwd=cwd
            )

            success = result.returncode == expected_return

            if success:
                print(f"✅ PASSOU: {name}")
                self.passed += 1
                status = "PASS"
            else:
                print(f"❌ FALHOU: {name}")
                print(f"   Return code: {result.returncode} (esperado: {expected_return})")
                print(f"   Stderr: {result.stderr[:200]}")
                self.failed += 1
                status = "FAIL"

            self.results.append(
                {
                    "name": name,
                    "status": status,
                    "return_code": result.returncode,
                    "stdout": result.stdout[:500] if result.stdout else "",
                    "stderr": result.stderr[:500] if result.stderr else "",
                }
            )

            return success

        except subprocess.TimeoutExpired:
            print(f"⏱️ TIMEOUT: {name} (>{timeout}s)")
            self.failed += 1
            self.results.append(
                {
                    "name": name,
                    "status": "TIMEOUT",
                    "return_code": -1,
                    "stdout": "",
                    "stderr": f"Timeout após {timeout}s",
                }
            )
            return False

        except Exception as e:
            print(f"❌ ERRO: {name} - {e}")
            self.failed += 1
            self.results.append(
                {"name": name, "status": "ERROR", "return_code": -1, "stdout": "", "stderr": str(e)}
            )
            return False

    def test_import(self, module_name):
        """Testa se um módulo pode ser importado."""
        name = f"Import: {module_name}"
        print(f"\n{'='*70}")
        print(f"📦 Testando: {name}")
        print(f"{'='*70}")

        try:
            __import__(module_name)
            print(f"✅ PASSOU: {name}")
            self.passed += 1
            self.results.append(
                {
                    "name": name,
                    "status": "PASS",
                    "return_code": 0,
                    "stdout": f"Módulo {module_name} importado com sucesso",
                    "stderr": "",
                }
            )
            return True
        except Exception as e:
            print(f"❌ FALHOU: {name}")
            print(f"   Erro: {e}")
            self.failed += 1
            self.results.append(
                {"name": name, "status": "FAIL", "return_code": 1, "stdout": "", "stderr": str(e)}
            )
            return False

    def print_summary(self):
        """Imprime resumo dos testes."""
        print(f"\n{'='*70}")
        print(f"📊 RESUMO DA VALIDAÇÃO")
        print(f"{'='*70}")
        print(f"Total de testes: {self.passed + self.failed}")
        print(f"✅ Passou: {self.passed}")
        print(f"❌ Falhou: {self.failed}")
        print(f"Taxa de sucesso: {self.passed/(self.passed + self.failed)*100:.1f}%")

        if self.failed > 0:
            print(f"\n⚠️ Testes que falharam:")
            for r in self.results:
                if r["status"] in ["FAIL", "ERROR", "TIMEOUT"]:
                    print(f"   • {r['name']}: {r['status']}")
                    if r["stderr"]:
                        print(f"     Erro: {r['stderr'][:100]}")

    def save_report(self, filename):
        """Salva relatório em arquivo."""
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"# Relatório de Validação Pós-Reorganização\n\n")
            f.write(f"**Data:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"## Resumo\n\n")
            f.write(f"- Total: {self.passed + self.failed} testes\n")
            f.write(f"- ✅ Passou: {self.passed}\n")
            f.write(f"- ❌ Falhou: {self.failed}\n")
            f.write(f"- Taxa: {self.passed/(self.passed + self.failed)*100:.1f}%\n\n")
            f.write(f"## Detalhes\n\n")

            for r in self.results:
                icon = "✅" if r["status"] == "PASS" else "❌"
                f.write(f"### {icon} {r['name']}\n\n")
                f.write(f"- **Status:** {r['status']}\n")
                f.write(f"- **Return Code:** {r['return_code']}\n")
                if r["stderr"]:
                    f.write(f"- **Erro:** `{r['stderr'][:200]}`\n")
                f.write(f"\n")

        print(f"\n💾 Relatório salvo em: {filename}")


def main():
    """Executa suite de validação."""
    suite = ValidationSuite()

    print("🚀 Iniciando Validação Pós-Reorganização do Projeto K@-75")
    print(f"{'='*70}\n")

    # 1. Testes de Scripts Principais
    print("\n📁 CATEGORIA 1: Scripts Principais")
    suite.test("Main.py --help", "python main.py --help", timeout=5)
    suite.test(
        "MCP Config", "python scripts/mcp/mcp_config.py --help", timeout=5, expected_return=2
    )  # argparse help retorna 0 ou 2

    # 2. Testes de Imports Críticos
    print("\n📦 CATEGORIA 2: Imports de Módulos Críticos")
    sys.path.insert(0, str(Path.cwd() / "src"))
    suite.test_import("agent_tools")
    suite.test_import("agent_tools.tools.quality_tool")
    suite.test_import("agent_tools.tools.architecture_tool")
    suite.test_import("agent_tools.tools.docs_tool")
    suite.test_import("agent_tools.api.gemini_api")
    suite.test_import("agent_tools.utils.ui_feedback")

    # 3. Testes de Estrutura de Diretórios
    print("\n📂 CATEGORIA 3: Estrutura de Diretórios")
    dirs_to_check = [
        "scripts/mcp",
        "scripts/gui",
        "scripts/dev_tools",
        "scripts/documentation",
        "scripts/archive",
        "tests/integration",
        "tests/validation",
        "config/ide",
        "docs/executivo",
        "docs/tecnica",
        "docs/usuario/mcp",
    ]

    for dir_path in dirs_to_check:
        exists = Path(dir_path).exists()
        name = f"Diretório existe: {dir_path}"
        if exists:
            print(f"✅ {name}")
            suite.passed += 1
            suite.results.append(
                {"name": name, "status": "PASS", "return_code": 0, "stdout": "", "stderr": ""}
            )
        else:
            print(f"❌ {name}")
            suite.failed += 1
            suite.results.append(
                {
                    "name": name,
                    "status": "FAIL",
                    "return_code": 1,
                    "stdout": "",
                    "stderr": "Diretório não existe",
                }
            )

    # 4. Testes de Arquivos Movidos
    print("\n📄 CATEGORIA 4: Arquivos Movidos Corretamente")
    files_to_check = [
        "scripts/mcp/start_mcp_server.py",
        "scripts/gui/start_gui.py",
        "scripts/dev_tools/semantic_analysis.py",
        "tests/integration/test_api_endpoints.py",
        "tests/validation/validate_error_detector.py",
        "config/ide/claude_desktop_config.json",
        "docs/executivo/STATUS_FINAL_PROJETO.md",
        "docs/tecnica/TECHNICAL_ROADMAP.md",
        "docs/usuario/mcp/GUIA_CONFIGURACAO_MCP.md",
    ]

    for file_path in files_to_check:
        exists = Path(file_path).exists()
        name = f"Arquivo movido: {file_path}"
        if exists:
            print(f"✅ {name}")
            suite.passed += 1
            suite.results.append(
                {"name": name, "status": "PASS", "return_code": 0, "stdout": "", "stderr": ""}
            )
        else:
            print(f"❌ {name}")
            suite.failed += 1
            suite.results.append(
                {
                    "name": name,
                    "status": "FAIL",
                    "return_code": 1,
                    "stdout": "",
                    "stderr": "Arquivo não encontrado",
                }
            )

    # 5. Teste de sintaxe Python
    print("\n🐍 CATEGORIA 5: Sintaxe Python")
    suite.test(
        "Verificação de sintaxe Python",
        "python -m py_compile scripts/dev_tools/semantic_analysis.py",
        timeout=5,
    )

    # Resumo e Relatório
    suite.print_summary()
    suite.save_report("validation_report_post_reorg.md")

    return 0 if suite.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

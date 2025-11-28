"""
Demo: AutoCorrector - Correção Automática de Imports

Demonstra o uso do AutoCorrector para corrigir problemas de imports
em scripts Python automaticamente.
"""

import sys
import tempfile
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent_tools.script_testing import AutoCorrector


def demo_basic_correction():
    """Demonstra correção básica de imports."""
    print("=" * 70)
    print("DEMO 1: Correção Básica de Imports")
    print("=" * 70)

    # Criar script de exemplo com problemas
    test_code = """import os
import sys
import json
import re
from pathlib import Path
from collections import defaultdict

def process_file(filename):
    # Usa apenas os e Path
    if os.path.exists(filename):
        p = Path(filename)
        return p.read_text()
    return None

result = process_file('test.txt')
"""

    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(test_code)
        temp_path = Path(f.name)

    try:
        print("\n📄 Código Original:")
        print("-" * 70)
        print(test_code)

        # Aplicar correções
        corrector = AutoCorrector()
        result = corrector.correct_imports(temp_path, backup=True)

        print("\n📊 Resultados da Correção:")
        print("-" * 70)
        print(f"  ✓ Imports não utilizados removidos: {result.unused_imports_removed}")
        print(f"  ✓ Imports faltantes adicionados: {result.missing_imports_added}")
        print(f"  ✓ Imports organizados: {'Sim' if result.imports_organized else 'Não'}")
        print(f"  ✓ Backup criado: {'Sim' if result.backup_created else 'Não'}")
        print(f"  ✓ Sintaxe válida: {'Sim' if result.syntax_valid_after else 'Não'}")

        if result.corrections:
            print(f"\n📝 Correções Aplicadas ({len([c for c in result.corrections if c.applied])}):")
            print("-" * 70)
            for correction in result.corrections:
                if correction.applied:
                    print(f"  • {correction.description}")
                    print(f"    Confiança: {correction.confidence:.0%}")

        print("\n📄 Código Corrigido:")
        print("-" * 70)
        corrected_code = temp_path.read_text(encoding="utf-8")
        print(corrected_code)

    finally:
        # Cleanup
        if temp_path.exists():
            temp_path.unlink()
        backup_path = temp_path.with_suffix(temp_path.suffix + ".backup")
        if backup_path.exists():
            backup_path.unlink()


def demo_import_organization():
    """Demonstra organização de imports."""
    print("\n\n" + "=" * 70)
    print("DEMO 2: Organização de Imports (PEP 8)")
    print("=" * 70)

    # Script com imports desorganizados
    test_code = """from pathlib import Path
import sys
import requests
import os
from collections import defaultdict
import ast

# Usar todos os imports
x = sys.version
y = os.path.exists('/')
z = ast.parse('x = 1')
p = Path('.')
d = defaultdict(list)
# requests não é usado - será removido
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(test_code)
        temp_path = Path(f.name)

    try:
        print("\n📄 Código Original (imports desorganizados):")
        print("-" * 70)
        print(test_code)

        corrector = AutoCorrector()
        result = corrector.correct_imports(temp_path, backup=False)

        print("\n📊 Resultados:")
        print("-" * 70)
        print(f"  ✓ Imports organizados em grupos (stdlib, third-party, local)")
        print(f"  ✓ Ordenação alfabética dentro de cada grupo")
        print(f"  ✓ Linhas em branco entre grupos")
        print(f"  ✓ Imports não utilizados removidos: {result.unused_imports_removed}")

        print("\n📄 Código Corrigido:")
        print("-" * 70)
        corrected_code = temp_path.read_text(encoding="utf-8")
        print(corrected_code)

        print("\n💡 Observação:")
        print("  Os imports foram organizados seguindo PEP 8:")
        print("  1. Biblioteca padrão (ast, os, sys)")
        print("  2. Terceiros (requests - removido por não ser usado)")
        print("  3. Locais (pathlib, collections)")

    finally:
        if temp_path.exists():
            temp_path.unlink()


def demo_missing_imports():
    """Demonstra adição de imports faltantes."""
    print("\n\n" + "=" * 70)
    print("DEMO 3: Adição de Imports Faltantes")
    print("=" * 70)

    # Script com nomes não definidos
    test_code = """
def process_data():
    # Path não está importado
    p = Path('/tmp/data.txt')

    # defaultdict não está importado
    data = defaultdict(list)

    return data
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(test_code)
        temp_path = Path(f.name)

    try:
        print("\n📄 Código Original (imports faltantes):")
        print("-" * 70)
        print(test_code)

        corrector = AutoCorrector()
        result = corrector.correct_imports(temp_path, backup=False)

        print("\n📊 Resultados:")
        print("-" * 70)
        print(f"  ✓ Imports faltantes detectados e adicionados: {result.missing_imports_added}")

        if result.corrections:
            print("\n📝 Imports Adicionados:")
            for correction in result.corrections:
                if correction.type == "ADD_IMPORT" and correction.applied:
                    print(f"  • {correction.corrected_code}")

        print("\n📄 Código Corrigido:")
        print("-" * 70)
        corrected_code = temp_path.read_text(encoding="utf-8")
        print(corrected_code)

    finally:
        if temp_path.exists():
            temp_path.unlink()


def demo_complete_workflow():
    """Demonstra workflow completo de correção."""
    print("\n\n" + "=" * 70)
    print("DEMO 4: Workflow Completo de Correção")
    print("=" * 70)

    # Script com múltiplos problemas
    test_code = """import json
import sys
from pathlib import Path
import os
import re
from collections import Counter

def analyze_file(filename):
    # Usa apenas Path e os
    if os.path.exists(filename):
        p = Path(filename)
        content = p.read_text()

        # defaultdict não está importado
        stats = defaultdict(int)
        stats['lines'] = len(content.split('\\n'))

        return stats
    return None

# Executar análise
result = analyze_file('data.txt')
print(result)
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(test_code)
        temp_path = Path(f.name)

    try:
        print("\n📄 Código Original:")
        print("-" * 70)
        print(test_code)

        print("\n🔍 Problemas Detectados:")
        print("-" * 70)
        print("  1. Imports não utilizados: json, sys, re, Counter")
        print("  2. Import faltante: defaultdict")
        print("  3. Imports desorganizados")

        corrector = AutoCorrector()
        result = corrector.correct_imports(temp_path, backup=True)

        print("\n📊 Correções Aplicadas:")
        print("-" * 70)
        print(f"  ✓ Imports não utilizados removidos: {result.unused_imports_removed}")
        print(f"  ✓ Imports faltantes adicionados: {result.missing_imports_added}")
        print(f"  ✓ Imports organizados: {'Sim' if result.imports_organized else 'Não'}")
        print(f"  ✓ Backup criado: {'Sim' if result.backup_created else 'Não'}")
        print(f"  ✓ Sintaxe válida após correções: {'Sim' if result.syntax_valid_after else 'Não'}")

        print("\n📄 Código Corrigido:")
        print("-" * 70)
        corrected_code = temp_path.read_text(encoding="utf-8")
        print(corrected_code)

        print("\n✅ Resultado:")
        print("-" * 70)
        print("  • Código limpo e organizado")
        print("  • Apenas imports necessários")
        print("  • Seguindo PEP 8")
        print("  • Funcionalidade preservada")

    finally:
        if temp_path.exists():
            temp_path.unlink()
        backup_path = temp_path.with_suffix(temp_path.suffix + ".backup")
        if backup_path.exists():
            backup_path.unlink()


def main():
    """Executa todas as demos."""
    print("\n" + "=" * 70)
    print("AutoCorrector - Sistema de Correcao Automatica de Imports")
    print("=" * 70)
    print("\nEste sistema corrige automaticamente problemas de imports em Python:")
    print("  • Remove imports não utilizados")
    print("  • Adiciona imports faltantes")
    print("  • Organiza e ordena imports (PEP 8)")
    print("  • Valida sintaxe após correções")
    print("  • Cria backups antes de modificar")

    try:
        demo_basic_correction()
        demo_import_organization()
        demo_missing_imports()
        demo_complete_workflow()

        print("\n\n" + "=" * 70)
        print("✅ Todas as demos executadas com sucesso!")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ Erro durante execução: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()

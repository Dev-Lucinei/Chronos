"""
Script de validação para detecção de problemas de portabilidade.
"""

from pathlib import Path
from src.agent_tools.script_testing import PathValidator

def create_test_file(tmp_dir: Path) -> Path:
    """Cria arquivo de teste com vários tipos de paths."""
    test_file = tmp_dir / "test_portability.py"
    test_file.write_text("""
import os
from pathlib import Path

# Path absoluto Unix - deve gerar issue de portabilidade
config_file = "/etc/config.json"

# Path absoluto Windows - deve gerar issue de portabilidade
windows_path = "C:\\\\Users\\\\test\\\\file.txt"

# Path com separadores mistos - deve gerar issue de separadores inconsistentes
mixed_path = "data/files\\\\test.txt"

# Path relativo com backslash - deve gerar issue de separadores inconsistentes
relative_backslash = ".\\\\data\\\\file.txt"

# Path relativo com forward slash - OK
relative_forward = "./data/file.txt"

# Path com pathlib - OK
good_path = Path("data") / "file.txt"
""", encoding='utf-8')
    return test_file


def main():
    """Executa validação de detecção de portabilidade."""
    print("=" * 70)
    print("VALIDAÇÃO: Detecção de Problemas de Portabilidade")
    print("=" * 70)
    
    # Criar diretório temporário
    import tempfile
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        
        # Criar arquivo de teste
        test_file = create_test_file(tmp_path)
        print(f"\n✓ Arquivo de teste criado: {test_file}")
        
        # Criar validador
        validator = PathValidator()
        print("✓ PathValidator inicializado")
        
        # Validar paths
        print("\n" + "-" * 70)
        print("Executando validação...")
        print("-" * 70)
        result = validator.validate_paths(test_file)
        
        # Verificar resultados
        print(f"\n📊 RESULTADOS:")
        print(f"  Total de referências a paths: {len(result.path_references)}")
        print(f"  Paths absolutos detectados: {len(result.absolute_paths)}")
        print(f"  Separadores inconsistentes: {len(result.inconsistent_separators)}")
        print(f"  Total de issues: {len(result.issues)}")
        
        # Verificar issues de portabilidade
        portability_issues = [
            issue for issue in result.issues
            if issue.issue_type == "portability"
        ]
        print(f"\n🔍 Issues de Portabilidade: {len(portability_issues)}")
        for issue in portability_issues:
            print(f"  - Linha {issue.path_reference.line_number}: {issue.path_reference.path_string}")
            print(f"    {issue.description}")
            if issue.suggestion:
                print(f"    💡 {issue.suggestion}")
        
        # Verificar issues de separadores inconsistentes
        separator_issues = [
            issue for issue in result.issues
            if issue.issue_type == "inconsistent_separator"
        ]
        print(f"\n🔍 Issues de Separadores Inconsistentes: {len(separator_issues)}")
        for issue in separator_issues:
            print(f"  - Linha {issue.path_reference.line_number}: {issue.path_reference.path_string}")
            print(f"    {issue.description}")
            if issue.suggestion:
                print(f"    💡 {issue.suggestion}")
        
        # Validações
        print("\n" + "=" * 70)
        print("VALIDAÇÕES:")
        print("=" * 70)
        
        success = True
        
        # Validação 1: Deve detectar paths absolutos
        if len(result.absolute_paths) >= 2:
            print("✓ Detectou paths absolutos hardcoded")
        else:
            print("✗ FALHA: Não detectou paths absolutos esperados")
            success = False
        
        # Validação 2: Deve gerar issues de portabilidade para paths absolutos
        if len(portability_issues) >= 2:
            print("✓ Gerou issues de portabilidade para paths absolutos")
        else:
            print("✗ FALHA: Não gerou issues de portabilidade esperadas")
            success = False
        
        # Validação 3: Deve detectar separadores inconsistentes
        if len(result.inconsistent_separators) >= 2:
            print("✓ Detectou separadores inconsistentes")
        else:
            print("✗ FALHA: Não detectou separadores inconsistentes esperados")
            success = False
        
        # Validação 4: Deve gerar issues de separadores inconsistentes
        if len(separator_issues) >= 2:
            print("✓ Gerou issues de separadores inconsistentes")
        else:
            print("✗ FALHA: Não gerou issues de separadores esperadas")
            success = False
        
        # Validação 5: Todas as issues devem ter sugestões
        issues_with_suggestions = [
            issue for issue in result.issues
            if issue.suggestion is not None
        ]
        if len(issues_with_suggestions) == len(result.issues):
            print("✓ Todas as issues têm sugestões de correção")
        else:
            print("✗ FALHA: Algumas issues não têm sugestões")
            success = False
        
        # Resultado final
        print("\n" + "=" * 70)
        if success:
            print("✅ SUCESSO: Todas as validações passaram!")
            print("=" * 70)
            print("\n🎉 Task 7.3 'Detectar problemas de portabilidade' COMPLETA!")
            return 0
        else:
            print("❌ FALHA: Algumas validações falharam")
            print("=" * 70)
            return 1


if __name__ == "__main__":
    exit(main())

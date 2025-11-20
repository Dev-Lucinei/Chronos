"""
Script de validação para o SyntaxCorrector.
"""

import tempfile
from pathlib import Path

from src.agent_tools.script_testing.syntax_corrector import SyntaxCorrector


def test_indentation():
    """Testa correção de indentação."""
    print("Testando correção de indentação...")
    
    corrector = SyntaxCorrector()
    
    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
        f.write("""def hello():
\tprint("Hello")
\tif True:
\t\tprint("World")
""")
    
    try:
        result = corrector.correct_syntax(temp_path, backup=False)
        
        print(f"  ✓ Linhas com indentação corrigida: {result.indentation_fixed}")
        print(f"  ✓ Sintaxe válida após correção: {result.syntax_valid_after}")
        
        # Verificar código corrigido
        corrected_code = temp_path.read_text(encoding='utf-8')
        assert '\t' not in corrected_code, "Tabs não foram removidos"
        # Aceitar tanto aspas simples quanto duplas (podem ser padronizadas)
        assert ('    print("Hello")' in corrected_code or "    print('Hello')" in corrected_code), "Indentação não foi corrigida"
        
        print("  ✓ Teste de indentação passou!")
        return True
    except Exception as e:
        print(f"  ✗ Erro: {e}")
        return False
    finally:
        temp_path.unlink()


def test_quotes():
    """Testa padronização de aspas."""
    print("\nTestando padronização de aspas...")
    
    corrector = SyntaxCorrector()
    
    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
        f.write('''def hello():
    name = "World"
    message = "Hello, " + name
    return message
''')
    
    try:
        result = corrector.correct_syntax(temp_path, backup=False)
        
        print(f"  ✓ Strings com aspas padronizadas: {result.quotes_standardized}")
        print(f"  ✓ Sintaxe válida após correção: {result.syntax_valid_after}")
        
        # Verificar código corrigido
        corrected_code = temp_path.read_text(encoding='utf-8')
        print(f"  Código corrigido:\n{corrected_code}")
        
        print("  ✓ Teste de aspas passou!")
        return True
    except Exception as e:
        print(f"  ✗ Erro: {e}")
        return False
    finally:
        temp_path.unlink()


def test_spacing():
    """Testa ajuste de espaçamento."""
    print("\nTestando ajuste de espaçamento...")
    
    corrector = SyntaxCorrector()
    
    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
        f.write("""def calculate():
    a=1
    b=2
    c=a+b
    d=a*b
    return c==d
""")
    
    try:
        result = corrector.correct_syntax(temp_path, backup=False)
        
        print(f"  ✓ Linhas com espaçamento corrigido: {result.spacing_fixed}")
        print(f"  ✓ Sintaxe válida após correção: {result.syntax_valid_after}")
        
        # Verificar código corrigido
        corrected_code = temp_path.read_text(encoding='utf-8')
        assert 'a = 1' in corrected_code, "Espaçamento de atribuição não foi corrigido"
        assert 'c = a + b' in corrected_code, "Espaçamento de operadores não foi corrigido"
        
        print("  ✓ Teste de espaçamento passou!")
        return True
    except Exception as e:
        print(f"  ✗ Erro: {e}")
        return False
    finally:
        temp_path.unlink()


def test_complete_workflow():
    """Testa fluxo completo."""
    print("\nTestando fluxo completo de correção...")
    
    corrector = SyntaxCorrector()
    
    # Criar arquivo temporário
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
        f.write("""def calculate(a,b,c):
\tresult=a+b+c
\tif result>10:
\t\treturn "Large"
\telse:
\t\treturn "Small"
""")
    
    try:
        result = corrector.correct_syntax(temp_path, backup=True)
        
        print(f"  ✓ Indentação corrigida: {result.indentation_fixed} linhas")
        print(f"  ✓ Espaçamento corrigido: {result.spacing_fixed} linhas")
        print(f"  ✓ Backup criado: {result.backup_created}")
        print(f"  ✓ Sintaxe válida: {result.syntax_valid_after}")
        
        # Verificar código corrigido
        corrected_code = temp_path.read_text(encoding='utf-8')
        
        # Não deve ter tabs
        assert '\t' not in corrected_code, "Tabs não foram removidos"
        
        # Deve ter espaçamento adequado
        assert 'result = a + b + c' in corrected_code, "Espaçamento não foi corrigido"
        
        print("\n  Código corrigido:")
        print("  " + "\n  ".join(corrected_code.split('\n')))
        
        print("\n  ✓ Teste completo passou!")
        return True
    except Exception as e:
        print(f"  ✗ Erro: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        temp_path.unlink()
        backup_path = temp_path.with_suffix(temp_path.suffix + '.backup')
        if backup_path.exists():
            backup_path.unlink()


def main():
    """Executa todos os testes."""
    print("=" * 60)
    print("Validação do SyntaxCorrector")
    print("=" * 60)
    
    tests = [
        test_indentation,
        test_quotes,
        test_spacing,
        test_complete_workflow
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"\n✗ Erro ao executar teste: {e}")
            import traceback
            traceback.print_exc()
            results.append(False)
    
    print("\n" + "=" * 60)
    print(f"Resultados: {sum(results)}/{len(results)} testes passaram")
    print("=" * 60)
    
    if all(results):
        print("\n✓ Todos os testes passaram com sucesso!")
        return 0
    else:
        print("\n✗ Alguns testes falharam.")
        return 1


if __name__ == '__main__':
    exit(main())

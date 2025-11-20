#!/usr/bin/env python3
"""
Teste REAL da ferramenta de auto correção - sem passar automaticamente.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_auto_correction_real():
    """Testa se a ferramenta de auto correção REALMENTE funciona."""
    print("🔍 TESTE REAL - Ferramenta de Auto Correção")
    print("=" * 50)
    
    try:
        from agent_tools.methodology.self_correction_tool import auto_correct
        print("✅ Import da ferramenta funcionou")
    except Exception as e:
        print(f"❌ FALHA CRÍTICA: Não conseguiu importar auto_correct: {e}")
        return False
    
    # TESTE 1: Código com erro de sintaxe óbvio
    print("\n📋 TESTE 1: Erro de sintaxe óbvio")
    error_info = "SyntaxError: unexpected EOF while parsing"
    broken_code = "print('Hello World'"  # Falta parêntese
    
    try:
        result = auto_correct(error_info, broken_code)
        print(f"   Código original: {broken_code}")
        print(f"   Código corrigido: {result.corrected_code}")
        
        # VALIDAÇÃO REAL: O código corrigido deve ser executável
        try:
            exec(result.corrected_code)
            print("   ✅ Código corrigido executa sem erro")
            test1_passed = True
        except Exception as e:
            print(f"   ❌ Código corrigido ainda tem erro: {e}")
            test1_passed = False
            
        # VALIDAÇÃO: Deve ter corrigido o parêntese
        if "print('Hello World')" in result.corrected_code:
            print("   ✅ Parêntese foi corrigido")
        else:
            print("   ❌ Parêntese NÃO foi corrigido")
            test1_passed = False
            
    except Exception as e:
        print(f"   ❌ FALHA: auto_correct falhou: {e}")
        test1_passed = False
    
    # TESTE 2: Variável não definida
    print("\n📋 TESTE 2: Variável não definida")
    error_info = "NameError: name 'x' is not defined"
    broken_code = "print(x)"
    
    try:
        result = auto_correct(error_info, broken_code)
        print(f"   Código original: {broken_code}")
        print(f"   Código corrigido: {result.corrected_code}")
        
        # VALIDAÇÃO REAL: Deve definir a variável ou usar uma alternativa
        try:
            exec(result.corrected_code)
            print("   ✅ Código corrigido executa sem erro")
            test2_passed = True
        except Exception as e:
            print(f"   ❌ Código corrigido ainda tem erro: {e}")
            test2_passed = False
            
    except Exception as e:
        print(f"   ❌ FALHA: auto_correct falhou: {e}")
        test2_passed = False
    
    # TESTE 3: Código que já está correto (não deve mudar)
    print("\n📋 TESTE 3: Código já correto")
    error_info = ""
    correct_code = "print('Hello World')"
    
    try:
        result = auto_correct(error_info, correct_code)
        print(f"   Código original: {correct_code}")
        print(f"   Código corrigido: {result.corrected_code}")
        
        # VALIDAÇÃO: Código correto não deve ser alterado
        if result.corrected_code == correct_code:
            print("   ✅ Código correto não foi alterado")
            test3_passed = True
        else:
            print("   ❌ Código correto foi alterado desnecessariamente")
            test3_passed = False
            
    except Exception as e:
        print(f"   ❌ FALHA: auto_correct falhou: {e}")
        test3_passed = False
    
    # TESTE 4: Função sem return
    print("\n📋 TESTE 4: Função sem return")
    error_info = ""
    broken_code = """def soma(a, b):
    resultado = a + b"""
    
    try:
        result = auto_correct(error_info, broken_code)
        print(f"   Código original:\n{broken_code}")
        print(f"   Código corrigido:\n{result.corrected_code}")
        
        # VALIDAÇÃO: Deve adicionar return
        if "return" in result.corrected_code:
            print("   ✅ Return foi adicionado")
            test4_passed = True
        else:
            print("   ❌ Return NÃO foi adicionado")
            test4_passed = False
            
    except Exception as e:
        print(f"   ❌ FALHA: auto_correct falhou: {e}")
        test4_passed = False
    
    # RESUMO REAL
    print("\n" + "=" * 50)
    print("RESULTADO REAL DOS TESTES")
    print("=" * 50)
    
    tests = [test1_passed, test2_passed, test3_passed, test4_passed]
    passed = sum(tests)
    total = len(tests)
    
    print(f"Testes aprovados: {passed}/{total}")
    print(f"Taxa de sucesso: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("✅ FERRAMENTA FUNCIONA CORRETAMENTE")
        return True
    else:
        print("❌ FERRAMENTA TEM PROBLEMAS SÉRIOS")
        print("\nProblemas identificados:")
        if not test1_passed:
            print("- Não corrige erros de sintaxe básicos")
        if not test2_passed:
            print("- Não resolve variáveis não definidas")
        if not test3_passed:
            print("- Altera código que já está correto")
        if not test4_passed:
            print("- Não detecta funções sem return")
        return False

if __name__ == "__main__":
    success = test_auto_correction_real()
    sys.exit(0 if success else 1)
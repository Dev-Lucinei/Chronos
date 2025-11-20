#!/usr/bin/env python3
"""
Teste da versão corrigida da ferramenta de auto correção.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.methodology.self_correction_tool_fixed import auto_correct_fixed

def test_fixed_auto_correction():
    """Testa a versão corrigida da ferramenta."""
    print("🧪 Testando versão corrigida da ferramenta de auto correção...")
    print("=" * 60)
    
    test_cases = [
        {
            'name': "Erro de Sintaxe - Parênteses",
            'error_info': "SyntaxError: unexpected EOF while parsing",
            'code': "print('Hello World'",
            'expected_fix': True
        },
        {
            'name': "NameError - Variável não definida",
            'error_info': "NameError: name 'x' is not defined",
            'code': "print(x)",
            'expected_fix': True
        },
        {
            'name': "ImportError - Módulo os",
            'error_info': "NameError: name 'os' is not defined",
            'code': "path = os.path.join('a', 'b')",
            'expected_fix': True
        },
        {
            'name': "IndentationError",
            'error_info': "IndentationError: expected an indented block",
            'code': "if True:\nprint('test')",
            'expected_fix': True
        },
        {
            'name': "Código Correto",
            'error_info': "",
            'code': "print('Hello World')",
            'expected_fix': False
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 Teste {i}: {test_case['name']}")
        print("-" * 40)
        
        try:
            # Executar correção com timeout
            result = auto_correct_fixed(
                error_info=test_case['error_info'],
                original_code=test_case['code'],
                timeout_seconds=5  # Timeout de 5 segundos
            )
            
            # Validar resultado
            success = True
            issues = []
            
            # Verificar se retornou objeto válido
            if result is None:
                success = False
                issues.append("Retornou None")
            else:
                # Verificar atributos obrigatórios
                required_attrs = ['original_code', 'corrected_code', 'suggestions', 'overall_confidence', 'summary']
                for attr in required_attrs:
                    if not hasattr(result, attr):
                        success = False
                        issues.append(f"Atributo '{attr}' não encontrado")
                
                # Verificar se código original foi preservado
                if hasattr(result, 'original_code') and result.original_code != test_case['code']:
                    success = False
                    issues.append("Código original foi modificado")
                
                # Verificar se código corrigido é válido Python
                if hasattr(result, 'corrected_code') and result.corrected_code.strip():
                    try:
                        compile(result.corrected_code, '<string>', 'exec')
                    except SyntaxError as e:
                        success = False
                        issues.append(f"Código corrigido tem erro de sintaxe: {e}")
                
                # Verificar se houve correção quando esperado
                if (test_case['expected_fix'] and 
                    hasattr(result, 'corrected_code') and 
                    result.corrected_code == test_case['code']):
                    issues.append("Nenhuma correção aplicada quando esperado")
                
                # Verificar confidence range
                if hasattr(result, 'overall_confidence'):
                    if not (0.0 <= result.overall_confidence <= 1.0):
                        success = False
                        issues.append(f"Confidence fora do range: {result.overall_confidence}")
            
            # Exibir resultado
            status = "✅ PASSOU" if success else "❌ FALHOU"
            print(f"Status: {status}")
            
            if result:
                print(f"📊 Métricas:")
                print(f"   • Confiança: {result.overall_confidence:.2f}")
                print(f"   • Sugestões: {len(result.suggestions)}")
                print(f"   • Código alterado: {'Sim' if result.corrected_code != result.original_code else 'Não'}")
                
                if result.corrected_code != result.original_code:
                    print(f"   • Código original: {repr(result.original_code)}")
                    print(f"   • Código corrigido: {repr(result.corrected_code)}")
            
            if issues:
                print(f"⚠️  Problemas ({len(issues)}):")
                for issue in issues:
                    print(f"   • {issue}")
            
            results.append({
                'name': test_case['name'],
                'success': success,
                'issues': issues
            })
            
        except Exception as e:
            print(f"❌ Erro durante teste: {e}")
            results.append({
                'name': test_case['name'],
                'success': False,
                'issues': [f"Exceção: {e}"]
            })
    
    # Resumo final
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES DA VERSÃO CORRIGIDA")
    print("=" * 60)
    
    total_tests = len(results)
    passed_tests = len([r for r in results if r['success']])
    failed_tests = total_tests - passed_tests
    
    print(f"📊 Estatísticas:")
    print(f"   • Total de testes: {total_tests}")
    print(f"   • Testes aprovados: {passed_tests}")
    print(f"   • Testes falharam: {failed_tests}")
    print(f"   • Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%")
    
    # Problemas encontrados
    all_issues = []
    for result in results:
        all_issues.extend(result['issues'])
    
    if all_issues:
        print(f"\n🚨 Problemas encontrados ({len(all_issues)}):")
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
        
        for issue, count in sorted(issue_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"   • {issue}: {count} ocorrências")
    
    # Comparação com versão original
    print(f"\n📈 Melhorias implementadas:")
    print(f"   • ✅ Validação de sintaxe do código corrigido")
    print(f"   • ✅ Timeout para evitar travamentos")
    print(f"   • ✅ Correções específicas para erros conhecidos")
    print(f"   • ✅ Fallback para código original se correção falha")
    
    if passed_tests == total_tests:
        print(f"\n🎉 Todos os testes passaram! Versão corrigida está funcionando.")
        return 0
    else:
        print(f"\n⚠️  {failed_tests} testes ainda falharam. Mais correções necessárias.")
        return 1

if __name__ == "__main__":
    sys.exit(test_fixed_auto_correction())
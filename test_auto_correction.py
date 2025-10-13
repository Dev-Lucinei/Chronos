#!/usr/bin/env python3
"""
Teste de auto-correção.
"""

import sys
sys.path.insert(0, 'src')

from agent_tools.methodology import auto_correct

def test_auto_correction():
    """Testa a auto-correção de código."""
    
    print('🔧 TESTANDO AUTO-CORREÇÃO...')
    print('='*35)
    
    # Código com problema de imports
    buggy_code = '''
from pathlib import Path
from datetime import datetime
import json

def analyze_project():
    """Função com imports não permitidos."""
    data = {"score": 95}
    return data

result = analyze_project()
print(f"Score: {result['score']}")
'''
    
    error_info = "Código não é seguro: Import não permitido: pathlib"
    
    try:
        correction_plan = auto_correct(
            error_info=error_info,
            original_code=buggy_code,
            context={'task_description': 'Implementar analisador de projeto seguro'}
        )
        
        print('✅ Auto-correção concluída!')
        print(f'🎯 Confiança: {correction_plan.overall_confidence:.2f}')
        print(f'💡 Sugestões: {len(correction_plan.suggestions)}')
        print()
        
        if correction_plan.suggestions:
            print('🔧 Sugestões de correção:')
            for i, suggestion in enumerate(correction_plan.suggestions, 1):
                print(f'  {i}. {suggestion.description}')
                print(f'     Confiança: {suggestion.confidence:.2f}')
                print(f'     Explicação: {suggestion.explanation}')
        
        print()
        print('📝 Código corrigido:')
        print('-'*40)
        print(correction_plan.corrected_code)
        
        return correction_plan.overall_confidence > 0.5
        
    except Exception as e:
        print('❌ Erro:', str(e))
        return False

if __name__ == "__main__":
    test_auto_correction()
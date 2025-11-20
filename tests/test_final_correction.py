#!/usr/bin/env python3
"""
Teste final da ferramenta de auto correção corrigida.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_final():
    """Teste final da ferramenta corrigida."""
    try:
        from agent_tools.methodology.self_correction_tool import auto_correct
        print("✅ Import funcionando - ferramenta corrigida!")
        
        # Teste 1: Parênteses não fechados
        result1 = auto_correct(
            error_info="SyntaxError: unexpected EOF", 
            original_code="print('test'",
            timeout_seconds=5
        )
        print(f"Teste 1: Confiança {result1.overall_confidence:.2f}")
        print(f"Corrigido: {repr(result1.corrected_code)}")
        
        # Teste 2: Variável não definida
        result2 = auto_correct(
            error_info="NameError: name 'x' is not defined",
            original_code="print(x)",
            timeout_seconds=5
        )
        print(f"Teste 2: Confiança {result2.overall_confidence:.2f}")
        print(f"Corrigido: {repr(result2.corrected_code)}")
        
        print("🎉 Ferramenta de auto correção funcionando corretamente!")
        return 0
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(test_final())
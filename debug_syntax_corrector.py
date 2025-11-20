"""Debug script to see what's happening."""

import tempfile
from pathlib import Path

from src.agent_tools.script_testing.syntax_corrector import SyntaxCorrector


def debug_indentation():
    """Debug indentação."""
    print("Debug: Correção de indentação")
    
    corrector = SyntaxCorrector()
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
        f.write("""def hello():
\tprint("Hello")
\tif True:
\t\tprint("World")
""")
    
    try:
        result = corrector.correct_syntax(temp_path, backup=False)
        corrected_code = temp_path.read_text(encoding='utf-8')
        
        print("Código corrigido:")
        print(repr(corrected_code))
        print("\nCódigo formatado:")
        print(corrected_code)
        
        # Check for the expected string
        if '    print("Hello")' in corrected_code:
            print("✓ Indentação correta encontrada")
        else:
            print("✗ Indentação esperada não encontrada")
            print("Procurando por: '    print(\"Hello\")'")
            
    finally:
        temp_path.unlink()


def debug_spacing():
    """Debug espaçamento."""
    print("\n\nDebug: Correção de espaçamento")
    
    corrector = SyntaxCorrector()
    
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
        result = corrector.correct_syntax(temp_path, backup=False)
        corrected_code = temp_path.read_text(encoding='utf-8')
        
        print("Código corrigido:")
        print(repr(corrected_code))
        print("\nCódigo formatado:")
        print(corrected_code)
        
        # Check for the expected string
        if 'result = a + b + c' in corrected_code:
            print("✓ Espaçamento correto encontrado")
        else:
            print("✗ Espaçamento esperado não encontrado")
            print("Procurando por: 'result = a + b + c'")
            
    finally:
        temp_path.unlink()


if __name__ == '__main__':
    debug_indentation()
    debug_spacing()

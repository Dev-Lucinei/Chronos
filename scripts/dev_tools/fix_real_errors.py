# -*- coding: utf-8 -*-
"""Script para corrigir os erros reais encontrados no projeto."""

import sys
from pathlib import Path

def fix_bom_files():
    """Corrigir arquivos com BOM (U+FEFF)."""
    project_root = Path(__file__).parent
    
    bom_files = [
        "scripts/src/__init__.py",
        "scripts/tests/__init__.py", 
        "scripts/tests/fixtures/__init__.py",
        "scripts/tests/integration/__init__.py",
        "scripts/tests/unit/__init__.py",
        "scripts/tests/unit/api/__init__.py",
        "scripts/tests/unit/core/__init__.py",
        "scripts/tests/unit/methodology/__init__.py",
        "scripts/tests/unit/optimization/__init__.py",
        "scripts/tests/unit/tools/__init__.py",
        "scripts/tests/unit/utils/__init__.py",
        "scripts/src/agent_tools/api/__init__.py",
        "scripts/src/agent_tools/config/__init__.py",
        "scripts/src/agent_tools/core/__init__.py",
        "scripts/src/agent_tools/methodology/__init__.py",
        "scripts/src/agent_tools/optimization/__init__.py",
        "scripts/src/agent_tools/tools/__init__.py",
        "scripts/src/agent_tools/utils/__init__.py"
    ]
    
    fixed_count = 0
    for file_path in bom_files:
        full_path = project_root / file_path
        if full_path.exists():
            try:
                with open(full_path, 'r', encoding='utf-8-sig') as f:
                    content = f.read()
                
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print(f"[CORRIGIDO] BOM removido: {file_path}")
                fixed_count += 1
            except Exception as e:
                print(f"[ERRO] Falha ao corrigir {file_path}: {e}")
    
    return fixed_count

def fix_syntax_errors():
    """Corrigir erros de sintaxe específicos."""
    project_root = Path(__file__).parent
    fixed_count = 0
    
    # 1. Corrigir validate_semantic_analysis.py
    file1 = project_root / "scripts/validate_semantic_analysis.py"
    if file1.exists():
        try:
            with open(file1, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Procurar e corrigir string não fechada
            if '"""' in content and content.count('"""') % 2 != 0:
                # Adicionar """ no final se necessário
                if not content.rstrip().endswith('"""'):
                    content = content.rstrip() + '\n"""\n'
                
                with open(file1, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print(f"[CORRIGIDO] String fechada: {file1.relative_to(project_root)}")
                fixed_count += 1
        except Exception as e:
            print(f"[ERRO] Falha ao corrigir {file1}: {e}")
    
    # 2. Corrigir duplication_reporter.py
    file2 = project_root / "src/agent_tools/documentation/duplication_reporter.py"
    if file2.exists():
        try:
            with open(file2, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Procurar linha 26 com colchete não fechado
            if len(lines) >= 26:
                line26 = lines[25]  # índice 25 = linha 26
                if '[' in line26 and ']' not in line26:
                    # Adicionar ] no final da linha
                    lines[25] = line26.rstrip() + ']\n'
                    
                    with open(file2, 'w', encoding='utf-8') as f:
                        f.writelines(lines)
                    
                    print(f"[CORRIGIDO] Colchete fechado: {file2.relative_to(project_root)}")
                    fixed_count += 1
        except Exception as e:
            print(f"[ERRO] Falha ao corrigir {file2}: {e}")
    
    return fixed_count

def main():
    """Executar correções."""
    print("CORRIGINDO ERROS REAIS DO PROJETO")
    print("=" * 50)
    
    # Corrigir arquivos BOM
    print("\n1. Corrigindo arquivos com BOM...")
    bom_fixed = fix_bom_files()
    
    # Corrigir erros de sintaxe
    print("\n2. Corrigindo erros de sintaxe...")
    syntax_fixed = fix_syntax_errors()
    
    total_fixed = bom_fixed + syntax_fixed
    
    print("\n" + "=" * 50)
    print("RESUMO DAS CORREÇÕES")
    print("=" * 50)
    print(f"Arquivos BOM corrigidos: {bom_fixed}")
    print(f"Erros de sintaxe corrigidos: {syntax_fixed}")
    print(f"Total de correções: {total_fixed}")
    
    if total_fixed > 0:
        print("\n[SUCESSO] Correções aplicadas!")
        print("Execute 'python check_project.py' para verificar.")
    else:
        print("\n[INFO] Nenhuma correção necessária.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
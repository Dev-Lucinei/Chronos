# -*- coding: utf-8 -*-
"""Script direto para verificar problemas reais no projeto K@-75."""

import ast
import sys
from pathlib import Path

def check_syntax(file_path):
    """Verificar sintaxe de um arquivo Python."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        ast.parse(content)
        return True, None
    except SyntaxError as e:
        return False, f"Linha {e.lineno}: {e.msg}"
    except Exception as e:
        return False, f"Erro ao ler arquivo: {e}"

def main():
    """Verificar todos os arquivos Python do projeto."""
    project_root = Path(__file__).parent
    
    print("VERIFICANDO PROJETO K@-75")
    print("=" * 50)
    
    # Diretórios a ignorar
    ignore_dirs = {'__pycache__', '.git', '.vscode', 'venv', 'env', '.kiro'}
    
    # Encontrar arquivos Python do projeto
    python_files = []
    for py_file in project_root.rglob("*.py"):
        # Ignorar diretórios específicos
        if any(ignore_dir in py_file.parts for ignore_dir in ignore_dirs):
            continue
        python_files.append(py_file)
    
    print(f"Encontrados {len(python_files)} arquivos Python")
    print()
    
    # Verificar cada arquivo
    errors_found = 0
    files_with_errors = []
    
    for py_file in python_files:
        rel_path = py_file.relative_to(project_root)
        print(f"Verificando: {rel_path}")
        
        is_valid, error_msg = check_syntax(py_file)
        
        if is_valid:
            print(f"   [OK]")
        else:
            print(f"   [ERRO]: {error_msg}")
            errors_found += 1
            files_with_errors.append((rel_path, error_msg))
    
    print()
    print("=" * 50)
    print("RESUMO")
    print("=" * 50)
    print(f"Arquivos verificados: {len(python_files)}")
    print(f"Arquivos com erro: {errors_found}")
    print(f"Arquivos OK: {len(python_files) - errors_found}")
    
    if files_with_errors:
        print()
        print("ARQUIVOS COM PROBLEMAS:")
        for file_path, error in files_with_errors:
            print(f"   {file_path}: {error}")
    else:
        print()
        print("TODOS OS ARQUIVOS ESTAO OK!")
    
    return errors_found

if __name__ == "__main__":
    errors = main()
    sys.exit(errors)
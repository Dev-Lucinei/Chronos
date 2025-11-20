"""Script simplificado para testar scripts do projeto."""

import ast
import sys
from pathlib import Path
from collections import defaultdict

def analyze_python_file(file_path):
    """Analisar um arquivo Python."""
    results = {
        'path': str(file_path),
        'syntax_valid': True,
        'errors': [],
        'imports': [],
        'functions': 0,
        'classes': 0,
        'lines': 0
    }
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Contar linhas
        results['lines'] = len([line for line in content.split('\n') if line.strip()])
        
        # Tentar fazer parse do AST
        try:
            tree = ast.parse(content)
            
            # Contar elementos
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    results['functions'] += 1
                elif isinstance(node, ast.ClassDef):
                    results['classes'] += 1
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        results['imports'].append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        results['imports'].append(node.module)
        
        except SyntaxError as e:
            results['syntax_valid'] = False
            results['errors'].append({
                'type': 'syntax_error',
                'line': e.lineno,
                'message': str(e.msg)
            })
    
    except Exception as e:
        results['errors'].append({
            'type': 'file_error',
            'line': 0,
            'message': str(e)
        })
    
    return results

def main():
    """Executar análise simplificada."""
    project_root = Path(__file__).parent
    
    print("=" * 60)
    print("ANÁLISE SIMPLIFICADA - PROJETO K@-75")
    print("=" * 60)
    print(f"Projeto: {project_root}")
    print()
    
    # Encontrar todos os arquivos Python
    python_files = list(project_root.rglob("*.py"))
    
    print(f"Encontrados {len(python_files)} arquivos Python")
    print()
    
    # Analisar cada arquivo
    results = []
    syntax_errors = 0
    total_errors = 0
    
    for py_file in python_files:
        print(f"Analisando: {py_file.relative_to(project_root)}")
        result = analyze_python_file(py_file)
        results.append(result)
        
        if not result['syntax_valid']:
            syntax_errors += 1
        
        total_errors += len(result['errors'])
    
    print()
    print("=" * 60)
    print("RESULTADOS")
    print("=" * 60)
    print(f"Arquivos analisados: {len(results)}")
    print(f"Arquivos com erro de sintaxe: {syntax_errors}")
    print(f"Total de erros: {total_errors}")
    
    # Mostrar estatísticas
    total_lines = sum(r['lines'] for r in results)
    total_functions = sum(r['functions'] for r in results)
    total_classes = sum(r['classes'] for r in results)
    
    print(f"Total de linhas: {total_lines}")
    print(f"Total de funções: {total_functions}")
    print(f"Total de classes: {total_classes}")
    
    # Mostrar arquivos com erros
    if syntax_errors > 0:
        print()
        print("ARQUIVOS COM ERROS DE SINTAXE:")
        for result in results:
            if not result['syntax_valid']:
                rel_path = Path(result['path']).relative_to(project_root)
                print(f"  - {rel_path}")
                for error in result['errors']:
                    if error['type'] == 'syntax_error':
                        print(f"    Linha {error['line']}: {error['message']}")
    
    # Mostrar imports mais comuns
    all_imports = []
    for result in results:
        all_imports.extend(result['imports'])
    
    if all_imports:
        import_counts = defaultdict(int)
        for imp in all_imports:
            import_counts[imp.split('.')[0]] += 1
        
        print()
        print("IMPORTS MAIS COMUNS:")
        for imp, count in sorted(import_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  - {imp}: {count} vezes")
    
    # Verificar se há dependências não padrão
    standard_libs = {
        'os', 'sys', 'pathlib', 'datetime', 'json', 'ast', 'collections',
        'typing', 'dataclasses', 'enum', 'tempfile', 'shutil', 'unittest',
        'importlib', 're', 'math', 'time', 'hashlib'
    }
    
    third_party = set()
    for imp in all_imports:
        base_imp = imp.split('.')[0]
        if base_imp not in standard_libs and not base_imp.startswith('src'):
            third_party.add(base_imp)
    
    if third_party:
        print()
        print("DEPENDÊNCIAS EXTERNAS DETECTADAS:")
        for dep in sorted(third_party):
            print(f"  - {dep}")
    
    print()
    print("Análise concluída!")

if __name__ == "__main__":
    main()
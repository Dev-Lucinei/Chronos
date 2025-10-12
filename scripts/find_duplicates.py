#!/usr/bin/env python3
"""
Ferramenta para encontrar arquivos duplicados no projeto Agent Tools Toolkit.
Baseada na ferramenta comparar_arquivos.py existente, mas expandida para busca automática.
"""

import os
import sys
import hashlib
import argparse
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Set

def calculate_file_hash(file_path: Path) -> str:
    """Calcula hash MD5 do conteúdo do arquivo."""
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
            return hashlib.md5(content).hexdigest()
    except Exception as e:
        print(f"⚠️  Erro ao ler {file_path}: {e}")
        return ""

def calculate_content_hash(file_path: Path) -> str:
    """Calcula hash do conteúdo textual (ignora diferenças de encoding)."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read().strip()
            return hashlib.md5(content.encode('utf-8')).hexdigest()
    except Exception as e:
        print(f"⚠️  Erro ao ler conteúdo de {file_path}: {e}")
        return ""

def should_skip_file(file_path: Path, skip_patterns: Set[str]) -> bool:
    """Verifica se o arquivo deve ser ignorado."""
    # Ignorar arquivos em diretórios específicos
    skip_dirs = {'.git', '__pycache__', '.pytest_cache', 'venv', 'node_modules', '.optimization_cache'}
    
    for part in file_path.parts:
        if part in skip_dirs:
            return True
    
    # Ignorar extensões específicas
    skip_extensions = {'.pyc', '.pyo', '.log', '.tmp', '.cache'}
    if file_path.suffix in skip_extensions:
        return True
    
    # Ignorar padrões específicos
    file_name = file_path.name
    for pattern in skip_patterns:
        if pattern in file_name:
            return True
    
    return False

def find_duplicate_files(root_dir: Path, skip_patterns: Set[str] = None) -> Dict[str, List[Path]]:
    """Encontra arquivos duplicados baseado no hash do conteúdo."""
    if skip_patterns is None:
        skip_patterns = set()
    
    file_hashes = defaultdict(list)
    
    print(f"🔍 Procurando arquivos duplicados em: {root_dir}")
    print("=" * 60)
    
    # Percorrer todos os arquivos
    for file_path in root_dir.rglob('*'):
        if not file_path.is_file():
            continue
            
        if should_skip_file(file_path, skip_patterns):
            continue
        
        # Calcular hash do conteúdo
        content_hash = calculate_content_hash(file_path)
        if content_hash:
            file_hashes[content_hash].append(file_path)
    
    # Filtrar apenas grupos com duplicatas
    duplicates = {hash_val: files for hash_val, files in file_hashes.items() if len(files) > 1}
    
    return duplicates

def compare_duplicate_files(file1: Path, file2: Path) -> None:
    """Compara dois arquivos duplicados usando a lógica da ferramenta original."""
    print(f"\n📋 Comparando arquivos duplicados:")
    print(f"   1: {file1}")
    print(f"   2: {file2}")
    
    try:
        with open(file1, 'r', encoding='utf-8', errors='ignore') as f1:
            content1 = f1.read()
        with open(file2, 'r', encoding='utf-8', errors='ignore') as f2:
            content2 = f2.read()
        
        if content1.strip() == content2.strip():
            print("   ✅ Conteúdo idêntico")
        else:
            print("   ⚠️  Pequenas diferenças encontradas")
            
        # Mostrar tamanhos
        size1 = file1.stat().st_size
        size2 = file2.stat().st_size
        print(f"   📏 Tamanhos: {size1} bytes vs {size2} bytes")
        
    except Exception as e:
        print(f"   ❌ Erro na comparação: {e}")

def analyze_duplicates(duplicates: Dict[str, List[Path]]) -> None:
    """Analisa e reporta arquivos duplicados encontrados."""
    if not duplicates:
        print("✅ Nenhum arquivo duplicado encontrado!")
        return
    
    print(f"❌ Encontrados {len(duplicates)} grupos de arquivos duplicados:")
    print("=" * 60)
    
    total_duplicates = 0
    
    for i, (hash_val, files) in enumerate(duplicates.items(), 1):
        print(f"\n🔍 Grupo {i} - Hash: {hash_val[:8]}...")
        print(f"   📁 {len(files)} arquivos duplicados:")
        
        for file_path in files:
            size = file_path.stat().st_size
            print(f"   • {file_path} ({size} bytes)")
        
        total_duplicates += len(files) - 1  # -1 porque um é o original
        
        # Comparar os dois primeiros arquivos do grupo
        if len(files) >= 2:
            compare_duplicate_files(files[0], files[1])
    
    print("\n" + "=" * 60)
    print(f"📊 Resumo:")
    print(f"   • {len(duplicates)} grupos de duplicatas")
    print(f"   • {total_duplicates} arquivos duplicados")
    print(f"   • Potencial economia de espaço ao remover duplicatas")

def suggest_cleanup(duplicates: Dict[str, List[Path]]) -> None:
    """Sugere ações de limpeza para arquivos duplicados."""
    if not duplicates:
        return
    
    print("\n🧹 Sugestões de Limpeza:")
    print("=" * 60)
    
    for i, (hash_val, files) in enumerate(duplicates.items(), 1):
        print(f"\n📁 Grupo {i}:")
        
        # Analisar quais arquivos manter/remover
        files_by_location = {}
        for file_path in files:
            location = str(file_path.parent)
            if location not in files_by_location:
                files_by_location[location] = []
            files_by_location[location].append(file_path)
        
        # Sugerir qual manter
        if 'src' in str(files[0]) or 'docs' in str(files[0]):
            keep_file = files[0]
            remove_files = files[1:]
        else:
            keep_file = files[0]
            remove_files = files[1:]
        
        print(f"   ✅ Manter: {keep_file}")
        for remove_file in remove_files:
            print(f"   🗑️  Considerar remover: {remove_file}")

def main():
    """Função principal."""
    parser = argparse.ArgumentParser(
        description="Encontra arquivos duplicados no projeto Agent Tools Toolkit",
        epilog="Exemplo: python find_duplicates.py --root . --skip-patterns test_ backup_"
    )
    
    parser.add_argument(
        "--root", 
        type=str, 
        default=".", 
        help="Diretório raiz para busca (padrão: diretório atual)"
    )
    
    parser.add_argument(
        "--skip-patterns",
        nargs="*",
        default=[],
        help="Padrões de nomes de arquivo para ignorar"
    )
    
    parser.add_argument(
        "--suggest-cleanup",
        action="store_true",
        help="Sugerir ações de limpeza"
    )
    
    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("FILE1", "FILE2"),
        help="Comparar dois arquivos específicos (modo compatibilidade)"
    )
    
    args = parser.parse_args()
    
    # Modo compatibilidade com comparar_arquivos.py
    if args.compare:
        from scripts.comparar_arquivos import compare_files
        compare_files(args.compare[0], args.compare[1])
        return
    
    # Busca por duplicatas
    root_path = Path(args.root).resolve()
    
    if not root_path.exists():
        print(f"❌ Erro: Diretório '{root_path}' não existe")
        sys.exit(1)
    
    skip_patterns = set(args.skip_patterns)
    
    print("🔍 Agent Tools Toolkit - Detector de Arquivos Duplicados")
    print("=" * 60)
    print(f"📁 Diretório: {root_path}")
    if skip_patterns:
        print(f"🚫 Ignorando padrões: {', '.join(skip_patterns)}")
    print()
    
    # Encontrar duplicatas
    duplicates = find_duplicate_files(root_path, skip_patterns)
    
    # Analisar resultados
    analyze_duplicates(duplicates)
    
    # Sugerir limpeza se solicitado
    if args.suggest_cleanup:
        suggest_cleanup(duplicates)
    
    print(f"\n🎯 Busca concluída em: {root_path}")

if __name__ == "__main__":
    main()
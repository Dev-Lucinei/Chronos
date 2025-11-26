#!/usr/bin/env python3
"""
Script Automatizado de Refatoração SRP
Remove print statements de classes de análise/lógica de negócio
"""

import re
from pathlib import Path
from typing import List, Tuple

def remove_prints_from_file(file_path: Path) -> Tuple[bool, int]:
    """
    Remove print statements de um arquivo Python.
    
    Returns:
        Tuple de (modificado: bool, prints_removidos: int)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        lines = content.split('\n')
        modified_lines = []
        prints_removed = 0
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Detectar linhas com print (exceto dentro de strings/docstrings)
            # Padrão simples: linhas que começam com espaços + print(
            stripped = line.lstrip()
            
            if stripped.startswith('print('):
                # Verificar se é um print multi-linha
                if stripped.count('(') > stripped.count(')'):
                    # Multi-linha, pular até fechar
                    while i < len(lines) and lines[i].count(')') == 0:
                        i += 1
                    i += 1  # Pular a linha de fechamento também
                    prints_removed += 1
                    continue
                else:
                    # Linha única, remover
                    prints_removed += 1
                    i += 1
                    continue
            
            # Manter linha
            modified_lines.append(line)
            i += 1
        
        if prints_removed > 0:
            new_content = '\n'.join(modified_lines)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True, prints_removed
        
        return False, 0
        
    except Exception as e:
        print(f"❌ Erro ao processar {file_path}: {e}")
        return False, 0


def refactor_documentation_classes():
    """Refatora classes de documentação removendo prints."""
    
    # Lista de arquivos a refatorar (baseada no relatório)
    target_files = [
        "src/agent_tools/documentation/coherence_analyzer.py",
        "src/agent_tools/documentation/comprehensive_analysis.py",
        "src/agent_tools/documentation/consolidation_engine.py",
        "src/agent_tools/documentation/cross_references.py",
        "src/agent_tools/documentation/cross_reference_manager.py",
        "src/agent_tools/documentation/document_clustering.py",
        "src/agent_tools/documentation/duplication_detector.py",
        "src/agent_tools/documentation/ecosystem_analyzer.py",
        "src/agent_tools/documentation/maintainability_analyzer.py",
        "src/agent_tools/documentation/maintainability_metrics.py",
        "src/agent_tools/documentation/merge_recommender.py",
        "src/agent_tools/documentation/optimization_reporter.py",
        "src/agent_tools/documentation/organizer.py",
        "src/agent_tools/documentation/refactoring_advisor.py",
        "src/agent_tools/documentation/refactoring_suggestions.py",
        "src/agent_tools/documentation/search.py",
        "src/agent_tools/documentation/template_applicator.py",
    ]
    
    print("🔧 Iniciando Refatoração Automática SRP")
    print("=" * 60)
    
    total_files = 0
    total_prints = 0
    modified_files = []
    
    for file_rel_path in target_files:
        file_path = Path(file_rel_path)
        
        if not file_path.exists():
            print(f"⚠️  Arquivo não encontrado: {file_path}")
            continue
        
        print(f"\n📄 Processando: {file_path.name}")
        modified, prints_removed = remove_prints_from_file(file_path)
        
        if modified:
            total_files += 1
            total_prints += prints_removed
            modified_files.append(str(file_path))
            print(f"   ✅ Removidos {prints_removed} print(s)")
        else:
            print(f"   ℹ️  Nenhum print encontrado")
    
    print("\n" + "=" * 60)
    print("📊 RESUMO DA REFATORAÇÃO")
    print("=" * 60)
    print(f"Arquivos Modificados: {total_files}")
    print(f"Prints Removidos: {total_prints}")
    
    if modified_files:
        print("\n📝 Arquivos Alterados:")
        for f in modified_files:
            print(f"  - {f}")
    
    print("\n✅ Refatoração concluída!")
    print("⚠️  Execute `python scripts/run_full_analysis.py` para verificar")


if __name__ == "__main__":
    refactor_documentation_classes()

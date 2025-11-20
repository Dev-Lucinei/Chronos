"""
Demonstração do Sistema de Análise de Dependências

Este script demonstra como usar o sistema de análise de dependências
para descobrir scripts, analisar imports e detectar dependências circulares.
"""

import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agent_tools.script_testing import (
    ScriptDiscovery,
    DependencyAnalyzer
)


def main():
    """Executa demonstração da análise de dependências."""
    print("=" * 70)
    print("DEMONSTRAÇÃO: Sistema de Análise de Dependências")
    print("=" * 70)
    print()
    
    # Definir diretório do projeto a analisar
    # Vamos analisar o próprio módulo script_testing
    project_root = Path(__file__).parent.parent
    target_dir = project_root / "src" / "agent_tools" / "script_testing"
    
    if not target_dir.exists():
        print(f"❌ Diretório não encontrado: {target_dir}")
        return
    
    print(f"📁 Analisando diretório: {target_dir}")
    print()
    
    # Fase 1: Descoberta de Scripts
    print("🔍 FASE 1: Descoberta de Scripts")
    print("-" * 70)
    
    discovery = ScriptDiscovery()
    scripts = discovery.discover(target_dir)
    
    print(f"✓ {len(scripts)} scripts Python descobertos:")
    for script in scripts:
        print(f"  - {script.name}")
    print()
    
    # Fase 2: Análise de Dependências
    print("🔗 FASE 2: Análise de Dependências")
    print("-" * 70)
    
    analyzer = DependencyAnalyzer(project_root=project_root)
    result = analyzer.analyze_project_dependencies(scripts)
    
    print(result)
    print()
    
    # Fase 3: Detalhes do Grafo
    print("📊 FASE 3: Detalhes do Grafo de Dependências")
    print("-" * 70)
    
    graph = result.graph
    
    print(f"Total de nós (scripts): {len(graph.nodes)}")
    print(f"Total de arestas (dependências): {sum(len(deps) for deps in graph.edges.values())}")
    print()
    
    # Mostrar dependências de cada script
    print("Dependências por script:")
    for script in sorted(graph.nodes):
        deps = graph.get_dependencies(script)
        dependents = graph.get_dependents(script)
        
        print(f"\n  📄 {script.name}")
        
        if deps:
            print(f"    ↓ Depende de ({len(deps)}):")
            for dep in sorted(deps):
                print(f"      - {dep.name}")
        
        if dependents:
            print(f"    ↑ É usado por ({len(dependents)}):")
            for dependent in sorted(dependents):
                print(f"      - {dependent.name}")
        
        if not deps and not dependents:
            print("    (sem dependências)")
    
    print()
    
    # Fase 4: Análise de Ciclos
    if result.circular_dependencies:
        print("⚠️  FASE 4: Dependências Circulares Detectadas")
        print("-" * 70)
        
        for i, cycle in enumerate(result.circular_dependencies, 1):
            print(f"\n  Ciclo #{i}:")
            print(f"    Tamanho: {cycle.cycle_length} scripts")
            print(f"    Caminho: {' → '.join([p.name for p in cycle.cycle])}")
        
        print()
        
        # Scripts envolvidos em ciclos
        scripts_in_cycles = graph.get_scripts_in_cycles()
        print(f"  Total de scripts em ciclos: {len(scripts_in_cycles)}")
        for script in sorted(scripts_in_cycles):
            print(f"    - {script.name}")
    else:
        print("✓ FASE 4: Nenhuma Dependência Circular Detectada")
        print("-" * 70)
        print("  O projeto está livre de dependências circulares!")
    
    print()
    
    # Fase 5: Métricas de Acoplamento
    print("📈 FASE 5: Métricas de Acoplamento")
    print("-" * 70)
    
    metrics = result.metrics
    print(f"  Scripts com mais dependências:")
    for script in metrics.scripts_with_max_dependencies[:5]:
        dep_count = graph.get_dependency_count(script)
        print(f"    - {script.name}: {dep_count} dependências")
    
    print()
    
    # Análise de qualidade
    if metrics.avg_dependencies_per_script > 5:
        print("  ⚠️  Alto acoplamento detectado!")
        print("     Considere refatorar para reduzir dependências.")
    elif metrics.avg_dependencies_per_script > 3:
        print("  ⚡ Acoplamento moderado.")
        print("     Projeto está razoavelmente organizado.")
    else:
        print("  ✓ Baixo acoplamento!")
        print("    Projeto bem modularizado.")
    
    print()
    print("=" * 70)
    print("Análise concluída com sucesso!")
    print("=" * 70)


if __name__ == "__main__":
    main()

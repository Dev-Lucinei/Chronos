#!/usr/bin/env python3
"""
Demonstração do sistema de scoring de confiança de obsolescência.

Este script demonstra as funcionalidades implementadas na tarefa 8.3:
- Sistema de scoring de confiança para remoções
- Sugestões de substituição para componentes obsoletos  
- Análise de impacto para remoções propostas
"""

import sys
import json
from pathlib import Path

# Adicionar src ao path para importação
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from agent_tools.documentation.obsolescence_detector import ObsolescenceDetector


def main():
    """Demonstração principal do sistema de confiança de obsolescência."""
    print("🔍 DEMONSTRAÇÃO: Sistema de Scoring de Confiança de Obsolescência")
    print("=" * 70)
    
    # Usar o diretório atual do projeto como exemplo
    project_root = Path(__file__).parent.parent
    print(f"📁 Analisando projeto: {project_root}")
    
    # Inicializar detector
    detector = ObsolescenceDetector(str(project_root))
    
    print("\n1️⃣ EXECUTANDO ANÁLISE TEMPORAL E DE USO...")
    print("-" * 50)
    
    # Descobrir arquivos do projeto
    file_paths = detector._discover_project_files()
    print(f"   Arquivos encontrados: {len(file_paths)}")
    
    # Executar análise temporal
    detector.temporal_analyzer.analyze_temporal_patterns(file_paths[:20])  # Limitar para demo
    detector.temporal_analyzer.build_dependency_graph(file_paths[:20])
    detector.temporal_analyzer.calculate_usage_metrics()
    
    print(f"   Padrões de uso analisados: {len(detector.temporal_analyzer.usage_patterns)}")
    
    print("\n2️⃣ GERANDO RELATÓRIO DE OBSOLESCÊNCIA COM CONFIANÇA...")
    print("-" * 50)
    
    # Gerar relatório completo
    report = detector.generate_comprehensive_obsolescence_report()
    
    # Mostrar resumo
    summary = report.get('summary', {})
    metadata = report.get('metadata', {})
    print(f"   📊 Arquivos analisados: {metadata.get('total_files_analyzed', 'N/A')}")
    print(f"   🗑️  Arquivos obsoletos: {summary.get('obsolete_files_found', 0)}")
    print(f"   ✅ Alta confiança: {summary.get('high_confidence_removals', 0)}")
    print(f"   ⚠️  Média confiança: {summary.get('medium_confidence_removals', 0)}")
    print(f"   ❓ Baixa confiança: {summary.get('low_confidence_removals', 0)}")
    print(f"   ⏱️  Esforço estimado: {summary.get('estimated_cleanup_effort_hours', 0):.1f} horas")
    
    print("\n3️⃣ ANÁLISE DE CONFIANÇA POR CATEGORIA...")
    print("-" * 50)
    
    confidence_cats = report['confidence_categories']
    
    # Mostrar exemplos de alta confiança
    if confidence_cats['high_confidence']:
        print("   🔴 ALTA CONFIANÇA (remoção recomendada):")
        for item in confidence_cats['high_confidence'][:3]:
            print(f"      • {Path(item['file_path']).name}")
            print(f"        Obsolescência: {item['obsolescence_score']:.2f}")
            print(f"        Confiança: {item['confidence_level']:.2f}")
            if item['replacement_suggestions']:
                print(f"        Sugestão: {item['replacement_suggestions'][0]}")
            print()
    
    # Mostrar exemplos de média confiança
    if confidence_cats['medium_confidence']:
        print("   🟡 MÉDIA CONFIANÇA (revisão manual recomendada):")
        for item in confidence_cats['medium_confidence'][:2]:
            print(f"      • {Path(item['file_path']).name}")
            print(f"        Obsolescência: {item['obsolescence_score']:.2f}")
            print(f"        Confiança: {item['confidence_level']:.2f}")
            print()
    
    print("\n4️⃣ ANÁLISE DE IMPACTO DETALHADA...")
    print("-" * 50)
    
    # Mostrar análise de impacto para arquivos de alta confiança
    high_confidence_items = confidence_cats['high_confidence']
    if high_confidence_items:
        example = high_confidence_items[0]
        impact = example.get('impact_analysis', {})
        
        print(f"   📄 Exemplo: {Path(example['file_path']).name}")
        print(f"      Dependências diretas: {impact.get('direct_dependencies', 0)}")
        print(f"      Módulos importados: {impact.get('imported_modules', 0)}")
        print(f"      Nível de risco: {impact.get('risk_assessment', 'unknown')}")
        print(f"      Complexidade migração: {impact.get('migration_complexity', 'unknown')}")
        print(f"      Esforço estimado: {impact.get('estimated_effort_hours', 0):.1f} horas")
        print(f"      Criticidade: {impact.get('criticality', 'unknown')}")
        
        if impact.get('affected_components'):
            print(f"      Componentes afetados: {len(impact['affected_components'])}")
    
    print("\n5️⃣ RECOMENDAÇÕES PRIORIZADAS...")
    print("-" * 50)
    
    for rec in report['recommendations']:
        priority_icon = "🔴" if rec['priority'] == 'high' else "🟡" if rec['priority'] == 'medium' else "🟢"
        print(f"   {priority_icon} {rec['description']}")
        print(f"      Esforço: {rec['estimated_effort']:.1f} horas")
        print(f"      Exemplos: {', '.join([Path(f).name for f in rec['files'][:3]])}")
        print()
    
    print("\n6️⃣ AVALIAÇÃO DE RISCO...")
    print("-" * 50)
    
    risk = report['risk_assessment']
    risk_icon = "🔴" if risk['overall_risk_level'] == 'high' else "🟡" if risk['overall_risk_level'] == 'medium' else "🟢"
    
    print(f"   {risk_icon} Nível de risco geral: {risk['overall_risk_level'].upper()}")
    print(f"   📊 Arquivos de alto risco: {risk['high_risk_files_count']}")
    print(f"   ⚠️  Componentes críticos: {risk['critical_components_count']}")
    print(f"   🎯 Abordagem recomendada: {risk['recommended_approach']}")
    
    print("\n   🛡️ Estratégias de mitigação:")
    for strategy in risk['mitigation_strategies'][:3]:
        print(f"      • {strategy}")
    
    print("\n7️⃣ DETECÇÃO DE CÓDIGO MORTO...")
    print("-" * 50)
    
    dead_code = report['dead_code_analysis']
    dead_summary = dead_code['summary']
    
    print(f"   🧹 Items de código morto: {dead_summary['dead_code_items_found']}")
    print(f"   ✅ Remoções de alta confiança: {dead_summary['high_confidence_removals']}")
    
    if dead_code['dead_code_reports']:
        print("\n   Exemplos de código morto:")
        for item in dead_code['dead_code_reports'][:3]:
            confidence_bar = "█" * int(item['confidence_score'] * 10)
            print(f"      • {Path(item['file_path']).name}:{item['line_number']}")
            print(f"        Tipo: {item['dead_code_type']}")
            print(f"        Item: {item['item_name']}")
            print(f"        Confiança: {confidence_bar} {item['confidence_score']:.2f}")
            print()
    
    print("\n8️⃣ SALVANDO RELATÓRIO DETALHADO...")
    print("-" * 50)
    
    # Salvar relatório completo
    output_path = project_root / "obsolescence_analysis_report.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"   💾 Relatório completo salvo em: {output_path}")
    print(f"   📏 Tamanho do relatório: {output_path.stat().st_size / 1024:.1f} KB")
    
    print("\n✅ DEMONSTRAÇÃO CONCLUÍDA!")
    print("=" * 70)
    print("O sistema de scoring de confiança de obsolescência está funcionando corretamente.")
    print("Principais funcionalidades implementadas:")
    print("  • Sistema de scoring de confiança para remoções")
    print("  • Sugestões de substituição para componentes obsoletos")
    print("  • Análise de impacto detalhada para remoções propostas")
    print("  • Categorização por níveis de confiança")
    print("  • Recomendações priorizadas de limpeza")
    print("  • Avaliação de risco abrangente")


if __name__ == '__main__':
    main()
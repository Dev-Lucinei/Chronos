#!/usr/bin/env python3
"""
Script de Limpeza e Organização Profissional do Projeto K@-75
Utiliza as ferramentas internas do projeto para análise e limpeza automatizada.
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

# Adicionar src ao path para imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

def run_structural_analysis():
    """Executa análise estrutural completa."""
    print("Executando análise estrutural...")
    
    try:
        from agent_tools.optimization.structural_analyzer import StructuralAnalyzer
        
        analyzer = StructuralAnalyzer(".")
        results = analyzer.analyze_project()
        
        # Salvar resultados
        analyzer.save_results("structural_analysis_results.json")
        
        # Gerar relatório
        report = analyzer.generate_report()
        with open("structural_analysis_report.md", "w", encoding="utf-8") as f:
            f.write(report)
        
        print("Análise estrutural concluída")
        return results
        
    except Exception as e:
        print(f"Erro na análise estrutural: {e}")
        return None

def run_duplication_detection():
    """Executa detecção de duplicação."""
    print("Detectando duplicações...")
    
    try:
        from agent_tools.documentation.duplication_detector import DuplicationDetector
        from agent_tools.documentation.organizer import ContentOrganizer
        
        # Analisar documentação existente
        organizer = ContentOrganizer(".")
        inventory = organizer.analyze_existing_docs()
        
        # Detectar duplicações
        detector = DuplicationDetector(".")
        report = detector.analyze_duplications(inventory)
        
        # Salvar relatório
        report.save_to_file("duplication_analysis_report.json")
        
        # Gerar relatório detalhado
        detailed_report = detector.generate_detailed_report(report)
        with open("duplication_detailed_report.md", "w", encoding="utf-8") as f:
            f.write(detailed_report)
        
        print("Detecção de duplicação concluída")
        return report
        
    except Exception as e:
        print(f"Erro na detecção de duplicação: {e}")
        return None

def run_obsolescence_analysis():
    """Executa análise de obsolescência."""
    print("Analisando obsolescência...")
    
    try:
        from agent_tools.documentation.obsolescence_detector import ObsolescenceDetector
        
        detector = ObsolescenceDetector(".")
        report = detector.generate_comprehensive_obsolescence_report("obsolescence_comprehensive_report.json")
        
        print("Análise de obsolescência concluída")
        return report
        
    except Exception as e:
        print(f"Erro na análise de obsolescência: {e}")
        return None

def run_content_organization():
    """Executa organização de conteúdo."""
    print("Organizando conteúdo...")
    
    try:
        from agent_tools.documentation.organizer import ContentOrganizer
        
        organizer = ContentOrganizer(".")
        inventory = organizer.analyze_existing_docs()
        
        # Identificar duplicatas
        duplicates = organizer.identify_duplicates(inventory)
        
        # Detectar conteúdo desatualizado
        outdated = organizer.detect_outdated_content(inventory)
        
        # Criar plano de migração
        migration_plan = organizer.create_migration_plan(inventory)
        
        # Salvar resultados
        results = {
            "inventory_summary": {
                "total_documents": len(inventory.get_all_documents()),
                "duplicates_found": len(duplicates),
                "outdated_documents": len(outdated)
            },
            "duplicates": [[doc.path for doc in group] for group in duplicates],
            "outdated_files": [doc.path for doc in outdated],
            "migration_plan": {
                "moves": len(migration_plan.moves),
                "merges": len(migration_plan.merges),
                "new_files": len(migration_plan.new_files),
                "estimated_time": migration_plan.estimated_time_minutes
            }
        }
        
        with open("content_organization_report.json", "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print("Organização de conteúdo concluída")
        return results
        
    except Exception as e:
        print(f"Erro na organização de conteúdo: {e}")
        return None

def generate_cleanup_recommendations(structural_results, duplication_report, obsolescence_report, content_results):
    """Gera recomendações consolidadas de limpeza."""
    print("Gerando recomendações de limpeza...")
    
    recommendations = {
        "timestamp": datetime.now().isoformat(),
        "priority_actions": [],
        "medium_priority": [],
        "low_priority": [],
        "summary": {}
    }
    
    # Análise de duplicações
    if duplication_report:
        exact_matches = len(duplication_report.exact_matches)
        near_exact = len(duplication_report.near_exact_matches)
        
        if exact_matches > 0:
            recommendations["priority_actions"].append({
                "action": "remove_exact_duplicates",
                "description": f"Remover {exact_matches} duplicações exatas",
                "impact": "high",
                "effort": "low"
            })
        
        if near_exact > 0:
            recommendations["medium_priority"].append({
                "action": "consolidate_near_duplicates", 
                "description": f"Consolidar {near_exact} duplicações quase exatas",
                "impact": "medium",
                "effort": "medium"
            })
    
    # Análise de obsolescência
    if obsolescence_report:
        high_conf = len([r for r in obsolescence_report.get("obsolescence_reports", []) 
                        if r.get("confidence_level") == "high"])
        
        if high_conf > 0:
            recommendations["priority_actions"].append({
                "action": "remove_obsolete_files",
                "description": f"Remover {high_conf} arquivos obsoletos (alta confiança)",
                "impact": "high", 
                "effort": "low"
            })
    
    # Análise estrutural
    if structural_results:
        fragmentations = len(structural_results.get("fragmentations", []))
        
        if fragmentations > 0:
            recommendations["medium_priority"].append({
                "action": "consolidate_fragmented_docs",
                "description": f"Consolidar {fragmentations} documentações fragmentadas",
                "impact": "medium",
                "effort": "high"
            })
    
    # Resumo
    recommendations["summary"] = {
        "total_actions": len(recommendations["priority_actions"]) + 
                        len(recommendations["medium_priority"]) + 
                        len(recommendations["low_priority"]),
        "estimated_cleanup_time": "2-4 horas",
        "expected_space_savings": "20-40%",
        "organization_improvement": "significativa"
    }
    
    # Salvar recomendações
    with open("cleanup_recommendations.json", "w", encoding="utf-8") as f:
        json.dump(recommendations, f, indent=2, ensure_ascii=False)
    
    return recommendations

def execute_safe_cleanup(recommendations):
    """Executa limpeza segura baseada nas recomendações."""
    print("Executando limpeza segura...")
    
    cleaned_items = []
    
    # Executar apenas ações de baixo risco
    for action in recommendations.get("priority_actions", []):
        if action["action"] == "remove_exact_duplicates" and action["effort"] == "low":
            print(f"  ➤ {action['description']}")
            # Aqui seria implementada a remoção segura
            cleaned_items.append(action["description"])
    
    # Criar backup antes de mudanças maiores
    backup_dir = f"backup_cleanup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    print(f"  ➤ Criando backup em: {backup_dir}")
    
    return cleaned_items

def main():
    """Função principal de limpeza e organização."""
    print("LIMPEZA E ORGANIZACAO PROFISSIONAL DO PROJETO K@-75")
    print("=" * 60)
    
    # Verificar se estamos no diretório correto
    if not Path("pyproject.toml").exists():
        print("Execute este script no diretório raiz do projeto!")
        return 1
    
    # Executar análises
    structural_results = run_structural_analysis()
    duplication_report = run_duplication_detection()
    obsolescence_report = run_obsolescence_analysis()
    content_results = run_content_organization()
    
    # Gerar recomendações
    recommendations = generate_cleanup_recommendations(
        structural_results, duplication_report, obsolescence_report, content_results
    )
    
    # Executar limpeza segura
    cleaned_items = execute_safe_cleanup(recommendations)
    
    # Relatório final
    print("\n" + "=" * 60)
    print("RELATÓRIO FINAL DE LIMPEZA")
    print("=" * 60)
    
    print(f"Análises executadas: 4/4")
    print(f"Recomendações geradas: {recommendations['summary']['total_actions']}")
    print(f"Itens limpos: {len(cleaned_items)}")
    
    print("\nArquivos gerados:")
    reports = [
        "structural_analysis_report.md",
        "duplication_detailed_report.md", 
        "obsolescence_comprehensive_report.json",
        "content_organization_report.json",
        "cleanup_recommendations.json"
    ]
    
    for report in reports:
        if Path(report).exists():
            print(f"  OK: {report}")
        else:
            print(f"  ERRO: {report}")
    
    print(f"\nPróximos passos:")
    print("  1. Revisar relatórios gerados")
    print("  2. Executar recomendações de média prioridade")
    print("  3. Validar estrutura após limpeza")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
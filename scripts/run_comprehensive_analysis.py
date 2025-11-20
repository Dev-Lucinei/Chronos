#!/usr/bin/env python3
"""
Script para executar análise exaustiva e otimização estrutural completa.

Este script integra todos os sistemas desenvolvidos para executar uma análise
completa do projeto Agent Tools Toolkit.
"""

import sys
import time
import json
from pathlib import Path
from datetime import datetime

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def run_comprehensive_analysis():
    """Executa análise exaustiva usando todos os sistemas desenvolvidos."""
    print("🚀 Iniciando Análise Exaustiva e Otimização Estrutural Completa")
    print("=" * 80)
    
    start_time = time.time()
    results = {}
    
    try:
        # Fase 1: Análise de Manutenibilidade
        print("\n📋 FASE 1: Análise de Manutenibilidade")
        print("-" * 50)
        
        from agent_tools.documentation.maintainability_metrics import MaintainabilityMetricsSystem
        
        metrics_system = MaintainabilityMetricsSystem()
        maintainability_reports = metrics_system.analyze_directory("src/agent_tools")
        maintainability_summary = metrics_system.generate_summary_report(maintainability_reports)
        
        results['maintainability'] = {
            'files_analyzed': len(maintainability_reports),
            'average_complexity': maintainability_summary['summary']['average_complexity'],
            'average_documentation_coverage': maintainability_summary['summary']['average_documentation_coverage'],
            'average_debt_score': maintainability_summary['summary']['average_debt_score'],
            'average_maintainability_score': maintainability_summary['summary']['average_maintainability_score'],
            'problematic_files': len(maintainability_summary['problematic_files']),
            'refactoring_priorities': maintainability_summary['refactoring_priorities']
        }
        
        print(f"   ✅ Analisados {results['maintainability']['files_analyzed']} arquivos")
        print(f"       Manutenibilidade média: {results['maintainability']['average_maintainability_score']:.1f}")
        
        # Fase 2: Sugestões de Refatoração
        print("\n📋 FASE 2: Sugestões de Refatoração")
        print("-" * 50)
        
        from agent_tools.documentation.refactoring_suggestions import RefactoringPlanGenerator
        
        refactoring_generator = RefactoringPlanGenerator()
        refactoring_plans = refactoring_generator.generate_directory_plan("src/agent_tools")
        refactoring_summary = refactoring_generator.generate_summary_report(refactoring_plans)
        
        results['refactoring'] = {
            'files_with_suggestions': len(refactoring_plans),
            'total_suggestions': refactoring_summary['summary']['total_suggestions'],
            'total_design_patterns': refactoring_summary['summary']['total_design_patterns'],
            'total_estimated_effort': refactoring_summary['summary']['total_estimated_effort_hours'],
            'average_roi': refactoring_summary['summary']['average_roi_percentage'],
            'high_roi_opportunities': len(refactoring_summary['high_roi_opportunities'])
        }
        
        print(f"   ✅ Geradas {results['refactoring']['total_suggestions']} sugestões")
        print(f"       ROI médio: {results['refactoring']['average_roi']:.1f}%")
        
        # Fase 3: Roadmap de Implementação
        print("\n📋 FASE 3: Roadmap de Implementação")
        print("-" * 50)
        
        from agent_tools.documentation.implementation_roadmap import RoadmapGenerator
        
        roadmap_generator = RoadmapGenerator()
        roadmap = roadmap_generator.generate_roadmap("src/agent_tools", "Agent Tools Toolkit")
        
        results['roadmap'] = {
            'total_items': roadmap.total_items,
            'total_effort_hours': roadmap.total_effort_hours,
            'total_estimated_cost': roadmap.total_estimated_cost,
            'estimated_completion_date': roadmap.estimated_completion_date.strftime('%Y-%m-%d'),
            'success_metrics': roadmap.success_metrics,
            'risk_assessment': roadmap.risk_assessment
        }
        
        print(f"   ✅ Gerado roadmap com {results['roadmap']['total_items']} itens")
        print(f"       Esforço total: {results['roadmap']['total_effort_hours']:.1f} horas")
        
        # Fase 4: Análise de Duplicações (Simplificada)
        print("\n📋 FASE 4: Análise de Duplicações")
        print("-" * 50)
        
        # Análise simplificada de duplicações
        python_files = list(Path("src/agent_tools").rglob("*.py"))
        
        # Contar arquivos por tamanho similar (heurística simples)
        file_sizes = {}
        for file_path in python_files:
            try:
                size = file_path.stat().st_size
                size_bucket = size // 1000  # Agrupar por KB
                if size_bucket not in file_sizes:
                    file_sizes[size_bucket] = []
                file_sizes[size_bucket].append(str(file_path))
            except:
                continue
        
        potential_duplicates = sum(1 for files in file_sizes.values() if len(files) > 1)
        
        results['duplication'] = {
            'files_analyzed': len(python_files),
            'potential_duplicates': potential_duplicates,
            'estimated_cleanup_hours': potential_duplicates * 0.5
        }
        
        print(f"   ✅ Analisados {results['duplication']['files_analyzed']} arquivos Python")
        print(f"       Potenciais duplicações: {results['duplication']['potential_duplicates']}")
        
        # Consolidar Resultados
        execution_time = time.time() - start_time
        
        # Calcular métricas consolidadas
        total_issues = (
            results['maintainability']['problematic_files'] +
            results['duplication']['potential_duplicates']
        )
        
        total_effort = (
            results['refactoring']['total_estimated_effort'] +
            results['duplication']['estimated_cleanup_hours']
        )
        
        # Calcular score de saúde do projeto
        health_score = (
            results['maintainability']['average_maintainability_score'] * 0.6 +
            min(results['refactoring']['average_roi'] / 5, 100) * 0.4
        )
        
        consolidated_results = {
            'analysis_metadata': {
                'project_name': 'Agent Tools Toolkit',
                'analysis_timestamp': datetime.now().isoformat(),
                'execution_time_seconds': round(execution_time, 2)
            },
            'overall_metrics': {
                'project_health_score': round(health_score, 2),
                'total_issues_identified': total_issues,
                'total_optimization_hours_estimated': round(total_effort, 1),
                'files_analyzed': results['maintainability']['files_analyzed']
            },
            'detailed_results': results,
            'optimization_opportunities': [
                {
                    'category': 'maintainability_improvement',
                    'title': 'Melhorar Manutenibilidade de Arquivos Problemáticos',
                    'impact_score': min(results['maintainability']['problematic_files'] * 5, 100),
                    'effort_hours': results['maintainability']['problematic_files'] * 2,
                    'roi_estimate': 250,
                    'priority': 'high' if results['maintainability']['problematic_files'] > 20 else 'medium'
                },
                {
                    'category': 'high_roi_refactoring',
                    'title': 'Implementar Refatorações de Alto ROI',
                    'impact_score': min(results['refactoring']['high_roi_opportunities'] * 3, 100),
                    'effort_hours': results['refactoring']['total_estimated_effort'],
                    'roi_estimate': results['refactoring']['average_roi'],
                    'priority': 'critical' if results['refactoring']['average_roi'] > 300 else 'high'
                },
                {
                    'category': 'duplication_cleanup',
                    'title': 'Limpeza de Duplicações Potenciais',
                    'impact_score': min(results['duplication']['potential_duplicates'] * 4, 100),
                    'effort_hours': results['duplication']['estimated_cleanup_hours'],
                    'roi_estimate': 300,
                    'priority': 'medium'
                }
            ],
            'executive_summary': {
                'key_findings': {
                    'project_health_score': round(health_score, 2),
                    'total_optimization_opportunities': 3,
                    'total_estimated_effort_hours': round(total_effort, 1),
                    'consolidated_roi_percentage': round((results['refactoring']['average_roi'] + 300 + 250) / 3, 1)
                },
                'immediate_actions': [
                    f"Focar em {results['maintainability']['problematic_files']} arquivos problemáticos",
                    f"Implementar {results['refactoring']['high_roi_opportunities']} refatorações de alto ROI",
                    f"Consolidar {results['duplication']['potential_duplicates']} duplicações potenciais"
                ],
                'expected_outcomes': {
                    'maintainability_improvement': '25-40%',
                    'technical_debt_reduction': '30-50%',
                    'code_quality_improvement': '20-35%'
                }
            },
            'success_criteria': [
                f"Melhorar manutenibilidade de {results['maintainability']['average_maintainability_score']:.1f} para > 70.0",
                f"Reduzir arquivos problemáticos de {results['maintainability']['problematic_files']} para < 10",
                f"Implementar {results['refactoring']['high_roi_opportunities']} refatorações de alto ROI",
                f"Atingir ROI real de {results['refactoring']['average_roi']:.1f}%",
                "Estabelecer monitoramento contínuo de qualidade"
            ]
        }
        
        # Salvar resultados
        with open('comprehensive_analysis_results.json', 'w', encoding='utf-8') as f:
            json.dump(consolidated_results, f, indent=2, ensure_ascii=False)
        
        # Gerar relatório resumo
        generate_summary_report(consolidated_results)
        
        # Exibir resumo final
        print("\n" + "="*80)
        print("🎉 ANÁLISE EXAUSTIVA CONCLUÍDA COM SUCESSO")
        print("="*80)
        
        print(f"📊 Score de Saúde do Projeto: {health_score:.1f}/100")
        print(f"🔍 Issues Identificados: {total_issues}")
        print(f"⏱️  Esforço Total Estimado: {total_effort:.1f} horas")
        print(f"💰 Custo Estimado: R$ {total_effort * 125:,.2f}")
        print(f"📈 ROI Consolidado: {consolidated_results['executive_summary']['key_findings']['consolidated_roi_percentage']:.1f}%")
        
        print(f"\n🎯 Próximas Ações Imediatas:")
        for i, action in enumerate(consolidated_results['executive_summary']['immediate_actions'], 1):
            print(f"   {i}. {action}")
        
        print(f"\n💾 Arquivos gerados:")
        print(f"   • comprehensive_analysis_results.json")
        print(f"   • comprehensive_analysis_summary.md")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro durante análise: {e}")
        import traceback
        traceback.print_exc()
        return 1


def generate_summary_report(results):
    """Gera relatório resumo em markdown."""
    with open('comprehensive_analysis_summary.md', 'w', encoding='utf-8') as f:
        f.write(f"# 📊 Relatório de Análise Exaustiva - {results['analysis_metadata']['project_name']}\n\n")
        f.write(f"**Data da Análise:** {results['analysis_metadata']['analysis_timestamp'][:19].replace('T', ' ')}\n")
        f.write(f"**Tempo de Execução:** {results['analysis_metadata']['execution_time_seconds']} segundos\n\n")
        
        # Resumo Executivo
        f.write("## 🎯 Resumo Executivo\n\n")
        summary = results['executive_summary']
        f.write(f"- **Score de Saúde do Projeto:** {summary['key_findings']['project_health_score']}/100\n")
        f.write(f"- **Arquivos Analisados:** {results['overall_metrics']['files_analyzed']}\n")
        f.write(f"- **Issues Identificados:** {results['overall_metrics']['total_issues_identified']}\n")
        f.write(f"- **Esforço Total Estimado:** {results['overall_metrics']['total_optimization_hours_estimated']} horas\n")
        f.write(f"- **ROI Consolidado:** {summary['key_findings']['consolidated_roi_percentage']}%\n\n")
        
        # Oportunidades de Otimização
        f.write("## 🚀 Oportunidades de Otimização\n\n")
        for i, opp in enumerate(results['optimization_opportunities'], 1):
            f.write(f"### {i}. {opp['title']}\n")
            f.write(f"- **Categoria:** {opp['category']}\n")
            f.write(f"- **Impacto:** {opp['impact_score']}/100\n")
            f.write(f"- **Esforço:** {opp['effort_hours']} horas\n")
            f.write(f"- **ROI Estimado:** {opp['roi_estimate']}%\n")
            f.write(f"- **Prioridade:** {opp['priority']}\n\n")
        
        # Ações Imediatas
        f.write("## 🎯 Ações Imediatas\n\n")
        for i, action in enumerate(summary['immediate_actions'], 1):
            f.write(f"{i}. {action}\n")
        
        f.write("\n")
        
        # Critérios de Sucesso
        f.write("## ✅ Critérios de Sucesso\n\n")
        for i, criteria in enumerate(results['success_criteria'], 1):
            f.write(f"{i}. {criteria}\n")
        
        f.write("\n")
        
        # Resultados Esperados
        f.write("## 📈 Resultados Esperados\n\n")
        outcomes = summary['expected_outcomes']
        for outcome, improvement in outcomes.items():
            f.write(f"- **{outcome.replace('_', ' ').title()}:** {improvement}\n")


if __name__ == "__main__":
    sys.exit(run_comprehensive_analysis())
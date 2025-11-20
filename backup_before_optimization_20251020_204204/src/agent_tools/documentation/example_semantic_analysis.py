"""
Exemplo de uso do Sistema de Análise de Redundância Semântica.

Este script demonstra como usar o sistema completo para analisar
redundância semântica em um projeto.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any

from .semantic_redundancy_system import SemanticRedundancySystem


def run_example_analysis(project_path: str = ".") -> Dict[str, Any]:
    """Executa análise de exemplo no projeto atual.
    
    Args:
        project_path: Caminho para o projeto (padrão: diretório atual)
        
    Returns:
        Resultados da análise
    """
    # Configurar logging para ver o progresso
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("🔍 Iniciando análise de redundância semântica...")
    print(f"📁 Projeto: {Path(project_path).absolute()}")
    print()
    
    # Inicializar sistema com configurações personalizadas
    system = SemanticRedundancySystem(
        semantic_threshold=0.7,  # 70% de similaridade semântica
        functional_threshold=0.8,  # 80% de similaridade funcional
        scoring_weights={
            'similarity': 0.4,  # Peso da similaridade
            'impact': 0.3,      # Peso do impacto
            'effort': 0.2,      # Peso do esforço
            'confidence': 0.1   # Peso da confiança
        }
    )
    
    # Configurar padrões de arquivos
    include_patterns = [
        '*.py',      # Código Python
        '*.md',      # Documentação Markdown
        '*.rst',     # Documentação reStructuredText
        '*.txt',     # Arquivos de texto
        '*.json',    # Arquivos de configuração JSON
        '*.yaml',    # Arquivos YAML
        '*.yml'      # Arquivos YML
    ]
    
    exclude_patterns = [
        '*.pyc',
        '__pycache__/*',
        '.git/*',
        '.venv/*',
        'venv/*',
        'node_modules/*',
        '.pytest_cache/*',
        '*.egg-info/*',
        'build/*',
        'dist/*'
    ]
    
    # Executar análise completa
    try:
        results = system.analyze_project_redundancy(
            project_path=project_path,
            include_patterns=include_patterns,
            exclude_patterns=exclude_patterns
        )
        
        # Exibir resumo dos resultados
        print_analysis_summary(results)
        
        # Salvar resultados detalhados
        output_dir = Path("analysis_results")
        output_dir.mkdir(exist_ok=True)
        
        # Salvar JSON completo
        json_path = output_dir / "semantic_analysis_results.json"
        system.save_analysis_results(results, str(json_path))
        
        # Gerar e salvar relatório textual
        report_path = output_dir / "semantic_analysis_report.txt"
        report = system.generate_analysis_report(results)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"📊 Resultados salvos em: {output_dir.absolute()}")
        print(f"   • JSON detalhado: {json_path.name}")
        print(f"   • Relatório textual: {report_path.name}")
        
        return results
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        logging.error(f"Erro na análise: {e}", exc_info=True)
        return {}


def print_analysis_summary(results: Dict[str, Any]):
    """Imprime resumo dos resultados da análise."""
    print("=" * 60)
    print("📋 RESUMO DA ANÁLISE DE REDUNDÂNCIA SEMÂNTICA")
    print("=" * 60)
    
    # Metadados
    metadata = results.get('analysis_metadata', {})
    print(f"📁 Projeto: {metadata.get('project_path', 'N/A')}")
    print(f"📅 Data: {metadata.get('analysis_timestamp', 'N/A')}")
    print(f"📄 Arquivos analisados: {metadata.get('total_files_analyzed', 0)}")
    print()
    
    # Métricas resumo
    summary = results.get('summary_metrics', {})
    print("📊 MÉTRICAS PRINCIPAIS")
    print("-" * 30)
    print(f"🔍 Total de redundâncias: {summary.get('total_redundancies_found', 0)}")
    print(f"📈 Densidade de redundância: {summary.get('redundancy_density', 0):.2%}")
    print(f"⚡ Recomendações prioritárias: {summary.get('high_priority_recommendations', 0)}")
    print(f"⏱️  Tempo de implementação: {summary.get('total_implementation_time', 0)} horas")
    print(f"💰 Economia potencial: {summary.get('potential_time_savings_hours', 0):.1f} horas")
    print(f"📊 ROI estimado: {summary.get('roi_estimate', 0):.2f}")
    print()
    
    # Análise semântica
    semantic = results.get('semantic_analysis', {})
    print("🧠 ANÁLISE SEMÂNTICA")
    print("-" * 30)
    print(f"🔗 Similaridades encontradas: {semantic.get('total_similarities', 0)}")
    print(f"🎯 Alta similaridade (>90%): {semantic.get('high_similarity_pairs', 0)}")
    print(f"🏷️  Clusters de conceitos: {len(semantic.get('concept_clusters', {}))}")
    print()
    
    # Análise funcional
    functional = results.get('functional_analysis', {})
    print("⚙️  ANÁLISE FUNCIONAL")
    print("-" * 30)
    print(f"🔧 Duplicatas de função: {functional.get('total_function_duplicates', 0)}")
    print(f"🌐 Duplicatas de API: {functional.get('total_api_duplicates', 0)}")
    print(f"🔄 Duplicatas de lógica: {functional.get('total_logic_duplicates', 0)}")
    print()
    
    # Plano de consolidação
    consolidation = results.get('consolidation_plan', {})
    print("📋 PLANO DE CONSOLIDAÇÃO")
    print("-" * 30)
    print(f"📝 Total de recomendações: {consolidation.get('total_recommendations', 0)}")
    print(f"🚨 Prioridade crítica: {consolidation.get('critical_priority', 0)}")
    print(f"⚠️  Prioridade alta: {consolidation.get('high_priority', 0)}")
    print(f"📊 Prioridade média: {consolidation.get('medium_priority', 0)}")
    print(f"📉 Prioridade baixa: {consolidation.get('low_priority', 0)}")
    print()
    
    # Top 5 recomendações
    recommendations = consolidation.get('recommendations', [])
    if recommendations:
        print("🏆 TOP 5 RECOMENDAÇÕES")
        print("-" * 30)
        for i, rec in enumerate(recommendations[:5], 1):
            priority_emoji = {
                'critical': '🚨',
                'high': '⚠️',
                'medium': '📊',
                'low': '📉'
            }.get(rec.get('priority_level', 'low'), '📋')
            
            print(f"{i}. {priority_emoji} {rec.get('title', 'N/A')}")
            print(f"   Score: {rec.get('final_score', 0):.2f} | "
                  f"Similaridade: {rec.get('similarity_score', 0):.1%} | "
                  f"Tempo: {rec.get('estimated_time_hours', 0)}h")
            print()
    
    print("=" * 60)


def demonstrate_individual_components():
    """Demonstra o uso individual dos componentes do sistema."""
    print("🔧 Demonstrando componentes individuais...")
    
    # Exemplo de análise semântica
    from .semantic_analyzer import SemanticAnalyzer
    
    semantic_analyzer = SemanticAnalyzer(similarity_threshold=0.7)
    
    # Exemplo de texto para análise
    text1 = """
    Este é um sistema de análise de qualidade de código que utiliza
    inteligência artificial para identificar problemas e sugerir melhorias.
    O sistema analisa métricas de complexidade e padrões de código.
    """
    
    text2 = """
    Sistema de análise de código que usa IA para detectar problemas
    e recomendar otimizações. Analisa complexidade e padrões no código.
    """
    
    # Extrair conceitos
    concepts1 = semantic_analyzer.extract_concepts(text1, "exemplo1.txt")
    concepts2 = semantic_analyzer.extract_concepts(text2, "exemplo2.txt")
    
    print(f"📝 Conceitos extraídos do texto 1: {len(concepts1)}")
    for concept in concepts1[:3]:  # Mostrar apenas os 3 primeiros
        print(f"   • {concept.term} (freq: {concept.frequency}, conf: {concept.confidence:.2f})")
    
    print(f"📝 Conceitos extraídos do texto 2: {len(concepts2)}")
    for concept in concepts2[:3]:  # Mostrar apenas os 3 primeiros
        print(f"   • {concept.term} (freq: {concept.frequency}, conf: {concept.confidence:.2f})")
    
    print()


def main():
    """Função principal para execução do exemplo."""
    print("🚀 Sistema de Análise de Redundância Semântica")
    print("=" * 50)
    print()
    
    # Demonstrar componentes individuais
    demonstrate_individual_components()
    
    # Executar análise completa no projeto atual
    results = run_example_analysis(".")
    
    if results:
        print("✅ Análise concluída com sucesso!")
        
        # Mostrar algumas recomendações específicas
        consolidation = results.get('consolidation_plan', {})
        recommendations = consolidation.get('recommendations', [])
        
        if recommendations:
            print("\n💡 EXEMPLOS DE RECOMENDAÇÕES ESPECÍFICAS:")
            print("-" * 40)
            
            for rec in recommendations[:3]:  # Mostrar apenas as 3 primeiras
                print(f"🎯 {rec.get('title', 'N/A')}")
                print(f"   Tipo: {rec.get('consolidation_type', 'N/A')}")
                print(f"   Arquivos: {', '.join(rec.get('target_files', [])[:2])}")
                print(f"   Score: {rec.get('final_score', 0):.2f}")
                print(f"   Tempo estimado: {rec.get('estimated_time_hours', 0)} horas")
                print()
    else:
        print("❌ Análise não pôde ser concluída.")


if __name__ == '__main__':
    main()
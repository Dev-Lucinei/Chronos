#!/usr/bin/env python3
"""
Script otimizado para executar análise semântica da documentação.
Versão com limitações e logs de progresso para evitar travamentos.
"""

import sys
import time
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    """Executa análise semântica otimizada da documentação."""
    print("🔍 Iniciando análise semântica otimizada da documentação...")
    
    try:
        # Usar o sistema de consolidação que já implementamos
        from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
        from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType
        from datetime import datetime
        import os
        
        print("📂 Escaneando diretório docs/...")
        
        # Escanear apenas o diretório docs para evitar travamento
        docs_dir = Path("docs")
        if not docs_dir.exists():
            print("❌ Diretório docs/ não encontrado")
            return 1
        
        documents = []
        file_count = 0
        
        # Limitar a 50 arquivos para evitar travamento
        max_files = 50
        
        for md_file in docs_dir.rglob("*.md"):
            if file_count >= max_files:
                print(f"⚠️  Limitando análise a {max_files} arquivos para evitar travamento")
                break
                
            try:
                print(f"📄 Processando: {md_file.name}")
                
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Determinar tipo e categoria
                doc_type = DocumentType.GENERAL
                category = CategoryType.MISC
                
                path_str = str(md_file).lower()
                if 'api' in path_str:
                    doc_type = DocumentType.API_REFERENCE
                    category = CategoryType.TECHNICAL
                elif 'user' in path_str or 'usuario' in path_str:
                    doc_type = DocumentType.USER_GUIDE
                    category = CategoryType.USER
                elif 'spec' in path_str:
                    doc_type = DocumentType.SPECIFICATION
                    category = CategoryType.SPECS
                elif 'tech' in path_str or 'tecnica' in path_str:
                    category = CategoryType.TECHNICAL
                
                doc_info = DocumentInfo(
                    path=str(md_file.relative_to(docs_dir)),
                    title=md_file.stem.replace('_', ' ').replace('-', ' ').title(),
                    doc_type=doc_type,
                    category=category,
                    last_modified=datetime.fromtimestamp(os.path.getmtime(md_file)),
                    size=len(content)
                )
                
                documents.append((doc_info, content))
                file_count += 1
                
            except Exception as e:
                print(f"⚠️  Erro ao processar {md_file}: {e}")
        
        if not documents:
            print("❌ Nenhum documento encontrado")
            return 1
        
        print(f"✅ {len(documents)} documentos carregados")
        print("🔄 Executando análise de consolidação...")
        
        # Executar análise usando nosso sistema otimizado
        start_time = time.time()
        result = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        end_time = time.time()
        
        print(f"⏱️  Análise concluída em {end_time - start_time:.2f} segundos")
        
        # Exibir resultados
        print("\n" + "="*60)
        print("RESULTADOS DA ANÁLISE SEMÂNTICA OTIMIZADA")
        print("="*60)
        
        assessment = result.overall_assessment
        metrics = assessment['key_metrics']
        
        print(f"📊 Documentos analisados: {metrics['total_documents']}")
        print(f"🔗 Clusters identificados: {metrics['total_clusters']}")
        print(f"📈 Score de coerência: {metrics['coherence_score']:.3f}")
        print(f"📂 Nível de fragmentação: {assessment['fragmentation_level']}")
        print(f"🎯 Prioridade de implementação: {result.implementation_priority.upper()}")
        
        print(f"\n📋 Recomendações de consolidação:")
        print(f"   • Alta prioridade: {len(result.merge_recommendations.high_priority_merges)}")
        print(f"   • Média prioridade: {len(result.merge_recommendations.medium_priority_merges)}")
        print(f"   • Baixa prioridade: {len(result.merge_recommendations.low_priority_merges)}")
        
        # Mostrar impacto estimado
        print(f"\n💪 Impacto estimado das consolidações:")
        for impact_type, value in result.estimated_impact.items():
            impact_name = impact_type.replace('_', ' ').title()
            print(f"   • {impact_name}: {value:.2f}")
        
        # Mostrar algumas recomendações específicas
        if result.merge_recommendations.high_priority_merges:
            print(f"\n🔥 Recomendações de Alta Prioridade:")
            for i, rec in enumerate(result.merge_recommendations.high_priority_merges[:3], 1):
                print(f"   {i}. {rec.recommendation_id}")
                print(f"      Tipo: {rec.merge_type}")
                print(f"      Score: {rec.priority_score:.3f}")
                print(f"      Documentos: {len(rec.source_documents)} → 1")
                if rec.benefits:
                    print(f"      Benefício: {rec.benefits[0]}")
        
        # Salvar relatório simplificado
        report_data = {
            'analysis_timestamp': datetime.now().isoformat(),
            'documents_analyzed': len(documents),
            'clusters_found': len(result.clustering_result.clusters),
            'coherence_score': result.coherence_analysis.coherence_score.overall_coherence,
            'fragmentation_level': assessment['fragmentation_level'],
            'priority': result.implementation_priority,
            'recommendations': {
                'high_priority': len(result.merge_recommendations.high_priority_merges),
                'medium_priority': len(result.merge_recommendations.medium_priority_merges),
                'low_priority': len(result.merge_recommendations.low_priority_merges)
            },
            'estimated_impact': result.estimated_impact
        }
        
        import json
        with open('semantic_analysis_optimized_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Relatório salvo em: semantic_analysis_optimized_report.json")
        print("✅ Análise semântica otimizada concluída com sucesso!")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
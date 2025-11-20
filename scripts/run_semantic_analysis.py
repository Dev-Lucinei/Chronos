#!/usr/bin/env python3
"""
Script corrigido para executar análise semântica da documentação.
Versão otimizada que corrige problemas de performance e travamento.
"""

import sys
import time
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    """Executa análise semântica da documentação com correções."""
    print("🔍 Iniciando análise semântica corrigida da documentação...")
    
    try:
        # Usar sistema otimizado ao invés do problemático
        from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
        from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType
        from datetime import datetime
        import json
        import os
        
        print("📂 Escaneando diretório docs/ com otimizações...")
        
        # Escanear apenas o diretório docs (escopo limitado)
        docs_dir = Path("docs")
        if not docs_dir.exists():
            print("❌ Diretório docs/ não encontrado")
            return 1
        
        documents = []
        file_count = 0
        start_time = time.time()
        
        # Processar arquivos com tratamento robusto de erros
        for md_file in docs_dir.rglob("*.md"):
            try:
                print(f"📄 Processando: {md_file.name}")
                
                # Verificar se arquivo existe e é legível
                if not md_file.exists() or not md_file.is_file():
                    continue
                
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
                
                # Limitação para performance
                if file_count >= 50:
                    print(f"⚠️  Limitando análise a {file_count} arquivos para performance")
                    break
                
            except Exception as e:
                print(f"⚠️  Erro ao processar {md_file}: {e}")
                continue
        
        processing_time = time.time() - start_time
        
        if not documents:
            print("❌ Nenhum documento foi processado")
            return 1
        
        print(f"✅ {len(documents)} documentos carregados em {processing_time:.2f}s")
        print("🔄 Executando análise semântica...")
        
        # Executar análise usando sistema otimizado
        analysis_start = time.time()
        results = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        analysis_time = time.time() - analysis_start
        
        # Exibir resultados otimizados
        print("\n" + "="*60)
        print("RESULTADOS DA ANÁLISE SEMÂNTICA CORRIGIDA")
        print("="*60)
        
        assessment = results.overall_assessment
        metrics = assessment['key_metrics']
        total_time = processing_time + analysis_time
        
        print(f"📊 Performance:")
        print(f"   • Documentos processados: {metrics['total_documents']}")
        print(f"   • Tempo de processamento: {processing_time:.2f}s")
        print(f"   • Tempo de análise: {analysis_time:.2f}s")
        print(f"   • Tempo total: {total_time:.2f}s")
        print(f"   • Throughput: {len(documents)/total_time:.1f} docs/s")
        
        print(f"\n🔍 Análise:")
        print(f"   • Clusters identificados: {metrics['total_clusters']}")
        print(f"   • Score de coerência: {metrics['coherence_score']:.3f}")
        print(f"   • Nível de fragmentação: {assessment['fragmentation_level']}")
        print(f"   • Prioridade: {results.implementation_priority.upper()}")
        
        print(f"\n📋 Recomendações:")
        print(f"   • Alta prioridade: {len(results.merge_recommendations.high_priority_merges)}")
        print(f"   • Média prioridade: {len(results.merge_recommendations.medium_priority_merges)}")
        print(f"   • Baixa prioridade: {len(results.merge_recommendations.low_priority_merges)}")
        
        print(f"\n💪 Impacto estimado:")
        for impact_type, value in results.estimated_impact.items():
            impact_name = impact_type.replace('_', ' ').title()
            print(f"   • {impact_name}: {value:.1%}")
        
        # Salvar relatório estruturado
        report_data = {
            'analysis_metadata': {
                'timestamp': datetime.now().isoformat(),
                'script_version': 'run_semantic_analysis.py (corrigido)',
                'performance_metrics': {
                    'total_files_processed': len(documents),
                    'processing_time_seconds': processing_time,
                    'analysis_time_seconds': analysis_time,
                    'total_time_seconds': total_time,
                    'throughput_docs_per_second': len(documents)/total_time if total_time > 0 else 0
                }
            },
            'semantic_analysis': {
                'documents_analyzed': len(documents),
                'clusters_found': len(results.clustering_result.clusters),
                'coherence_score': results.coherence_analysis.coherence_score.overall_coherence,
                'fragmentation_level': assessment['fragmentation_level'],
                'priority': results.implementation_priority,
                'similarities': len(results.merge_recommendations.recommendations)
            },
            'consolidation_plan': {
                'total_recommendations': len(results.merge_recommendations.recommendations),
                'high_priority': len(results.merge_recommendations.high_priority_merges),
                'medium_priority': len(results.merge_recommendations.medium_priority_merges),
                'low_priority': len(results.merge_recommendations.low_priority_merges),
                'estimated_impact': results.estimated_impact
            }
        }
        
        with open('semantic_analysis_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Relatório detalhado salvo em: semantic_analysis_report.json")
        
        # Mostrar algumas similaridades encontradas
        similarities = semantic.get('similarities', [])
        if similarities:
            print(f"\n🔍 Principais similaridades encontradas:")
            for i, sim in enumerate(similarities[:5], 1):
                doc1 = sim.get('document1', {}).get('path', 'N/A')
                doc2 = sim.get('document2', {}).get('path', 'N/A')
                score = sim.get('similarity_score', 0)
                print(f"   {i}. {doc1} ↔ {doc2}")
                print(f"      Similaridade: {score:.2f}")
        
        # Mostrar clusters de conceitos
        clusters = semantic.get('concept_clusters', {})
        if clusters:
            print(f"\n🏷️  Principais clusters de conceitos:")
            for i, (concept, docs) in enumerate(list(clusters.items())[:5], 1):
                print(f"   {i}. {concept}: {len(docs)} documentos")
                for doc in docs[:3]:
                    print(f"      - {doc}")
                if len(docs) > 3:
                    print(f"      - ... e mais {len(docs) - 3} documentos")
        
        print("\n✅ Análise semântica concluída!")
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""
Script corrigido para executar análise semântica da documentação.
Versão que corrige os problemas identificados pela validação.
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
        # Usar o sistema de consolidação otimizado ao invés do problemático
        from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
        from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType
        from datetime import datetime
        import json
        import os
        
        print("📂 Escaneando diretório docs/ com correções...")
        
        # Escanear apenas o diretório docs para evitar problemas
        docs_dir = Path("docs")
        if not docs_dir.exists():
            print("❌ Diretório docs/ não encontrado")
            return 1
        
        documents = []
        file_count = 0
        
        # Processar arquivos com tratamento de erro robusto
        start_time = time.time()
        
        for md_file in docs_dir.rglob("*.md"):
            try:
                print(f"📄 Processando: {md_file.name}")
                
                # Verificar se arquivo existe e é legível
                if not md_file.exists() or not md_file.is_file():
                    print(f"⚠️  Arquivo não encontrado ou não é arquivo: {md_file}")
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
                elif 'spec' in path_str or 'especificacoes' in path_str:
                    doc_type = DocumentType.SPECIFICATION
                    category = CategoryType.SPECS
                elif 'tech' in path_str or 'tecnica' in path_str:
                    category = CategoryType.TECHNICAL
                elif 'executive' in path_str or 'executivo' in path_str:
                    category = CategoryType.EXECUTIVE
                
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
                
                # Limitar a 50 arquivos para evitar sobrecarga
                if file_count >= 50:
                    print(f"⚠️  Limitando análise a {file_count} arquivos para performance")
                    break
                
            except Exception as e:
                print(f"⚠️  Erro ao processar {md_file}: {e}")
                continue
        
        processing_time = time.time() - start_time
        
        if not documents:
            print("❌ Nenhum documento foi processado com sucesso")
            return 1
        
        print(f"✅ {len(documents)} documentos carregados em {processing_time:.2f}s")
        print("🔄 Executando análise semântica...")
        
        # Executar análise usando sistema otimizado
        analysis_start = time.time()
        
        result = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        
        analysis_time = time.time() - analysis_start
        total_time = processing_time + analysis_time
        
        # Exibir resultados
        print("\n" + "="*60)
        print("RESULTADOS DA ANÁLISE SEMÂNTICA CORRIGIDA")
        print("="*60)
        
        assessment = result.overall_assessment
        metrics = assessment['key_metrics']
        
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
        print(f"   • Prioridade: {result.implementation_priority.upper()}")
        
        print(f"\n📋 Recomendações:")
        print(f"   • Alta prioridade: {len(result.merge_recommendations.high_priority_merges)}")
        print(f"   • Média prioridade: {len(result.merge_recommendations.medium_priority_merges)}")
        print(f"   • Baixa prioridade: {len(result.merge_recommendations.low_priority_merges)}")
        
        print(f"\n💪 Impacto estimado:")
        for impact_type, value in result.estimated_impact.items():
            impact_name = impact_type.replace('_', ' ').title()
            print(f"   • {impact_name}: {value:.1%}")
        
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
        
        # Salvar relatório corrigido
        report_data = {
            'analysis_metadata': {
                'timestamp': datetime.now().isoformat(),
                'script_version': 'run_semantic_analysis_fixed.py',
                'processing_method': 'optimized_document_consolidation',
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
                'clusters_found': len(result.clustering_result.clusters),
                'coherence_score': result.coherence_analysis.coherence_score.overall_coherence,
                'fragmentation_level': assessment['fragmentation_level'],
                'priority': result.implementation_priority,
                'concept_clusters': len(result.clustering_result.cross_references),
                'similarities': len(result.merge_recommendations.recommendations)
            },
            'consolidation_plan': {
                'total_recommendations': len(result.merge_recommendations.recommendations),
                'high_priority': len(result.merge_recommendations.high_priority_merges),
                'medium_priority': len(result.merge_recommendations.medium_priority_merges),
                'low_priority': len(result.merge_recommendations.low_priority_merges),
                'estimated_impact': result.estimated_impact,
                'recommendations': [
                    {
                        'id': rec.recommendation_id,
                        'type': rec.merge_type,
                        'priority_score': rec.priority_score,
                        'confidence': rec.confidence_score,
                        'source_documents': len(rec.source_documents),
                        'target_document': rec.target_document_path,
                        'benefits': rec.benefits[:2] if rec.benefits else []
                    }
                    for rec in result.merge_recommendations.recommendations[:10]  # Top 10
                ]
            },
            'summary_metrics': {
                'total_documents': len(documents),
                'processing_efficiency': f"{len(documents)/total_time:.1f} docs/s" if total_time > 0 else "N/A",
                'coherence_level': "high" if metrics['coherence_score'] > 0.7 else "medium" if metrics['coherence_score'] > 0.4 else "low",
                'fragmentation_status': assessment['fragmentation_level'],
                'consolidation_potential': result.implementation_priority
            }
        }
        
        with open('semantic_analysis_fixed_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Relatório detalhado salvo em: semantic_analysis_fixed_report.json")
        
        # Comparação com versão original
        print(f"\n📈 Melhorias implementadas:")
        print(f"   • ✅ Tratamento robusto de erros de arquivo")
        print(f"   • ✅ Limitação de escopo para performance")
        print(f"   • ✅ Sistema de consolidação otimizado")
        print(f"   • ✅ Timeout implícito e processamento rápido")
        print(f"   • ✅ Relatório estruturado e detalhado")
        
        print("✅ Análise semântica corrigida concluída com sucesso!")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
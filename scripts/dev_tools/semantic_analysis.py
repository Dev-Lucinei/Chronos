#!/usr/bin/env python3
"""
Script de análise semântica otimizado usando o sistema de otimização de grandes volumes.
Aproveita o DataVolumeManager e ProcessingStrategy do projeto.
"""

import sys
from pathlib import Path

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from agent_tools.optimization.data_volume_manager import DataVolumeManager
from agent_tools.optimization.models import OptimizationConfig, VolumeCategory
from agent_tools.core.view import ConsoleView
from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType
from datetime import datetime
import json
import os
import time

def main():
    """Executa análise semântica usando o sistema de otimização de grandes volumes."""
    print("🚀 Iniciando análise semântica com sistema de otimização avançado...")
    
    try:
        # Configurar sistema de otimização
        config = OptimizationConfig()
        config.small_volume_threshold = 5_000      # 5k chars
        config.medium_volume_threshold = 25_000    # 25k chars  
        config.large_volume_threshold = 100_000    # 100k chars
        config.default_batch_size = 20             # Processar 20 arquivos por vez
        config.max_concurrent_operations = 2       # Máximo 2 operações simultâneas
        config.cache_enabled = True                # Habilitar cache
        
        # Inicializar componentes
        view = ConsoleView()
        volume_manager = DataVolumeManager(view)
        
        print("⚙️  Sistema de otimização configurado:")
        print(f"   • Threshold pequeno: {config.small_volume_threshold:,} chars")
        print(f"   • Threshold médio: {config.medium_volume_threshold:,} chars")
        print(f"   • Threshold grande: {config.large_volume_threshold:,} chars")
        print(f"   • Tamanho do lote: {config.default_batch_size}")
        print(f"   • Cache habilitado: {config.cache_enabled}")
        
        # Descobrir arquivos de documentação
        print("\n📂 Descobrindo arquivos de documentação...")
        docs_dir = Path("docs")
        if not docs_dir.exists():
            print("❌ Diretório docs/ não encontrado")
            return 1
        
        # Coletar arquivos com informações de tamanho
        file_info = []
        total_size = 0
        
        for md_file in docs_dir.rglob("*.md"):
            try:
                size = md_file.stat().st_size
                total_size += size
                file_info.append((md_file, size))
            except Exception as e:
                print(f"⚠️  Erro ao acessar {md_file}: {e}")
        
        print(f"📊 Encontrados {len(file_info)} arquivos ({total_size:,} bytes total)")
        
        # Categorizar por volume usando o sistema de otimização
        categorized_files = {
            VolumeCategory.SMALL: [],
            VolumeCategory.MEDIUM: [],
            VolumeCategory.LARGE: [],
            VolumeCategory.XLARGE: []
        }
        
        for file_path, size in file_info:
            # Estimar caracteres (aproximadamente 1 byte = 1 char para texto)
            if size < config.small_volume_threshold:
                categorized_files[VolumeCategory.SMALL].append(file_path)
            elif size < config.medium_volume_threshold:
                categorized_files[VolumeCategory.MEDIUM].append(file_path)
            elif size < config.large_volume_threshold:
                categorized_files[VolumeCategory.LARGE].append(file_path)
            else:
                categorized_files[VolumeCategory.XLARGE].append(file_path)
        
        # Exibir categorização
        print("\n📋 Categorização por volume:")
        for category, files in categorized_files.items():
            if files:
                print(f"   • {category.value.title()}: {len(files)} arquivos")
        
        # Processar arquivos usando estratégias otimizadas
        print("\n🔄 Processando arquivos com estratégias otimizadas...")
        documents = []
        
        start_time = time.time()
        
        # Processar cada categoria com estratégia apropriada
        for category, files in categorized_files.items():
            if not files:
                continue
                
            print(f"\n📁 Processando {len(files)} arquivos {category.value}...")
            
            # Usar estratégia baseada no volume
            if category in [VolumeCategory.SMALL, VolumeCategory.MEDIUM]:
                # Processar em lotes para arquivos pequenos/médios
                batch_size = config.default_batch_size
                for i in range(0, len(files), batch_size):
                    batch = files[i:i + batch_size]
                    batch_docs = process_file_batch(batch, docs_dir, category)
                    documents.extend(batch_docs)
                    print(f"   ✅ Lote {i//batch_size + 1}: {len(batch_docs)} documentos processados")
            
            else:
                # Processar individualmente para arquivos grandes
                for file_path in files:
                    doc = process_single_file(file_path, docs_dir, category)
                    if doc:
                        documents.append(doc)
                        print(f"   ✅ Arquivo grande processado: {file_path.name}")
        
        processing_time = time.time() - start_time
        print(f"\n⏱️  Processamento concluído em {processing_time:.2f} segundos")
        print(f"📄 Total de documentos carregados: {len(documents)}")
        
        if not documents:
            print("❌ Nenhum documento foi processado com sucesso")
            return 1
        
        # Executar análise de consolidação
        print("\n🧠 Executando análise semântica e consolidação...")
        analysis_start = time.time()
        
        result = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        
        analysis_time = time.time() - analysis_start
        print(f"⏱️  Análise concluída em {analysis_time:.2f} segundos")
        
        # Exibir resultados otimizados
        print("\n" + "="*70)
        print("RESULTADOS DA ANÁLISE SEMÂNTICA OTIMIZADA V2")
        print("="*70)
        
        assessment = result.overall_assessment
        metrics = assessment['key_metrics']
        
        print(f"📊 Performance:")
        print(f"   • Documentos processados: {metrics['total_documents']}")
        print(f"   • Tempo de processamento: {processing_time:.2f}s")
        print(f"   • Tempo de análise: {analysis_time:.2f}s")
        print(f"   • Tempo total: {processing_time + analysis_time:.2f}s")
        print(f"   • Throughput: {len(documents)/(processing_time + analysis_time):.1f} docs/s")
        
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
        
        # Salvar relatório com métricas de performance
        report_data = {
            'analysis_metadata': {
                'timestamp': datetime.now().isoformat(),
                'optimization_system': 'DataVolumeManager v2',
                'processing_strategy': 'adaptive_batch_processing',
                'performance_metrics': {
                    'total_files_discovered': len(file_info),
                    'total_documents_processed': len(documents),
                    'processing_time_seconds': processing_time,
                    'analysis_time_seconds': analysis_time,
                    'total_time_seconds': processing_time + analysis_time,
                    'throughput_docs_per_second': len(documents)/(processing_time + analysis_time),
                    'file_categorization': {
                        category.value: len(files) for category, files in categorized_files.items() if files
                    }
                }
            },
            'analysis_results': {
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
        }
        
        with open('semantic_analysis_optimized_v2_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Relatório detalhado salvo em: semantic_analysis_optimized_v2_report.json")
        print("✅ Análise semântica otimizada V2 concluída com sucesso!")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()
        return 1

def process_file_batch(files: list, docs_dir: Path, category: VolumeCategory) -> list:
    """Processa um lote de arquivos de forma otimizada."""
    documents = []
    
    for file_path in files:
        doc = process_single_file(file_path, docs_dir, category)
        if doc:
            documents.append(doc)
    
    return documents

def process_single_file(file_path: Path, docs_dir: Path, category: VolumeCategory) -> tuple:
    """Processa um único arquivo."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Determinar tipo e categoria
        doc_type = DocumentType.GENERAL
        doc_category = CategoryType.MISC
        
        path_str = str(file_path).lower()
        if 'api' in path_str:
            doc_type = DocumentType.API_REFERENCE
            doc_category = CategoryType.TECHNICAL
        elif 'user' in path_str or 'usuario' in path_str:
            doc_type = DocumentType.USER_GUIDE
            doc_category = CategoryType.USER
        elif 'spec' in path_str:
            doc_type = DocumentType.SPECIFICATION
            doc_category = CategoryType.SPECS
        elif 'tech' in path_str or 'tecnica' in path_str:
            doc_category = CategoryType.TECHNICAL
        
        doc_info = DocumentInfo(
            path=str(file_path.relative_to(docs_dir)),
            title=file_path.stem.replace('_', ' ').replace('-', ' ').title(),
            doc_type=doc_type,
            category=doc_category,
            last_modified=datetime.fromtimestamp(os.path.getmtime(file_path)),
            size=len(content)
        )
        
        return (doc_info, content)
        
    except Exception as e:
        print(f"⚠️  Erro ao processar {file_path}: {e}")
        return None

if __name__ == "__main__":
    sys.exit(main())
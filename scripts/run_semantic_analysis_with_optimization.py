#!/usr/bin/env python3
"""
Script de análise semântica que aproveita os conceitos do sistema de otimização.
Evita importações circulares usando apenas os modelos e estratégias necessárias.
"""

import sys
from pathlib import Path
import time
import json
import os
from datetime import datetime

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Importar apenas os modelos para evitar circular imports
from agent_tools.optimization.models import OptimizationConfig, VolumeCategory
from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType

class OptimizedSemanticAnalyzer:
    """Analisador semântico otimizado usando estratégias de volume."""
    
    def __init__(self):
        """Inicializa o analisador com configurações otimizadas."""
        self.config = OptimizationConfig()
        # Configurações específicas para análise semântica
        self.config.small_volume_threshold = 5_000      # 5k chars
        self.config.medium_volume_threshold = 25_000    # 25k chars  
        self.config.large_volume_threshold = 100_000    # 100k chars
        self.config.default_batch_size = 15             # Lotes menores para melhor controle
        self.config.max_concurrent_operations = 2       # Evitar sobrecarga
        
        self.stats = {
            'files_discovered': 0,
            'files_processed': 0,
            'processing_time': 0,
            'analysis_time': 0,
            'categorization': {}
        }
    
    def discover_and_categorize_files(self, docs_dir: Path) -> dict:
        """Descobre e categoriza arquivos por volume usando estratégias otimizadas."""
        print("📂 Descobrindo e categorizando arquivos...")
        
        categorized_files = {
            VolumeCategory.SMALL: [],
            VolumeCategory.MEDIUM: [],
            VolumeCategory.LARGE: [],
            VolumeCategory.XLARGE: []
        }
        
        total_size = 0
        file_count = 0
        
        # Descobrir arquivos com análise de tamanho
        for md_file in docs_dir.rglob("*.md"):
            try:
                size = md_file.stat().st_size
                total_size += size
                file_count += 1
                
                # Categorizar por volume (usando bytes como aproximação de chars)
                if size < self.config.small_volume_threshold:
                    categorized_files[VolumeCategory.SMALL].append(md_file)
                elif size < self.config.medium_volume_threshold:
                    categorized_files[VolumeCategory.MEDIUM].append(md_file)
                elif size < self.config.large_volume_threshold:
                    categorized_files[VolumeCategory.LARGE].append(md_file)
                else:
                    categorized_files[VolumeCategory.XLARGE].append(md_file)
                    
            except Exception as e:
                print(f"⚠️  Erro ao acessar {md_file}: {e}")
        
        self.stats['files_discovered'] = file_count
        
        # Exibir estatísticas de descoberta
        print(f"📊 Descoberta concluída:")
        print(f"   • Total de arquivos: {file_count}")
        print(f"   • Tamanho total: {total_size:,} bytes")
        
        print(f"\n📋 Categorização por volume:")
        for category, files in categorized_files.items():
            count = len(files)
            if count > 0:
                self.stats['categorization'][category.value] = count
                print(f"   • {category.value.title()}: {count} arquivos")
        
        return categorized_files
    
    def process_files_with_strategy(self, categorized_files: dict, docs_dir: Path) -> list:
        """Processa arquivos usando estratégias otimizadas baseadas no volume."""
        print("\n🔄 Processando arquivos com estratégias adaptativas...")
        
        documents = []
        start_time = time.time()
        
        # Estratégia 1: Lotes para arquivos pequenos e médios
        small_medium_files = (
            categorized_files[VolumeCategory.SMALL] + 
            categorized_files[VolumeCategory.MEDIUM]
        )
        
        if small_medium_files:
            print(f"📦 Processando {len(small_medium_files)} arquivos pequenos/médios em lotes...")
            batch_docs = self._process_batch_strategy(small_medium_files, docs_dir)
            documents.extend(batch_docs)
            print(f"   ✅ {len(batch_docs)} documentos processados em lotes")
        
        # Estratégia 2: Processamento individual para arquivos grandes
        large_files = categorized_files[VolumeCategory.LARGE]
        if large_files:
            print(f"📄 Processando {len(large_files)} arquivos grandes individualmente...")
            for file_path in large_files:
                doc = self._process_single_file(file_path, docs_dir)
                if doc:
                    documents.append(doc)
            print(f"   ✅ {len(large_files)} arquivos grandes processados")
        
        # Estratégia 3: Processamento especial para arquivos extra-grandes
        xlarge_files = categorized_files[VolumeCategory.XLARGE]
        if xlarge_files:
            print(f"📚 Processando {len(xlarge_files)} arquivos extra-grandes com cuidado...")
            for file_path in xlarge_files:
                print(f"   🔍 Processando arquivo grande: {file_path.name}")
                doc = self._process_single_file(file_path, docs_dir)
                if doc:
                    documents.append(doc)
                    print(f"   ✅ Arquivo processado: {len(doc[1]):,} caracteres")
        
        self.stats['processing_time'] = time.time() - start_time
        self.stats['files_processed'] = len(documents)
        
        return documents
    
    def _process_batch_strategy(self, files: list, docs_dir: Path) -> list:
        """Processa arquivos em lotes otimizados."""
        documents = []
        batch_size = self.config.default_batch_size
        
        for i in range(0, len(files), batch_size):
            batch = files[i:i + batch_size]
            print(f"   📦 Processando lote {i//batch_size + 1}: {len(batch)} arquivos")
            
            for file_path in batch:
                doc = self._process_single_file(file_path, docs_dir)
                if doc:
                    documents.append(doc)
            
            # Pequena pausa entre lotes para evitar sobrecarga
            time.sleep(0.1)
        
        return documents
    
    def _process_single_file(self, file_path: Path, docs_dir: Path) -> tuple:
        """Processa um único arquivo com tratamento de erro robusto."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Determinar tipo e categoria baseado no caminho
            doc_type = DocumentType.GENERAL
            doc_category = CategoryType.MISC
            
            path_str = str(file_path).lower()
            if 'api' in path_str:
                doc_type = DocumentType.API_REFERENCE
                doc_category = CategoryType.TECHNICAL
            elif 'user' in path_str or 'usuario' in path_str:
                doc_type = DocumentType.USER_GUIDE
                doc_category = CategoryType.USER
            elif 'spec' in path_str or 'especificacoes' in path_str:
                doc_type = DocumentType.SPECIFICATION
                doc_category = CategoryType.SPECS
            elif 'tech' in path_str or 'tecnica' in path_str:
                doc_category = CategoryType.TECHNICAL
            elif 'executive' in path_str or 'executivo' in path_str:
                doc_category = CategoryType.EXECUTIVE
            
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
            print(f"⚠️  Erro ao processar {file_path.name}: {e}")
            return None
    
    def run_analysis(self) -> dict:
        """Executa análise semântica completa com otimizações."""
        print("🚀 Iniciando análise semântica com sistema de otimização integrado...")
        
        # Verificar diretório
        docs_dir = Path("docs")
        if not docs_dir.exists():
            raise FileNotFoundError("Diretório docs/ não encontrado")
        
        # Fase 1: Descoberta e categorização
        categorized_files = self.discover_and_categorize_files(docs_dir)
        
        # Fase 2: Processamento otimizado
        documents = self.process_files_with_strategy(categorized_files, docs_dir)
        
        if not documents:
            raise ValueError("Nenhum documento foi processado com sucesso")
        
        print(f"\n📄 Total de documentos carregados: {len(documents)}")
        
        # Fase 3: Análise semântica
        print("🧠 Executando análise semântica e consolidação...")
        analysis_start = time.time()
        
        result = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        
        self.stats['analysis_time'] = time.time() - analysis_start
        
        return result

def main():
    """Função principal do script otimizado."""
    try:
        # Inicializar analisador otimizado
        analyzer = OptimizedSemanticAnalyzer()
        
        # Executar análise
        result = analyzer.run_analysis()
        
        # Exibir resultados
        print("\n" + "="*70)
        print("RESULTADOS DA ANÁLISE SEMÂNTICA COM OTIMIZAÇÃO INTEGRADA")
        print("="*70)
        
        # Métricas de performance
        stats = analyzer.stats
        total_time = stats['processing_time'] + stats['analysis_time']
        
        print(f"⚡ Performance:")
        print(f"   • Arquivos descobertos: {stats['files_discovered']}")
        print(f"   • Documentos processados: {stats['files_processed']}")
        print(f"   • Tempo de processamento: {stats['processing_time']:.2f}s")
        print(f"   • Tempo de análise: {stats['analysis_time']:.2f}s")
        print(f"   • Tempo total: {total_time:.2f}s")
        print(f"   • Throughput: {stats['files_processed']/total_time:.1f} docs/s")
        
        # Resultados da análise
        assessment = result.overall_assessment
        metrics = assessment['key_metrics']
        
        print(f"\n🔍 Análise:")
        print(f"   • Clusters identificados: {metrics['total_clusters']}")
        print(f"   • Score de coerência: {metrics['coherence_score']:.3f}")
        print(f"   • Fragmentação: {assessment['fragmentation_level']}")
        print(f"   • Prioridade: {result.implementation_priority.upper()}")
        
        print(f"\n📋 Recomendações:")
        recs = result.merge_recommendations
        print(f"   • Alta prioridade: {len(recs.high_priority_merges)}")
        print(f"   • Média prioridade: {len(recs.medium_priority_merges)}")
        print(f"   • Baixa prioridade: {len(recs.low_priority_merges)}")
        
        # Salvar relatório com métricas de otimização
        report_data = {
            'optimization_metadata': {
                'timestamp': datetime.now().isoformat(),
                'optimization_system': 'OptimizedSemanticAnalyzer',
                'strategy': 'adaptive_volume_based_processing',
                'performance_stats': stats,
                'config_used': {
                    'small_threshold': analyzer.config.small_volume_threshold,
                    'medium_threshold': analyzer.config.medium_volume_threshold,
                    'large_threshold': analyzer.config.large_volume_threshold,
                    'batch_size': analyzer.config.default_batch_size
                }
            },
            'analysis_results': {
                'coherence_score': metrics['coherence_score'],
                'clusters_found': metrics['total_clusters'],
                'fragmentation_level': assessment['fragmentation_level'],
                'priority': result.implementation_priority,
                'recommendations_count': len(recs.recommendations),
                'estimated_impact': result.estimated_impact
            }
        }
        
        with open('semantic_analysis_with_optimization_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Relatório salvo em: semantic_analysis_with_optimization_report.json")
        print("✅ Análise semântica com otimização concluída com sucesso!")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro durante a análise: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
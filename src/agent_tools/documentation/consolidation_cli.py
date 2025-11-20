#!/usr/bin/env python3
"""
CLI para análise de consolidação de documentos fragmentados.

Este script fornece uma interface de linha de comando para executar
análises de consolidação de documentos usando o sistema implementado.
"""

import argparse
import logging
import sys
from pathlib import Path
from typing import List, Tuple

# Adicionar o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

try:
    from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
    from agent_tools.documentation.models import DocumentInfo, DocumentType
    from agent_tools.documentation.example_consolidation_analysis import create_sample_documents, run_consolidation_analysis
except ImportError as e:
    print(f"❌ Erro ao importar módulos: {e}")
    print("Certifique-se de que está executando do diretório correto")
    sys.exit(1)

def setup_logging(verbose: bool = False):
    """Configura o sistema de logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

def scan_directory_for_docs(directory: Path) -> List[Tuple[DocumentInfo, str]]:
    """
    Escaneia um diretório em busca de documentos markdown.
    
    Args:
        directory: Diretório para escanear
        
    Returns:
        Lista de tuplas (DocumentInfo, conteúdo)
    """
    documents = []
    
    # Procurar por arquivos markdown
    for md_file in directory.rglob("*.md"):
        try:
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Determinar tipo de documento baseado no caminho
            doc_type = DocumentType.GENERAL
            path_str = str(md_file).lower()
            
            if 'api' in path_str or 'reference' in path_str:
                doc_type = DocumentType.API_REFERENCE
            elif 'guide' in path_str or 'tutorial' in path_str or 'user' in path_str:
                doc_type = DocumentType.USER_GUIDE
            elif 'spec' in path_str or 'requirement' in path_str:
                doc_type = DocumentType.SPECIFICATION
            
            from agent_tools.documentation.models import CategoryType
            from datetime import datetime
            import os
            
            # Determinar categoria baseada no caminho
            category = CategoryType.MISC
            path_str = str(md_file).lower()
            
            if 'user' in path_str or 'usuario' in path_str:
                category = CategoryType.USER
            elif 'tech' in path_str or 'tecnica' in path_str or 'api' in path_str:
                category = CategoryType.TECHNICAL
            elif 'spec' in path_str or 'especificacoes' in path_str:
                category = CategoryType.SPECS
            elif 'executive' in path_str or 'executivo' in path_str:
                category = CategoryType.EXECUTIVE
            elif 'contrib' in path_str:
                category = CategoryType.CONTRIBUTING
            
            # Criar DocumentInfo
            doc_info = DocumentInfo(
                path=str(md_file.relative_to(directory)),
                title=md_file.stem.replace('_', ' ').replace('-', ' ').title(),
                doc_type=doc_type,
                category=category,
                last_modified=datetime.fromtimestamp(os.path.getmtime(md_file)),
                size=len(content)
            )
            
            documents.append((doc_info, content))
            
        except Exception as e:
            logging.warning(f"Erro ao processar {md_file}: {e}")
    
    return documents

def main():
    """Função principal do CLI."""
    parser = argparse.ArgumentParser(
        description="Análise de consolidação de documentos fragmentados",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos de uso:
  %(prog)s --demo                    # Executar análise com dados de exemplo
  %(prog)s --directory docs/         # Analisar documentos no diretório docs/
  %(prog)s --directory docs/ --threshold 0.7  # Usar threshold personalizado
  %(prog)s --directory docs/ --method kmeans  # Usar método específico de clustering
        """
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Executar análise com documentos de exemplo'
    )
    
    parser.add_argument(
        '--directory', '-d',
        type=Path,
        help='Diretório para escanear em busca de documentos'
    )
    
    parser.add_argument(
        '--threshold', '-t',
        type=float,
        default=0.6,
        help='Threshold para consolidação (padrão: 0.6)'
    )
    
    parser.add_argument(
        '--method', '-m',
        choices=['auto', 'kmeans', 'hierarchical', 'topic'],
        default='auto',
        help='Método de clustering (padrão: auto)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=Path,
        help='Arquivo para salvar o relatório (opcional)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Modo verboso'
    )
    
    args = parser.parse_args()
    
    # Configurar logging
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)
    
    # Validar argumentos
    if not args.demo and not args.directory:
        parser.error("Especifique --demo ou --directory")
    
    if args.directory and not args.directory.exists():
        parser.error(f"Diretório não encontrado: {args.directory}")
    
    try:
        # Executar análise
        if args.demo:
            logger.info("🚀 Executando análise com documentos de exemplo")
            run_consolidation_analysis()
        else:
            logger.info(f"🚀 Escaneando diretório: {args.directory}")
            documents = scan_directory_for_docs(args.directory)
            
            if not documents:
                logger.error("❌ Nenhum documento markdown encontrado")
                return 1
            
            logger.info(f"📄 Encontrados {len(documents)} documentos")
            
            # Executar análise
            result = analyze_document_consolidation(
                documents=documents,
                consolidation_threshold=args.threshold,
                clustering_method=args.method
            )
            
            # Exibir resultados
            print("\n" + "="*60)
            print("RESULTADOS DA ANÁLISE DE CONSOLIDAÇÃO")
            print("="*60)
            
            assessment = result.overall_assessment
            metrics = assessment['key_metrics']
            
            print(f"📊 Documentos analisados: {metrics['total_documents']}")
            print(f"🔗 Clusters identificados: {metrics['total_clusters']}")
            print(f"📈 Score de coerência: {metrics['coherence_score']:.3f}")
            print(f"📂 Fragmentação: {assessment['fragmentation_level']}")
            print(f"🎯 Prioridade: {result.implementation_priority.upper()}")
            
            print(f"\n📋 Recomendações:")
            print(f"   • Alta prioridade: {len(result.merge_recommendations.high_priority_merges)}")
            print(f"   • Média prioridade: {len(result.merge_recommendations.medium_priority_merges)}")
            print(f"   • Baixa prioridade: {len(result.merge_recommendations.low_priority_merges)}")
            
            # Salvar relatório se solicitado
            if args.output:
                logger.info(f"💾 Salvando relatório em: {args.output}")
                from agent_tools.documentation.document_consolidation_system import DocumentConsolidationSystem
                system = DocumentConsolidationSystem()
                report = system.generate_comprehensive_report(result)
                
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(report)
                
                logger.info("✅ Relatório salvo com sucesso")
        
        logger.info("🎉 Análise concluída com sucesso!")
        return 0
        
    except KeyboardInterrupt:
        logger.info("❌ Análise interrompida pelo usuário")
        return 1
    except Exception as e:
        logger.error(f"❌ Erro durante a análise: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
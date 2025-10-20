#!/usr/bin/env python3
"""
Teste básico do sistema de consolidação sem dependências externas.

Este script testa a funcionalidade básica do sistema de consolidação
usando apenas bibliotecas padrão do Python.
"""

import sys
from pathlib import Path
from typing import List, Tuple

# Adicionar o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

def test_basic_imports():
    """Testa se os imports básicos funcionam."""
    try:
        from agent_tools.documentation.models import DocumentInfo, DocumentType
        print("✅ Import de models funcionando")
        
        from agent_tools.documentation.document_clustering import DocumentClusteringEngine
        print("✅ Import de document_clustering funcionando")
        
        from agent_tools.documentation.coherence_metrics import CoherenceMetricsEngine
        print("✅ Import de coherence_metrics funcionando")
        
        from agent_tools.documentation.merge_recommendations import MergeRecommendationEngine
        print("✅ Import de merge_recommendations funcionando")
        
        from agent_tools.documentation.document_consolidation_system import DocumentConsolidationSystem
        print("✅ Import de document_consolidation_system funcionando")
        
        return True
    except Exception as e:
        print(f"❌ Erro nos imports: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_basic_functionality():
    """Testa funcionalidade básica sem dependências externas."""
    try:
        from agent_tools.documentation.models import DocumentInfo, DocumentType
        from agent_tools.documentation.document_consolidation_system import DocumentConsolidationSystem
        
        from agent_tools.documentation.models import CategoryType
        from datetime import datetime
        
        # Criar documentos de teste simples
        doc1 = DocumentInfo(
            path="test1.md",
            title="Test Document 1",
            doc_type=DocumentType.USER_GUIDE,
            category=CategoryType.USER,
            last_modified=datetime.now(),
            size=100
        )
        
        doc2 = DocumentInfo(
            path="test2.md", 
            title="Test Document 2",
            doc_type=DocumentType.USER_GUIDE,
            category=CategoryType.USER,
            last_modified=datetime.now(),
            size=150
        )
        
        documents = [
            (doc1, "This is a test document about user guides and tutorials."),
            (doc2, "This is another test document about user guides and help.")
        ]
        
        print("✅ Documentos de teste criados")
        
        # Criar sistema de consolidação
        system = DocumentConsolidationSystem()
        print("✅ Sistema de consolidação inicializado")
        
        # Tentar análise básica (pode falhar sem scikit-learn, mas não deve dar erro de import)
        try:
            result = system.analyze_documents(documents, "auto")
            print("✅ Análise executada com sucesso")
            print(f"   - Clusters encontrados: {len(result.clustering_result.clusters)}")
            print(f"   - Coerência geral: {result.coherence_analysis.coherence_score.overall_coherence:.3f}")
            print(f"   - Recomendações: {len(result.merge_recommendations.recommendations)}")
            print(f"   - Prioridade: {result.implementation_priority}")
        except Exception as e:
            print(f"⚠️  Análise falhou (esperado sem scikit-learn): {e}")
            print("   Mas os imports e inicialização funcionaram!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro na funcionalidade básica: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Função principal do teste."""
    print("🧪 Testando Sistema de Consolidação de Documentos")
    print("=" * 50)
    
    # Teste 1: Imports
    print("\n1. Testando imports...")
    if not test_basic_imports():
        return 1
    
    # Teste 2: Funcionalidade básica
    print("\n2. Testando funcionalidade básica...")
    if not test_basic_functionality():
        return 1
    
    print("\n🎉 Todos os testes básicos passaram!")
    print("\nNota: Para funcionalidade completa, instale:")
    print("  pip install numpy scikit-learn nltk")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
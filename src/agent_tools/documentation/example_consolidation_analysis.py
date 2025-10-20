"""
Exemplo de uso do sistema de consolidação de documentos fragmentados.

Este script demonstra como usar o sistema completo de análise de consolidação
incluindo clustering, métricas de coerência e recomendações de merge.
"""

import logging
from pathlib import Path
from typing import List, Tuple

from .models import DocumentInfo, DocumentType
from .document_consolidation_system import analyze_document_consolidation

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_documents() -> List[Tuple[DocumentInfo, str]]:
    """Cria documentos de exemplo para demonstração."""
    
    documents = []
    
    # Documento 1: API Documentation
    doc1 = DocumentInfo(
        path="docs/api/authentication.md",
        title="Authentication API",
        doc_type=DocumentType.API_REFERENCE,
        size=2500
    )
    content1 = """
    # Authentication API
    
    This document describes the authentication endpoints for our API.
    
    ## Login Endpoint
    
    POST /api/auth/login
    
    Authenticates a user and returns a JWT token.
    
    ### Parameters
    - username: string (required)
    - password: string (required)
    
    ### Response
    Returns a JWT token for authenticated requests.
    """
    
    documents.append((doc1, content1))
    
    # Documento 2: User Guide
    doc2 = DocumentInfo(
        path="docs/user/login-guide.md",
        title="Login Guide",
        doc_type=DocumentType.USER_GUIDE,
        size=1800
    )
    content2 = """
    # How to Login
    
    This guide shows users how to login to the application.
    
    ## Steps
    
    1. Go to the login page
    2. Enter your username and password
    3. Click the login button
    4. You will receive an authentication token
    
    ## Troubleshooting
    
    If you can't login, check your credentials.
    """
    
    documents.append((doc2, content2))
    
    # Documento 3: Another API doc
    doc3 = DocumentInfo(
        path="docs/api/user-endpoints.md",
        title="User Endpoints",
        doc_type=DocumentType.API_REFERENCE,
        size=3200
    )
    content3 = """
    # User Management API
    
    This document describes user management endpoints.
    
    ## Get User Profile
    
    GET /api/users/profile
    
    Retrieves the authenticated user's profile information.
    
    ### Authentication
    Requires a valid JWT token in the Authorization header.
    
    ### Response
    Returns user profile data including username, email, and preferences.
    """
    
    documents.append((doc3, content3))
    
    # Documento 4: Setup Guide
    doc4 = DocumentInfo(
        path="docs/setup/installation.md",
        title="Installation Guide",
        doc_type=DocumentType.USER_GUIDE,
        size=2100
    )
    content4 = """
    # Installation Guide
    
    This guide helps you install and configure the application.
    
    ## Requirements
    
    - Python 3.8+
    - Node.js 14+
    - Database (PostgreSQL or MySQL)
    
    ## Installation Steps
    
    1. Clone the repository
    2. Install dependencies
    3. Configure environment variables
    4. Run database migrations
    5. Start the application
    
    ## Configuration
    
    Set up your environment variables in the .env file.
    """
    
    documents.append((doc4, content4))
    
    # Documento 5: Another setup doc (fragmentado)
    doc5 = DocumentInfo(
        path="docs/setup/configuration.md",
        title="Configuration",
        doc_type=DocumentType.USER_GUIDE,
        size=1200
    )
    content5 = """
    # Configuration
    
    This document explains how to configure the application.
    
    ## Environment Variables
    
    Set the following variables:
    - DATABASE_URL: Connection string for your database
    - JWT_SECRET: Secret key for JWT token generation
    - API_PORT: Port for the API server
    
    ## Database Setup
    
    Configure your database connection and run migrations.
    """
    
    documents.append((doc5, content5))
    
    # Documento 6: Troubleshooting (isolado)
    doc6 = DocumentInfo(
        path="docs/troubleshooting.md",
        title="Troubleshooting",
        doc_type=DocumentType.USER_GUIDE,
        size=800
    )
    content6 = """
    # Troubleshooting
    
    Common issues and solutions.
    
    ## Login Problems
    - Check your credentials
    - Verify the server is running
    - Clear browser cache
    
    ## API Errors
    - Check authentication token
    - Verify request format
    - Check server logs
    """
    
    documents.append((doc6, content6))
    
    return documents

def run_consolidation_analysis():
    """Executa análise completa de consolidação nos documentos de exemplo."""
    
    logger.info("🚀 Iniciando análise de consolidação de documentos")
    
    # Criar documentos de exemplo
    documents = create_sample_documents()
    logger.info(f"📄 Criados {len(documents)} documentos de exemplo")
    
    # Executar análise de consolidação
    try:
        result = analyze_document_consolidation(
            documents=documents,
            consolidation_threshold=0.6,
            clustering_method="auto"
        )
        
        logger.info("✅ Análise de consolidação concluída com sucesso")
        
        # Exibir resumo dos resultados
        print("\n" + "="*60)
        print("RESUMO DA ANÁLISE DE CONSOLIDAÇÃO")
        print("="*60)
        
        assessment = result.overall_assessment
        print(f"📊 Total de documentos analisados: {assessment['key_metrics']['total_documents']}")
        print(f"🔗 Total de clusters identificados: {assessment['key_metrics']['total_clusters']}")
        print(f"📈 Score de coerência geral: {assessment['key_metrics']['coherence_score']:.3f}")
        print(f"📂 Nível de fragmentação: {assessment['fragmentation_level']}")
        print(f"🎯 Prioridade de implementação: {result.implementation_priority.upper()}")
        
        print(f"\n📋 Recomendações de merge:")
        print(f"   • Alta prioridade: {len(result.merge_recommendations.high_priority_merges)}")
        print(f"   • Média prioridade: {len(result.merge_recommendations.medium_priority_merges)}")
        print(f"   • Baixa prioridade: {len(result.merge_recommendations.low_priority_merges)}")
        
        print(f"\n💪 Impacto estimado:")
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
                print()
        
        # Gerar relatório completo (opcional)
        generate_full_report = input("\n📝 Gerar relatório completo? (s/n): ").lower().strip()
        if generate_full_report == 's':
            logger.info("📝 Gerando relatório completo...")
            full_report = result.clustering_result.analysis_metadata.get('method', 'unknown')
            
            # Salvar relatório
            report_path = Path("consolidation_analysis_report.md")
            try:
                comprehensive_report = analyze_document_consolidation.__globals__['DocumentConsolidationSystem']().generate_comprehensive_report(result)
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(comprehensive_report)
                logger.info(f"📄 Relatório salvo em: {report_path}")
            except Exception as e:
                logger.error(f"❌ Erro ao gerar relatório: {e}")
        
        print("\n✨ Análise concluída com sucesso!")
        
    except Exception as e:
        logger.error(f"❌ Erro durante a análise: {e}")
        raise

if __name__ == "__main__":
    run_consolidation_analysis()
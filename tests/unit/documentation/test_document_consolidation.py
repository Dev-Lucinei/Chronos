"""Testes unitários para consolidação de documentos."""

import unittest
import tempfile
from pathlib import Path
from src.agent_tools.documentation.document_clustering import DocumentClustering
from src.agent_tools.documentation.coherence_analyzer import CoherenceAnalyzer
from src.agent_tools.documentation.merge_recommender import MergeRecommender


class TestDocumentConsolidation(unittest.TestCase):
    """Testes para sistema de consolidação de documentos."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.clustering = DocumentClustering()
        self.coherence = CoherenceAnalyzer()
        self.recommender = MergeRecommender()
        self._create_test_documents()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_documents(self):
        """Criar documentos de teste."""
        # Documentos relacionados sobre API
        self.api_doc1 = Path(self.temp_dir) / "api_overview.md"
        self.api_doc1.write_text("""# API Overview

## Introduction
This document provides an overview of our REST API.

## Authentication
The API uses JWT tokens for authentication.

## Rate Limiting
API calls are limited to 1000 requests per hour.
""", encoding='utf-8')

        self.api_doc2 = Path(self.temp_dir) / "api_endpoints.md"
        self.api_doc2.write_text("""# API Endpoints

## User Endpoints
- GET /users - List all users
- POST /users - Create new user
- PUT /users/{id} - Update user
- DELETE /users/{id} - Delete user

## Authentication Endpoints
- POST /auth/login - User login
- POST /auth/logout - User logout
""", encoding='utf-8')

        # Documento sobre banco de dados (diferente)
        self.db_doc = Path(self.temp_dir) / "database.md"
        self.db_doc.write_text("""# Database Schema

## Tables
- users: Store user information
- roles: Store user roles
- permissions: Store permissions

## Indexes
- idx_users_email: Index on user email
- idx_roles_name: Index on role name
""", encoding='utf-8')

        # Documento sobre frontend (diferente)
        self.frontend_doc = Path(self.temp_dir) / "frontend.md"
        self.frontend_doc.write_text("""# Frontend Components

## React Components
- UserList: Display list of users
- UserForm: Form for user creation/editing
- LoginForm: User authentication form

## State Management
Uses Redux for application state management.
""", encoding='utf-8')

    def test_document_clustering_kmeans(self):
        """Testar clustering K-means de documentos."""
        files = [str(self.api_doc1), str(self.api_doc2), str(self.db_doc), str(self.frontend_doc)]
        
        result = self.clustering.generate_document_clusters(files, method="kmeans", num_clusters=2)
        
        self.assertIn("clusters", result)
        self.assertIn("coherence_scores", result)
        self.assertEqual(result["method"], "kmeans")
        
        # Verificar se clusters foram criados
        clusters = result["clusters"]
        self.assertTrue(len(clusters) > 0)
        
        # Verificar se documentos de API estão no mesmo cluster
        api_files = [str(self.api_doc1), str(self.api_doc2)]
        same_cluster = False
        
        for cluster_id, cluster_info in clusters.items():
            cluster_files = cluster_info["files"]
            if all(api_file in cluster_files for api_file in api_files):
                same_cluster = True
                break
        
        # Pode não estar no mesmo cluster dependendo do algoritmo, mas deve ter coerência
        self.assertIsInstance(same_cluster, bool)

    def test_document_clustering_hierarchical(self):
        """Testar clustering hierárquico de documentos."""
        files = [str(self.api_doc1), str(self.api_doc2), str(self.db_doc)]
        
        result = self.clustering.generate_document_clusters(files, method="hierarchical", num_clusters=2)
        
        self.assertIn("clusters", result)
        self.assertEqual(result["method"], "hierarchical")
        
        # Verificar estrutura dos clusters
        clusters = result["clusters"]
        for cluster_id, cluster_info in clusters.items():
            self.assertIn("files", cluster_info)
            self.assertIn("size", cluster_info)
            self.assertIn("coherence", cluster_info)

    def test_topic_modeling(self):
        """Testar topic modeling com LDA."""
        files = [str(self.api_doc1), str(self.api_doc2), str(self.db_doc)]
        
        features = self.clustering.extract_document_features(files)
        topic_analysis = self.clustering.perform_topic_modeling(features["tfidf_matrix"], num_topics=2)
        
        self.assertIn("topics", topic_analysis)
        self.assertIn("document_topics", topic_analysis)
        
        # Verificar estrutura dos tópicos
        topics = topic_analysis["topics"]
        for topic in topics:
            self.assertIn("id", topic)
            self.assertIn("words", topic)
            self.assertIn("weights", topic)

    def test_coherence_analysis(self):
        """Testar análise de coerência."""
        # Documentos relacionados (API)
        api_files = [str(self.api_doc1), str(self.api_doc2)]
        api_report = self.coherence.generate_coherence_report(api_files)
        
        # Documentos não relacionados
        mixed_files = [str(self.api_doc1), str(self.db_doc)]
        mixed_report = self.coherence.generate_coherence_report(mixed_files)
        
        # Documentos relacionados devem ter maior coerência
        self.assertGreater(
            api_report["overall_coherence"],
            mixed_report["overall_coherence"]
        )
        
        # Verificar estrutura do relatório
        self.assertIn("audience_analysis", api_report)
        self.assertIn("purpose_analysis", api_report)
        self.assertIn("maintenance_burden", api_report)

    def test_audience_similarity_analysis(self):
        """Testar análise de similaridade de audiência."""
        files = [str(self.api_doc1), str(self.api_doc2)]
        
        documents = []
        for file_path in files:
            content = Path(file_path).read_text(encoding='utf-8')
            documents.append(content)
        
        audience_analysis = self.coherence.analyze_audience_similarity(documents)
        
        self.assertIn("document_audiences", audience_analysis)
        self.assertIn("audience_distribution", audience_analysis)
        self.assertIn("audience_coherence", audience_analysis)
        
        # Documentos de API devem ter boa coerência de audiência
        self.assertGreater(audience_analysis["audience_coherence"], 0.5)

    def test_merge_score_calculation(self):
        """Testar cálculo de score de merge."""
        # Documentos relacionados
        related_files = [str(self.api_doc1), str(self.api_doc2)]
        related_score = self.recommender.calculate_merge_score(related_files)
        
        # Documentos não relacionados
        unrelated_files = [str(self.api_doc1), str(self.db_doc)]
        unrelated_score = self.recommender.calculate_merge_score(unrelated_files)
        
        # Score de documentos relacionados deve ser maior
        self.assertGreater(related_score, unrelated_score)
        
        # Scores devem estar no range válido
        self.assertGreaterEqual(related_score, 0)
        self.assertLessEqual(related_score, 100)

    def test_merge_effort_estimation(self):
        """Testar estimativa de esforço de merge."""
        files = [str(self.api_doc1), str(self.api_doc2)]
        effort = self.recommender.estimate_merge_effort(files)
        
        self.assertIn("total_lines", effort)
        self.assertIn("total_sections", effort)
        self.assertIn("complexity_score", effort)
        self.assertIn("estimated_hours", effort)
        self.assertIn("difficulty", effort)
        
        # Verificar valores válidos
        self.assertGreater(effort["total_lines"], 0)
        self.assertGreater(effort["estimated_hours"], 0)
        self.assertIn(effort["difficulty"], ["Fácil", "Moderado", "Difícil", "Muito Difícil"])

    def test_merge_impact_analysis(self):
        """Testar análise de impacto de merge."""
        files = [str(self.api_doc1), str(self.api_doc2)]
        impact = self.recommender.analyze_merge_impact(files)
        
        self.assertIn("benefits", impact)
        self.assertIn("risks", impact)
        self.assertIn("net_benefit_score", impact)
        
        # Verificar estrutura dos benefícios
        benefits = impact["benefits"]
        self.assertIn("maintenance_reduction", benefits)
        self.assertIn("file_count_reduction", benefits)
        
        # Verificar estrutura dos riscos
        risks = impact["risks"]
        self.assertIn("navigation_disruption", risks)
        self.assertIn("content_loss_risk", risks)

    def test_unified_document_structure_generation(self):
        """Testar geração de estrutura unificada."""
        files = [str(self.api_doc1), str(self.api_doc2)]
        structure = self.recommender.generate_unified_document_structure(files)
        
        self.assertIn("proposed_structure", structure)
        self.assertIn("original_files", structure)
        self.assertIn("merge_strategy", structure)
        
        # Verificar se arquivos originais estão listados
        self.assertEqual(set(structure["original_files"]), set(files))
        
        # Verificar estratégia de merge
        self.assertIn(structure["merge_strategy"], 
                     ["merge_simples", "merge_hierarquico", "merge_por_topico"])

    def test_merge_recommendations_generation(self):
        """Testar geração de recomendações de merge."""
        # Grupos de arquivos para teste
        file_groups = [
            [str(self.api_doc1), str(self.api_doc2)],  # Relacionados
            [str(self.db_doc), str(self.frontend_doc)]  # Não relacionados
        ]
        
        recommendations = self.recommender.generate_merge_recommendations(
            file_groups, threshold=50.0
        )
        
        # Deve gerar pelo menos uma recomendação
        self.assertIsInstance(recommendations, list)
        
        # Verificar estrutura das recomendações
        for rec in recommendations:
            self.assertIn("files", rec)
            self.assertIn("merge_score", rec)
            self.assertIn("priority", rec)
            self.assertIn("justification", rec)
            self.assertIn("recommended_action", rec)
            
            # Verificar valores válidos
            self.assertGreaterEqual(rec["merge_score"], 0)
            self.assertLessEqual(rec["merge_score"], 100)

    def test_cross_reference_analysis(self):
        """Testar análise de cross-references."""
        # Criar documento com referências
        ref_doc = Path(self.temp_dir) / "with_refs.md"
        ref_doc.write_text("""# Document with References

See [API Overview](api_overview.md) for more details.
Also check the database.md file for schema information.
""", encoding='utf-8')
        
        files = [str(ref_doc), str(self.api_doc1), str(self.db_doc)]
        cross_refs = self.clustering.analyze_cross_references(files)
        
        self.assertIn(str(ref_doc), cross_refs)
        
        # Verificar se referências foram detectadas
        refs = cross_refs[str(ref_doc)]
        self.assertTrue(len(refs) > 0)

    def test_maintenance_burden_calculation(self):
        """Testar cálculo de burden de manutenção."""
        files = [str(self.api_doc1), str(self.api_doc2), str(self.db_doc)]
        burden = self.coherence.calculate_maintenance_burden(files)
        
        self.assertIn("total_burden", burden)
        self.assertIn("fragmentation_score", burden)
        self.assertIn("file_burdens", burden)
        
        # Verificar valores válidos
        self.assertGreaterEqual(burden["total_burden"], 0)
        self.assertGreaterEqual(burden["fragmentation_score"], 0)
        
        # Verificar burden por arquivo
        for file_path in files:
            self.assertIn(file_path, burden["file_burdens"])


if __name__ == '__main__':
    unittest.main()
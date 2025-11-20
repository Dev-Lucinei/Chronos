"""Testes unitários para SemanticAnalyzer."""

import unittest
import tempfile
from pathlib import Path
from src.agent_tools.documentation.semantic_analyzer import SemanticAnalyzer


class TestSemanticAnalyzer(unittest.TestCase):
    """Testes para SemanticAnalyzer."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.analyzer = SemanticAnalyzer()
        self._create_test_documents()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_documents(self):
        """Criar documentos de teste."""
        # Documento sobre API REST
        self.doc1 = Path(self.temp_dir) / "api_rest.md"
        self.doc1.write_text("""# API REST Documentation

This document describes the REST API endpoints for user management.
The API provides CRUD operations for users, authentication, and authorization.
Endpoints include GET /users, POST /users, PUT /users/{id}, DELETE /users/{id}.
""", encoding='utf-8')

        # Documento sobre API HTTP (semanticamente similar)
        self.doc2 = Path(self.temp_dir) / "http_api.md"
        self.doc2.write_text("""# HTTP API Guide

This guide explains the HTTP API for managing users in the system.
The service offers create, read, update, delete functionality for user accounts.
Available routes: GET /users, POST /users, PUT /users/{id}, DELETE /users/{id}.
""", encoding='utf-8')

        # Documento sobre banco de dados (diferente)
        self.doc3 = Path(self.temp_dir) / "database.md"
        self.doc3.write_text("""# Database Schema

This document describes the database schema for the application.
Tables include users, roles, permissions, and audit logs.
The database uses PostgreSQL with proper indexing and constraints.
""", encoding='utf-8')

        # Documento sobre frontend (diferente)
        self.doc4 = Path(self.temp_dir) / "frontend.md"
        self.doc4.write_text("""# Frontend Components

This document describes the React components used in the user interface.
Components include UserList, UserForm, LoginForm, and Navigation.
The frontend uses Redux for state management and Material-UI for styling.
""", encoding='utf-8')

    def test_extract_key_concepts(self):
        """Testar extração de conceitos-chave."""
        content = self.doc1.read_text(encoding='utf-8')
        concepts = self.analyzer.extract_key_concepts(content)
        
        # Verificar se conceitos relevantes foram extraídos
        self.assertIsInstance(concepts, list)
        self.assertTrue(len(concepts) > 0)
        
        # Verificar se conceitos relacionados a API foram encontrados
        concept_text = ' '.join(concepts).lower()
        self.assertIn('api', concept_text)

    def test_calculate_semantic_similarity(self):
        """Testar cálculo de similaridade semântica."""
        content1 = self.doc1.read_text(encoding='utf-8')
        content2 = self.doc2.read_text(encoding='utf-8')
        content3 = self.doc3.read_text(encoding='utf-8')
        
        # Documentos semanticamente similares (API REST vs HTTP API)
        similarity_high = self.analyzer.calculate_semantic_similarity(content1, content2)
        
        # Documentos semanticamente diferentes (API vs Database)
        similarity_low = self.analyzer.calculate_semantic_similarity(content1, content3)
        
        # Similaridade alta deve ser maior que baixa
        self.assertGreater(similarity_high, similarity_low)
        
        # Similaridade deve estar entre 0 e 100
        self.assertGreaterEqual(similarity_high, 0)
        self.assertLessEqual(similarity_high, 100)

    def test_detect_conceptual_overlap(self):
        """Testar detecção de sobreposição conceitual."""
        files = [str(self.doc1), str(self.doc2), str(self.doc3), str(self.doc4)]
        overlaps = self.analyzer.detect_conceptual_overlap(files, threshold=70.0)
        
        # Deve encontrar sobreposição entre doc1 e doc2 (ambos sobre API)
        self.assertIsInstance(overlaps, list)
        
        # Verificar se encontrou sobreposição entre documentos de API
        found_api_overlap = False
        for overlap in overlaps:
            files_in_overlap = [item['file'] for item in overlap]
            if str(self.doc1) in files_in_overlap and str(self.doc2) in files_in_overlap:
                found_api_overlap = True
                break
        
        self.assertTrue(found_api_overlap)

    def test_analyze_functional_equivalence(self):
        """Testar análise de equivalência funcional."""
        # Simular código Python equivalente
        code1 = """
def get_user(user_id):
    return database.query("SELECT * FROM users WHERE id = ?", user_id)

def create_user(user_data):
    return database.insert("users", user_data)
"""
        
        code2 = """
def fetch_user(id):
    return db.execute("SELECT * FROM users WHERE id = ?", id)

def add_user(data):
    return db.create("users", data)
"""
        
        equivalence = self.analyzer.analyze_functional_equivalence(code1, code2)
        
        # Deve detectar equivalência funcional
        self.assertGreater(equivalence, 60.0)  # Threshold para equivalência

    def test_generate_semantic_clusters(self):
        """Testar geração de clusters semânticos."""
        files = [str(self.doc1), str(self.doc2), str(self.doc3), str(self.doc4)]
        clusters = self.analyzer.generate_semantic_clusters(files, num_clusters=2)
        
        # Deve gerar clusters
        self.assertIsInstance(clusters, dict)
        self.assertTrue(len(clusters) > 0)
        
        # Verificar se documentos de API estão no mesmo cluster
        api_docs = [str(self.doc1), str(self.doc2)]
        same_cluster = False
        
        for cluster_id, docs in clusters.items():
            if all(doc in docs for doc in api_docs):
                same_cluster = True
                break
        
        self.assertTrue(same_cluster)

    def test_extract_entities_and_topics(self):
        """Testar extração de entidades e tópicos."""
        content = self.doc1.read_text(encoding='utf-8')
        entities = self.analyzer.extract_entities_and_topics(content)
        
        self.assertIn("entities", entities)
        self.assertIn("topics", entities)
        
        # Verificar se entidades foram extraídas
        self.assertIsInstance(entities["entities"], list)
        self.assertIsInstance(entities["topics"], list)

    def test_calculate_topic_similarity(self):
        """Testar cálculo de similaridade de tópicos."""
        topics1 = ["API", "REST", "HTTP", "endpoints", "users"]
        topics2 = ["API", "HTTP", "service", "endpoints", "management"]
        topics3 = ["database", "schema", "tables", "PostgreSQL", "indexing"]
        
        # Tópicos similares
        similarity_high = self.analyzer.calculate_topic_similarity(topics1, topics2)
        
        # Tópicos diferentes
        similarity_low = self.analyzer.calculate_topic_similarity(topics1, topics3)
        
        self.assertGreater(similarity_high, similarity_low)

    def test_generate_consolidation_recommendations(self):
        """Testar geração de recomendações de consolidação."""
        files = [str(self.doc1), str(self.doc2), str(self.doc3)]
        recommendations = self.analyzer.generate_consolidation_recommendations(
            files, threshold=70.0
        )
        
        self.assertIsInstance(recommendations, list)
        
        # Deve recomendar consolidação dos documentos de API
        found_recommendation = False
        for rec in recommendations:
            if str(self.doc1) in rec["files"] and str(self.doc2) in rec["files"]:
                found_recommendation = True
                self.assertIn("justification", rec)
                self.assertIn("confidence", rec)
                break
        
        self.assertTrue(found_recommendation)

    def test_semantic_redundancy_report(self):
        """Testar geração de relatório de redundância semântica."""
        files = [str(self.doc1), str(self.doc2), str(self.doc3), str(self.doc4)]
        report = self.analyzer.generate_semantic_redundancy_report(files)
        
        self.assertIn("redundant_groups", report)
        self.assertIn("recommendations", report)
        self.assertIn("summary", report)
        
        # Verificar estatísticas
        summary = report["summary"]
        self.assertIn("total_files", summary)
        self.assertIn("redundant_groups", summary)
        self.assertIn("consolidation_potential", summary)


if __name__ == '__main__':
    unittest.main()
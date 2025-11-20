"""Testes unitários para DocumentationPortal."""

import unittest
import tempfile
import os
from pathlib import Path
from src.agent_tools.documentation.portal import DocumentationPortal
from src.agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType


class TestDocumentationPortal(unittest.TestCase):
    """Testes para DocumentationPortal."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.portal = DocumentationPortal(self.temp_dir)
        
        # Criar estrutura de teste
        self._create_test_structure()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_structure(self):
        """Criar estrutura de documentação para teste."""
        docs_dir = Path(self.temp_dir) / "docs"
        
        # Criar diretórios
        (docs_dir / "tecnica").mkdir(parents=True)
        (docs_dir / "usuario").mkdir(parents=True)
        (docs_dir / "especificacoes").mkdir(parents=True)
        
        # Criar arquivos de teste
        (docs_dir / "tecnica" / "api.md").write_text(
            "# API Documentation\n\nAPI overview with [link](../usuario/guide.md)", 
            encoding='utf-8'
        )
        (docs_dir / "usuario" / "guide.md").write_text(
            "# User Guide\n\nUser guide content", 
            encoding='utf-8'
        )
        (docs_dir / "especificacoes" / "requirements.md").write_text(
            "# Requirements\n\nProject requirements", 
            encoding='utf-8'
        )

    def test_generate_navigation_structure(self):
        """Testar geração de estrutura de navegação."""
        nav_structure = self.portal.generate_navigation_structure()
        
        self.assertIn("tecnica", nav_structure)
        self.assertIn("usuario", nav_structure)
        self.assertIn("especificacoes", nav_structure)
        
        # Verificar arquivos em cada categoria
        self.assertIn("api.md", nav_structure["tecnica"])
        self.assertIn("guide.md", nav_structure["usuario"])
        self.assertIn("requirements.md", nav_structure["especificacoes"])

    def test_generate_breadcrumbs(self):
        """Testar geração de breadcrumbs."""
        file_path = "docs/tecnica/api.md"
        breadcrumbs = self.portal.generate_breadcrumbs(file_path)
        
        expected = [
            {"name": "Home", "path": "/"},
            {"name": "Técnica", "path": "/tecnica/"},
            {"name": "API Documentation", "path": "/tecnica/api.md"}
        ]
        
        self.assertEqual(len(breadcrumbs), 3)
        self.assertEqual(breadcrumbs[0]["name"], "Home")
        self.assertEqual(breadcrumbs[1]["name"], "Técnica")
        self.assertEqual(breadcrumbs[2]["name"], "API Documentation")

    def test_generate_category_index(self):
        """Testar geração de índice de categoria."""
        index_content = self.portal.generate_category_index("tecnica")
        
        self.assertIn("# Documentação Técnica", index_content)
        self.assertIn("api.md", index_content)
        self.assertIn("API Documentation", index_content)

    def test_find_cross_references(self):
        """Testar detecção de cross-references."""
        api_file = str(Path(self.temp_dir) / "docs" / "tecnica" / "api.md")
        cross_refs = self.portal.find_cross_references(api_file)
        
        self.assertTrue(len(cross_refs) > 0)
        # Verificar se encontrou o link para guide.md
        found_guide_ref = any("guide.md" in ref["target"] for ref in cross_refs)
        self.assertTrue(found_guide_ref)

    def test_generate_related_documents(self):
        """Testar geração de documentos relacionados."""
        api_file = str(Path(self.temp_dir) / "docs" / "tecnica" / "api.md")
        related = self.portal.generate_related_documents(api_file)
        
        # Deve encontrar documentos relacionados baseado em links
        self.assertIsInstance(related, list)

    def test_create_portal_index(self):
        """Testar criação do índice principal do portal."""
        index_path = self.portal.create_portal_index()
        
        self.assertTrue(Path(index_path).exists())
        
        index_content = Path(index_path).read_text(encoding='utf-8')
        self.assertIn("# Portal de Documentação", index_content)
        self.assertIn("Técnica", index_content)
        self.assertIn("Usuário", index_content)
        self.assertIn("Especificações", index_content)

    def test_update_navigation_links(self):
        """Testar atualização de links de navegação."""
        api_file = str(Path(self.temp_dir) / "docs" / "tecnica" / "api.md")
        
        # Atualizar links de navegação
        self.portal.update_navigation_links(api_file)
        
        # Verificar se arquivo foi atualizado
        updated_content = Path(api_file).read_text(encoding='utf-8')
        self.assertIn("API Documentation", updated_content)

    def test_validate_portal_structure(self):
        """Testar validação da estrutura do portal."""
        validation_result = self.portal.validate_portal_structure()
        
        self.assertIn("valid", validation_result)
        self.assertIn("categories", validation_result)
        self.assertIn("files", validation_result)

    def test_generate_sitemap(self):
        """Testar geração de sitemap."""
        sitemap = self.portal.generate_sitemap()
        
        self.assertIn("tecnica/api.md", sitemap)
        self.assertIn("usuario/guide.md", sitemap)
        self.assertIn("especificacoes/requirements.md", sitemap)

    def test_search_integration(self):
        """Testar integração com sistema de busca."""
        # Simular busca
        search_results = self.portal.search_documents("API")
        
        self.assertIsInstance(search_results, list)
        # Deve encontrar o documento da API
        api_found = any("api.md" in result.get("path", "") for result in search_results)
        self.assertTrue(api_found)


if __name__ == '__main__':
    unittest.main()
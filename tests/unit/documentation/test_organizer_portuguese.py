"""
Testes específicos para funcionalidades em português do ContentOrganizer.

Este módulo testa as melhorias implementadas para documentos em português brasileiro,
incluindo detecção de tipos, categorização e análise de qualidade.
"""

import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import os

from src.agent_tools.documentation.organizer import ContentOrganizer
from src.agent_tools.documentation.models import DocumentType, CategoryType


class TestContentOrganizerPortuguese:
    """Testes para funcionalidades específicas do português."""

    @pytest.fixture
    def temp_project(self):
        """Criar projeto temporário para testes."""
        with tempfile.TemporaryDirectory() as temp_dir:
            yield Path(temp_dir)

    def test_portuguese_document_type_detection(self, temp_project):
        """Testar detecção de tipos de documento em português."""
        organizer = ContentOrganizer(str(temp_project))

        # Teste com nomes de arquivo em português
        test_cases = [
            ("requisitos.md", "# Requisitos do Sistema", DocumentType.REQUIREMENTS),
            ("projeto.md", "# Design do Sistema", DocumentType.DESIGN),
            ("tarefas.md", "# Lista de Tarefas", DocumentType.TASKS),
            ("guia_usuario.md", "# Guia do Usuário", DocumentType.USER_GUIDE),
            ("manual.md", "# Manual de Instalação", DocumentType.TUTORIAL),
            ("arquitetura.md", "# Arquitetura do Sistema", DocumentType.ARCHITECTURE),
            ("solucao_problemas.md", "# Solução de Problemas", DocumentType.TROUBLESHOOTING),
            ("roteiro.md", "# Roteiro do Projeto", DocumentType.ROADMAP),
            ("diretrizes.md", "# Diretrizes de Contribuição", DocumentType.GUIDELINES),
        ]

        for filename, content, expected_type in test_cases:
            file_path = temp_project / filename
            doc_type = organizer._determine_document_type(file_path, content)
            assert (
                doc_type == expected_type
            ), f"Falhou para {filename}: esperado {expected_type}, obtido {doc_type}"

    def test_portuguese_content_patterns(self, temp_project):
        """Testar padrões de conteúdo em português."""
        organizer = ContentOrganizer(str(temp_project))

        # Teste com conteúdo em português
        test_cases = [
            (
                "doc.md",
                "História de usuário: Como desenvolvedor, eu quero... Critérios de aceitação:",
                DocumentType.REQUIREMENTS,
            ),
            ("doc.md", "Plano de implementação com lista de tarefas detalhada", DocumentType.TASKS),
            (
                "doc.md",
                "Resumo executivo do projeto com métricas importantes",
                DocumentType.EXECUTIVE_REPORT,
            ),
            ("doc.md", "Como fazer a instalação passo a passo do sistema", DocumentType.USER_GUIDE),
            (
                "doc.md",
                "Arquitetura do sistema com componentes e módulos",
                DocumentType.ARCHITECTURE,
            ),
        ]

        for filename, content, expected_type in test_cases:
            file_path = temp_project / filename
            doc_type = organizer._determine_document_type(file_path, content)
            assert doc_type == expected_type, f"Falhou para conteúdo: {content[:50]}..."

    def test_portuguese_title_extraction(self, temp_project):
        """Testar extração de títulos em português."""
        organizer = ContentOrganizer(str(temp_project))

        test_cases = [
            ("# Sistema de Gestão de Documentação", "Sistema de Gestão de Documentação"),
            (
                "# Documento de Requisitos do Projeto",
                "Requisitos do Projeto",
            ),  # Remove prefixo comum
            ("# Especificação de API REST", "API REST"),  # Remove prefixo comum
            (
                "# Guia de Instalação e Configuração",
                "Instalação e Configuração",
            ),  # Remove prefixo comum
            (
                "**Título Principal do Documento**",
                "Título Principal do Documento",
            ),  # Texto em negrito
            ("título: Sistema de Monitoramento", "Sistema de Monitoramento"),  # Padrão título:
        ]

        for content, expected_title in test_cases:
            title = organizer._extract_title(content, "documento.md")
            assert (
                title == expected_title
            ), f"Falhou para '{content}': esperado '{expected_title}', obtido '{title}'"

    def test_portuguese_quality_scoring(self, temp_project):
        """Testar pontuação de qualidade com indicadores em português."""
        organizer = ContentOrganizer(str(temp_project))

        # Documento com muitos indicadores de qualidade em português
        high_quality_content = """
        # Sistema de Documentação

        ## Objetivo
        Este documento descreve a implementação do sistema de documentação.

        ## Descrição
        O sistema permite organizar e gerenciar toda a documentação do projeto.

        ## Funcionalidades
        - Organização automática de documentos
        - Validação de qualidade
        - Geração de índices

        ## Configuração
        Para configurar o sistema, siga os passos:
        1. Instale as dependências
        2. Configure os parâmetros
        3. Execute a migração

        ## Exemplos de Uso
        ```python
        organizer = ContentOrganizer("/projeto")
        inventory = organizer.analyze_existing_docs()
        ```

        ## Documentação Adicional
        Consulte o [manual completo](manual.md) para mais informações.
        """

        # Documento com poucos indicadores
        low_quality_content = "Texto simples sem estrutura."

        high_score = organizer._calculate_quality_score(
            high_quality_content, temp_project / "doc.md"
        )
        low_score = organizer._calculate_quality_score(low_quality_content, temp_project / "doc.md")

        assert (
            high_score > low_score
        ), f"Documento de alta qualidade deveria ter pontuação maior: {high_score} vs {low_score}"
        assert (
            high_score > 70
        ), f"Documento de alta qualidade deveria ter pontuação > 70: {high_score}"
        assert (
            low_score < 30
        ), f"Documento de baixa qualidade deveria ter pontuação < 30: {low_score}"

    def test_portuguese_dependency_extraction(self, temp_project):
        """Testar extração de dependências com referências em português."""
        organizer = ContentOrganizer(str(temp_project))

        content = """
        # Documentação do Sistema

        Veja o [documento de requisitos](requisitos.md) para mais detalhes.

        Consulte o arquivo especificação_técnica.md para informações técnicas.

        Conforme descrito em arquitetura_sistema.md, o sistema possui três camadas.

        Ver também: manual_usuario.pdf

        #[[file:design_patterns.md]]
        """

        dependencies = organizer._extract_dependencies(content)

        expected_deps = [
            "requisitos.md",
            "especificação_técnica.md",
            "arquitetura_sistema.md",
            "manual_usuario.pdf",
            "design_patterns.md",
        ]

        for dep in expected_deps:
            assert dep in dependencies, f"Dependência '{dep}' não foi encontrada em {dependencies}"

    def test_language_detection(self, temp_project):
        """Testar detecção de idioma do documento."""
        organizer = ContentOrganizer(str(temp_project))

        portuguese_content = """
        # Documentação do Sistema

        Este documento descreve a implementação do sistema de gestão.
        O projeto utiliza tecnologias modernas para desenvolvimento.
        Os usuários podem configurar o sistema através da interface.
        """

        english_content = """
        # System Documentation

        This document describes the implementation of the management system.
        The project uses modern technologies for development.
        Users can configure the system through the interface.
        """

        mixed_content = """
        # Sistema Documentation

        Este document describes a implementação.
        """

        pt_lang = organizer.analyze_content_language(portuguese_content)
        en_lang = organizer.analyze_content_language(english_content)
        mixed_lang = organizer.analyze_content_language(mixed_content)

        assert pt_lang == "pt-br", f"Deveria detectar português: {pt_lang}"
        assert en_lang == "en", f"Deveria detectar inglês: {en_lang}"
        assert mixed_lang in [
            "pt-br",
            "en",
            "unknown",
        ], f"Conteúdo misto deveria retornar idioma válido: {mixed_lang}"

    def test_outdated_content_detection(self, temp_project):
        """Testar detecção de conteúdo obsoleto."""
        organizer = ContentOrganizer(str(temp_project))

        # Criar alguns arquivos de teste
        old_file = temp_project / "documento_antigo.md"
        old_file.write_text("# Documento Antigo\nConteúdo muito simples.")

        recent_file = temp_project / "documento_recente.md"
        recent_file.write_text(
            """
        # Documento Recente

        ## Descrição
        Este é um documento bem estruturado com muito conteúdo.

        ## Funcionalidades
        - Item 1
        - Item 2
        - Item 3

        ## Configuração
        Passos detalhados para configuração do sistema.
        """
        )

        # Modificar timestamp do arquivo antigo
        old_timestamp = datetime.now().timestamp() - (400 * 24 * 3600)  # 400 dias atrás
        os.utime(old_file, (old_timestamp, old_timestamp))

        # Analisar documentos
        inventory = organizer.analyze_existing_docs()
        outdated_docs = organizer.detect_outdated_content(inventory)

        # Verificar se o documento antigo foi detectado como obsoleto
        outdated_paths = [doc.path for doc in outdated_docs]
        assert any(
            "documento_antigo.md" in path for path in outdated_paths
        ), f"Documento antigo deveria ser detectado como obsoleto: {outdated_paths}"

    def test_portuguese_directory_structure(self, temp_project):
        """Testar estrutura de diretórios em português."""
        organizer = ContentOrganizer(str(temp_project))

        # Criar documento de teste
        test_file = temp_project / "api_doc.md"
        test_file.write_text("# Documentação da API\nDescrição da API do sistema.")

        inventory = organizer.analyze_existing_docs()
        plan = organizer.create_migration_plan(inventory)

        # Verificar se os diretórios estão em português
        new_file_paths = [nf.path for nf in plan.new_files]

        expected_portuguese_paths = [
            "docs/tecnica/index.md",
            "docs/usuario/index.md",
            "docs/especificacoes/index.md",
            "docs/executivo/index.md",
            "docs/contribuicao/index.md",
        ]

        for path in expected_portuguese_paths:
            assert (
                path in new_file_paths
            ), f"Caminho em português '{path}' não encontrado em {new_file_paths}"

        # Verificar se os movimentos usam estrutura em português
        if plan.moves:
            move_targets = [move.target_path for move in plan.moves]
            # Pelo menos um movimento deveria usar estrutura em português
            assert any(
                "docs/tecnica/" in target or "docs/usuario/" in target for target in move_targets
            ), f"Movimentos deveriam usar estrutura em português: {move_targets}"

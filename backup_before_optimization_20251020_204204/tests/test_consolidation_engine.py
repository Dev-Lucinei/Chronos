"""
Testes para o sistema de consolidação automática.

Este módulo testa os algoritmos de merge inteligente, criação de backups
e validação de integridade pós-consolidação.
"""

import tempfile
import shutil
import json
from pathlib import Path
from datetime import datetime

import pytest

from src.agent_tools.documentation.consolidation_engine import (
    ConsolidationEngine, ConsolidationPlan, ConsolidationResult
)
from src.agent_tools.documentation.duplication_detector import (
    DuplicationDetector, DuplicationGroup, DuplicationMatch
)
from src.agent_tools.documentation.models import (
    DocumentInfo, DocumentationInventory, DocumentType, CategoryType
)


class TestConsolidationEngine:
    """Testes para ConsolidationEngine."""
    
    @pytest.fixture
    def temp_project(self):
        """Criar projeto temporário com arquivos de teste."""
        temp_dir = tempfile.mkdtemp()
        project_path = Path(temp_dir)
        
        # Criar arquivos de teste
        test_files = {
            'doc1.md': """# Documento Original
Este é o conteúdo principal do documento.
Tem várias seções importantes.

## Seção Principal
Conteúdo detalhado aqui.
""",
            'doc2.md': """# Documento Original
Este é o conteúdo principal do documento.
Tem várias seções importantes.

## Seção Principal
Conteúdo detalhado aqui.
""",  # Duplicata exata
            'doc3.md': """# Documento Similar
Este é o conteúdo principal do documento.
Tem várias seções importantes.

## Seção Principal
Conteúdo detalhado aqui.

## Seção Única
Esta seção só existe neste arquivo.
Conteúdo exclusivo que deve ser preservado.
""",  # Similar com conteúdo único
            'doc4.md': """# Documento Diferente
Conteúdo completamente diferente.
Não deve ser consolidado.
""",
        }
        
        for filename, content in test_files.items():
            file_path = project_path / filename
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        
        yield project_path
        
        # Cleanup
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def sample_duplication_report(self, temp_project):
        """Criar relatório de duplicação de exemplo."""
        # Criar inventário
        inventory = DocumentationInventory()
        docs = []
        
        for i, filename in enumerate(['doc1.md', 'doc2.md', 'doc3.md', 'doc4.md']):
            doc = DocumentInfo(
                path=filename,
                title=f"Documento {i+1}",
                doc_type=DocumentType.MISC,
                category=CategoryType.MISC,
                last_modified=datetime.now(),
                size=100 + i * 50,
                quality_score=70.0 + i * 5
            )
            inventory.add_document(doc)
            docs.append(doc)
        
        # Executar detecção real
        detector = DuplicationDetector(str(temp_project))
        report = detector.analyze_duplications(inventory)
        
        return report
    
    def test_engine_initialization(self, temp_project):
        """Testar inicialização do motor."""
        engine = ConsolidationEngine(str(temp_project))
        
        assert engine.project_root == temp_project
        assert engine.backup_dir == temp_project / ".consolidation_backups"
        assert not engine.dry_run
    
    def test_create_consolidation_plan(self, temp_project, sample_duplication_report):
        """Testar criação de plano de consolidação."""
        engine = ConsolidationEngine(str(temp_project))
        plan = engine.create_consolidation_plan(sample_duplication_report)
        
        assert isinstance(plan, ConsolidationPlan)
        assert len(plan.operations) > 0
        assert plan.backup_directory
        assert plan.estimated_space_saved >= 0
        assert plan.risk_level in ['low', 'medium', 'high']
    
    def test_plan_serialization(self, temp_project, sample_duplication_report):
        """Testar serialização do plano."""
        engine = ConsolidationEngine(str(temp_project))
        plan = engine.create_consolidation_plan(sample_duplication_report)
        
        # Testar conversão para dicionário
        plan_dict = plan.to_dict()
        assert isinstance(plan_dict, dict)
        assert 'operations' in plan_dict
        assert 'total_operations' in plan_dict
        
        # Testar serialização JSON
        json_str = json.dumps(plan_dict, ensure_ascii=False)
        loaded_dict = json.loads(json_str)
        assert loaded_dict['total_operations'] == len(plan.operations)
    
    def test_dry_run_execution(self, temp_project, sample_duplication_report):
        """Testar execução em modo dry run."""
        engine = ConsolidationEngine(str(temp_project))
        plan = engine.create_consolidation_plan(sample_duplication_report)
        
        # Contar arquivos antes
        files_before = list(temp_project.glob('*.md'))
        
        # Executar dry run
        results = engine.execute_consolidation(plan, dry_run=True)
        
        # Verificar que nenhum arquivo foi alterado
        files_after = list(temp_project.glob('*.md'))
        assert len(files_before) == len(files_after)
        
        # Verificar resultados
        assert len(results) == len(plan.operations)
        for result in results:
            assert isinstance(result, ConsolidationResult)
    
    def test_exact_duplicate_merge(self, temp_project):
        """Testar merge de duplicatas exatas."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Executar merge de duplicatas exatas
        result = engine._merge_exact_duplicates(
            source_files=['doc2.md'],
            target_file='doc1.md',
            backup_dir=str(temp_project / 'backup')
        )
        
        assert result.success
        assert result.target_file == 'doc1.md'
        assert 'doc2.md' in result.source_files
        assert result.removed_duplicates == 1
        
        # Verificar que doc2.md foi removido
        assert not (temp_project / 'doc2.md').exists()
        assert (temp_project / 'doc1.md').exists()
    
    def test_similar_document_merge(self, temp_project):
        """Testar merge de documentos similares."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Executar merge de documentos similares
        result = engine._merge_similar_documents(
            source_files=['doc3.md'],
            target_file='doc1.md',
            backup_dir=str(temp_project / 'backup')
        )
        
        assert result.success
        assert result.target_file == 'doc1.md'
        assert len(result.preserved_sections) > 0
        
        # Verificar que conteúdo único foi preservado
        with open(temp_project / 'doc1.md', 'r', encoding='utf-8') as f:
            merged_content = f.read()
        
        assert 'Seção Única' in merged_content
        assert 'Conteúdo Preservado' in merged_content
    
    def test_backup_creation(self, temp_project):
        """Testar criação de backups."""
        engine = ConsolidationEngine(str(temp_project))
        backup_dir = str(temp_project / 'test_backup')
        
        # Criar backup
        backup_file = engine._create_backup('doc1.md', backup_dir)
        
        assert Path(backup_file).exists()
        
        # Verificar conteúdo do backup
        with open(temp_project / 'doc1.md', 'r', encoding='utf-8') as f:
            original_content = f.read()
        
        with open(backup_file, 'r', encoding='utf-8') as f:
            backup_content = f.read()
        
        assert original_content == backup_content
    
    def test_unique_content_extraction(self, temp_project):
        """Testar extração de conteúdo único."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Ler conteúdos
        with open(temp_project / 'doc1.md', 'r', encoding='utf-8') as f:
            target_content = f.read()
        
        with open(temp_project / 'doc3.md', 'r', encoding='utf-8') as f:
            source_content = f.read()
        
        # Extrair conteúdo único
        unique_sections = engine._extract_unique_content(source_content, target_content)
        
        assert len(unique_sections) > 0
        assert any('Seção Única' in section for section in unique_sections)
    
    def test_content_section_splitting(self, temp_project):
        """Testar divisão de conteúdo em seções."""
        engine = ConsolidationEngine(str(temp_project))
        
        content = """# Título Principal
Conteúdo do título.

## Seção 1
Conteúdo da seção 1.

## Seção 2
Conteúdo da seção 2.

Parágrafo sem cabeçalho.
"""
        
        sections = engine._split_into_sections(content)
        
        assert len(sections) >= 3  # Pelo menos título e 2 seções
        assert any('Título Principal' in section for section in sections)
        assert any('Seção 1' in section for section in sections)
    
    def test_formatting_difference_detection(self, temp_project):
        """Testar detecção de diferenças apenas de formatação."""
        engine = ConsolidationEngine(str(temp_project))
        
        section1 = "## Título da Seção\nConteúdo importante aqui."
        section2 = "### Título da Seção\n**Conteúdo** *importante* aqui."
        
        target_sections = [section2]
        
        # Deve detectar como diferença de formatação
        is_formatting = engine._is_formatting_difference(section1, target_sections)
        assert is_formatting
    
    def test_space_savings_estimation(self, temp_project, sample_duplication_report):
        """Testar estimativa de economia de espaço."""
        engine = ConsolidationEngine(str(temp_project))
        plan = engine.create_consolidation_plan(sample_duplication_report)
        
        savings = engine._estimate_space_savings(plan)
        
        assert savings >= 0
        assert isinstance(savings, int)
    
    def test_risk_assessment(self, temp_project):
        """Testar avaliação de risco."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Criar plano com diferentes níveis de risco
        plan = ConsolidationPlan()
        plan.add_operation("merge_exact", ["file1.md"], "target.md", "test", "low")
        plan.add_operation("merge_similar", ["file2.md"], "target.md", "test", "medium")
        
        risk = engine._assess_overall_risk(plan)
        assert risk in ['low', 'medium', 'high']
    
    def test_consolidation_validation(self, temp_project, sample_duplication_report):
        """Testar validação pós-consolidação."""
        engine = ConsolidationEngine(str(temp_project))
        plan = engine.create_consolidation_plan(sample_duplication_report)
        
        # Executar consolidação
        results = engine.execute_consolidation(plan, dry_run=False)
        
        # Validar resultados
        validation = engine.validate_consolidation(results)
        
        assert isinstance(validation, dict)
        assert 'total_operations' in validation
        assert 'successful_operations' in validation
        assert 'integrity_checks' in validation
        assert 'overall_success' in validation
    
    def test_rollback_functionality(self, temp_project):
        """Testar funcionalidade de rollback."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Criar backup manual para teste
        backup_dir = temp_project / 'test_rollback'
        backup_dir.mkdir()
        
        # Copiar arquivo para backup
        original_file = temp_project / 'doc1.md'
        backup_file = backup_dir / 'doc1.md'
        shutil.copy2(original_file, backup_file)
        
        # Modificar arquivo original
        with open(original_file, 'w', encoding='utf-8') as f:
            f.write("Conteúdo modificado")
        
        # Executar rollback
        success = engine.rollback_consolidation(str(backup_dir))
        
        assert success
        
        # Verificar que arquivo foi restaurado
        with open(original_file, 'r', encoding='utf-8') as f:
            restored_content = f.read()
        
        assert 'Documento Original' in restored_content
    
    def test_error_handling(self, temp_project):
        """Testar tratamento de erros."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Testar merge com arquivo inexistente
        result = engine._merge_exact_duplicates(
            source_files=['nonexistent.md'],
            target_file='doc1.md',
            backup_dir=str(temp_project / 'backup')
        )
        
        assert result.success  # Deve continuar mesmo com arquivo inexistente
        
        # Testar merge com arquivo alvo inexistente
        result = engine._merge_exact_duplicates(
            source_files=['doc2.md'],
            target_file='nonexistent.md',
            backup_dir=str(temp_project / 'backup')
        )
        
        assert not result.success
        assert result.error_message is not None
    
    def test_full_consolidation_workflow(self, temp_project, sample_duplication_report):
        """Testar fluxo completo de consolidação."""
        engine = ConsolidationEngine(str(temp_project))
        
        # Contar arquivos iniciais
        initial_files = len(list(temp_project.glob('*.md')))
        
        # Criar e executar plano
        plan = engine.create_consolidation_plan(sample_duplication_report)
        results = engine.execute_consolidation(plan, dry_run=False)
        
        # Validar resultados
        validation = engine.validate_consolidation(results)
        
        # Verificar que alguns arquivos foram removidos
        final_files = len(list(temp_project.glob('*.md')))
        assert final_files < initial_files
        
        # Verificar que backups foram criados
        backup_path = Path(plan.backup_directory)
        assert backup_path.exists()
        assert len(list(backup_path.rglob('*.md'))) > 0
        
        # Verificar integridade
        assert validation['overall_success']


if __name__ == "__main__":
    pytest.main([__file__])
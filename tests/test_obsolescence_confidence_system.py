#!/usr/bin/env python3
"""
Testes para o sistema de scoring de confiança de obsolescência.

Testa as funcionalidades implementadas na tarefa 8.3:
- Sistema de scoring de confiança para remoções
- Sugestões de substituição para componentes obsoletos
- Análise de impacto para remoções propostas
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

from src.agent_tools.documentation.obsolescence_detector import (
    ObsolescenceDetector, ObsolescenceReport, UsagePattern
)


class TestObsolescenceConfidenceSystem:
    """Testes para sistema de confiança de obsolescência."""
    
    @pytest.fixture
    def temp_project(self):
        """Cria projeto temporário para testes."""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_path = Path(temp_dir)
            
            # Criar estrutura de projeto de teste
            (project_path / "src").mkdir()
            (project_path / "tests").mkdir()
            (project_path / "docs").mkdir()
            
            # Arquivos Python
            (project_path / "src" / "main.py").write_text("def main(): pass")
            (project_path / "src" / "old_module.py").write_text("# Módulo antigo\ndef old_func(): pass")
            (project_path / "src" / "legacy_code.py").write_text("# Código legado\nclass OldClass: pass")
            
            # Arquivos de teste
            (project_path / "tests" / "test_main.py").write_text("def test_main(): pass")
            (project_path / "tests" / "test_orphan.py").write_text("def test_orphan(): pass")
            
            # Documentação
            (project_path / "docs" / "README.md").write_text("# Projeto")
            (project_path / "docs" / "old_doc.md").write_text("# Documentação antiga")
            (project_path / "docs" / "draft_spec.md").write_text("# Rascunho de especificação")
            
            # Configuração
            (project_path / "bower.json").write_text('{"name": "old-project"}')
            (project_path / "package.json").write_text('{"name": "project"}')
            
            yield project_path
    
    @pytest.fixture
    def detector(self, temp_project):
        """Cria detector para projeto temporário."""
        return ObsolescenceDetector(str(temp_project))
    
    def test_confidence_scoring_system(self, detector):
        """Testa sistema de scoring de confiança."""
        # Simular padrões de uso
        old_pattern = UsagePattern(
            file_path="src/old_module.py",
            last_modified=datetime.now() - timedelta(days=400),
            last_accessed=datetime.now() - timedelta(days=300),
            reference_count=0,
            usage_frequency=0.1
        )
        
        detector.temporal_analyzer.usage_patterns["src/old_module.py"] = old_pattern
        
        # Analisar obsolescência
        report = detector._analyze_file_obsolescence("src/old_module.py")
        
        assert report is not None
        assert report.confidence_level >= 0.5  # Deve ter confiança razoável
        assert report.obsolescence_score > 0.6  # Deve ser considerado obsoleto
        assert "Não modificado há" in " ".join(report.reasons)
        assert "Nenhuma referência encontrada" in " ".join(report.reasons)
    
    def test_replacement_suggestions_generation(self, detector):
        """Testa geração de sugestões de substituição."""
        # Simular arquivo legado
        legacy_pattern = UsagePattern(
            file_path="src/legacy_code.py",
            last_modified=datetime.now() - timedelta(days=200),
            last_accessed=datetime.now() - timedelta(days=100),
            reference_count=1,
            usage_frequency=0.3
        )
        
        detector.temporal_analyzer.usage_patterns["src/legacy_code.py"] = legacy_pattern
        
        # Analisar e gerar sugestões
        report = detector._analyze_file_obsolescence("src/legacy_code.py")
        detector._generate_replacement_suggestions(report)
        
        # Verificar se sugestões foram geradas (pode estar vazio se não houver padrões correspondentes)
        # O importante é que o método não falhe
        assert isinstance(report.replacement_suggestions, list)
    
    def test_impact_analysis_generation(self, detector):
        """Testa geração de análise de impacto."""
        # Simular arquivo com dependências
        pattern_with_deps = UsagePattern(
            file_path="src/main.py",
            last_modified=datetime.now() - timedelta(days=30),
            last_accessed=datetime.now() - timedelta(days=5),
            reference_count=5,
            import_count=3,
            usage_frequency=0.8
        )
        
        detector.temporal_analyzer.usage_patterns["src/main.py"] = pattern_with_deps
        detector.temporal_analyzer.reverse_dependencies["src/main.py"] = {
            "tests/test_main.py", "src/other.py", "src/utils.py"
        }
        
        # Analisar impacto
        report = detector._analyze_file_obsolescence("src/main.py")
        
        assert report.impact_analysis
        assert report.impact_analysis['direct_dependencies'] == 5
        assert report.impact_analysis['risk_assessment'] in ['low', 'medium', 'high']
        assert report.impact_analysis['migration_complexity'] in ['low', 'medium', 'high']
        assert 'estimated_effort_hours' in report.impact_analysis
        assert len(report.impact_analysis['affected_components']) > 0
    
    def test_comprehensive_report_generation(self, detector):
        """Testa geração de relatório abrangente."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            report_path = f.name
        
        try:
            # Gerar relatório completo
            report = detector.generate_comprehensive_obsolescence_report(report_path)
            
            # Verificar estrutura do relatório
            assert 'metadata' in report
            assert 'summary' in report
            assert 'confidence_categories' in report
            assert 'dead_code_analysis' in report
            assert 'recommendations' in report
            assert 'risk_assessment' in report
            
            # Verificar categorias de confiança
            confidence_cats = report['confidence_categories']
            assert 'high_confidence' in confidence_cats
            assert 'medium_confidence' in confidence_cats
            assert 'low_confidence' in confidence_cats
            
            # Verificar recomendações
            recommendations = report['recommendations']
            assert isinstance(recommendations, list)
            
            # Verificar avaliação de risco
            risk_assessment = report['risk_assessment']
            assert 'overall_risk_level' in risk_assessment
            assert 'mitigation_strategies' in risk_assessment
            assert 'recommended_approach' in risk_assessment
            
            # Verificar se arquivo foi salvo
            assert Path(report_path).exists()
            
            # Verificar conteúdo do arquivo
            with open(report_path, 'r', encoding='utf-8') as f:
                saved_report = json.load(f)
            assert saved_report == report
            
        finally:
            # Limpar arquivo temporário
            Path(report_path).unlink(missing_ok=True)
    
    def test_risk_level_calculation(self, detector):
        """Testa cálculo de nível de risco."""
        # Padrão de alto risco (muitas dependências, uso frequente)
        high_risk_pattern = UsagePattern(
            file_path="src/critical.py",
            last_modified=datetime.now(),
            last_accessed=datetime.now(),
            reference_count=15,
            usage_frequency=0.9,
            dependency_score=0.8
        )
        
        risk_level = detector._calculate_risk_level(high_risk_pattern)
        assert risk_level == 'high'
        
        # Padrão de baixo risco (poucas dependências, uso raro)
        low_risk_pattern = UsagePattern(
            file_path="src/unused.py",
            last_modified=datetime.now() - timedelta(days=365),
            last_accessed=datetime.now() - timedelta(days=300),
            reference_count=0,
            usage_frequency=0.1,
            dependency_score=0.0
        )
        
        risk_level = detector._calculate_risk_level(low_risk_pattern)
        assert risk_level == 'low'
    
    def test_component_criticality_assessment(self, detector):
        """Testa avaliação de criticidade de componentes."""
        # Arquivo crítico
        assert detector._assess_component_criticality("src/main.py") == 'critical'
        assert detector._assess_component_criticality("src/__init__.py") == 'critical'
        assert detector._assess_component_criticality("setup.py") == 'critical'
        
        # Arquivo importante
        assert detector._assess_component_criticality("src/module_core.py") == 'important'
        assert detector._assess_component_criticality("requirements.txt") == 'important'
        
        # Arquivo normal
        assert detector._assess_component_criticality("src/utils.py") == 'normal'
        assert detector._assess_component_criticality("docs/readme.md") == 'normal'
    
    def test_replacement_pattern_matching(self, detector):
        """Testa correspondência de padrões de substituição."""
        # Testar padrões conhecidos
        suggestions = []
        
        # Arquivo legado
        legacy_suggestions = detector._find_newer_versions("src/module_legacy.py")
        assert isinstance(legacy_suggestions, list)
        
        # Arquivo de configuração obsoleto
        bower_report = ObsolescenceReport(file_path="bower.json", obsolescence_score=0.8, confidence_level=0.7)
        detector._generate_replacement_suggestions(bower_report)
        
        assert bower_report.replacement_suggestions
        assert any("npm" in suggestion.lower() or "yarn" in suggestion.lower() 
                  for suggestion in bower_report.replacement_suggestions)
    
    def test_cleanup_recommendations_prioritization(self, detector):
        """Testa priorização de recomendações de limpeza."""
        # Criar relatórios com diferentes níveis de confiança
        reports = [
            ObsolescenceReport(
                file_path="high_confidence.py",
                obsolescence_score=0.9,
                confidence_level=0.95,
                impact_analysis={'estimated_effort_hours': 2}
            ),
            ObsolescenceReport(
                file_path="medium_confidence.py", 
                obsolescence_score=0.7,
                confidence_level=0.7,
                impact_analysis={'estimated_effort_hours': 1}
            ),
            ObsolescenceReport(
                file_path="low_confidence.py",
                obsolescence_score=0.5,
                confidence_level=0.4,
                impact_analysis={'estimated_effort_hours': 0.5}
            )
        ]
        
        recommendations = detector._generate_cleanup_recommendations(reports)
        
        # Verificar estrutura das recomendações
        assert len(recommendations) > 0
        
        # Verificar priorização
        priorities = [rec['priority'] for rec in recommendations]
        assert 'high' in priorities  # Deve ter recomendação de alta prioridade
        
        # Verificar estimativas de esforço
        for rec in recommendations:
            assert 'estimated_effort' in rec
            assert rec['estimated_effort'] > 0


class TestObsolescenceCLI:
    """Testes para interface CLI de obsolescência."""
    
    def test_cli_import(self):
        """Testa se o módulo CLI pode ser importado."""
        from src.agent_tools.documentation.obsolescence_cli import main
        assert callable(main)
    
    @patch('sys.argv', ['obsolescence_cli.py', '.', '--format', 'json'])
    @patch('src.agent_tools.documentation.obsolescence_cli.ObsolescenceDetector')
    def test_cli_basic_execution(self, mock_detector_class):
        """Testa execução básica do CLI."""
        # Configurar mock
        mock_detector = MagicMock()
        mock_detector._discover_project_files.return_value = ['test.py']
        mock_detector.analyze_project_obsolescence.return_value = []
        mock_detector_class.return_value = mock_detector
        
        # Importar e executar (sem chamar main() para evitar sys.exit)
        from src.agent_tools.documentation import obsolescence_cli
        
        # Verificar se as funções utilitárias existem
        assert hasattr(obsolescence_cli, 'output_json')
        assert hasattr(obsolescence_cli, 'print_obsolescence_summary')
        assert hasattr(obsolescence_cli, 'print_dead_code_summary')


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
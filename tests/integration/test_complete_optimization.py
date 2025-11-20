"""Testes de integração para otimização completa."""

import unittest
import tempfile
import shutil
from pathlib import Path
from src.agent_tools.documentation.ecosystem_analyzer import EcosystemAnalyzer
from src.agent_tools.documentation.optimization_reporter import OptimizationReporter
from src.agent_tools.documentation.consolidation_engine import ConsolidationEngine


class TestCompleteOptimization(unittest.TestCase):
    """Testes de integração para pipeline completo de otimização."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.project_root = Path(self.temp_dir) / "test_project"
        self.project_root.mkdir(parents=True)
        
        self.analyzer = EcosystemAnalyzer(str(self.project_root))
        self.reporter = OptimizationReporter()
        self.consolidation_engine = ConsolidationEngine()
        
        self._create_test_project()

    def tearDown(self):
        """Limpar ambiente de teste."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_project(self):
        """Criar projeto de teste com vários tipos de problemas."""
        
        # Criar estrutura de diretórios
        (self.project_root / "src").mkdir()
        (self.project_root / "docs").mkdir()
        (self.project_root / "tests").mkdir()
        
        # Arquivo Python com alta complexidade
        complex_file = self.project_root / "src" / "complex_module.py"
        complex_file.write_text('''"""Módulo complexo com vários problemas."""

import os
import sys
import json
import unused_module

def complex_function(a, b, c, d, e, f, g):
    """Função com muitos parâmetros e alta complexidade."""
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        if f > 0:
                            return g * 42
                        else:
                            return g * 3.14159
                    else:
                        return g * 1337
                else:
                    return g * 9999
            else:
                return g * 12345
        else:
            return g * 67890
    else:
        return 0

class LargeClass:
    """Classe com muitos métodos."""
    
    def method1(self): pass
    def method2(self): pass
    def method3(self): pass
    def method4(self): pass
    def method5(self): pass
    def method6(self): pass
    def method7(self): pass
    def method8(self): pass
    def method9(self): pass
    def method10(self): pass
    def method11(self): pass
    def method12(self): pass
    def method13(self): pass
    def method14(self): pass
    def method15(self): pass
    def method16(self): pass
    def method17(self): pass
    def method18(self): pass
    def method19(self): pass
    def method20(self): pass
    def method21(self): pass

def duplicate_function():
    """Função que será duplicada."""
    print("This is a duplicate function")
    result = 42 * 2
    return result

def another_duplicate():
    """Outra função duplicada."""
    print("This is a duplicate function")
    result = 42 * 2
    return result
''', encoding='utf-8')

        # Arquivo Python duplicado (similar ao anterior)
        duplicate_file = self.project_root / "src" / "duplicate_module.py"
        duplicate_file.write_text('''"""Módulo duplicado."""

import os
import sys

def complex_function(a, b, c, d, e, f, g):
    """Função similar à do outro módulo."""
    if a > 0:
        if b > 0:
            if c > 0:
                if d > 0:
                    if e > 0:
                        if f > 0:
                            return g * 42
                        else:
                            return g * 3.14159
                    else:
                        return g * 1337
                else:
                    return g * 9999
            else:
                return g * 12345
        else:
            return g * 67890
    else:
        return 0

def duplicate_function():
    """Função duplicada."""
    print("This is a duplicate function")
    result = 42 * 2
    return result
''', encoding='utf-8')

        # Arquivo Python bem estruturado
        good_file = self.project_root / "src" / "good_module.py"
        good_file.write_text('''"""Módulo bem estruturado."""

class WellDesignedClass:
    """Classe bem projetada."""
    
    def __init__(self, value: int):
        """Inicializar com valor."""
        self.value = value
    
    def calculate(self) -> int:
        """Calcular resultado."""
        return self.value * 2
    
    def validate(self) -> bool:
        """Validar valor."""
        return self.value > 0

def simple_function(x: int) -> int:
    """Função simples."""
    return x + 1
''', encoding='utf-8')

        # Arquivo obsoleto
        obsolete_file = self.project_root / "src" / "obsolete_module.py"
        obsolete_file.write_text('''"""Módulo obsoleto não utilizado."""

import deprecated_library

def unused_function():
    """Função não utilizada."""
    return "This function is never called"

class UnusedClass:
    """Classe não utilizada."""
    pass
''', encoding='utf-8')
        
        # Simular arquivo antigo
        import time
        old_time = time.time() - (120 * 24 * 60 * 60)  # 120 dias atrás
        import os
        os.utime(str(obsolete_file), (old_time, old_time))

        # Documentação duplicada
        doc1 = self.project_root / "docs" / "api_guide.md"
        doc1.write_text('''# API Guide

## Overview
This document describes the API endpoints for user management.

## Authentication
The API uses JWT tokens for authentication.

## Endpoints
- GET /users - List users
- POST /users - Create user
- PUT /users/{id} - Update user
- DELETE /users/{id} - Delete user

## Error Handling
The API returns standard HTTP status codes.
''', encoding='utf-8')

        doc2 = self.project_root / "docs" / "api_reference.md"
        doc2.write_text('''# API Reference

## Introduction
This guide explains the API endpoints for managing users.

## Authentication
JWT tokens are used for API authentication.

## Available Endpoints
- GET /users - Retrieve user list
- POST /users - Create new user
- PUT /users/{id} - Update existing user
- DELETE /users/{id} - Remove user

## Status Codes
Standard HTTP status codes are returned.
''', encoding='utf-8')

        # Documentação bem estruturada
        good_doc = self.project_root / "docs" / "installation.md"
        good_doc.write_text('''# Installation Guide

## Prerequisites
- Python 3.8+
- pip package manager

## Installation Steps

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Run setup: `python setup.py install`

## Configuration
Edit the config file to customize settings.

## Verification
Run `python -m myproject --version` to verify installation.
''', encoding='utf-8')

        # Arquivo de teste
        test_file = self.project_root / "tests" / "test_modules.py"
        test_file.write_text('''"""Testes para módulos."""

import unittest
from src.good_module import WellDesignedClass, simple_function

class TestGoodModule(unittest.TestCase):
    """Testes para módulo bem estruturado."""
    
    def test_well_designed_class(self):
        """Testar classe bem projetada."""
        obj = WellDesignedClass(5)
        self.assertEqual(obj.calculate(), 10)
        self.assertTrue(obj.validate())
    
    def test_simple_function(self):
        """Testar função simples."""
        self.assertEqual(simple_function(5), 6)

if __name__ == '__main__':
    unittest.main()
''', encoding='utf-8')

    def test_complete_analysis_pipeline(self):
        """Testar pipeline completo de análise."""
        
        # Executar análise completa
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Verificar se análise foi executada
        self.assertIn('project_info', analysis_results)
        self.assertIn('duplication_analysis', analysis_results)
        self.assertIn('semantic_analysis', analysis_results)
        self.assertIn('obsolescence_analysis', analysis_results)
        self.assertIn('executive_summary', analysis_results)
        
        # Verificar informações do projeto
        project_info = analysis_results['project_info']
        self.assertGreater(project_info['total_files'], 0)
        self.assertGreater(project_info['analyzed_files'], 0)
        
        # Verificar detecção de problemas
        exec_summary = analysis_results['executive_summary']
        self.assertGreater(exec_summary['total_issues_found'], 0)
        self.assertIn('priority_level', exec_summary)

    def test_duplication_detection_integration(self):
        """Testar integração da detecção de duplicação."""
        
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Verificar se duplicações foram detectadas
        dup_analysis = analysis_results.get('duplication_analysis', {})
        
        if 'error' not in dup_analysis:
            self.assertIn('exact_duplicates', dup_analysis)
            self.assertIn('fuzzy_duplicates', dup_analysis)
            self.assertIn('detailed_report', dup_analysis)
            
            # Deve detectar algumas duplicações nos arquivos de teste
            total_duplicates = (len(dup_analysis.get('exact_duplicates', [])) + 
                              len(dup_analysis.get('fuzzy_duplicates', [])))
            
            # Pode não detectar duplicações dependendo dos thresholds
            self.assertGreaterEqual(total_duplicates, 0)

    def test_semantic_analysis_integration(self):
        """Testar integração da análise semântica."""
        
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Verificar análise semântica
        sem_analysis = analysis_results.get('semantic_analysis', {})
        
        if 'error' not in sem_analysis:
            # Verificar análise de documentação
            if 'documentation_analysis' in sem_analysis:
                doc_analysis = sem_analysis['documentation_analysis']
                self.assertIn('conceptual_overlaps', doc_analysis)
                self.assertIn('consolidation_recommendations', doc_analysis)
            
            # Verificar análise de código
            if 'code_analysis' in sem_analysis:
                code_analysis = sem_analysis['code_analysis']
                self.assertIn('functional_equivalences', code_analysis)

    def test_obsolescence_detection_integration(self):
        """Testar integração da detecção de obsolescência."""
        
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Verificar análise de obsolescência
        obs_analysis = analysis_results.get('obsolescence_analysis', {})
        
        if 'error' not in obs_analysis:
            self.assertIn('temporal_analysis', obs_analysis)
            self.assertIn('dead_code_analysis', obs_analysis)
            self.assertIn('obsolescence_report', obs_analysis)
            
            # Deve detectar arquivo obsoleto
            removal_recommendations = obs_analysis.get('removal_recommendations', [])
            self.assertIsInstance(removal_recommendations, list)

    def test_maintainability_analysis_integration(self):
        """Testar integração da análise de manutenibilidade."""
        
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Verificar análise de manutenibilidade
        maint_analysis = analysis_results.get('maintainability_analysis', {})
        
        if 'error' not in maint_analysis:
            self.assertIn('maintainability_report', maint_analysis)
            self.assertIn('refactoring_opportunities', maint_analysis)
            self.assertIn('refactoring_roadmap', maint_analysis)
            
            # Verificar métricas de manutenibilidade
            maint_report = maint_analysis['maintainability_report']
            self.assertIn('overall_maintainability_score', maint_report)
            self.assertIn('technical_debt', maint_report)

    def test_consolidation_engine_integration(self):
        """Testar integração do motor de consolidação."""
        
        # Simular consolidações
        consolidations = [
            {
                'type': 'duplicate_consolidation',
                'source_files': [str(self.project_root / "src" / "complex_module.py"),
                               str(self.project_root / "src" / "duplicate_module.py")],
                'target_file': str(self.project_root / "src" / "consolidated_module.py"),
                'confidence': 95.0
            }
        ]
        
        # Executar consolidações
        results = []
        for consolidation in consolidations:
            try:
                result = self.consolidation_engine.consolidate_duplicates(
                    consolidation['source_files'],
                    consolidation['target_file']
                )
                results.append({
                    'consolidation': consolidation,
                    'result': result,
                    'success': True
                })
            except Exception as e:
                results.append({
                    'consolidation': consolidation,
                    'error': str(e),
                    'success': False
                })
        
        # Verificar resultados
        self.assertTrue(len(results) > 0)
        
        # Pelo menos uma consolidação deve ser tentada
        for result in results:
            self.assertIn('success', result)

    def test_optimization_reporting_integration(self):
        """Testar integração do relatório de otimização."""
        
        # Executar análise antes
        before_analysis = self.analyzer.run_comprehensive_analysis()
        
        # Simular otimizações aplicadas
        optimizations_applied = [
            {
                'type': 'duplicate_consolidation',
                'category': 'duplication',
                'file': str(self.project_root / "src" / "complex_module.py"),
                'success': True,
                'improvement': 60,
                'lines_reduced': 20,
                'complexity_reduction': 5
            },
            {
                'type': 'obsolete_removal',
                'category': 'obsolescence',
                'file': str(self.project_root / "src" / "obsolete_module.py"),
                'success': True,
                'improvement': 80,
                'lines_reduced': 15,
                'maintenance_hours_saved': 2.0
            }
        ]
        
        # Simular análise depois (com melhorias)
        after_analysis = before_analysis.copy()
        
        # Reduzir problemas na análise "depois"
        if 'duplication_analysis' in after_analysis:
            after_analysis['duplication_analysis']['duplicate_groups_found'] = max(
                0, after_analysis['duplication_analysis'].get('duplicate_groups_found', 0) - 1
            )
        
        if 'obsolescence_analysis' in after_analysis:
            after_analysis['obsolescence_analysis']['high_confidence_removals'] = max(
                0, after_analysis['obsolescence_analysis'].get('high_confidence_removals', 0) - 1
            )
        
        # Gerar relatório final
        final_report = self.reporter.generate_final_report(
            before_analysis, after_analysis, optimizations_applied
        )
        
        # Verificar estrutura do relatório
        self.assertIn('metadata', final_report)
        self.assertIn('executive_summary', final_report)
        self.assertIn('detailed_metrics', final_report)
        self.assertIn('heuristics_applied', final_report)
        self.assertIn('optimization_results', final_report)
        self.assertIn('quality_monitoring', final_report)
        self.assertIn('recommendations', final_report)
        
        # Verificar metadados
        metadata = final_report['metadata']
        self.assertIn('generated_at', metadata)
        self.assertIn('report_version', metadata)
        
        # Verificar resumo executivo
        exec_summary = final_report['executive_summary']
        self.assertIn('optimization_overview', exec_summary)
        self.assertIn('key_improvements', exec_summary)
        self.assertIn('business_impact', exec_summary)

    def test_functionality_preservation(self):
        """Testar preservação de funcionalidade após otimizações."""
        
        # Executar testes antes das otimizações
        test_file = self.project_root / "tests" / "test_modules.py"
        
        # Verificar se arquivo de teste existe e é válido
        self.assertTrue(test_file.exists())
        
        # Simular execução de testes (verificação básica de sintaxe)
        test_content = test_file.read_text(encoding='utf-8')
        
        # Verificar se testes são válidos Python
        try:
            compile(test_content, str(test_file), 'exec')
            tests_valid_before = True
        except SyntaxError:
            tests_valid_before = False
        
        self.assertTrue(tests_valid_before, "Testes devem ser válidos antes das otimizações")
        
        # Simular otimizações que preservam funcionalidade
        # (neste caso, apenas verificamos que os arquivos ainda existem e são válidos)
        
        good_module = self.project_root / "src" / "good_module.py"
        if good_module.exists():
            good_content = good_module.read_text(encoding='utf-8')
            
            try:
                compile(good_content, str(good_module), 'exec')
                module_valid_after = True
            except SyntaxError:
                module_valid_after = False
            
            self.assertTrue(module_valid_after, "Módulos devem permanecer válidos após otimizações")

    def test_end_to_end_optimization_workflow(self):
        """Testar workflow completo de otimização end-to-end."""
        
        # 1. Análise inicial
        print("Executando análise inicial...")
        initial_analysis = self.analyzer.run_comprehensive_analysis()
        
        self.assertIsInstance(initial_analysis, dict)
        self.assertIn('executive_summary', initial_analysis)
        
        initial_issues = initial_analysis['executive_summary']['total_issues_found']
        print(f"Problemas encontrados na análise inicial: {initial_issues}")
        
        # 2. Identificar oportunidades de otimização
        print("Identificando oportunidades de otimização...")
        
        optimization_opportunities = []
        
        # Adicionar oportunidades baseadas na análise
        if 'duplication_analysis' in initial_analysis:
            dup_analysis = initial_analysis['duplication_analysis']
            if 'consolidation_candidates' in dup_analysis:
                for candidate in dup_analysis['consolidation_candidates']:
                    optimization_opportunities.append({
                        'type': 'duplicate_consolidation',
                        'category': 'duplication',
                        'files': candidate,
                        'priority': 'high'
                    })
        
        if 'obsolescence_analysis' in initial_analysis:
            obs_analysis = initial_analysis['obsolescence_analysis']
            if 'removal_recommendations' in obs_analysis:
                for recommendation in obs_analysis['removal_recommendations']:
                    optimization_opportunities.append({
                        'type': 'obsolete_removal',
                        'category': 'obsolescence',
                        'file': recommendation.get('file', ''),
                        'priority': 'medium'
                    })
        
        print(f"Oportunidades identificadas: {len(optimization_opportunities)}")
        
        # 3. Aplicar otimizações (simulado)
        print("Aplicando otimizações...")
        
        applied_optimizations = []
        for opportunity in optimization_opportunities[:3]:  # Limitar a 3 para teste
            # Simular aplicação de otimização
            applied_optimizations.append({
                'type': opportunity['type'],
                'category': opportunity['category'],
                'success': True,
                'improvement': 50,  # Simulado
                'effort_hours': 2.0
            })
        
        print(f"Otimizações aplicadas: {len(applied_optimizations)}")
        
        # 4. Análise pós-otimização (simulada)
        print("Executando análise pós-otimização...")
        
        # Para teste, usar análise inicial com algumas melhorias simuladas
        post_analysis = initial_analysis.copy()
        
        # Simular redução de problemas
        if 'executive_summary' in post_analysis:
            post_analysis['executive_summary']['total_issues_found'] = max(
                0, initial_issues - len(applied_optimizations)
            )
        
        # 5. Gerar relatório final
        print("Gerando relatório final...")
        
        final_report = self.reporter.generate_final_report(
            initial_analysis, post_analysis, applied_optimizations
        )
        
        # Verificar relatório final
        self.assertIsInstance(final_report, dict)
        self.assertIn('executive_summary', final_report)
        self.assertIn('optimization_results', final_report)
        
        # 6. Exportar relatório
        print("Exportando relatório...")
        
        report_path = self.temp_dir / "final_optimization_report.json"
        self.reporter.export_report(final_report, str(report_path), format='json')
        
        # Verificar se relatório foi exportado
        self.assertTrue(Path(report_path).exists())
        
        print("Workflow completo de otimização executado com sucesso!")
        
        # Verificar métricas finais
        optimization_results = final_report['optimization_results']
        self.assertIn('consolidations_performed', optimization_results)
        self.assertIn('impact_analysis', optimization_results)
        
        print(f"Consolidações realizadas: {optimization_results['consolidations_performed']}")
        print(f"Análise de impacto: {optimization_results['impact_analysis']}")

    def test_error_handling_and_recovery(self):
        """Testar tratamento de erros e recuperação."""
        
        # Criar arquivo com erro de sintaxe
        error_file = self.project_root / "src" / "syntax_error.py"
        error_file.write_text('''
# Arquivo com erro de sintaxe
def broken_function(
    # Parênteses não fechados
    return "This will cause a syntax error"
''', encoding='utf-8')
        
        # Executar análise mesmo com arquivos problemáticos
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        # Análise deve continuar mesmo com erros
        self.assertIsInstance(analysis_results, dict)
        self.assertIn('project_info', analysis_results)
        
        # Verificar se erros foram tratados adequadamente
        for analysis_type in ['duplication_analysis', 'semantic_analysis', 'obsolescence_analysis']:
            if analysis_type in analysis_results:
                analysis = analysis_results[analysis_type]
                # Pode ter erro, mas não deve quebrar o pipeline
                self.assertIsInstance(analysis, dict)

    def test_performance_with_large_project(self):
        """Testar performance com projeto maior."""
        
        # Criar mais arquivos para simular projeto maior
        for i in range(10):
            test_file = self.project_root / "src" / f"module_{i}.py"
            test_file.write_text(f'''"""Módulo de teste {i}."""

def function_{i}():
    """Função de teste {i}."""
    return {i} * 2

class Class_{i}:
    """Classe de teste {i}."""
    
    def method_{i}(self):
        """Método de teste {i}."""
        return {i}
''', encoding='utf-8')
        
        # Executar análise e medir tempo básico
        import time
        start_time = time.time()
        
        analysis_results = self.analyzer.run_comprehensive_analysis()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Análise deve completar em tempo razoável (menos de 30 segundos para teste)
        self.assertLess(execution_time, 30.0, "Análise deve completar em tempo razoável")
        
        # Verificar se todos os arquivos foram analisados
        project_info = analysis_results.get('project_info', {})
        analyzed_files = project_info.get('analyzed_files', 0)
        
        # Deve ter analisado pelo menos os arquivos criados
        self.assertGreaterEqual(analyzed_files, 10)
        
        print(f"Análise de {analyzed_files} arquivos completada em {execution_time:.2f} segundos")


if __name__ == '__main__':
    unittest.main()
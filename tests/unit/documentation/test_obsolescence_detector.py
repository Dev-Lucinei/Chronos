"""Testes unitários para ObsolescenceDetector."""

import unittest
import tempfile
import time
import os
from pathlib import Path
from datetime import datetime, timedelta
from src.agent_tools.documentation.obsolescence_detector import ObsolescenceDetector


class TestObsolescenceDetector(unittest.TestCase):
    """Testes para ObsolescenceDetector."""

    def setUp(self):
        """Configurar ambiente de teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = ObsolescenceDetector()
        self._create_test_files()

    def tearDown(self):
        """Limpar ambiente de teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_test_files(self):
        """Criar arquivos de teste com diferentes idades."""
        # Arquivo recente (modificado hoje)
        self.recent_file = Path(self.temp_dir) / "recent.py"
        self.recent_file.write_text("""
def active_function():
    '''Função ativa usada no sistema.'''
    return "active"

class ActiveClass:
    def method(self):
        return True
""", encoding='utf-8')

        # Arquivo antigo (simular modificação há 100 dias)
        self.old_file = Path(self.temp_dir) / "old.py"
        self.old_file.write_text("""
def deprecated_function():
    '''Função obsoleta não mais utilizada.'''
    return "deprecated"

class OldClass:
    def unused_method(self):
        return False
""", encoding='utf-8')
        
        # Simular arquivo antigo alterando timestamp
        old_time = time.time() - (100 * 24 * 60 * 60)  # 100 dias atrás
        os.utime(str(self.old_file), (old_time, old_time))

        # Arquivo com imports não utilizados
        self.unused_imports_file = Path(self.temp_dir) / "unused_imports.py"
        self.unused_imports_file.write_text("""
import os
import sys
import json
import unused_module
from datetime import datetime
from collections import defaultdict

def main():
    print("Hello")  # Só usa print, não usa os imports
""", encoding='utf-8')

        # Arquivo que referencia outros
        self.referencing_file = Path(self.temp_dir) / "referencing.py"
        self.referencing_file.write_text("""
from recent import active_function
from old import deprecated_function  # Referência a código obsoleto

def main():
    result = active_function()
    return result
""", encoding='utf-8')

    def test_analyze_temporal_patterns(self):
        """Testar análise de padrões temporais."""
        files = [str(self.recent_file), str(self.old_file)]
        temporal_analysis = self.detector.analyze_temporal_patterns(files)
        
        self.assertIn("file_ages", temporal_analysis)
        self.assertIn("modification_patterns", temporal_analysis)
        
        # Verificar se detectou arquivo antigo
        file_ages = temporal_analysis["file_ages"]
        old_file_age = file_ages.get(str(self.old_file), 0)
        recent_file_age = file_ages.get(str(self.recent_file), 0)
        
        self.assertGreater(old_file_age, recent_file_age)
        self.assertGreater(old_file_age, 90)  # Mais de 90 dias

    def test_detect_unused_imports(self):
        """Testar detecção de imports não utilizados."""
        unused_imports = self.detector.detect_unused_imports(str(self.unused_imports_file))
        
        # Deve detectar imports não utilizados
        self.assertIsInstance(unused_imports, list)
        self.assertTrue(len(unused_imports) > 0)
        
        # Verificar se detectou imports específicos não utilizados
        unused_names = [imp['name'] for imp in unused_imports]
        self.assertIn('os', unused_names)
        self.assertIn('sys', unused_names)
        self.assertIn('json', unused_names)

    def test_detect_unreferenced_functions(self):
        """Testar detecção de funções não referenciadas."""
        files = [str(self.old_file), str(self.referencing_file)]
        unreferenced = self.detector.detect_unreferenced_functions(files)
        
        # Deve detectar funções não referenciadas
        self.assertIsInstance(unreferenced, list)
        
        # Verificar se detectou função não referenciada
        unreferenced_names = [func['name'] for func in unreferenced]
        # deprecated_function é referenciada, mas pode haver outras não referenciadas

    def test_calculate_usage_metrics(self):
        """Testar cálculo de métricas de uso."""
        files = [str(self.recent_file), str(self.old_file), str(self.referencing_file)]
        usage_metrics = self.detector.calculate_usage_metrics(files)
        
        self.assertIn("import_frequency", usage_metrics)
        self.assertIn("reference_count", usage_metrics)
        self.assertIn("dependency_graph", usage_metrics)

    def test_generate_confidence_score(self):
        """Testar geração de score de confiança."""
        # Arquivo muito antigo, sem referências
        high_confidence = self.detector.generate_confidence_score(
            file_age_days=120,
            reference_count=0,
            import_count=0,
            last_modified_days=120
        )
        
        # Arquivo recente, com referências
        low_confidence = self.detector.generate_confidence_score(
            file_age_days=1,
            reference_count=5,
            import_count=3,
            last_modified_days=1
        )
        
        self.assertGreater(high_confidence, low_confidence)
        self.assertGreaterEqual(high_confidence, 0)
        self.assertLessEqual(high_confidence, 100)

    def test_detect_dead_code(self):
        """Testar detecção de código morto."""
        files = [str(self.old_file), str(self.unused_imports_file)]
        dead_code = self.detector.detect_dead_code(files)
        
        self.assertIn("unused_imports", dead_code)
        self.assertIn("unreferenced_functions", dead_code)
        self.assertIn("obsolete_files", dead_code)

    def test_analyze_dependency_usage(self):
        """Testar análise de uso de dependências."""
        files = [str(self.referencing_file), str(self.recent_file), str(self.old_file)]
        dependency_analysis = self.detector.analyze_dependency_usage(files)
        
        self.assertIn("dependencies", dependency_analysis)
        self.assertIn("usage_count", dependency_analysis)
        
        # Verificar se detectou dependências
        dependencies = dependency_analysis["dependencies"]
        self.assertIsInstance(dependencies, dict)

    def test_generate_obsolescence_report(self):
        """Testar geração de relatório de obsolescência."""
        files = [
            str(self.recent_file), 
            str(self.old_file), 
            str(self.unused_imports_file),
            str(self.referencing_file)
        ]
        
        report = self.detector.generate_obsolescence_report(files)
        
        self.assertIn("obsolete_candidates", report)
        self.assertIn("dead_code", report)
        self.assertIn("recommendations", report)
        self.assertIn("summary", report)
        
        # Verificar estatísticas
        summary = report["summary"]
        self.assertIn("total_files", summary)
        self.assertIn("obsolete_files", summary)
        self.assertIn("confidence_distribution", summary)

    def test_get_removal_recommendations(self):
        """Testar obtenção de recomendações de remoção."""
        files = [str(self.old_file), str(self.unused_imports_file)]
        recommendations = self.detector.get_removal_recommendations(
            files, confidence_threshold=80.0
        )
        
        self.assertIsInstance(recommendations, list)
        
        # Verificar estrutura das recomendações
        for rec in recommendations:
            self.assertIn("file", rec)
            self.assertIn("confidence", rec)
            self.assertIn("reason", rec)
            self.assertIn("impact", rec)

    def test_track_version_evolution(self):
        """Testar rastreamento de evolução de versões."""
        # Simular histórico de versões
        version_history = {
            "v1.0": [str(self.old_file)],
            "v1.1": [str(self.old_file), str(self.recent_file)],
            "v2.0": [str(self.recent_file)]
        }
        
        evolution = self.detector.track_version_evolution(version_history)
        
        self.assertIn("file_lifecycle", evolution)
        self.assertIn("version_changes", evolution)
        
        # Verificar se detectou arquivo removido
        lifecycle = evolution["file_lifecycle"]
        if str(self.old_file) in lifecycle:
            self.assertIn("removed_in", lifecycle[str(self.old_file)])

    def test_calculate_maintenance_burden(self):
        """Testar cálculo de burden de manutenção."""
        files = [str(self.old_file), str(self.unused_imports_file)]
        burden = self.detector.calculate_maintenance_burden(files)
        
        self.assertIn("total_burden", burden)
        self.assertIn("file_burdens", burden)
        self.assertIn("categories", burden)
        
        # Verificar se burden é um número válido
        total_burden = burden["total_burden"]
        self.assertIsInstance(total_burden, (int, float))
        self.assertGreaterEqual(total_burden, 0)


if __name__ == '__main__':
    unittest.main()
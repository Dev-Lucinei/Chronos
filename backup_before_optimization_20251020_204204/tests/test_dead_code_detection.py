"""
Testes para detecção de código morto e componentes não utilizados.
"""

import os
import tempfile
from pathlib import Path
import pytest

from src.agent_tools.documentation.obsolescence_detector import (
    DeadCodeDetector, 
    ObsolescenceDetector,
    DeadCodeReport
)


class TestDeadCodeDetector:
    """Testes para o detector de código morto."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = DeadCodeDetector(self.temp_dir)
        
    def teardown_method(self):
        """Limpeza após cada teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_detect_unused_imports(self):
        """Testa detecção de imports não utilizados."""
        # Criar arquivo com import não utilizado
        test_file = Path(self.temp_dir) / "test_unused_import.py"
        test_file.write_text("""import os
import sys
import json  # Este import nao e usado

def main():
    print(os.getcwd())
    return sys.version
""", encoding='utf-8')
        
        reports = self.detector.detect_dead_code([str(test_file)])
        
        # Deve detectar o import json não utilizado
        unused_imports = [r for r in reports if r.dead_code_type == 'unused_import']
        assert len(unused_imports) >= 1
        
        json_import = next((r for r in unused_imports if r.item_name == 'json'), None)
        assert json_import is not None
        assert json_import.confidence_score > 0.5
    
    def test_detect_unused_functions(self):
        """Testa detecção de funções não utilizadas."""
        # Criar arquivo com função não utilizada
        test_file = Path(self.temp_dir) / "test_unused_function.py"
        test_file.write_text("""def used_function():
    return "used"

def unused_function():
    return "never called"

def main():
    result = used_function()
    print(result)
""", encoding='utf-8')
        
        reports = self.detector.detect_dead_code([str(test_file)])
        
        # Deve detectar a função não utilizada
        unused_functions = [r for r in reports if r.dead_code_type == 'unused_function']
        assert len(unused_functions) >= 1
        
        unused_func = next((r for r in unused_functions if r.item_name == 'unused_function'), None)
        assert unused_func is not None
        assert unused_func.confidence_score > 0.5
    
    def test_detect_unused_classes(self):
        """Testa detecção de classes não utilizadas."""
        # Criar arquivo com classe não utilizada
        test_file = Path(self.temp_dir) / "test_unused_class.py"
        test_file.write_text("""class UsedClass:
    def method(self):
        pass

class UnusedClass:
    def method(self):
        pass

def main():
    obj = UsedClass()
    obj.method()
""", encoding='utf-8')
        
        reports = self.detector.detect_dead_code([str(test_file)])
        
        # Deve detectar a classe não utilizada
        unused_classes = [r for r in reports if r.dead_code_type == 'unused_class']
        assert len(unused_classes) >= 1
        
        unused_class = next((r for r in unused_classes if r.item_name == 'UnusedClass'), None)
        assert unused_class is not None
        assert unused_class.confidence_score > 0.5
    
    def test_detect_obsolete_config_files(self):
        """Testa detecção de arquivos de configuração obsoletos."""
        # Criar arquivo de configuração obsoleto
        obsolete_config = Path(self.temp_dir) / "bower.json"
        obsolete_config.write_text('{"name": "old-project"}', encoding='utf-8')
        
        reports = self.detector.detect_dead_code([str(obsolete_config)])
        
        # Deve detectar o arquivo obsoleto
        obsolete_configs = [r for r in reports if r.dead_code_type == 'obsolete_config']
        assert len(obsolete_configs) >= 1
        
        bower_config = next((r for r in obsolete_configs if 'bower.json' in r.item_name), None)
        assert bower_config is not None
        assert bower_config.confidence_score > 0.3


class TestObsolescenceDetectorIntegration:
    """Testes de integração para o detector de obsolescência."""
    
    def setup_method(self):
        """Configuração para cada teste."""
        self.temp_dir = tempfile.mkdtemp()
        self.detector = ObsolescenceDetector(self.temp_dir)
        
    def teardown_method(self):
        """Limpeza após cada teste."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_comprehensive_dead_code_detection(self):
        """Testa detecção abrangente de código morto."""
        # Criar arquivo com vários tipos de problemas
        test_file = Path(self.temp_dir) / "comprehensive_test.py"
        test_file.write_text("""import os
import sys
import json  # Nao usado
import datetime  # Nao usado

class UsedClass:
    def method(self):
        return os.getcwd()

class UnusedClass:  # Nao usada
    def method(self):
        pass

def used_function():
    return "used"

def unused_function():  # Nao usada
    return "unused"

def main():
    obj = UsedClass()
    result = obj.method()
    used_result = used_function()
    print(f"{result} - {used_result}")
""", encoding='utf-8')
        
        # Executar análise abrangente
        results = self.detector.detect_dead_code_comprehensive([str(test_file)])
        
        # Verificar estrutura do resultado
        assert 'dead_code_reports' in results
        assert 'summary' in results
        
        dead_code_reports = results['dead_code_reports']
        assert len(dead_code_reports) > 0
        
        # Verificar tipos de problemas detectados
        problem_types = {report['dead_code_type'] for report in dead_code_reports}
        expected_types = {'unused_import', 'unused_function', 'unused_class'}
        
        # Deve detectar pelo menos alguns dos tipos esperados
        assert len(problem_types.intersection(expected_types)) > 0
        
        # Verificar resumo
        summary = results['summary']
        assert summary['total_files_analyzed'] == 1
        assert summary['dead_code_items_found'] > 0
        assert 'analysis_timestamp' in summary
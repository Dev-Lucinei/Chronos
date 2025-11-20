"""
Testes para ScriptDiscovery

Testa a funcionalidade de descoberta de scripts Python.
"""

import pytest
from pathlib import Path
import tempfile
import os

from src.agent_tools.script_testing.script_discovery import ScriptDiscovery


class TestScriptDiscovery:
    """Testes para a classe ScriptDiscovery"""
    
    def test_discover_basic(self, tmp_path):
        """Testa descoberta básica de scripts Python"""
        # Criar estrutura de teste
        (tmp_path / "script1.py").write_text("print('hello')")
        (tmp_path / "script2.py").write_text("print('world')")
        
        discovery = ScriptDiscovery()
        scripts = discovery.discover(tmp_path)
        
        assert len(scripts) == 2
        assert all(s.suffix == '.py' for s in scripts)
        assert all(s.is_absolute() for s in scripts)
    
    def test_discover_recursive(self, tmp_path):
        """Testa descoberta recursiva em subdiretórios"""
        # Criar estrutura com subdiretórios
        (tmp_path / "script1.py").write_text("print('root')")
        
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "script2.py").write_text("print('sub')")
        
        nested = subdir / "nested"
        nested.mkdir()
        (nested / "script3.py").write_text("print('nested')")
        
        discovery = ScriptDiscovery()
        scripts = discovery.discover(tmp_path)
        
        assert len(scripts) == 3
    
    def test_exclude_default_dirs(self, tmp_path):
        """Testa exclusão de diretórios padrão"""
        # Criar scripts em diretórios que devem ser excluídos
        (tmp_path / "script1.py").write_text("print('include')")
        
        pycache = tmp_path / "__pycache__"
        pycache.mkdir()
        (pycache / "cached.py").write_text("print('exclude')")
        
        venv = tmp_path / "venv"
        venv.mkdir()
        (venv / "venv_script.py").write_text("print('exclude')")
        
        discovery = ScriptDiscovery()
        scripts = discovery.discover(tmp_path)
        
        # Deve encontrar apenas script1.py
        assert len(scripts) == 1
        assert scripts[0].name == "script1.py"
    
    def test_custom_exclude_dirs(self, tmp_path):
        """Testa exclusão de diretórios customizados"""
        (tmp_path / "script1.py").write_text("print('include')")
        
        custom = tmp_path / "custom_exclude"
        custom.mkdir()
        (custom / "script2.py").write_text("print('exclude')")
        
        discovery = ScriptDiscovery(exclude_dirs=["custom_exclude"])
        scripts = discovery.discover(tmp_path)
        
        assert len(scripts) == 1
        assert scripts[0].name == "script1.py"
    
    def test_custom_exclude_patterns(self, tmp_path):
        """Testa exclusão com patterns customizados"""
        (tmp_path / "script1.py").write_text("print('include')")
        (tmp_path / "test_script.py").write_text("print('exclude')")
        (tmp_path / "script_test.py").write_text("print('exclude')")
        
        discovery = ScriptDiscovery(exclude_patterns=["test_*.py", "*_test.py"])
        scripts = discovery.discover(tmp_path)
        
        assert len(scripts) == 1
        assert scripts[0].name == "script1.py"
    
    def test_is_python_file(self, tmp_path):
        """Testa verificação de arquivo Python válido"""
        py_file = tmp_path / "valid.py"
        py_file.write_text("print('valid')")
        
        txt_file = tmp_path / "invalid.txt"
        txt_file.write_text("not python")
        
        discovery = ScriptDiscovery()
        
        assert discovery.is_python_file(py_file) is True
        assert discovery.is_python_file(txt_file) is False
    
    def test_sorted_output(self, tmp_path):
        """Testa que a saída é ordenada"""
        (tmp_path / "z_script.py").write_text("print('z')")
        (tmp_path / "a_script.py").write_text("print('a')")
        (tmp_path / "m_script.py").write_text("print('m')")
        
        discovery = ScriptDiscovery()
        scripts = discovery.discover(tmp_path)
        
        names = [s.name for s in scripts]
        assert names == sorted(names)
    
    def test_invalid_root_dir(self):
        """Testa erro quando diretório raiz não existe"""
        discovery = ScriptDiscovery()
        
        with pytest.raises(ValueError, match="não existe"):
            discovery.discover("/path/that/does/not/exist")
    
    def test_add_exclude_dir(self, tmp_path):
        """Testa adição dinâmica de diretório de exclusão"""
        (tmp_path / "script1.py").write_text("print('include')")
        
        custom = tmp_path / "custom"
        custom.mkdir()
        (custom / "script2.py").write_text("print('maybe')")
        
        discovery = ScriptDiscovery()
        
        # Primeiro deve encontrar ambos
        scripts = discovery.discover(tmp_path)
        assert len(scripts) == 2
        
        # Adicionar exclusão e descobrir novamente
        discovery.add_exclude_dir("custom")
        scripts = discovery.discover(tmp_path)
        assert len(scripts) == 1
    
    def test_empty_directory(self, tmp_path):
        """Testa descoberta em diretório vazio"""
        discovery = ScriptDiscovery()
        scripts = discovery.discover(tmp_path)
        
        assert scripts == []

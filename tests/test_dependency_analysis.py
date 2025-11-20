"""
Testes para análise de dependências entre scripts Python.
"""

import pytest
from pathlib import Path
import tempfile
import shutil

from src.agent_tools.script_testing import (
    DependencyGraph,
    DependencyAnalyzer,
    ScriptDiscovery
)


class TestDependencyGraph:
    """Testes para a classe DependencyGraph."""
    
    def test_add_node(self):
        """Testa adição de nós ao grafo."""
        graph = DependencyGraph()
        script1 = Path("/test/script1.py")
        
        graph.add_node(script1)
        
        assert script1 in graph.nodes
        assert len(graph) == 1
    
    def test_add_dependency(self):
        """Testa adição de dependências ao grafo."""
        graph = DependencyGraph()
        script1 = Path("/test/script1.py")
        script2 = Path("/test/script2.py")
        
        graph.add_dependency(script1, script2)
        
        assert script1 in graph.nodes
        assert script2 in graph.nodes
        assert script2 in graph.get_dependencies(script1)
        assert script1 in graph.get_dependents(script2)
    
    def test_find_simple_cycle(self):
        """Testa detecção de ciclo simples (A -> B -> A)."""
        graph = DependencyGraph()
        script_a = Path("/test/a.py")
        script_b = Path("/test/b.py")
        
        # Criar ciclo: A -> B -> A
        graph.add_dependency(script_a, script_b)
        graph.add_dependency(script_b, script_a)
        
        cycles = graph.find_cycles()
        
        assert len(cycles) > 0
        assert cycles[0].cycle_length == 2
    
    def test_find_complex_cycle(self):
        """Testa detecção de ciclo complexo (A -> B -> C -> A)."""
        graph = DependencyGraph()
        script_a = Path("/test/a.py")
        script_b = Path("/test/b.py")
        script_c = Path("/test/c.py")
        
        # Criar ciclo: A -> B -> C -> A
        graph.add_dependency(script_a, script_b)
        graph.add_dependency(script_b, script_c)
        graph.add_dependency(script_c, script_a)
        
        cycles = graph.find_cycles()
        
        assert len(cycles) > 0
        assert cycles[0].cycle_length == 3
    
    def test_no_cycles(self):
        """Testa grafo sem ciclos."""
        graph = DependencyGraph()
        script_a = Path("/test/a.py")
        script_b = Path("/test/b.py")
        script_c = Path("/test/c.py")
        
        # Criar grafo acíclico: A -> B -> C
        graph.add_dependency(script_a, script_b)
        graph.add_dependency(script_b, script_c)
        
        cycles = graph.find_cycles()
        
        assert len(cycles) == 0
        assert not graph.has_cycles()
    
    def test_calculate_metrics(self):
        """Testa cálculo de métricas de acoplamento."""
        graph = DependencyGraph()
        script_a = Path("/test/a.py")
        script_b = Path("/test/b.py")
        script_c = Path("/test/c.py")
        
        # A depende de B e C
        graph.add_dependency(script_a, script_b)
        graph.add_dependency(script_a, script_c)
        # B depende de C
        graph.add_dependency(script_b, script_c)
        
        metrics = graph.calculate_metrics()
        
        assert metrics.total_scripts == 3
        assert metrics.total_dependencies == 3
        assert metrics.max_dependencies == 2  # A tem 2 dependências
        assert script_a in metrics.scripts_with_max_dependencies


class TestDependencyAnalyzer:
    """Testes para a classe DependencyAnalyzer."""
    
    @pytest.fixture
    def temp_project(self):
        """Cria um projeto temporário para testes."""
        temp_dir = tempfile.mkdtemp()
        project_path = Path(temp_dir)
        
        # Criar estrutura de projeto
        # main.py importa utils.py
        main_content = """
import utils

def main():
    utils.helper()
"""
        
        # utils.py não importa nada
        utils_content = """
def helper():
    return "help"
"""
        
        # circular_a.py importa circular_b
        circular_a_content = """
import circular_b

def func_a():
    circular_b.func_b()
"""
        
        # circular_b.py importa circular_a (cria ciclo)
        circular_b_content = """
import circular_a

def func_b():
    circular_a.func_a()
"""
        
        # Escrever arquivos
        (project_path / "main.py").write_text(main_content)
        (project_path / "utils.py").write_text(utils_content)
        (project_path / "circular_a.py").write_text(circular_a_content)
        (project_path / "circular_b.py").write_text(circular_b_content)
        
        yield project_path
        
        # Cleanup
        shutil.rmtree(temp_dir)
    
    def test_analyze_project_dependencies(self, temp_project):
        """Testa análise de dependências de projeto completo."""
        # Descobrir scripts
        discovery = ScriptDiscovery()
        scripts = discovery.discover(temp_project)
        
        # Analisar dependências
        analyzer = DependencyAnalyzer(project_root=temp_project)
        result = analyzer.analyze_project_dependencies(scripts)
        
        # Verificar resultados
        assert result.scripts_analyzed == 4
        assert len(result.graph.nodes) == 4
        
        # Verificar que há dependências circulares
        assert len(result.circular_dependencies) > 0
        
        # Verificar métricas
        assert result.metrics.total_scripts == 4
        assert result.metrics.total_dependencies > 0
    
    def test_resolve_local_imports(self, temp_project):
        """Testa resolução de imports locais."""
        scripts = list(temp_project.glob("*.py"))
        
        analyzer = DependencyAnalyzer(project_root=temp_project)
        
        # Analisar dependências de main.py
        main_py = temp_project / "main.py"
        dependencies = analyzer.analyze_script_dependencies(main_py, scripts)
        
        # main.py deve depender de utils.py
        utils_py = temp_project / "utils.py"
        assert utils_py in dependencies


def test_integration_full_analysis():
    """Teste de integração: descoberta + análise + detecção de ciclos."""
    # Usar o próprio projeto como teste
    project_root = Path(__file__).parent.parent
    
    # Descobrir scripts no módulo script_testing
    discovery = ScriptDiscovery()
    script_testing_dir = project_root / "src" / "agent_tools" / "script_testing"
    
    if script_testing_dir.exists():
        scripts = discovery.discover(script_testing_dir)
        
        if scripts:
            # Analisar dependências
            analyzer = DependencyAnalyzer(project_root=project_root)
            result = analyzer.analyze_project_dependencies(scripts)
            
            # Verificar que a análise foi executada
            assert result.scripts_analyzed > 0
            assert len(result.graph.nodes) > 0
            
            # Imprimir resultados
            print("\n" + "="*60)
            print(result)
            print("="*60)


if __name__ == "__main__":
    # Executar teste de integração
    test_integration_full_analysis()

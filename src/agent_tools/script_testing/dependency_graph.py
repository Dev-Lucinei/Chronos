"""
DependencyGraph - Análise de Dependências entre Scripts

Componente responsável pela construção de grafo de dependências entre scripts Python,
detecção de dependências circulares e cálculo de métricas de acoplamento.
"""

from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional


@dataclass
class CircularDependency:
    """
    Representa uma dependência circular detectada.
    
    Attributes:
        cycle: Lista de paths dos scripts envolvidos no ciclo (em ordem)
        cycle_length: Número de scripts no ciclo
    """
    cycle: List[Path]
    cycle_length: int
    
    def __str__(self) -> str:
        """Retorna representação legível da dependência circular."""
        cycle_str = " -> ".join([p.name for p in self.cycle])
        return f"Ciclo de {self.cycle_length} scripts: {cycle_str}"


@dataclass
class DependencyMetrics:
    """
    Métricas de acoplamento do grafo de dependências.
    
    Attributes:
        total_scripts: Número total de scripts no grafo
        total_dependencies: Número total de dependências (arestas)
        avg_dependencies_per_script: Média de dependências por script
        max_dependencies: Número máximo de dependências de um único script
        scripts_with_max_dependencies: Scripts com o maior número de dependências
        circular_dependencies_count: Número de ciclos detectados
    """
    total_scripts: int
    total_dependencies: int
    avg_dependencies_per_script: float
    max_dependencies: int
    scripts_with_max_dependencies: List[Path] = field(default_factory=list)
    circular_dependencies_count: int = 0
    
    def __str__(self) -> str:
        """Retorna representação legível das métricas."""
        result = "Métricas de Acoplamento:\n"
        result += f"  Total de scripts: {self.total_scripts}\n"
        result += f"  Total de dependências: {self.total_dependencies}\n"
        result += f"  Média de dependências por script: {self.avg_dependencies_per_script:.2f}\n"
        result += f"  Máximo de dependências: {self.max_dependencies}\n"
        
        if self.scripts_with_max_dependencies:
            result += f"  Scripts com mais dependências:\n"
            for script in self.scripts_with_max_dependencies[:5]:  # Mostrar top 5
                result += f"    - {script.name}\n"
        
        if self.circular_dependencies_count > 0:
            result += f"  ⚠ Dependências circulares detectadas: {self.circular_dependencies_count}\n"
        
        return result


class DependencyGraph:
    """
    Grafo de dependências entre scripts Python.
    
    Usa estrutura de adjacência para representar dependências entre scripts.
    Suporta detecção de ciclos e cálculo de métricas de acoplamento.
    
    Attributes:
        nodes: Conjunto de todos os scripts (nós) no grafo
        edges: Dicionário mapeando cada script para seus dependentes
        reverse_edges: Dicionário mapeando cada script para quem depende dele
    """
    
    def __init__(self):
        """Inicializa um grafo de dependências vazio."""
        self.nodes: Set[Path] = set()
        self.edges: Dict[Path, Set[Path]] = defaultdict(set)
        self.reverse_edges: Dict[Path, Set[Path]] = defaultdict(set)
    
    def add_node(self, script_path: Path) -> None:
        """
        Adiciona um nó (script) ao grafo.
        
        Args:
            script_path: Caminho do script a adicionar
        """
        self.nodes.add(script_path)
    
    def add_dependency(self, from_script: Path, to_script: Path) -> None:
        """
        Adiciona uma dependência (aresta) no grafo.
        
        Representa que from_script depende de to_script (from_script importa to_script).
        
        Args:
            from_script: Script que importa (origem da dependência)
            to_script: Script importado (destino da dependência)
        """
        # Adicionar nós se não existirem
        self.add_node(from_script)
        self.add_node(to_script)
        
        # Adicionar aresta
        self.edges[from_script].add(to_script)
        
        # Adicionar aresta reversa para facilitar análises
        self.reverse_edges[to_script].add(from_script)
    
    def get_dependencies(self, script_path: Path) -> Set[Path]:
        """
        Retorna todos os scripts dos quais o script dado depende.
        
        Args:
            script_path: Caminho do script
            
        Returns:
            Conjunto de scripts dos quais script_path depende
        """
        return self.edges.get(script_path, set()).copy()
    
    def get_dependents(self, script_path: Path) -> Set[Path]:
        """
        Retorna todos os scripts que dependem do script dado.
        
        Args:
            script_path: Caminho do script
            
        Returns:
            Conjunto de scripts que dependem de script_path
        """
        return self.reverse_edges.get(script_path, set()).copy()
    
    def get_dependency_count(self, script_path: Path) -> int:
        """
        Retorna o número de dependências diretas de um script.
        
        Args:
            script_path: Caminho do script
            
        Returns:
            Número de scripts dos quais script_path depende
        """
        return len(self.edges.get(script_path, set()))
    
    def get_dependent_count(self, script_path: Path) -> int:
        """
        Retorna o número de scripts que dependem diretamente de um script.
        
        Args:
            script_path: Caminho do script
            
        Returns:
            Número de scripts que dependem de script_path
        """
        return len(self.reverse_edges.get(script_path, set()))
    
    def find_cycles(self) -> List[CircularDependency]:
        """
        Detecta todos os ciclos no grafo de dependências usando DFS.
        
        Implementa algoritmo de detecção de ciclos baseado em DFS com
        rastreamento de pilha de recursão.
        
        Returns:
            Lista de CircularDependency representando todos os ciclos encontrados
        """
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(node: Path) -> None:
            """
            Busca em profundidade para detectar ciclos.
            
            Args:
                node: Nó atual sendo visitado
            """
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            # Visitar todos os vizinhos (dependências)
            for neighbor in self.edges.get(node, set()):
                if neighbor not in visited:
                    # Continuar DFS
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Ciclo detectado!
                    # Encontrar onde o ciclo começa no path
                    cycle_start_idx = path.index(neighbor)
                    cycle_nodes = path[cycle_start_idx:] + [neighbor]
                    
                    # Criar objeto CircularDependency
                    cycle = CircularDependency(
                        cycle=cycle_nodes.copy(),
                        cycle_length=len(cycle_nodes) - 1  # -1 porque o último é repetição
                    )
                    
                    # Adicionar apenas se não for duplicata
                    if not self._is_duplicate_cycle(cycle, cycles):
                        cycles.append(cycle)
            
            # Remover da pilha de recursão e do path ao retornar
            path.pop()
            rec_stack.remove(node)
        
        # Executar DFS a partir de cada nó não visitado
        for node in self.nodes:
            if node not in visited:
                dfs(node)
        
        return cycles
    
    def _is_duplicate_cycle(self, new_cycle: CircularDependency, 
                           existing_cycles: List[CircularDependency]) -> bool:
        """
        Verifica se um ciclo já foi detectado (considerando rotações).
        
        Dois ciclos são considerados iguais se um é rotação do outro.
        Por exemplo: [A, B, C, A] é igual a [B, C, A, B] e [C, A, B, C].
        
        Args:
            new_cycle: Novo ciclo a verificar
            existing_cycles: Lista de ciclos já detectados
            
        Returns:
            True se o ciclo já existe, False caso contrário
        """
        new_nodes = new_cycle.cycle[:-1]  # Remover último nó (repetição)
        
        for existing in existing_cycles:
            existing_nodes = existing.cycle[:-1]
            
            # Verificar se têm o mesmo tamanho
            if len(new_nodes) != len(existing_nodes):
                continue
            
            # Verificar se new_nodes é rotação de existing_nodes
            doubled = existing_nodes + existing_nodes
            if new_nodes in [doubled[i:i+len(new_nodes)] 
                           for i in range(len(existing_nodes))]:
                return True
        
        return False
    
    def calculate_metrics(self) -> DependencyMetrics:
        """
        Calcula métricas de acoplamento do grafo.
        
        Returns:
            DependencyMetrics com estatísticas do grafo
        """
        total_scripts = len(self.nodes)
        
        if total_scripts == 0:
            return DependencyMetrics(
                total_scripts=0,
                total_dependencies=0,
                avg_dependencies_per_script=0.0,
                max_dependencies=0
            )
        
        # Contar total de dependências (arestas)
        total_dependencies = sum(len(deps) for deps in self.edges.values())
        
        # Calcular média
        avg_dependencies = total_dependencies / total_scripts if total_scripts > 0 else 0.0
        
        # Encontrar máximo de dependências
        max_dependencies = 0
        scripts_with_max = []
        
        for script in self.nodes:
            dep_count = self.get_dependency_count(script)
            if dep_count > max_dependencies:
                max_dependencies = dep_count
                scripts_with_max = [script]
            elif dep_count == max_dependencies and max_dependencies > 0:
                scripts_with_max.append(script)
        
        # Detectar ciclos
        cycles = self.find_cycles()
        
        return DependencyMetrics(
            total_scripts=total_scripts,
            total_dependencies=total_dependencies,
            avg_dependencies_per_script=avg_dependencies,
            max_dependencies=max_dependencies,
            scripts_with_max_dependencies=scripts_with_max,
            circular_dependencies_count=len(cycles)
        )
    
    def get_all_cycles(self) -> List[CircularDependency]:
        """
        Retorna todos os ciclos detectados no grafo.
        
        Returns:
            Lista de CircularDependency
        """
        return self.find_cycles()
    
    def has_cycles(self) -> bool:
        """
        Verifica se o grafo contém ciclos.
        
        Returns:
            True se há ciclos, False caso contrário
        """
        return len(self.find_cycles()) > 0
    
    def get_scripts_in_cycles(self) -> Set[Path]:
        """
        Retorna todos os scripts envolvidos em dependências circulares.
        
        Returns:
            Conjunto de paths de scripts em ciclos
        """
        scripts_in_cycles = set()
        
        for cycle in self.find_cycles():
            # Adicionar todos os scripts do ciclo (exceto o último que é repetição)
            scripts_in_cycles.update(cycle.cycle[:-1])
        
        return scripts_in_cycles
    
    def to_dict(self) -> Dict[str, any]:
        """
        Converte o grafo para um dicionário serializável.
        
        Returns:
            Dicionário representando o grafo
        """
        return {
            'nodes': [str(node) for node in self.nodes],
            'edges': {
                str(from_node): [str(to_node) for to_node in to_nodes]
                for from_node, to_nodes in self.edges.items()
            }
        }
    
    def __len__(self) -> int:
        """Retorna o número de nós no grafo."""
        return len(self.nodes)
    
    def __str__(self) -> str:
        """Retorna representação legível do grafo."""
        result = f"Grafo de Dependências ({len(self.nodes)} scripts, "
        total_deps = sum(len(deps) for deps in self.edges.values())
        result += f"{total_deps} dependências)\n"
        
        if self.nodes:
            result += "\nDependências:\n"
            for script in sorted(self.nodes):
                deps = self.edges.get(script, set())
                if deps:
                    result += f"  {script.name} depende de:\n"
                    for dep in sorted(deps):
                        result += f"    - {dep.name}\n"
        
        return result

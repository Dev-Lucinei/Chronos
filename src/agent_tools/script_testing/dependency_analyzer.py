"""
DependencyAnalyzer - Análise de Dependências de Projeto

Componente que coordena a análise de dependências entre scripts Python,
construindo o grafo de dependências e mapeando imports locais para arquivos.
"""

from pathlib import Path
from typing import List, Dict, Set, Optional
from dataclasses import dataclass

from .script_analyzer import ScriptAnalyzer, ImportAnalysisResult
from .dependency_graph import DependencyGraph, CircularDependency, DependencyMetrics


@dataclass
class DependencyAnalysisResult:
    """
    Resultado completo da análise de dependências de um projeto.
    
    Attributes:
        graph: Grafo de dependências construído
        circular_dependencies: Lista de dependências circulares detectadas
        metrics: Métricas de acoplamento do projeto
        unresolved_local_imports: Imports locais que não puderam ser mapeados
        scripts_analyzed: Número de scripts analisados
    """
    graph: DependencyGraph
    circular_dependencies: List[CircularDependency]
    metrics: DependencyMetrics
    unresolved_local_imports: Dict[Path, List[str]]
    scripts_analyzed: int
    
    def __str__(self) -> str:
        """Retorna representação legível do resultado."""
        result = f"Análise de Dependências - {self.scripts_analyzed} scripts\n"
        result += "=" * 60 + "\n\n"
        result += str(self.metrics) + "\n"
        
        if self.circular_dependencies:
            result += f"\n⚠ Dependências Circulares Detectadas ({len(self.circular_dependencies)}):\n"
            for i, cycle in enumerate(self.circular_dependencies, 1):
                result += f"  {i}. {cycle}\n"
        
        if self.unresolved_local_imports:
            result += f"\n⚠ Imports Locais Não Resolvidos:\n"
            for script, imports in self.unresolved_local_imports.items():
                result += f"  {script.name}:\n"
                for imp in imports:
                    result += f"    - {imp}\n"
        
        return result


class DependencyAnalyzer:
    """
    Analisador de dependências entre scripts Python.
    
    Coordena a análise de imports e construção do grafo de dependências,
    mapeando imports locais para arquivos do projeto.
    """
    
    def __init__(self, project_root: Optional[Path] = None):
        """
        Inicializa o DependencyAnalyzer.
        
        Args:
            project_root: Diretório raiz do projeto (usado para resolver imports relativos)
        """
        self.script_analyzer = ScriptAnalyzer()
        self.project_root = Path(project_root).resolve() if project_root else None
    
    def analyze_project_dependencies(self, script_paths: List[Path]) -> DependencyAnalysisResult:
        """
        Analisa dependências de um projeto completo.
        
        Analisa todos os scripts fornecidos, extrai imports, mapeia imports locais
        para arquivos, constrói grafo de dependências e detecta ciclos.
        
        Args:
            script_paths: Lista de caminhos de scripts Python do projeto
            
        Returns:
            DependencyAnalysisResult com análise completa
        """
        # Criar grafo de dependências
        graph = DependencyGraph()
        
        # Mapear módulos para arquivos
        module_to_file = self._build_module_map(script_paths)
        
        # Rastrear imports não resolvidos
        unresolved_local_imports: Dict[Path, List[str]] = {}
        
        # Analisar cada script
        for script_path in script_paths:
            try:
                # Adicionar script ao grafo
                graph.add_node(script_path)
                
                # Analisar imports do script
                import_result = self.script_analyzer.analyze_imports(script_path)
                
                # Processar imports locais
                local_imports = self._extract_local_import_names(import_result)
                
                for module_name in local_imports:
                    # Tentar mapear import para arquivo
                    target_file = self._resolve_local_import(
                        module_name, 
                        script_path, 
                        module_to_file
                    )
                    
                    if target_file:
                        # Adicionar dependência ao grafo
                        graph.add_dependency(script_path, target_file)
                    else:
                        # Registrar import não resolvido
                        if script_path not in unresolved_local_imports:
                            unresolved_local_imports[script_path] = []
                        unresolved_local_imports[script_path].append(module_name)
                
            except Exception as e:
                # Continuar mesmo se houver erro em um script
                print(f"Erro ao analisar {script_path}: {e}")
                continue
        
        # Detectar ciclos
        circular_dependencies = graph.find_cycles()
        
        # Calcular métricas
        metrics = graph.calculate_metrics()
        
        return DependencyAnalysisResult(
            graph=graph,
            circular_dependencies=circular_dependencies,
            metrics=metrics,
            unresolved_local_imports=unresolved_local_imports,
            scripts_analyzed=len(script_paths)
        )
    
    def _build_module_map(self, script_paths: List[Path]) -> Dict[str, Path]:
        """
        Constrói mapeamento de nomes de módulos para arquivos.
        
        Cria um dicionário que mapeia nomes de módulos Python (ex: 'mymodule')
        para seus caminhos de arquivo correspondentes.
        
        Args:
            script_paths: Lista de caminhos de scripts do projeto
            
        Returns:
            Dicionário mapeando nome de módulo para Path
        """
        module_map = {}
        
        for script_path in script_paths:
            # Obter nome do módulo (nome do arquivo sem extensão)
            module_name = script_path.stem
            
            # Adicionar ao mapa
            module_map[module_name] = script_path
            
            # Se o script está em um pacote, também mapear o caminho completo
            if self.project_root:
                try:
                    # Obter caminho relativo ao projeto
                    rel_path = script_path.relative_to(self.project_root)
                    
                    # Converter para nome de módulo (ex: src/pkg/mod.py -> src.pkg.mod)
                    parts = list(rel_path.parts[:-1]) + [rel_path.stem]
                    full_module_name = '.'.join(parts)
                    
                    module_map[full_module_name] = script_path
                    
                except ValueError:
                    # Script não está dentro do project_root
                    pass
        
        return module_map
    
    def _extract_local_import_names(self, import_result: ImportAnalysisResult) -> Set[str]:
        """
        Extrai nomes de módulos de imports locais.
        
        Args:
            import_result: Resultado da análise de imports
            
        Returns:
            Conjunto de nomes de módulos locais importados
        """
        local_imports = set()
        
        # Adicionar imports locais identificados
        local_imports.update(import_result.local_imports)
        
        # Também considerar imports não resolvidos como potencialmente locais
        for imp in import_result.unresolved_imports:
            if not imp.is_relative and imp.module:
                local_imports.add(imp.module)
        
        return local_imports
    
    def _resolve_local_import(self, module_name: str, importing_script: Path,
                             module_map: Dict[str, Path]) -> Optional[Path]:
        """
        Resolve um import local para o arquivo correspondente.
        
        Tenta mapear um nome de módulo para o arquivo Python correspondente
        usando várias estratégias.
        
        Args:
            module_name: Nome do módulo importado
            importing_script: Script que está importando
            module_map: Mapeamento de módulos para arquivos
            
        Returns:
            Path do arquivo correspondente, ou None se não encontrado
        """
        # Estratégia 1: Busca direta no mapa
        if module_name in module_map:
            return module_map[module_name]
        
        # Estratégia 2: Buscar no mesmo diretório
        script_dir = importing_script.parent
        same_dir_file = script_dir / f"{module_name}.py"
        if same_dir_file.exists() and same_dir_file in module_map.values():
            return same_dir_file
        
        # Estratégia 3: Buscar como pacote (diretório com __init__.py)
        package_dir = script_dir / module_name
        if package_dir.is_dir():
            init_file = package_dir / '__init__.py'
            if init_file.exists() and init_file in module_map.values():
                return init_file
        
        # Estratégia 4: Buscar módulo com caminho completo
        # Ex: 'pkg.module' -> buscar 'pkg/module.py'
        if '.' in module_name:
            parts = module_name.split('.')
            
            # Tentar a partir do diretório do script
            potential_path = script_dir
            for part in parts[:-1]:
                potential_path = potential_path / part
            potential_path = potential_path / f"{parts[-1]}.py"
            
            if potential_path.exists() and potential_path in module_map.values():
                return potential_path
            
            # Tentar a partir do project_root
            if self.project_root:
                potential_path = self.project_root
                for part in parts[:-1]:
                    potential_path = potential_path / part
                potential_path = potential_path / f"{parts[-1]}.py"
                
                if potential_path.exists() and potential_path in module_map.values():
                    return potential_path
        
        # Estratégia 5: Buscar em diretórios pais (para imports relativos implícitos)
        current_dir = script_dir.parent
        max_levels = 3  # Limitar busca a 3 níveis acima
        
        for _ in range(max_levels):
            if not current_dir or current_dir == current_dir.parent:
                break
            
            potential_file = current_dir / f"{module_name}.py"
            if potential_file.exists() and potential_file in module_map.values():
                return potential_file
            
            current_dir = current_dir.parent
        
        return None
    
    def analyze_script_dependencies(self, script_path: Path, 
                                   all_project_scripts: List[Path]) -> List[Path]:
        """
        Analisa dependências de um único script.
        
        Args:
            script_path: Caminho do script a analisar
            all_project_scripts: Lista de todos os scripts do projeto
            
        Returns:
            Lista de scripts dos quais o script dado depende
        """
        # Construir mapa de módulos
        module_map = self._build_module_map(all_project_scripts)
        
        # Analisar imports
        import_result = self.script_analyzer.analyze_imports(script_path)
        
        # Resolver imports locais
        dependencies = []
        local_imports = self._extract_local_import_names(import_result)
        
        for module_name in local_imports:
            target_file = self._resolve_local_import(
                module_name,
                script_path,
                module_map
            )
            if target_file and target_file != script_path:
                dependencies.append(target_file)
        
        return dependencies
    
    def get_dependency_chain(self, script_path: Path, graph: DependencyGraph,
                            max_depth: int = 10) -> List[List[Path]]:
        """
        Obtém todas as cadeias de dependências a partir de um script.
        
        Args:
            script_path: Script inicial
            graph: Grafo de dependências
            max_depth: Profundidade máxima da busca
            
        Returns:
            Lista de cadeias de dependências (cada cadeia é uma lista de Paths)
        """
        chains = []
        visited = set()
        
        def dfs(current: Path, chain: List[Path], depth: int):
            if depth > max_depth or current in visited:
                return
            
            visited.add(current)
            chain.append(current)
            
            dependencies = graph.get_dependencies(current)
            
            if not dependencies:
                # Fim da cadeia
                chains.append(chain.copy())
            else:
                for dep in dependencies:
                    dfs(dep, chain.copy(), depth + 1)
            
            visited.remove(current)
        
        dfs(script_path, [], 0)
        return chains

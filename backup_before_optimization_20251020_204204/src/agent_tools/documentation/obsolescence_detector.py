"""
Sistema de detecção de obsolescência funcional.

Este módulo implementa algoritmos para detectar artefatos obsoletos baseado em:
- Análise de timestamps e padrões de uso
- Detecção de código morto e dependências não utilizadas
- Rastreamento de evolução de versões
"""

import os
import ast
import re
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from collections import defaultdict
import logging


@dataclass
class UsagePattern:
    """Padrão de uso de um artefato."""
    file_path: str
    last_modified: datetime
    last_accessed: datetime
    reference_count: int = 0
    import_count: int = 0
    function_calls: int = 0
    dependency_score: float = 0.0
    usage_frequency: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            'file_path': self.file_path,
            'last_modified': self.last_modified.isoformat(),
            'last_accessed': self.last_accessed.isoformat(),
            'reference_count': self.reference_count,
            'import_count': self.import_count,
            'function_calls': self.function_calls,
            'dependency_score': self.dependency_score,
            'usage_frequency': self.usage_frequency
        }


@dataclass
class ObsolescenceReport:
    """Relatório de obsolescência de um artefato."""
    file_path: str
    obsolescence_score: float
    confidence_level: float
    reasons: List[str] = field(default_factory=list)
    suggested_actions: List[str] = field(default_factory=list)
    replacement_suggestions: List[str] = field(default_factory=list)
    impact_analysis: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            'file_path': self.file_path,
            'obsolescence_score': self.obsolescence_score,
            'confidence_level': self.confidence_level,
            'reasons': self.reasons,
            'suggested_actions': self.suggested_actions,
            'replacement_suggestions': self.replacement_suggestions,
            'impact_analysis': self.impact_analysis
        }


class TemporalUsageAnalyzer:
    """Analisador de padrões temporais e de uso."""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.logger = logging.getLogger(__name__)
        self.usage_patterns: Dict[str, UsagePattern] = {}
        self.dependency_graph: Dict[str, Set[str]] = defaultdict(set)
        self.reverse_dependencies: Dict[str, Set[str]] = defaultdict(set)
        
    def analyze_temporal_patterns(self, file_paths: List[str]) -> Dict[str, UsagePattern]:
        """
        Analisa padrões temporais de modificação e acesso.
        
        Args:
            file_paths: Lista de caminhos de arquivos para analisar
            
        Returns:
            Dicionário com padrões de uso por arquivo
        """
        self.logger.info(f"Analisando padrões temporais para {len(file_paths)} arquivos")
        
        for file_path in file_paths:
            try:
                pattern = self._analyze_file_temporal_pattern(file_path)
                if pattern:
                    self.usage_patterns[file_path] = pattern
            except Exception as e:
                self.logger.warning(f"Erro ao analisar {file_path}: {e}")
                
        return self.usage_patterns
    
    def _analyze_file_temporal_pattern(self, file_path: str) -> Optional[UsagePattern]:
        """Analisa padrão temporal de um arquivo específico."""
        path = Path(file_path)
        
        if not path.exists():
            return None
            
        try:
            stat = path.stat()
            last_modified = datetime.fromtimestamp(stat.st_mtime)
            last_accessed = datetime.fromtimestamp(stat.st_atime)
            
            pattern = UsagePattern(
                file_path=file_path,
                last_modified=last_modified,
                last_accessed=last_accessed
            )
            
            # Calcular frequência de uso baseada em timestamps
            now = datetime.now()
            days_since_modified = (now - last_modified).days
            days_since_accessed = (now - last_accessed).days
            
            # Score de frequência (mais recente = maior score)
            if days_since_modified == 0:
                pattern.usage_frequency = 1.0
            else:
                pattern.usage_frequency = max(0.0, 1.0 - (days_since_modified / 365.0))
                
            return pattern
            
        except Exception as e:
            self.logger.error(f"Erro ao analisar timestamps de {file_path}: {e}")
            return None
    
    def build_dependency_graph(self, file_paths: List[str]) -> Dict[str, Set[str]]:
        """
        Constrói grafo de dependências entre arquivos.
        
        Args:
            file_paths: Lista de arquivos para analisar
            
        Returns:
            Grafo de dependências
        """
        self.logger.info("Construindo grafo de dependências")
        
        for file_path in file_paths:
            try:
                dependencies = self._extract_file_dependencies(file_path)
                self.dependency_graph[file_path] = dependencies
                
                # Construir dependências reversas
                for dep in dependencies:
                    self.reverse_dependencies[dep].add(file_path)
                    
            except Exception as e:
                self.logger.warning(f"Erro ao extrair dependências de {file_path}: {e}")
                
        return dict(self.dependency_graph)
    
    def _extract_file_dependencies(self, file_path: str) -> Set[str]:
        """Extrai dependências de um arquivo."""
        dependencies = set()
        path = Path(file_path)
        
        if not path.exists() or path.suffix not in ['.py', '.md', '.txt', '.json', '.yaml', '.yml']:
            return dependencies
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if path.suffix == '.py':
                dependencies.update(self._extract_python_dependencies(content, file_path))
            elif path.suffix == '.md':
                dependencies.update(self._extract_markdown_dependencies(content, file_path))
            elif path.suffix in ['.json', '.yaml', '.yml']:
                dependencies.update(self._extract_config_dependencies(content, file_path))
                
        except Exception as e:
            self.logger.warning(f"Erro ao ler {file_path}: {e}")
            
        return dependencies
    
    def _extract_python_dependencies(self, content: str, file_path: str) -> Set[str]:
        """Extrai dependências de arquivo Python."""
        dependencies = set()
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        dependencies.add(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        dependencies.add(node.module)
                        
        except SyntaxError:
            # Se não conseguir parsear, usar regex como fallback
            import_patterns = [
                r'^\s*import\s+([a-zA-Z_][a-zA-Z0-9_\.]*)',
                r'^\s*from\s+([a-zA-Z_][a-zA-Z0-9_\.]*)\s+import'
            ]
            
            for pattern in import_patterns:
                matches = re.findall(pattern, content, re.MULTILINE)
                dependencies.update(matches)
                
        return dependencies
    
    def _extract_markdown_dependencies(self, content: str, file_path: str) -> Set[str]:
        """Extrai dependências de arquivo Markdown."""
        dependencies = set()
        
        # Links para outros arquivos
        link_patterns = [
            r'\[.*?\]\(([^)]+)\)',  # [text](link)
            r'<([^>]+\.(?:md|py|json|yaml|yml))>',  # <file.ext>
            r'`([^`]+\.(?:md|py|json|yaml|yml))`'  # `file.ext`
        ]
        
        for pattern in link_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if not match.startswith(('http://', 'https://', 'mailto:')):
                    # Resolver caminho relativo
                    base_dir = Path(file_path).parent
                    resolved_path = (base_dir / match).resolve()
                    if resolved_path.exists():
                        dependencies.add(str(resolved_path))
                        
        return dependencies
    
    def _extract_config_dependencies(self, content: str, file_path: str) -> Set[str]:
        """Extrai dependências de arquivos de configuração."""
        dependencies = set()
        
        # Padrões comuns em arquivos de configuração
        file_patterns = [
            r'"([^"]+\.(?:py|md|json|yaml|yml))"',
            r"'([^']+\.(?:py|md|json|yaml|yml))'",
            r'path:\s*([^\s]+\.(?:py|md|json|yaml|yml))',
            r'file:\s*([^\s]+\.(?:py|md|json|yaml|yml))'
        ]
        
        for pattern in file_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            dependencies.update(matches)
            
        return dependencies
    
    def calculate_usage_metrics(self) -> Dict[str, UsagePattern]:
        """Calcula métricas de utilização baseadas em dependências."""
        self.logger.info("Calculando métricas de utilização")
        
        for file_path, pattern in self.usage_patterns.items():
            # Contar referências (quantos arquivos dependem deste)
            pattern.reference_count = len(self.reverse_dependencies.get(file_path, set()))
            
            # Contar imports (quantos módulos este arquivo importa)
            pattern.import_count = len(self.dependency_graph.get(file_path, set()))
            
            # Calcular score de dependência
            if pattern.reference_count > 0:
                pattern.dependency_score = min(1.0, pattern.reference_count / 10.0)
            else:
                pattern.dependency_score = 0.0
                
        return self.usage_patterns
    
    def generate_usage_report(self, output_path: str = None) -> Dict[str, Any]:
        """Gera relatório de padrões de uso."""
        report = {
            'analysis_timestamp': datetime.now().isoformat(),
            'total_files_analyzed': len(self.usage_patterns),
            'usage_patterns': {
                path: pattern.to_dict() 
                for path, pattern in self.usage_patterns.items()
            },
            'dependency_statistics': {
                'total_dependencies': sum(len(deps) for deps in self.dependency_graph.values()),
                'files_with_no_dependencies': len([
                    f for f, deps in self.dependency_graph.items() if len(deps) == 0
                ]),
                'files_with_no_references': len([
                    f for f, refs in self.reverse_dependencies.items() if len(refs) == 0
                ]),
                'most_referenced_files': sorted([
                    (f, len(refs)) for f, refs in self.reverse_dependencies.items()
                ], key=lambda x: x[1], reverse=True)[:10]
            }
        }
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
                
        return report


@dataclass
class DeadCodeReport:
    """Relatório de código morto detectado."""
    file_path: str
    dead_code_type: str  # 'unused_import', 'unused_function', 'unused_class', 'obsolete_config'
    item_name: str
    line_number: int = 0
    confidence_score: float = 0.0
    reason: str = ""
    suggested_action: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            'file_path': self.file_path,
            'dead_code_type': self.dead_code_type,
            'item_name': self.item_name,
            'line_number': self.line_number,
            'confidence_score': self.confidence_score,
            'reason': self.reason,
            'suggested_action': self.suggested_action
        }


class DeadCodeDetector:
    """Detector de código morto e componentes não utilizados."""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.logger = logging.getLogger(__name__)
        self.python_files: List[str] = []
        self.config_files: List[str] = []
        self.all_imports: Dict[str, Set[str]] = {}
        self.all_definitions: Dict[str, Dict[str, int]] = {}  # file -> {name: line_number}
        self.all_usages: Dict[str, Set[str]] = {}
        
    def detect_dead_code(self, file_paths: List[str] = None) -> List[DeadCodeReport]:
        """
        Detecta código morto em arquivos do projeto.
        
        Args:
            file_paths: Lista específica de arquivos (opcional)
            
        Returns:
            Lista de relatórios de código morto
        """
        if file_paths is None:
            file_paths = self._discover_project_files()
            
        self.logger.info("Iniciando detecção de código morto para %d arquivos", len(file_paths))
        
        # Separar arquivos por tipo
        self.python_files = [f for f in file_paths if f.endswith('.py')]
        self.config_files = [f for f in file_paths if self._is_config_file(f)]
        
        reports = []
        
        # Detectar imports não utilizados
        reports.extend(self._detect_unused_imports())
        
        # Detectar funções e classes não utilizadas
        reports.extend(self._detect_unused_functions_and_classes())
        
        # Detectar arquivos de configuração obsoletos
        reports.extend(self._detect_obsolete_config_files())
        
        # Ordenar por score de confiança
        reports.sort(key=lambda r: r.confidence_score, reverse=True)
        
        return reports
    
    def _discover_project_files(self) -> List[str]:
        """Descobre arquivos do projeto para análise."""
        file_extensions = {'.py', '.json', '.yaml', '.yml', '.toml', '.cfg', '.ini'}
        exclude_patterns = {
            '__pycache__', '.git', '.venv', 'venv', 'node_modules', 
            '.pytest_cache', '.mypy_cache', 'dist', 'build'
        }
        
        files = []
        for root, dirs, filenames in os.walk(self.project_root):
            # Filtrar diretórios excluídos
            dirs[:] = [d for d in dirs if d not in exclude_patterns]
            
            for filename in filenames:
                if Path(filename).suffix in file_extensions:
                    files.append(str(Path(root) / filename))
                    
        return files
    
    def _is_config_file(self, file_path: str) -> bool:
        """Verifica se é um arquivo de configuração."""
        config_extensions = {'.json', '.yaml', '.yml', '.toml', '.cfg', '.ini'}
        config_names = {
            'setup.py', 'setup.cfg', 'pyproject.toml', 'requirements.txt',
            'Dockerfile', 'docker-compose.yml', '.gitignore', '.env'
        }
        
        path = Path(file_path)
        return path.suffix in config_extensions or path.name in config_names
    
    def _detect_unused_imports(self) -> List[DeadCodeReport]:
        """Detecta imports não utilizados em arquivos Python."""
        reports = []
        
        for file_path in self.python_files:
            try:
                unused_imports = self._analyze_file_imports(file_path)
                for import_info in unused_imports:
                    report = DeadCodeReport(
                        file_path=file_path,
                        dead_code_type='unused_import',
                        item_name=import_info['name'],
                        line_number=import_info['line'],
                        confidence_score=import_info['confidence'],
                        reason=f"Import '{import_info['name']}' não é utilizado no código",
                        suggested_action="Remover import não utilizado"
                    )
                    reports.append(report)
                    
            except Exception as e:
                self.logger.warning("Erro ao analisar imports em %s: %s", file_path, e)
                
        return reports
    
    def _analyze_file_imports(self, file_path: str) -> List[Dict[str, Any]]:
        """Analisa imports de um arquivo Python específico."""
        unused_imports = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            tree = ast.parse(content)
            
            # Coletar todos os imports
            imports = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append({
                            'name': alias.asname or alias.name,
                            'module': alias.name,
                            'line': node.lineno,
                            'type': 'import'
                        })
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        for alias in node.names:
                            imports.append({
                                'name': alias.asname or alias.name,
                                'module': f"{node.module}.{alias.name}",
                                'line': node.lineno,
                                'type': 'from_import'
                            })
            
            # Verificar uso de cada import
            for import_info in imports:
                if not self._is_import_used(content, import_info['name'], tree):
                    confidence = 0.9  # Alta confiança para imports claramente não utilizados
                    
                    # Reduzir confiança para casos especiais
                    if import_info['name'].startswith('_'):
                        confidence = 0.6  # Imports privados podem ter uso implícito
                    elif import_info['name'] in ['typing', 'annotations']:
                        confidence = 0.4  # Imports de typing podem ser usados em anotações
                    
                    unused_imports.append({
                        'name': import_info['name'],
                        'line': import_info['line'],
                        'confidence': confidence
                    })
                    
        except SyntaxError:
            self.logger.warning("Erro de sintaxe ao analisar %s", file_path)
        except Exception as e:
            self.logger.warning("Erro ao analisar imports em %s: %s", file_path, e)
            
        return unused_imports
    
    def _is_import_used(self, content: str, import_name: str, tree: ast.AST) -> bool:
        """Verifica se um import é utilizado no código."""
        # Verificação simples por nome no conteúdo
        if import_name in content.replace(f"import {import_name}", ""):
            return True
            
        # Verificação mais sofisticada usando AST
        for node in ast.walk(tree):
            if isinstance(node, ast.Name) and node.id == import_name:
                # Verificar se não é a própria declaração do import
                if not isinstance(node.ctx, ast.Store):
                    return True
            elif isinstance(node, ast.Attribute):
                if hasattr(node.value, 'id') and node.value.id == import_name:
                    return True
                    
        return False
    
    def _detect_unused_functions_and_classes(self) -> List[DeadCodeReport]:
        """Detecta funções e classes não utilizadas."""
        reports = []
        
        # Primeiro passo: coletar todas as definições
        self._collect_all_definitions()
        
        # Segundo passo: coletar todos os usos
        self._collect_all_usages()
        
        # Terceiro passo: identificar definições não utilizadas
        for file_path, definitions in self.all_definitions.items():
            for name, line_number in definitions.items():
                if not self._is_definition_used(name, file_path):
                    # Determinar tipo (função ou classe)
                    def_type = self._get_definition_type(file_path, name, line_number)
                    
                    confidence = 0.8
                    # Reduzir confiança para métodos especiais e privados
                    if name.startswith('__') and name.endswith('__'):
                        confidence = 0.3  # Métodos mágicos
                    elif name.startswith('_'):
                        confidence = 0.6  # Métodos/funções privados
                    elif name in ['main', 'run', 'execute']:
                        confidence = 0.4  # Funções de entrada comuns
                        
                    report = DeadCodeReport(
                        file_path=file_path,
                        dead_code_type=f'unused_{def_type}',
                        item_name=name,
                        line_number=line_number,
                        confidence_score=confidence,
                        reason=f"{def_type.capitalize()} '{name}' não possui referências",
                        suggested_action=f"Considerar remoção da {def_type} não utilizada"
                    )
                    reports.append(report)
                    
        return reports
    
    def _collect_all_definitions(self):
        """Coleta todas as definições de funções e classes."""
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                tree = ast.parse(content)
                definitions = {}
                
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        definitions[node.name] = node.lineno
                        
                self.all_definitions[file_path] = definitions
                
            except Exception as e:
                self.logger.warning("Erro ao coletar definições de %s: %s", file_path, e)
    
    def _collect_all_usages(self):
        """Coleta todos os usos de nomes em arquivos Python."""
        for file_path in self.python_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                tree = ast.parse(content)
                usages = set()
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                        usages.add(node.id)
                    elif isinstance(node, ast.Attribute):
                        usages.add(node.attr)
                        
                self.all_usages[file_path] = usages
                
            except Exception as e:
                self.logger.warning("Erro ao coletar usos de %s: %s", file_path, e)
    
    def _is_definition_used(self, name: str, defining_file: str) -> bool:
        """Verifica se uma definição é utilizada em algum lugar."""
        # Verificar uso no próprio arquivo
        if name in self.all_usages.get(defining_file, set()):
            return True
            
        # Verificar uso em outros arquivos
        for file_path, usages in self.all_usages.items():
            if file_path != defining_file and name in usages:
                return True
                
        return False
    
    def _get_definition_type(self, file_path: str, name: str, line_number: int) -> str:
        """Determina o tipo de definição (função ou classe)."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            if line_number <= len(lines):
                line = lines[line_number - 1].strip()
                if line.startswith('class '):
                    return 'class'
                elif line.startswith('def ') or line.startswith('async def '):
                    return 'function'
                    
        except Exception:
            pass
            
        return 'definition'
    
    def _detect_obsolete_config_files(self) -> List[DeadCodeReport]:
        """Detecta arquivos de configuração obsoletos."""
        reports = []
        
        for file_path in self.config_files:
            try:
                obsolescence_info = self._analyze_config_obsolescence(file_path)
                if obsolescence_info['is_obsolete']:
                    report = DeadCodeReport(
                        file_path=file_path,
                        dead_code_type='obsolete_config',
                        item_name=Path(file_path).name,
                        confidence_score=obsolescence_info['confidence'],
                        reason=obsolescence_info['reason'],
                        suggested_action=obsolescence_info['action']
                    )
                    reports.append(report)
                    
            except Exception as e:
                self.logger.warning("Erro ao analisar config %s: %s", file_path, e)
                
        return reports
    
    def _analyze_config_obsolescence(self, file_path: str) -> Dict[str, Any]:
        """Analisa se um arquivo de configuração está obsoleto."""
        path = Path(file_path)
        result = {'is_obsolete': False, 'confidence': 0.0, 'reason': '', 'action': ''}
        
        # Verificar idade do arquivo
        try:
            stat = path.stat()
            last_modified = datetime.fromtimestamp(stat.st_mtime)
            days_old = (datetime.now() - last_modified).days
            
            if days_old > 365:  # Mais de 1 ano
                result['confidence'] += 0.3
                result['reason'] += f"Não modificado há {days_old} dias. "
                
        except Exception:
            pass
        
        # Verificar padrões de arquivos obsoletos
        obsolete_patterns = {
            '.babelrc': 'Babel config - verificar se ainda usa Babel',
            'bower.json': 'Bower está descontinuado - migrar para npm/yarn',
            'gulpfile.js': 'Gulp - verificar se ainda usa Gulp',
            'webpack.config.js': 'Webpack - verificar se configuração está atualizada'
        }
        
        filename = path.name.lower()
        for pattern, reason in obsolete_patterns.items():
            if pattern in filename:
                result['is_obsolete'] = True
                result['confidence'] += 0.4
                result['reason'] += reason + ". "
                result['action'] = "Verificar se ainda é necessário"
                break
        
        # Verificar arquivos de configuração duplicados
        if self._has_duplicate_config(file_path):
            result['is_obsolete'] = True
            result['confidence'] += 0.5
            result['reason'] += "Configuração duplicada encontrada. "
            result['action'] = "Consolidar configurações duplicadas"
        
        # Se não foi marcado como obsoleto mas tem baixa confiança, não reportar
        if not result['is_obsolete'] and result['confidence'] < 0.3:
            result['confidence'] = 0.0
            
        return result
    
    def _has_duplicate_config(self, file_path: str) -> bool:
        """Verifica se existe configuração duplicada."""
        path = Path(file_path)
        base_name = path.stem
        
        # Procurar por arquivos similares
        similar_files = []
        for config_file in self.config_files:
            config_path = Path(config_file)
            if (config_path != path and 
                config_path.parent == path.parent and
                base_name in config_path.stem):
                similar_files.append(config_file)
                
        return len(similar_files) > 0


class ObsolescenceDetector:
    """Detector principal de obsolescência funcional."""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.logger = logging.getLogger(__name__)
        self.temporal_analyzer = TemporalUsageAnalyzer(project_root)
        self.dead_code_detector = DeadCodeDetector(project_root)
        self.obsolescence_threshold = 0.7  # Score acima de 0.7 indica alta probabilidade de obsolescência
        self.confidence_threshold = 0.8    # Confiança mínima para sugerir remoção
        self.replacement_patterns = self._load_replacement_patterns()
        self.project_structure = self._analyze_project_structure()
        
    def analyze_project_obsolescence(self, file_paths: List[str] = None) -> List[ObsolescenceReport]:
        """
        Analisa obsolescência em todo o projeto.
        
        Args:
            file_paths: Lista específica de arquivos (opcional)
            
        Returns:
            Lista de relatórios de obsolescência
        """
        if file_paths is None:
            file_paths = self._discover_project_files()
            
        self.logger.info(f"Iniciando análise de obsolescência para {len(file_paths)} arquivos")
        
        # Fase 1: Análise temporal e de uso
        self.temporal_analyzer.analyze_temporal_patterns(file_paths)
        self.temporal_analyzer.build_dependency_graph(file_paths)
        self.temporal_analyzer.calculate_usage_metrics()
        
        # Fase 2: Detecção de obsolescência
        reports = []
        for file_path in file_paths:
            report = self._analyze_file_obsolescence(file_path)
            if report and report.obsolescence_score > 0.3:  # Só incluir se houver alguma indicação
                reports.append(report)
                
        # Ordenar por score de obsolescência
        reports.sort(key=lambda r: r.obsolescence_score, reverse=True)
        
        return reports
    
    def _discover_project_files(self) -> List[str]:
        """Descobre arquivos do projeto para análise."""
        file_extensions = {'.py', '.md', '.txt', '.json', '.yaml', '.yml', '.rst'}
        exclude_patterns = {
            '__pycache__', '.git', '.venv', 'venv', 'node_modules', 
            '.pytest_cache', '.mypy_cache', 'dist', 'build'
        }
        
        files = []
        for root, dirs, filenames in os.walk(self.project_root):
            # Filtrar diretórios excluídos
            dirs[:] = [d for d in dirs if d not in exclude_patterns]
            
            for filename in filenames:
                if Path(filename).suffix in file_extensions:
                    files.append(str(Path(root) / filename))
                    
        return files
    
    def _analyze_file_obsolescence(self, file_path: str) -> Optional[ObsolescenceReport]:
        """Analisa obsolescência de um arquivo específico."""
        usage_pattern = self.temporal_analyzer.usage_patterns.get(file_path)
        if not usage_pattern:
            return None
            
        report = ObsolescenceReport(file_path=file_path, obsolescence_score=0.0, confidence_level=0.0)
        
        # Critério 1: Tempo desde última modificação
        now = datetime.now()
        days_since_modified = (now - usage_pattern.last_modified).days
        
        if days_since_modified > 365:  # Mais de 1 ano
            report.obsolescence_score += 0.4
            report.reasons.append(f"Não modificado há {days_since_modified} dias")
            report.confidence_level += 0.3
        elif days_since_modified > 180:  # Mais de 6 meses
            report.obsolescence_score += 0.2
            report.reasons.append(f"Não modificado há {days_since_modified} dias")
            report.confidence_level += 0.1
            
        # Critério 2: Falta de referências
        if usage_pattern.reference_count == 0:
            report.obsolescence_score += 0.3
            report.reasons.append("Nenhuma referência encontrada")
            report.confidence_level += 0.2
        elif usage_pattern.reference_count < 2:
            report.obsolescence_score += 0.1
            report.reasons.append(f"Poucas referências ({usage_pattern.reference_count})")
            
        # Critério 3: Baixa frequência de uso
        if usage_pattern.usage_frequency < 0.1:
            report.obsolescence_score += 0.2
            report.reasons.append("Baixa frequência de uso")
            report.confidence_level += 0.1
            
        # Critério 4: Arquivos de teste ou exemplo órfãos
        if self._is_orphaned_test_or_example(file_path):
            report.obsolescence_score += 0.3
            report.reasons.append("Arquivo de teste ou exemplo órfão")
            report.confidence_level += 0.2
            
        # Normalizar scores
        report.obsolescence_score = min(1.0, report.obsolescence_score)
        report.confidence_level = min(1.0, report.confidence_level)
        
        # Gerar sugestões de ação
        self._generate_action_suggestions(report)
        
        return report
    
    def detect_dead_code_comprehensive(self, file_paths: List[str] = None) -> Dict[str, List[Any]]:
        """
        Executa detecção abrangente de código morto e obsolescência.
        
        Args:
            file_paths: Lista específica de arquivos (opcional)
            
        Returns:
            Dicionário com relatórios de obsolescência e código morto
        """
        if file_paths is None:
            file_paths = self._discover_project_files()
            
        self.logger.info("Executando análise abrangente de obsolescência e código morto")
        
        # Análise de obsolescência temporal
        obsolescence_reports = self.analyze_project_obsolescence(file_paths)
        
        # Detecção de código morto
        dead_code_reports = self.dead_code_detector.detect_dead_code(file_paths)
        
        return {
            'obsolescence_reports': [report.to_dict() for report in obsolescence_reports],
            'dead_code_reports': [report.to_dict() for report in dead_code_reports],
            'summary': {
                'total_files_analyzed': len(file_paths),
                'obsolete_files_found': len(obsolescence_reports),
                'dead_code_items_found': len(dead_code_reports),
                'high_confidence_removals': len([
                    r for r in dead_code_reports if r.confidence_score >= 0.8
                ]),
                'analysis_timestamp': datetime.now().isoformat()
            }
        }
    
    def _is_orphaned_test_or_example(self, file_path: str) -> bool:
        """Verifica se é um arquivo de teste ou exemplo órfão."""
        path = Path(file_path)
        name_lower = path.name.lower()
        
        # Identificar arquivos de teste/exemplo
        test_indicators = ['test_', '_test', 'example_', '_example', 'demo_', '_demo']
        is_test_or_example = any(indicator in name_lower for indicator in test_indicators)
        
        if not is_test_or_example:
            return False
            
        # Verificar se o arquivo principal correspondente existe
        usage_pattern = self.temporal_analyzer.usage_patterns.get(file_path)
        if usage_pattern and usage_pattern.reference_count == 0:
            return True
            
        return False
    
    def _generate_action_suggestions(self, report: ObsolescenceReport):
        """Gera sugestões de ação baseadas no score de obsolescência."""
        if report.obsolescence_score >= 0.8 and report.confidence_level >= 0.8:
            report.suggested_actions.append("Considerar remoção imediata")
            report.suggested_actions.append("Fazer backup antes da remoção")
        elif report.obsolescence_score >= 0.6:
            report.suggested_actions.append("Marcar para revisão")
            report.suggested_actions.append("Verificar se ainda é necessário")
        elif report.obsolescence_score >= 0.4:
            report.suggested_actions.append("Monitorar uso futuro")
            report.suggested_actions.append("Considerar refatoração")
        else:
            report.suggested_actions.append("Manter sob observação")
            
        # Análise de impacto detalhada
        self._generate_detailed_impact_analysis(report)
        
        # Gerar sugestões de substituição
        self._generate_replacement_suggestions(report)
    
    def _load_replacement_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Carrega padrões de substituição para componentes obsoletos."""
        return {
            # Padrões de arquivos Python
            'python': {
                'patterns': {
                    r'.*_legacy\.py$': {
                        'replacement': 'Versão moderna do mesmo módulo',
                        'confidence': 0.8,
                        'action': 'Migrar para implementação atual'
                    },
                    r'.*_old\.py$': {
                        'replacement': 'Versão atualizada do módulo',
                        'confidence': 0.9,
                        'action': 'Substituir por versão atual'
                    },
                    r'.*_deprecated\.py$': {
                        'replacement': 'Implementação recomendada atual',
                        'confidence': 0.95,
                        'action': 'Remover e usar alternativa recomendada'
                    }
                }
            },
            # Padrões de configuração
            'config': {
                'patterns': {
                    r'.*\.babelrc$': {
                        'replacement': 'babel.config.js ou package.json',
                        'confidence': 0.7,
                        'action': 'Migrar configuração para formato atual'
                    },
                    r'bower\.json$': {
                        'replacement': 'package.json com npm/yarn',
                        'confidence': 0.9,
                        'action': 'Migrar dependências para npm/yarn'
                    }
                }
            },
            # Padrões de documentação
            'documentation': {
                'patterns': {
                    r'.*_backup\.md$': {
                        'replacement': 'Versão principal do documento',
                        'confidence': 0.8,
                        'action': 'Consolidar com documento principal'
                    },
                    r'.*_draft\.md$': {
                        'replacement': 'Versão final do documento',
                        'confidence': 0.6,
                        'action': 'Finalizar ou remover rascunho'
                    }
                }
            }
        }
    
    def _analyze_project_structure(self) -> Dict[str, Any]:
        """Analisa estrutura do projeto para identificar padrões."""
        structure = {
            'main_modules': set(),
            'test_directories': set(),
            'config_files': set(),
            'documentation_dirs': set(),
            'version_patterns': defaultdict(list)
        }
        
        try:
            for root, dirs, files in os.walk(self.project_root):
                root_path = Path(root)
                
                # Identificar diretórios de teste
                if any(test_dir in root_path.name.lower() for test_dir in ['test', 'tests', 'testing']):
                    structure['test_directories'].add(str(root_path))
                
                # Identificar diretórios de documentação
                if any(doc_dir in root_path.name.lower() for doc_dir in ['doc', 'docs', 'documentation']):
                    structure['documentation_dirs'].add(str(root_path))
                
                for file in files:
                    file_path = root_path / file
                    
                    # Identificar módulos principais
                    if file.endswith('.py') and not file.startswith('test_'):
                        structure['main_modules'].add(str(file_path))
                    
                    # Identificar arquivos de configuração
                    if any(file.endswith(ext) for ext in ['.json', '.yaml', '.yml', '.toml', '.cfg']):
                        structure['config_files'].add(str(file_path))
                    
                    # Identificar padrões de versão
                    version_match = re.search(r'(.+)_v(\d+)\.(\w+)$', file)
                    if version_match:
                        base_name, version, ext = version_match.groups()
                        structure['version_patterns'][f"{base_name}.{ext}"].append({
                            'file': str(file_path),
                            'version': int(version)
                        })
        
        except Exception as e:
            self.logger.warning(f"Erro ao analisar estrutura do projeto: {e}")
        
        return structure
    
    def _generate_detailed_impact_analysis(self, report: ObsolescenceReport):
        """Gera análise de impacto detalhada para remoção."""
        usage_pattern = self.temporal_analyzer.usage_patterns.get(report.file_path)
        if not usage_pattern:
            return
        
        impact = {
            'direct_dependencies': usage_pattern.reference_count,
            'imported_modules': usage_pattern.import_count,
            'risk_assessment': self._calculate_risk_level(usage_pattern),
            'affected_components': [],
            'migration_complexity': 'low',
            'estimated_effort_hours': 0
        }
        
        # Identificar componentes afetados
        reverse_deps = self.temporal_analyzer.reverse_dependencies.get(report.file_path, set())
        for dep_file in reverse_deps:
            component_info = {
                'file': dep_file,
                'type': self._classify_component_type(dep_file),
                'modification_required': True
            }
            impact['affected_components'].append(component_info)
        
        # Calcular complexidade de migração
        if usage_pattern.reference_count > 10:
            impact['migration_complexity'] = 'high'
            impact['estimated_effort_hours'] = usage_pattern.reference_count * 2
        elif usage_pattern.reference_count > 3:
            impact['migration_complexity'] = 'medium'
            impact['estimated_effort_hours'] = usage_pattern.reference_count * 1
        else:
            impact['migration_complexity'] = 'low'
            impact['estimated_effort_hours'] = max(1, usage_pattern.reference_count * 0.5)
        
        # Análise de criticidade
        impact['criticality'] = self._assess_component_criticality(report.file_path)
        
        report.impact_analysis = impact
    
    def _calculate_risk_level(self, usage_pattern: UsagePattern) -> str:
        """Calcula nível de risco para remoção."""
        risk_score = 0
        
        # Fator de dependências
        if usage_pattern.reference_count > 10:
            risk_score += 3
        elif usage_pattern.reference_count > 3:
            risk_score += 2
        elif usage_pattern.reference_count > 0:
            risk_score += 1
        
        # Fator de frequência de uso
        if usage_pattern.usage_frequency > 0.8:
            risk_score += 2
        elif usage_pattern.usage_frequency > 0.5:
            risk_score += 1
        
        # Fator de score de dependência
        if usage_pattern.dependency_score > 0.7:
            risk_score += 2
        elif usage_pattern.dependency_score > 0.3:
            risk_score += 1
        
        if risk_score >= 5:
            return 'high'
        elif risk_score >= 3:
            return 'medium'
        else:
            return 'low'
    
    def _classify_component_type(self, file_path: str) -> str:
        """Classifica o tipo de componente."""
        path = Path(file_path)
        
        if 'test' in path.name.lower() or 'test' in str(path.parent).lower():
            return 'test'
        elif path.suffix == '.py':
            return 'module'
        elif path.suffix in ['.md', '.rst', '.txt']:
            return 'documentation'
        elif path.suffix in ['.json', '.yaml', '.yml', '.toml']:
            return 'configuration'
        else:
            return 'other'
    
    def _assess_component_criticality(self, file_path: str) -> str:
        """Avalia criticidade do componente."""
        path = Path(file_path)
        
        # Arquivos críticos
        critical_patterns = [
            r'main\.py$', r'__init__\.py$', r'setup\.py$', r'app\.py$',
            r'server\.py$', r'config\.py$', r'settings\.py$'
        ]
        
        for pattern in critical_patterns:
            if re.search(pattern, path.name):
                return 'critical'
        
        # Arquivos importantes
        important_patterns = [
            r'.*_core\.py$', r'.*_base\.py$', r'.*_main\.py$',
            r'requirements\.txt$', r'pyproject\.toml$'
        ]
        
        for pattern in important_patterns:
            if re.search(pattern, path.name):
                return 'important'
        
        return 'normal'
    
    def _generate_replacement_suggestions(self, report: ObsolescenceReport):
        """Gera sugestões de substituição para componentes obsoletos."""
        file_path = report.file_path
        path = Path(file_path)
        
        suggestions = []
        
        # Verificar padrões de substituição conhecidos
        for category, patterns_data in self.replacement_patterns.items():
            for pattern, replacement_info in patterns_data['patterns'].items():
                if re.search(pattern, str(path)):
                    suggestions.append({
                        'type': 'pattern_match',
                        'replacement': replacement_info['replacement'],
                        'confidence': replacement_info['confidence'],
                        'action': replacement_info['action']
                    })
        
        # Procurar por versões mais recentes do mesmo arquivo
        version_suggestions = self._find_newer_versions(file_path)
        suggestions.extend(version_suggestions)
        
        # Procurar por arquivos similares mais recentes
        similar_suggestions = self._find_similar_newer_files(file_path)
        suggestions.extend(similar_suggestions)
        
        # Sugestões baseadas na estrutura do projeto
        structural_suggestions = self._generate_structural_suggestions(file_path)
        suggestions.extend(structural_suggestions)
        
        # Ordenar por confiança
        suggestions.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        
        # Converter para formato de string para o relatório
        report.replacement_suggestions = [
            f"{s['replacement']} (confiança: {s.get('confidence', 0):.1f})"
            for s in suggestions[:3]  # Top 3 sugestões
        ]
    
    def _find_newer_versions(self, file_path: str) -> List[Dict[str, Any]]:
        """Encontra versões mais recentes do mesmo arquivo."""
        suggestions = []
        path = Path(file_path)
        base_name = path.stem
        
        # Procurar por padrões de versão
        version_patterns = self.project_structure['version_patterns']
        
        for pattern_key, versions in version_patterns.items():
            if base_name in pattern_key:
                # Encontrar versão mais recente
                latest_version = max(versions, key=lambda x: x['version'])
                if latest_version['file'] != file_path:
                    suggestions.append({
                        'type': 'newer_version',
                        'replacement': f"Versão {latest_version['version']} em {latest_version['file']}",
                        'confidence': 0.9,
                        'action': f"Migrar para versão {latest_version['version']}"
                    })
        
        return suggestions
    
    def _find_similar_newer_files(self, file_path: str) -> List[Dict[str, Any]]:
        """Encontra arquivos similares mais recentes."""
        suggestions = []
        path = Path(file_path)
        usage_pattern = self.temporal_analyzer.usage_patterns.get(file_path)
        
        if not usage_pattern:
            return suggestions
        
        # Procurar arquivos com nomes similares mas mais recentes
        for other_path, other_pattern in self.temporal_analyzer.usage_patterns.items():
            if other_path == file_path:
                continue
            
            other_file = Path(other_path)
            
            # Verificar similaridade de nome
            similarity = self._calculate_name_similarity(path.stem, other_file.stem)
            
            if (similarity > 0.7 and 
                other_pattern.last_modified > usage_pattern.last_modified and
                other_pattern.usage_frequency > usage_pattern.usage_frequency):
                
                suggestions.append({
                    'type': 'similar_newer',
                    'replacement': f"Arquivo similar mais recente: {other_path}",
                    'confidence': similarity * 0.8,
                    'action': f"Considerar migração para {other_file.name}"
                })
        
        return suggestions
    
    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """Calcula similaridade entre nomes de arquivos."""
        # Implementação simples usando conjuntos de caracteres
        set1 = set(name1.lower())
        set2 = set(name2.lower())
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def _generate_structural_suggestions(self, file_path: str) -> List[Dict[str, Any]]:
        """Gera sugestões baseadas na estrutura do projeto."""
        suggestions = []
        path = Path(file_path)
        
        # Sugestões para arquivos de teste órfãos
        if self._classify_component_type(file_path) == 'test':
            main_file = self._find_corresponding_main_file(file_path)
            if main_file:
                suggestions.append({
                    'type': 'test_consolidation',
                    'replacement': f"Consolidar com testes de {main_file}",
                    'confidence': 0.7,
                    'action': "Mover testes para arquivo principal de testes"
                })
        
        # Sugestões para documentação fragmentada
        if self._classify_component_type(file_path) == 'documentation':
            main_doc = self._find_main_documentation_file(file_path)
            if main_doc:
                suggestions.append({
                    'type': 'doc_consolidation',
                    'replacement': f"Consolidar com {main_doc}",
                    'confidence': 0.6,
                    'action': "Mover conteúdo para documento principal"
                })
        
        return suggestions
    
    def _find_corresponding_main_file(self, test_file_path: str) -> Optional[str]:
        """Encontra arquivo principal correspondente a um arquivo de teste."""
        test_path = Path(test_file_path)
        test_name = test_path.stem
        
        # Remover prefixos/sufixos de teste
        main_name = test_name.replace('test_', '').replace('_test', '')
        
        # Procurar arquivo principal
        for main_file in self.project_structure['main_modules']:
            main_path = Path(main_file)
            if main_path.stem == main_name:
                return main_file
        
        return None
    
    def _find_main_documentation_file(self, doc_file_path: str) -> Optional[str]:
        """Encontra arquivo principal de documentação."""
        doc_path = Path(doc_file_path)
        
        # Procurar README ou index na mesma pasta
        parent_dir = doc_path.parent
        main_docs = ['README.md', 'index.md', 'README.rst', 'index.rst']
        
        for main_doc in main_docs:
            main_path = parent_dir / main_doc
            if main_path.exists() and str(main_path) != doc_file_path:
                return str(main_path)
        
        return None
    
    def generate_comprehensive_obsolescence_report(self, output_path: str = None) -> Dict[str, Any]:
        """
        Gera relatório abrangente de obsolescência com scoring de confiança.
        
        Args:
            output_path: Caminho para salvar o relatório (opcional)
            
        Returns:
            Relatório completo de obsolescência
        """
        self.logger.info("Gerando relatório abrangente de obsolescência")
        
        # Executar análise completa
        file_paths = self._discover_project_files()
        obsolescence_reports = self.analyze_project_obsolescence(file_paths)
        dead_code_analysis = self.detect_dead_code_comprehensive(file_paths)
        
        # Categorizar por nível de confiança
        high_confidence = [r for r in obsolescence_reports if r.confidence_level >= 0.8]
        medium_confidence = [r for r in obsolescence_reports if 0.5 <= r.confidence_level < 0.8]
        low_confidence = [r for r in obsolescence_reports if r.confidence_level < 0.5]
        
        # Estatísticas de impacto
        total_files_for_removal = len([r for r in obsolescence_reports if r.obsolescence_score >= 0.7])
        total_effort_hours = sum(
            r.impact_analysis.get('estimated_effort_hours', 0) 
            for r in obsolescence_reports 
            if r.impact_analysis
        )
        
        report = {
            'metadata': {
                'analysis_timestamp': datetime.now().isoformat(),
                'project_root': str(self.project_root),
                'total_files_analyzed': len(file_paths),
                'analysis_version': '1.0'
            },
            'summary': {
                'obsolete_files_found': len(obsolescence_reports),
                'high_confidence_removals': len(high_confidence),
                'medium_confidence_removals': len(medium_confidence),
                'low_confidence_removals': len(low_confidence),
                'dead_code_items': len(dead_code_analysis['dead_code_reports']),
                'total_files_for_removal': total_files_for_removal,
                'estimated_cleanup_effort_hours': total_effort_hours
            },
            'confidence_categories': {
                'high_confidence': [r.to_dict() for r in high_confidence],
                'medium_confidence': [r.to_dict() for r in medium_confidence],
                'low_confidence': [r.to_dict() for r in low_confidence]
            },
            'dead_code_analysis': dead_code_analysis,
            'recommendations': self._generate_cleanup_recommendations(obsolescence_reports),
            'risk_assessment': self._generate_risk_assessment(obsolescence_reports)
        }
        
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Relatório salvo em: {output_path}")
        
        return report
    
    def _generate_cleanup_recommendations(self, reports: List[ObsolescenceReport]) -> List[Dict[str, Any]]:
        """Gera recomendações priorizadas de limpeza."""
        recommendations = []
        
        # Agrupar por tipo de ação
        immediate_removals = [r for r in reports if r.confidence_level >= 0.9 and r.obsolescence_score >= 0.8]
        review_candidates = [r for r in reports if 0.6 <= r.confidence_level < 0.9]
        monitoring_items = [r for r in reports if r.confidence_level < 0.6]
        
        if immediate_removals:
            recommendations.append({
                'priority': 'high',
                'action': 'immediate_removal',
                'description': f'Remover {len(immediate_removals)} arquivos com alta confiança de obsolescência',
                'files': [r.file_path for r in immediate_removals[:10]],  # Top 10
                'estimated_effort': sum(r.impact_analysis.get('estimated_effort_hours', 1) for r in immediate_removals)
            })
        
        if review_candidates:
            recommendations.append({
                'priority': 'medium',
                'action': 'manual_review',
                'description': f'Revisar manualmente {len(review_candidates)} arquivos candidatos',
                'files': [r.file_path for r in review_candidates[:10]],
                'estimated_effort': len(review_candidates) * 0.5  # 30 min por arquivo
            })
        
        if monitoring_items:
            recommendations.append({
                'priority': 'low',
                'action': 'monitor',
                'description': f'Monitorar {len(monitoring_items)} arquivos com baixa confiança',
                'files': [r.file_path for r in monitoring_items[:5]],
                'estimated_effort': 1  # Revisão periódica
            })
        
        return recommendations
    
    def _generate_risk_assessment(self, reports: List[ObsolescenceReport]) -> Dict[str, Any]:
        """Gera avaliação de risco para o processo de limpeza."""
        high_risk_files = [r for r in reports if r.impact_analysis.get('risk_assessment') == 'high']
        critical_components = [r for r in reports if r.impact_analysis.get('criticality') == 'critical']
        
        return {
            'overall_risk_level': 'high' if critical_components else 'medium' if high_risk_files else 'low',
            'high_risk_files_count': len(high_risk_files),
            'critical_components_count': len(critical_components),
            'mitigation_strategies': [
                'Criar backup completo antes de iniciar limpeza',
                'Executar testes automatizados após cada remoção',
                'Implementar remoções em batches pequenos',
                'Manter log detalhado de todas as mudanças',
                'Ter plano de rollback preparado'
            ],
            'recommended_approach': 'incremental' if high_risk_files or critical_components else 'batch'
        }
"""
ScriptDiscovery - Descoberta de Scripts Python

Componente responsável pela descoberta recursiva de scripts Python no projeto.
Implementa filtros de exclusão para diretórios padrão e suporte para patterns customizados.
"""

from pathlib import Path
from typing import List, Set
import fnmatch


class ScriptDiscovery:
    """
    Descobre scripts Python recursivamente em um diretório.
    
    Attributes:
        DEFAULT_EXCLUDE_DIRS: Lista de diretórios padrão a excluir
    """
    
    DEFAULT_EXCLUDE_DIRS = {
        '__pycache__',
        '.git',
        'venv',
        'env',
        '.venv',
        '.env',
        'build',
        'dist',
        '.pytest_cache',
        '.tox',
        '.eggs',
        '*.egg-info',
        'node_modules',
        '.mypy_cache',
        '.ruff_cache',
    }
    
    def __init__(self, exclude_dirs: List[str] = None, exclude_patterns: List[str] = None):
        """
        Inicializa o ScriptDiscovery.
        
        Args:
            exclude_dirs: Lista adicional de diretórios a excluir (além dos padrão)
            exclude_patterns: Lista de patterns glob para exclusão customizada
        """
        self.exclude_dirs = self.DEFAULT_EXCLUDE_DIRS.copy()
        if exclude_dirs:
            self.exclude_dirs.update(exclude_dirs)
        
        self.exclude_patterns = exclude_patterns or []
    
    def discover(self, root_dir: Path | str) -> List[Path]:
        """
        Descobre todos os scripts Python recursivamente no diretório raiz.
        
        Args:
            root_dir: Diretório raiz para iniciar a busca
            
        Returns:
            Lista ordenada de paths absolutos de scripts Python descobertos
            
        Raises:
            ValueError: Se o diretório raiz não existe ou não é um diretório
        """
        root_path = Path(root_dir).resolve()
        
        if not root_path.exists():
            raise ValueError(f"Diretório raiz não existe: {root_path}")
        
        if not root_path.is_dir():
            raise ValueError(f"Caminho não é um diretório: {root_path}")
        
        discovered_scripts = []
        
        # Usar rglob para escaneamento recursivo
        for py_file in root_path.rglob('*.py'):
            # Verificar se deve ser excluído
            if not self.should_exclude(py_file):
                # Verificar se é realmente um arquivo Python válido
                if self.is_python_file(py_file):
                    discovered_scripts.append(py_file.resolve())
        
        # Retornar lista ordenada de paths absolutos
        return sorted(discovered_scripts)
    
    def is_python_file(self, path: Path) -> bool:
        """
        Verifica se o arquivo é um script Python válido.
        
        Args:
            path: Caminho do arquivo a verificar
            
        Returns:
            True se é um arquivo Python válido, False caso contrário
        """
        # Verificar extensão .py
        if path.suffix != '.py':
            return False
        
        # Verificar se é um arquivo (não diretório)
        if not path.is_file():
            return False
        
        # Verificar se o arquivo pode ser lido
        try:
            path.stat()
            return True
        except (OSError, PermissionError):
            return False
    
    def should_exclude(self, path: Path) -> bool:
        """
        Verifica se o caminho deve ser excluído baseado nos filtros configurados.
        
        Args:
            path: Caminho a verificar
            
        Returns:
            True se deve ser excluído, False caso contrário
        """
        # Verificar se algum componente do path está na lista de exclusão
        for part in path.parts:
            # Verificar exclusão exata
            if part in self.exclude_dirs:
                return True
            
            # Verificar patterns glob
            for pattern in self.exclude_dirs:
                if '*' in pattern and fnmatch.fnmatch(part, pattern):
                    return True
        
        # Verificar patterns customizados
        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(str(path), pattern):
                return True
            
            # Também verificar contra o nome do arquivo
            if fnmatch.fnmatch(path.name, pattern):
                return True
        
        return False
    
    def get_exclude_dirs(self) -> Set[str]:
        """
        Retorna o conjunto de diretórios configurados para exclusão.
        
        Returns:
            Conjunto de nomes de diretórios a excluir
        """
        return self.exclude_dirs.copy()
    
    def add_exclude_dir(self, dir_name: str) -> None:
        """
        Adiciona um diretório à lista de exclusão.
        
        Args:
            dir_name: Nome do diretório a excluir
        """
        self.exclude_dirs.add(dir_name)
    
    def add_exclude_pattern(self, pattern: str) -> None:
        """
        Adiciona um pattern de exclusão customizado.
        
        Args:
            pattern: Pattern glob para exclusão
        """
        if pattern not in self.exclude_patterns:
            self.exclude_patterns.append(pattern)
    
    def remove_exclude_dir(self, dir_name: str) -> None:
        """
        Remove um diretório da lista de exclusão.
        
        Args:
            dir_name: Nome do diretório a remover
        """
        self.exclude_dirs.discard(dir_name)
    
    def clear_custom_excludes(self) -> None:
        """
        Remove todas as exclusões customizadas, mantendo apenas as padrão.
        """
        self.exclude_dirs = self.DEFAULT_EXCLUDE_DIRS.copy()
        self.exclude_patterns = []

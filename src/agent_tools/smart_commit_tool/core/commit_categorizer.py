"""
CommitCategorizer - Categorização de mudanças em commits

Este módulo categoriza mudanças em arquivos por tipo de commit e agrupa
mudanças relacionadas para criar commits coesos e bem organizados.
"""

import re
from pathlib import Path
from typing import Dict, List

from ..models import FileChange, ChangeType, CommitType, CommitGroup


class CategorizationConfig:
    """
    Configuração para regras de categorização.
    
    Define padrões de arquivos e diretórios para cada tipo de commit.
    """
    
    def __init__(self):
        # Regras por extensão de arquivo
        self.extension_rules = {
            # Documentação
            '.md': CommitType.DOCS,
            '.rst': CommitType.DOCS,
            '.txt': CommitType.DOCS,
            '.pdf': CommitType.DOCS,
            
            # Configuração
            '.json': CommitType.CHORE,
            '.yaml': CommitType.CHORE,
            '.yml': CommitType.CHORE,
            '.toml': CommitType.CHORE,
            '.ini': CommitType.CHORE,
            '.cfg': CommitType.CHORE,
            '.conf': CommitType.CHORE,
            '.config': CommitType.CHORE,
            
            # Ignorar arquivos especiais
            '.gitignore': CommitType.CHORE,
            '.dockerignore': CommitType.CHORE,
        }
        
        # Regras por padrão de diretório
        self.directory_rules = {
            'docs/': CommitType.DOCS,
            'doc/': CommitType.DOCS,
            'documentation/': CommitType.DOCS,
            
            'tests/': CommitType.TEST,
            'test/': CommitType.TEST,
            '__tests__/': CommitType.TEST,
            'spec/': CommitType.TEST,
            'specs/': CommitType.TEST,
            
            '.github/': CommitType.CHORE,
            '.gitlab/': CommitType.CHORE,
            'ci/': CommitType.CHORE,
            '.circleci/': CommitType.CHORE,
        }
        
        # Regras por padrão de nome de arquivo
        self.filename_patterns = {
            r'^test_.*\.py$': CommitType.TEST,
            r'.*_test\.py$': CommitType.TEST,
            r'.*\.test\.(js|ts|jsx|tsx)$': CommitType.TEST,
            r'.*\.spec\.(js|ts|jsx|tsx)$': CommitType.TEST,
            r'^README.*': CommitType.DOCS,
            r'^LICENSE.*': CommitType.DOCS,
            r'^CHANGELOG.*': CommitType.DOCS,
            r'^CONTRIBUTING.*': CommitType.DOCS,
            r'Dockerfile.*': CommitType.CHORE,
            r'docker-compose.*': CommitType.CHORE,
        }
        
        # Regras customizadas (podem ser adicionadas)
        self.custom_rules = {}
    
    def add_custom_rule(self, pattern: str, commit_type: CommitType):
        """Adiciona regra customizada de categorização."""
        self.custom_rules[pattern] = commit_type


class CommitCategorizer:
    """
    Categorizador de mudanças em commits.
    
    Analisa arquivos modificados e os categoriza por tipo de commit,
    agrupando mudanças relacionadas.
    """
    
    def __init__(self, config: CategorizationConfig = None):
        """
        Inicializa o categorizador.
        
        Args:
            config: Configuração de categorização (usa padrão se None)
        """
        self.config = config or CategorizationConfig()
    
    def categorize(self, changes: List[FileChange]) -> Dict[CommitType, List[FileChange]]:
        """
        Categoriza mudanças por tipo de commit.
        
        Args:
            changes: Lista de mudanças de arquivos
            
        Returns:
            Dict[CommitType, List[FileChange]]: Mudanças agrupadas por tipo
        """
        categorized = {commit_type: [] for commit_type in CommitType}
        
        for file_change in changes:
            commit_type = self.analyze_file(file_change)
            categorized[commit_type].append(file_change)
        
        # Remover categorias vazias
        return {k: v for k, v in categorized.items() if v}
    
    def analyze_file(self, file_change: FileChange) -> CommitType:
        """
        Analisa um arquivo individual e retorna o tipo de commit.
        
        Args:
            file_change: Mudança de arquivo a analisar
            
        Returns:
            CommitType: Tipo de commit apropriado
        """
        path = Path(file_change.path)
        
        # 1. Verificar se é arquivo binário
        if file_change.is_binary:
            # Binários geralmente são assets ou dependências
            return CommitType.CHORE
        
        # 2. Verificar remoções/renomeações
        if file_change.change_type == ChangeType.DELETED:
            return CommitType.CLEANUP
        
        if file_change.change_type == ChangeType.RENAMED:
            return CommitType.REFACTOR
        
        # 3. Verificar padrões de nome de arquivo
        filename = path.name
        for pattern, commit_type in self.config.filename_patterns.items():
            if re.match(pattern, filename, re.IGNORECASE):
                return commit_type
        
        # 3.5. Verificar arquivos especiais (como .gitignore)
        if filename in ['.gitignore', '.dockerignore', '.npmignore', '.eslintignore']:
            return CommitType.CHORE
        
        # 4. Verificar extensão
        suffix = path.suffix
        if suffix in self.config.extension_rules:
            return self.config.extension_rules[suffix]
        
        # 5. Verificar diretório
        path_str = str(path).replace('\\', '/')
        for dir_pattern, commit_type in self.config.directory_rules.items():
            if dir_pattern in path_str:
                return commit_type
        
        # 6. Verificar regras customizadas
        for pattern, commit_type in self.config.custom_rules.items():
            if re.search(pattern, path_str):
                return commit_type
        
        # 7. Padrão: assumir que é feature (código novo/modificado)
        if file_change.change_type == ChangeType.ADDED:
            return CommitType.FEAT
        
        # Modificação de arquivo existente sem categoria específica
        return CommitType.FEAT
    
    def group_related_changes(
        self, 
        categorized: Dict[CommitType, List[FileChange]]
    ) -> List[CommitGroup]:
        """
        Agrupa mudanças relacionadas em CommitGroups.
        
        Mudanças são consideradas relacionadas se:
        - Estão no mesmo diretório
        - Testes e implementação do mesmo módulo
        - Mesmo tipo de commit
        
        Args:
            categorized: Mudanças categorizadas por tipo
            
        Returns:
            List[CommitGroup]: Lista de grupos de commits
        """
        groups = []
        
        for commit_type, files in categorized.items():
            if not files:
                continue
            
            # Agrupar por diretório
            by_directory = self._group_by_directory(files)
            
            for directory, dir_files in by_directory.items():
                # Verificar se há testes e implementação juntos
                test_files = [f for f in dir_files if self._is_test_file(f)]
                impl_files = [f for f in dir_files if not self._is_test_file(f)]
                
                if test_files and impl_files and commit_type == CommitType.FEAT:
                    # Agrupar testes com implementação
                    group = CommitGroup(
                        commit_type=CommitType.FEAT,
                        files=dir_files,
                        related_by='feature_with_tests',
                        priority=1  # Alta prioridade para features com testes
                    )
                    groups.append(group)
                else:
                    # Grupo normal por diretório
                    group = CommitGroup(
                        commit_type=commit_type,
                        files=dir_files,
                        related_by=f'directory:{directory}',
                        priority=self._calculate_priority(commit_type)
                    )
                    groups.append(group)
        
        # Ordenar por prioridade
        groups.sort(key=lambda g: g.priority, reverse=True)
        
        return groups
    
    def _group_by_directory(self, files: List[FileChange]) -> Dict[str, List[FileChange]]:
        """Agrupa arquivos por diretório."""
        by_dir = {}
        
        for file_change in files:
            directory = str(Path(file_change.path).parent)
            if directory not in by_dir:
                by_dir[directory] = []
            by_dir[directory].append(file_change)
        
        return by_dir
    
    def _is_test_file(self, file_change: FileChange) -> bool:
        """Verifica se é arquivo de teste."""
        path = file_change.path.lower()
        return (
            'test' in path or
            'spec' in path or
            path.startswith('test_') or
            path.endswith('_test.py') or
            '.test.' in path or
            '.spec.' in path
        )
    
    def _calculate_priority(self, commit_type: CommitType) -> int:
        """
        Calcula prioridade do commit baseado no tipo.
        
        Prioridades:
        - FIX: 5 (mais alta - bugs devem ser corrigidos primeiro)
        - FEAT: 4 (features novas)
        - REFACTOR: 3 (melhorias de código)
        - TEST: 2 (testes)
        - DOCS: 1 (documentação)
        - CHORE: 0 (tarefas de manutenção)
        """
        priority_map = {
            CommitType.FIX: 5,
            CommitType.FEAT: 4,
            CommitType.REFACTOR: 3,
            CommitType.TEST: 2,
            CommitType.DOCS: 1,
            CommitType.CHORE: 0,
            CommitType.CLEANUP: 0,
            CommitType.PERF: 4,
            CommitType.STYLE: 1,
        }
        
        return priority_map.get(commit_type, 0)
    
    def merge_groups(self, groups: List[CommitGroup], max_files_per_commit: int = 10) -> List[CommitGroup]:
        """
        Mescla grupos pequenos do mesmo tipo para evitar commits muito fragmentados.
        
        Args:
            groups: Lista de grupos de commits
            max_files_per_commit: Número máximo de arquivos por commit
            
        Returns:
            List[CommitGroup]: Grupos mesclados
        """
        merged = []
        by_type = {}
        
        # Agrupar por tipo de commit
        for group in groups:
            if group.commit_type not in by_type:
                by_type[group.commit_type] = []
            by_type[group.commit_type].append(group)
        
        # Mesclar grupos do mesmo tipo
        for commit_type, type_groups in by_type.items():
            current_files = []
            
            for group in type_groups:
                if len(current_files) + len(group.files) <= max_files_per_commit:
                    current_files.extend(group.files)
                else:
                    # Criar grupo mesclado
                    if current_files:
                        merged.append(CommitGroup(
                            commit_type=commit_type,
                            files=current_files,
                            related_by='merged',
                            priority=self._calculate_priority(commit_type)
                        ))
                    current_files = list(group.files)
            
            # Adicionar último grupo
            if current_files:
                merged.append(CommitGroup(
                    commit_type=commit_type,
                    files=current_files,
                    related_by='merged',
                    priority=self._calculate_priority(commit_type)
                ))
        
        # Reordenar por prioridade
        merged.sort(key=lambda g: g.priority, reverse=True)
        
        return merged

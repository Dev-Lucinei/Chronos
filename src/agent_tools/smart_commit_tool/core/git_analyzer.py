"""
GitAnalyzer - Análise de repositórios Git

Este módulo fornece funcionalidades para analisar repositórios Git,
identificar mudanças e extrair informações do histórico de commits.
"""

from datetime import datetime
from pathlib import Path
from typing import List

import git
from git import Repo, GitCommandError

from ..exceptions import GitError
from ..models import ChangeSet, CommitInfo, FileChange, ChangeType


class GitAnalyzer:
    """
    Analisador de repositórios Git.
    
    Fornece métodos para identificar mudanças, verificar o estado do repositório
    e extrair informações do histórico de commits.
    """
    
    def __init__(self, repo_path: str):
        """
        Inicializa o analisador com o caminho do repositório.
        
        Args:
            repo_path: Caminho para o repositório Git
            
        Raises:
            GitError: Se o caminho não for um repositório Git válido
        """
        self.repo_path = Path(repo_path).resolve()
        
        # Validar que é um repositório Git
        try:
            self.repo = Repo(self.repo_path)
        except git.exc.InvalidGitRepositoryError:
            raise GitError(f"'{self.repo_path}' não é um repositório Git válido")
        except git.exc.NoSuchPathError:
            raise GitError(f"Caminho não encontrado: '{self.repo_path}'")
        
        # Verificar se o repositório tem pelo menos um commit
        try:
            _ = self.repo.head.commit
        except ValueError:
            raise GitError("Repositório não possui commits. Faça um commit inicial primeiro.")
    
    def is_clean(self) -> bool:
        """
        Verifica se o working directory está limpo.
        
        Returns:
            bool: True se não há mudanças não commitadas, False caso contrário
        """
        try:
            # Verifica se há arquivos modificados, adicionados ou removidos
            return not self.repo.is_dirty(untracked_files=False)
        except GitCommandError as e:
            raise GitError(f"Erro ao verificar estado do repositório: {e}")
    
    def has_conflicts(self) -> bool:
        """
        Verifica se há conflitos de merge não resolvidos.
        
        Returns:
            bool: True se há conflitos, False caso contrário
        """
        try:
            # Verifica se há arquivos com conflitos de merge
            # Arquivos em conflito aparecem no index com múltiplos stages
            index = self.repo.index
            
            # Obter todos os entries do index
            entries = index.entries
            
            # Verificar se há entries com stage > 0 (indicando conflito)
            for entry_key in entries:
                stage = entry_key[1]  # O stage é o segundo elemento da tupla
                if stage > 0:
                    return True
            
            return False
        except GitCommandError as e:
            raise GitError(f"Erro ao verificar conflitos: {e}")
    
    def get_changes(self) -> ChangeSet:
        """
        Retorna todas as mudanças desde o último commit.
        
        Identifica arquivos modificados, adicionados, removidos, renomeados
        e não rastreados.
        
        Returns:
            ChangeSet: Conjunto completo de mudanças no repositório
            
        Raises:
            GitError: Se houver erro ao acessar o repositório
        """
        try:
            changeset = ChangeSet()
            
            # Obter arquivos modificados e adicionados no index
            # diff entre HEAD e index (staged changes)
            staged_diff = self.repo.index.diff(self.repo.head.commit)
            
            # diff entre index e working tree (unstaged changes)
            unstaged_diff = self.repo.index.diff(None)
            
            # Combinar ambos os diffs
            all_diffs = list(staged_diff) + list(unstaged_diff)
            
            # Processar cada diff
            processed_paths = set()
            
            for diff_item in all_diffs:
                # Evitar processar o mesmo arquivo duas vezes
                path = diff_item.a_path if diff_item.a_path else diff_item.b_path
                if path in processed_paths:
                    continue
                processed_paths.add(path)
                
                # Determinar o tipo de mudança
                if diff_item.change_type == 'A':
                    # Arquivo adicionado
                    file_change = self._create_file_change(
                        path, ChangeType.ADDED, diff_item
                    )
                    changeset.added.append(file_change)
                    
                elif diff_item.change_type == 'D':
                    # Arquivo removido
                    file_change = self._create_file_change(
                        path, ChangeType.DELETED, diff_item
                    )
                    changeset.deleted.append(file_change)
                    
                elif diff_item.change_type == 'R':
                    # Arquivo renomeado
                    old_path = diff_item.a_path
                    new_path = diff_item.b_path
                    changeset.renamed.append((old_path, new_path))
                    
                    # Também adicionar como FileChange
                    file_change = self._create_file_change(
                        new_path, ChangeType.RENAMED, diff_item
                    )
                    changeset.modified.append(file_change)
                    
                elif diff_item.change_type == 'M':
                    # Arquivo modificado
                    file_change = self._create_file_change(
                        path, ChangeType.MODIFIED, diff_item
                    )
                    changeset.modified.append(file_change)
            
            # Obter arquivos não rastreados (untracked)
            untracked_files = self.repo.untracked_files
            changeset.untracked = untracked_files
            
            return changeset
            
        except GitCommandError as e:
            raise GitError(f"Erro ao obter mudanças: {e}")
        except Exception as e:
            raise GitError(f"Erro inesperado ao analisar mudanças: {e}")
    
    def get_file_diff(self, file_path: str) -> str:
        """
        Retorna o diff de um arquivo específico.
        
        Args:
            file_path: Caminho do arquivo relativo à raiz do repositório
            
        Returns:
            str: Diff do arquivo em formato texto
            
        Raises:
            GitError: Se houver erro ao obter o diff
        """
        try:
            # Tentar obter diff staged primeiro
            staged_diff = self.repo.index.diff(self.repo.head.commit, paths=[file_path])
            
            if staged_diff:
                diff_item = staged_diff[0]
                return diff_item.diff.decode('utf-8', errors='replace')
            
            # Se não há diff staged, tentar unstaged
            unstaged_diff = self.repo.index.diff(None, paths=[file_path])
            
            if unstaged_diff:
                diff_item = unstaged_diff[0]
                return diff_item.diff.decode('utf-8', errors='replace')
            
            return ""
            
        except GitCommandError as e:
            raise GitError(f"Erro ao obter diff do arquivo '{file_path}': {e}")
        except Exception as e:
            raise GitError(f"Erro inesperado ao obter diff: {e}")
    
    def _create_file_change(
        self, 
        path: str, 
        change_type: ChangeType,
        diff_item
    ) -> FileChange:
        """
        Cria um objeto FileChange a partir de um diff item.
        
        Args:
            path: Caminho do arquivo
            change_type: Tipo de mudança
            diff_item: Item de diff do GitPython
            
        Returns:
            FileChange: Objeto representando a mudança no arquivo
        """
        # Determinar se é arquivo binário
        is_binary = False
        try:
            # GitPython marca arquivos binários
            if hasattr(diff_item, 'a_blob') and diff_item.a_blob:
                is_binary = diff_item.a_blob.mime_type.startswith('application/')
            elif hasattr(diff_item, 'b_blob') and diff_item.b_blob:
                is_binary = diff_item.b_blob.mime_type.startswith('application/')
        except Exception:
            # Se não conseguir determinar, assumir que não é binário
            pass
        
        # Obter tamanho do arquivo
        size = 0
        try:
            file_full_path = self.repo_path / path
            if file_full_path.exists():
                size = file_full_path.stat().st_size
        except Exception:
            pass
        
        # Obter diff (apenas para arquivos de texto)
        diff_text = None
        if not is_binary:
            try:
                if hasattr(diff_item, 'diff') and diff_item.diff:
                    diff_text = diff_item.diff.decode('utf-8', errors='replace')
            except Exception:
                pass
        
        return FileChange(
            path=path,
            change_type=change_type,
            diff=diff_text,
            is_binary=is_binary,
            size=size
        )
    
    def get_commit_history(self, limit: int = 50) -> List[CommitInfo]:
        """
        Retorna histórico de commits para análise de padrões.
        
        Extrai informações dos últimos N commits do repositório, incluindo
        hash, mensagem, autor, data e número de arquivos modificados.
        
        Args:
            limit: Número máximo de commits a retornar (padrão: 50)
            
        Returns:
            List[CommitInfo]: Lista de informações de commits
            
        Raises:
            GitError: Se houver erro ao acessar o histórico
        """
        try:
            commits_info = []
            
            # Iterar pelos commits do branch atual
            for commit in self.repo.iter_commits(max_count=limit):
                # Extrair informações do commit
                commit_info = CommitInfo(
                    hash=commit.hexsha,
                    message=commit.message.strip(),
                    author=commit.author.name,
                    date=datetime.fromtimestamp(commit.committed_date),
                    files_changed=len(commit.stats.files)
                )
                
                commits_info.append(commit_info)
            
            return commits_info
            
        except GitCommandError as e:
            raise GitError(f"Erro ao obter histórico de commits: {e}")
        except Exception as e:
            raise GitError(f"Erro inesperado ao analisar histórico: {e}")

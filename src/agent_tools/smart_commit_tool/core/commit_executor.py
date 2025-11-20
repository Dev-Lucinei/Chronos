"""
CommitExecutor - Execução de commits

Este módulo executa commits de forma segura e controlada,
com suporte a dry-run, rollback e execução em lote.
"""

import os
import time
from typing import List, Optional

from git import Repo, GitCommandError

from ..exceptions import GitError
from ..models import CommitPlan, CommitResult, BatchResult, CommitMessage


class CommitExecutor:
    """
    Executor de commits Git.
    
    Executa commits de forma segura com suporte a dry-run e rollback.
    """
    
    def __init__(self, repo_path: str, dry_run: bool = False):
        """
        Inicializa o executor.
        
        Args:
            repo_path: Caminho do repositório Git
            dry_run: Se True, simula execução sem fazer commits reais
        """
        self.repo_path = repo_path
        self.dry_run = dry_run
        
        try:
            self.repo = Repo(repo_path)
        except Exception as e:
            raise GitError(f"Erro ao acessar repositório: {e}")
    
    def stage_files(self, file_paths: List[str]) -> None:
        """
        Adiciona arquivos ao staging area.
        
        Args:
            file_paths: Lista de caminhos de arquivos a adicionar
            
        Raises:
            GitError: Se houver erro ao adicionar arquivos
        """
        if self.dry_run:
            return
        
        try:
            # Separar arquivos existentes de deletados
            existing_files = []
            deleted_files = []
            
            for file_path in file_paths:
                full_path = os.path.join(self.repo_path, file_path)
                if os.path.exists(full_path):
                    existing_files.append(file_path)
                else:
                    deleted_files.append(file_path)
            
            # Adicionar arquivos existentes
            if existing_files:
                self.repo.index.add(existing_files)
            
            # Adicionar arquivos deletados (usando remove)
            if deleted_files:
                self.repo.index.remove(deleted_files, working_tree=True)
                
        except GitCommandError as e:
            raise GitError(f"Erro ao adicionar arquivos ao staging: {e}")
    
    def commit(self, message: CommitMessage) -> CommitResult:
        """
        Executa um commit com a mensagem fornecida.
        
        Args:
            message: Mensagem de commit formatada
            
        Returns:
            CommitResult: Resultado da operação
        """
        if self.dry_run:
            return CommitResult(
                success=True,
                commit_hash="dry-run-simulation",
                message=message.subject,
                error=None
            )
        
        try:
            # Formatar mensagem
            commit_message = message.format()
            
            # Executar commit
            commit = self.repo.index.commit(commit_message)
            
            return CommitResult(
                success=True,
                commit_hash=commit.hexsha,
                message=message.subject,
                error=None
            )
        
        except GitCommandError as e:
            return CommitResult(
                success=False,
                commit_hash=None,
                message=message.subject,
                error=str(e)
            )
        except Exception as e:
            return CommitResult(
                success=False,
                commit_hash=None,
                message=message.subject,
                error=f"Erro inesperado: {e}"
            )
    
    def execute_plan(self, plan: CommitPlan) -> CommitResult:
        """
        Executa um plano de commit completo.
        
        Args:
            plan: Plano de commit a executar
            
        Returns:
            CommitResult: Resultado da operação
        """
        try:
            # Adicionar arquivos ao staging
            self.stage_files(plan.files_to_stage)
            
            # Executar commit
            result = self.commit(plan.message)
            
            return result
        
        except GitError as e:
            return CommitResult(
                success=False,
                commit_hash=None,
                message=plan.message.subject,
                error=str(e)
            )
    
    def execute_batch(self, plans: List[CommitPlan]) -> BatchResult:
        """
        Executa múltiplos commits em sequência.
        
        Args:
            plans: Lista de planos de commit ordenados
            
        Returns:
            BatchResult: Resultado da execução em lote
        """
        start_time = time.time()
        results = []
        successful = 0
        failed = 0
        
        for plan in plans:
            result = self.execute_plan(plan)
            results.append(result)
            
            if result.success:
                successful += 1
            else:
                failed += 1
                # Parar na primeira falha (comportamento seguro)
                break
        
        duration = time.time() - start_time
        
        return BatchResult(
            results=results,
            total_commits=len(plans),
            successful=successful,
            failed=failed,
            duration=duration
        )
    
    def rollback_last(self) -> bool:
        """
        Desfaz o último commit (soft reset).
        
        Returns:
            bool: True se o rollback foi bem-sucedido
            
        Raises:
            GitError: Se houver erro ao fazer rollback
        """
        if self.dry_run:
            return True
        
        try:
            # Reset soft - mantém mudanças no working directory
            self.repo.head.reset('HEAD~1', index=False, working_tree=False)
            return True
        except GitCommandError as e:
            raise GitError(f"Erro ao fazer rollback: {e}")
    
    def get_uncommitted_changes_count(self) -> int:
        """
        Retorna número de mudanças não commitadas.
        
        Returns:
            int: Número de arquivos modificados/adicionados/removidos
        """
        try:
            # Arquivos staged
            staged = len(self.repo.index.diff("HEAD"))
            
            # Arquivos unstaged
            unstaged = len(self.repo.index.diff(None))
            
            # Arquivos untracked
            untracked = len(self.repo.untracked_files)
            
            return staged + unstaged + untracked
        except:
            return 0
    
    def verify_clean_state(self) -> bool:
        """
        Verifica se não há mudanças pendentes após commits.
        
        Returns:
            bool: True se repositório está limpo
        """
        return self.get_uncommitted_changes_count() == 0

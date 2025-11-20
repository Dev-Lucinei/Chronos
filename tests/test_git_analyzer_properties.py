"""
Testes de Propriedade para GitAnalyzer usando Hypothesis.

Este módulo implementa testes baseados em propriedades para validar a correção
do GitAnalyzer conforme as propriedades definidas no design.md.
"""

import gc
import os
import shutil
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st, HealthCheck
from git import Repo

from src.agent_tools.smart_commit_tool.core.git_analyzer import GitAnalyzer
from src.agent_tools.smart_commit_tool.models import ChangeSet, ChangeType


# ============================================================================
# HELPERS
# ============================================================================

def create_file(repo_path: str, filename: str, content: str = "test content"):
    """Helper para criar arquivo no repositório."""
    filepath = Path(repo_path) / filename
    filepath.parent.mkdir(parents=True, exist_ok=True)
    filepath.write_text(content, encoding='utf-8')
    return str(filepath)


def modify_file(repo_path: str, filename: str, content: str = "modified"):
    """Helper para modificar arquivo existente."""
    filepath = Path(repo_path) / filename
    filepath.write_text(content, encoding='utf-8')


def commit_all(repo: Repo, message: str = "Test commit"):
    """Helper para adicionar e commitar todos os arquivos."""
    repo.git.add(A=True)
    repo.index.commit(message)


# ============================================================================
# CONTEXT MANAGER PARA REPOS TEMPORÁRIOS (compatível com Hypothesis)
# ============================================================================

@contextmanager
def temp_git_repo_cm():
    """Context manager para criar repositório Git temporário."""
    tmpdir = None
    repo = None
    try:
        tmpdir = tempfile.mkdtemp()
        repo = Repo.init(tmpdir)
        
        # Configurar usuário para commits
        with repo.config_writer() as config:
            config.set_value("user", "name", "Test User")
            config.set_value("user", "email", "test@example.com")
        
        yield tmpdir, repo
    finally:
        # Limpar recursos do Git
        if repo:
            try:
                repo.git.clear_cache()
                repo.close()
                del repo
            except:
                pass
        
        # Forçar garbage collection para liberar handles
        gc.collect()
        time.sleep(0.1)
        
        # Tentar remover diretório com retry
        if tmpdir:
            for attempt in range(3):
                try:
                    shutil.rmtree(tmpdir, ignore_errors=False)
                    break
                except (PermissionError, OSError):
                    if attempt < 2:
                        time.sleep(0.2)
                        gc.collect()
                    else:
                        shutil.rmtree(tmpdir, ignore_errors=True)


# ============================================================================
# PROPERTY 1: Completude de identificação de mudanças
# ============================================================================

@settings(max_examples=50, deadline=10000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    num_modified=st.integers(min_value=0, max_value=3),
    num_added=st.integers(min_value=0, max_value=3),
    num_deleted=st.integers(min_value=0, max_value=3)
)
def test_property_1_completeness_of_change_identification(
    num_modified, 
    num_added, 
    num_deleted
):
    """
    Property 1: Completude de identificação de mudanças.
    
    Garante que todos os arquivos modificados, adicionados e removidos
    são identificados pelo GitAnalyzer.
    """
    with temp_git_repo_cm() as (repo_path, repo):
        # Criar commit inicial
        initial_files = []
        for i in range(max(num_modified + num_deleted, 1)):
            filename = f"initial_{i}.txt"
            create_file(repo_path, filename, f"initial content {i}")
            initial_files.append(filename)
        commit_all(repo, "Initial commit")
        
        # Rastrear mudanças esperadas
        expected_modified = set()
        expected_added = set()
        expected_deleted = set()
        
        # Modificar arquivos
        for i in range(min(num_modified, len(initial_files))):
            filename = initial_files[i]
            modify_file(repo_path, filename, f"modified content {i}")
            expected_modified.add(filename)
        
        # Adicionar novos arquivos E ADICIONAR AO GIT
        for i in range(num_added):
            filename = f"new_{i}.txt"
            create_file(repo_path, filename, f"new content {i}")
            repo.index.add([filename])  # Adicionar ao staging area
            expected_added.add(filename)
        
        # Deletar arquivos
        deletion_start = num_modified
        for i in range(min(num_deleted, len(initial_files) - deletion_start)):
            filename = initial_files[deletion_start + i]
            filepath = Path(repo_path) / filename
            filepath.unlink()
            expected_deleted.add(filename)
        
        # Analisar mudanças
        analyzer = GitAnalyzer(repo_path)
        changes = analyzer.get_changes()
        
        # Extrair caminhos dos resultados
        actual_modified = {fc.path for fc in changes.modified}
        actual_added = {fc.path for fc in changes.added}
        actual_deleted = {fc.path for fc in changes.deleted}
        
        # VALIDAR PROPERTY 1
        assert actual_modified == expected_modified, \
            f"Modified mismatch. Expected: {expected_modified}, Got: {actual_modified}"
        assert actual_added == expected_added, \
            f"Added mismatch. Expected: {expected_added}, Got: {actual_added}"
        assert actual_deleted == expected_deleted, \
            f"Deleted mismatch. Expected: {expected_deleted}, Got: {actual_deleted}"


# ============================================================================
# PROPERTY 2: Organização por tipo de mudança
# ============================================================================

@settings(max_examples=50, deadline=10000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(num_changes=st.integers(min_value=2, max_value=5))
def test_property_2_organization_by_change_type(num_changes):
    """
    Property 2: Organização por tipo de mudança.
    
    Garante que os arquivos estão organizados em listas separadas sem interseção.
    """
    with temp_git_repo_cm() as (repo_path, repo):
        # Criar commit inicial
        for i in range(num_changes):
            create_file(repo_path, f"file_{i}.txt", f"content {i}")
        commit_all(repo, "Initial commit")
        
        # Criar diferentes tipos de mudanças
        modify_file(repo_path, "file_0.txt", "modified")
        create_file(repo_path, "new_file.txt", "new content")
        if num_changes >= 2:
            Path(repo_path, "file_1.txt").unlink()
        
        # Analisar
        analyzer = GitAnalyzer(repo_path)
        changes = analyzer.get_changes()
        
        # Coletar todos os caminhos
        modified_paths = {fc.path for fc in changes.modified}
        added_paths = {fc.path for fc in changes.added}
        deleted_paths = {fc.path for fc in changes.deleted}
        untracked_paths = set(changes.untracked)
        
        # VALIDAR PROPERTY 2: Não deve haver interseção entre listas
        assert modified_paths.isdisjoint(added_paths)
        assert modified_paths.isdisjoint(deleted_paths)
        assert added_paths.isdisjoint(deleted_paths)
        assert modified_paths.isdisjoint(untracked_paths)
        
        # Verificar que cada FileChange tem o ChangeType correto
        for fc in changes.modified:
            assert fc.change_type == ChangeType.MODIFIED
        for fc in changes.added:
            assert fc.change_type == ChangeType.ADDED
        for fc in changes.deleted:
            assert fc.change_type == ChangeType.DELETED


# ============================================================================
# PROPERTY 4: Separação de arquivos não rastreados
# ============================================================================

@settings(max_examples=50, deadline=10000, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(
    num_tracked=st.integers(min_value=1, max_value=3),
    num_untracked=st.integers(min_value=1, max_value=3)
)
def test_property_4_separation_of_untracked_files(num_tracked, num_untracked):
    """
    Property 4: Separação de arquivos não rastreados.
    
    Garante que arquivos untracked aparecem em lista separada.
    """
    with temp_git_repo_cm() as (repo_path, repo):
        # Criar commit inicial com arquivos rastreados
        tracked_files = []
        for i in range(num_tracked):
            filename = f"tracked_{i}.txt"
            create_file(repo_path, filename, f"tracked {i}")
            tracked_files.append(filename)
        commit_all(repo, "Initial commit")
        
        # Modificar alguns arquivos rastreados
        if num_tracked > 0:
            modify_file(repo_path, tracked_files[0], "modified content")
        
        # Criar arquivos não rastreados
        untracked_files = []
        for i in range(num_untracked):
            filename = f"untracked_{i}.txt"
            create_file(repo_path, filename, f"untracked {i}")
            untracked_files.append(filename)
        
        # Analisar
        analyzer = GitAnalyzer(repo_path)
        changes = analyzer.get_changes()
        
        # VALIDAR PROPERTY 4
        assert len(changes.untracked) == num_untracked
        
        untracked_set = set(changes.untracked)
        modified_paths = {fc.path for fc in changes.modified}
        added_paths = {fc.path for fc in changes.added}
        
        assert untracked_set.isdisjoint(modified_paths)
        assert untracked_set.isdisjoint(added_paths)
        assert untracked_set == set(untracked_files)


# ============================================================================
# TESTES UNITÁRIOS COM PYTEST FIXTURE
# ============================================================================

@pytest.fixture
def temp_git_repo():
    """Fixture pytest para testes unitários."""
    with temp_git_repo_cm() as (tmpdir, repo):
        yield tmpdir, repo


def test_property_28_conflict_detection(temp_git_repo):
    """
    Property 28: Detecção de conflitos.
    
    Garante que conflitos de merge são detectados corretamente.
    """
    repo_path, repo = temp_git_repo
    
    # Criar arquivo no branch principal
    create_file(repo_path, "conflict.txt", "main content")
    commit_all(repo, "Main branch commit")
    
    # Criar branch alternativo
    repo.git.checkout('-b', 'feature')
    modify_file(repo_path, "conflict.txt", "feature content")
    commit_all(repo, "Feature branch commit")
    
    # Voltar para main e fazer mudança conflitante
    repo.git.checkout('master')
    modify_file(repo_path, "conflict.txt", "different main content")
    commit_all(repo, "Conflicting commit on main")
    
    # Tentar merge (irá criar conflito)
    try:
        repo.git.merge('feature')
    except Exception:
        pass  # Esperado ter conflito
    
    # Analisar
    analyzer = GitAnalyzer(repo_path)
    
    # VALIDAR PROPERTY 28
    assert analyzer.has_conflicts()
    assert not analyzer.is_clean()


def test_property_3_complete_paths(temp_git_repo):
    """
    Property 3: Caminhos completos.
    
    Garante que todos os caminhos são válidos e completos.
    """
    repo_path, repo = temp_git_repo
    
    # Criar estrutura de diretórios
    create_file(repo_path, "root.txt", "root")
    create_file(repo_path, "dir1/file1.txt", "file1")
    create_file(repo_path, "dir1/subdir/file2.txt", "file2")
    commit_all(repo, "Initial commit")
    
    # Modificar arquivos em diferentes níveis
    modify_file(repo_path, "root.txt", "modified root")
    modify_file(repo_path, "dir1/file1.txt", "modified file1")
    create_file(repo_path, "dir2/new.txt", "new file")
    
    # Analisar
    analyzer = GitAnalyzer(repo_path)
    changes = analyzer.get_changes()
    
    # Coletar todos os arquivos mudados
    all_changed_files = changes.modified + changes.added + changes.deleted
    
    # VALIDAR PROPERTY 3
    for file_change in all_changed_files:
        assert file_change.path
        assert not os.path.isabs(file_change.path)
    
    modified_paths = {fc.path for fc in changes.modified}
    assert "root.txt" in modified_paths


def test_clean_working_directory(temp_git_repo):
    """Verifica detecção de working directory limpo."""
    repo_path, repo = temp_git_repo
    
    # Criar commit inicial
    create_file(repo_path, "file.txt", "content")
    commit_all(repo, "Initial commit")
    
    # Analisar
    analyzer = GitAnalyzer(repo_path)
    
    # Deve estar limpo
    assert analyzer.is_clean()
    
    # Modificar arquivo
    modify_file(repo_path, "file.txt", "modified")
    
    # Não deve mais estar limpo
    assert not analyzer.is_clean()

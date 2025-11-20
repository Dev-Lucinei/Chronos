"""
Basic tests for GitAnalyzer

Testes básicos para verificar a funcionalidade do GitAnalyzer.
"""

import pytest
from pathlib import Path

from src.agent_tools.smart_commit_tool.core import GitAnalyzer
from src.agent_tools.smart_commit_tool.exceptions import GitError


def test_git_analyzer_initialization_with_valid_repo():
    """Testa inicialização do GitAnalyzer com repositório válido."""
    # Usar o próprio repositório do projeto como teste
    repo_path = Path.cwd()
    
    # Deve inicializar sem erros
    analyzer = GitAnalyzer(str(repo_path))
    
    assert analyzer is not None
    assert analyzer.repo is not None
    assert analyzer.repo_path == repo_path


def test_git_analyzer_initialization_with_invalid_path():
    """Testa inicialização com caminho inválido."""
    invalid_path = "/path/that/does/not/exist"
    
    with pytest.raises(GitError) as exc_info:
        GitAnalyzer(invalid_path)
    
    assert "não encontrado" in str(exc_info.value).lower() or "not found" in str(exc_info.value).lower()


def test_git_analyzer_initialization_with_non_git_directory():
    """Testa inicialização com diretório que não é repositório Git."""
    # Usar um diretório que existe mas não é um repositório Git
    # Por exemplo, o diretório de testes
    non_git_dir = Path(__file__).parent
    
    # Verificar se não é um repositório Git (se for, pular o teste)
    try:
        from git import Repo
        try:
            Repo(non_git_dir)
            pytest.skip("O diretório de testes é um repositório Git")
        except:
            pass
    except:
        pass
    
    # Agora testar com um subdiretório que definitivamente não é um repo
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        non_git_dir = os.path.join(tmpdir, "not_a_repo")
        os.makedirs(non_git_dir, exist_ok=True)
        
        with pytest.raises(GitError) as exc_info:
            GitAnalyzer(str(non_git_dir))
        
        assert "não é um repositório git válido" in str(exc_info.value).lower()


def test_is_clean():
    """Testa verificação de working directory limpo."""
    repo_path = Path.cwd()
    analyzer = GitAnalyzer(str(repo_path))
    
    # Deve retornar um booleano
    result = analyzer.is_clean()
    assert isinstance(result, bool)


def test_has_conflicts():
    """Testa detecção de conflitos."""
    repo_path = Path.cwd()
    analyzer = GitAnalyzer(str(repo_path))
    
    # Deve retornar um booleano
    result = analyzer.has_conflicts()
    assert isinstance(result, bool)
    
    # Em um repositório normal sem merge em andamento, não deve haver conflitos
    assert result is False


def test_get_changes():
    """Testa obtenção de mudanças."""
    repo_path = Path.cwd()
    analyzer = GitAnalyzer(str(repo_path))
    
    # Deve retornar um ChangeSet
    changeset = analyzer.get_changes()
    
    assert changeset is not None
    assert hasattr(changeset, 'modified')
    assert hasattr(changeset, 'added')
    assert hasattr(changeset, 'deleted')
    assert hasattr(changeset, 'renamed')
    assert hasattr(changeset, 'untracked')


def test_get_commit_history():
    """Testa obtenção de histórico de commits."""
    repo_path = Path.cwd()
    analyzer = GitAnalyzer(str(repo_path))
    
    # Obter últimos 10 commits
    history = analyzer.get_commit_history(limit=10)
    
    assert isinstance(history, list)
    
    # Se há commits, verificar estrutura
    if len(history) > 0:
        commit = history[0]
        assert hasattr(commit, 'hash')
        assert hasattr(commit, 'message')
        assert hasattr(commit, 'author')
        assert hasattr(commit, 'date')
        assert hasattr(commit, 'files_changed')
        
        # Verificar tipos
        assert isinstance(commit.hash, str)
        assert isinstance(commit.message, str)
        assert isinstance(commit.author, str)
        assert isinstance(commit.files_changed, int)


def test_get_commit_history_respects_limit():
    """Testa que get_commit_history respeita o limite."""
    repo_path = Path.cwd()
    analyzer = GitAnalyzer(str(repo_path))
    
    # Obter últimos 5 commits
    history = analyzer.get_commit_history(limit=5)
    
    # Deve retornar no máximo 5 commits
    assert len(history) <= 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

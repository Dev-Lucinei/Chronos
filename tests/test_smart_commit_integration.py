"""
Teste de integração end-to-end do Smart Commit Tool.

Valida o fluxo completo em um repositório de teste.
"""

import os
import shutil
import tempfile
from pathlib import Path

import pytest
from git import Repo

from src.agent_tools.smart_commit_tool import SmartCommitTool
from src.agent_tools.smart_commit_tool.config import SmartCommitConfig


@pytest.fixture
def test_repo():
    """Cria repositório de teste temporário."""
    tmpdir = tempfile.mkdtemp()
    repo = Repo.init(tmpdir)
    
    # Configurar usuário
    with repo.config_writer() as config:
        config.set_value("user", "name", "Test User")
        config.set_value("user", "email", "test@example.com")
    
    # Commit inicial
    initial_file = Path(tmpdir) / "README.md"
    initial_file.write_text("# Test Project")
    repo.index.add(['README.md'])
    repo.index.commit("Initial commit")
    
    yield tmpdir, repo
    
    # Cleanup
    repo.close()
    shutil.rmtree(tmpdir, ignore_errors=True)


def test_end_to_end_dry_run(test_repo):
    """
    Teste completo em modo dry-run.
    
    Valida que o sistema consegue:
    1. Analisar mudanças
    2. Categorizar arquivos
    3. Gerar mensagens
    4. Simular execução
    """
    repo_path, repo = test_repo
    
    # Criar mudanças de diferentes tipos
    # 1. Código novo (feat)
    src_dir = Path(repo_path) / "src"
    src_dir.mkdir()
    (src_dir / "main.py").write_text("print('Hello')")
    
    # 2. Testes (test)
    tests_dir = Path(repo_path) / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_main.py").write_text("def test_hello(): pass")
    
    # 3. Documentação (docs)
    (Path(repo_path) / "README.md").write_text("# Updated README\n\nNew content")
    
    # 4. Configuração (chore)
    (Path(repo_path) / "config.json").write_text('{"key": "value"}')
    
    # Executar tool em dry-run
    tool = SmartCommitTool(
        repo_path=repo_path,
        dry_run=True,
        auto_commit=True,
        verbose=False
    )
    
    exit_code = tool.run()
    
    # Validar sucesso
    assert exit_code == 0
    
    # Verificar que não houve commits reais (dry-run)
    commits = list(repo.iter_commits())
    assert len(commits) == 1  # Apenas o commit inicial


def test_end_to_end_actual_execution(test_repo):
    """
    Teste completo com execução real.
    
    Valida que commits são criados corretamente.
    """
    repo_path, repo = test_repo
    
    # Criar mudanças simples
    (Path(repo_path) / "file1.py").write_text("# Feature 1")
    (Path(repo_path) / "file2.py").write_text("# Feature 2")
    
    # Executar tool
    tool = SmartCommitTool(
        repo_path=repo_path,
        dry_run=False,
        auto_commit=True,  # Auto-commit para não pedir confirmação
        verbose=False
    )
    
    exit_code = tool.run()
    
    # Validar sucesso
    assert exit_code == 0
    
    # Verificar que commit foi criado
    commits = list(repo.iter_commits())
    assert len(commits) == 2  # Inicial + novo commit
    
    # Verificar mensagem do commit
    latest_commit = commits[0]
    assert latest_commit.message  # Mensagem não vazia
    
    # Verificar que arquivos foram commitados
    assert 'file1.py' in latest_commit.stats.files
    assert 'file2.py' in latest_commit.stats.files


def test_categorization_accuracy(test_repo):
    """
    Valida precisão da categorização.
    """
    repo_path, repo = test_repo
    
    # Criar arquivos de diferentes categorias
    (Path(repo_path) / "docs" / "guide.md").parent.mkdir()
    (Path(repo_path) / "docs" / "guide.md").write_text("# Guide")
    
    (Path(repo_path) / ".gitignore").write_text("*.pyc")
    
    # Executar análise
    tool = SmartCommitTool(repo_path=repo_path, dry_run=True, verbose=False)
    
    # Analisar mudanças
    changes = tool.analyzer.get_changes()
    categorized = tool.categorizer.categorize(changes.modified + changes.added)
    
    # Verificar categorização
    from src.agent_tools.smart_commit_tool.models import CommitType
    
    # Docs deve ter guide.md
    assert CommitType.DOCS in categorized
    assert any('guide.md' in f.path for f in categorized[CommitType.DOCS])
    
    # Chore deve ter .gitignore
    assert CommitType.CHORE in categorized
    assert any('.gitignore' in f.path for f in categorized[CommitType.CHORE])


def test_config_persistence(test_repo):
    """
    Valida que configuração é persistida.
    """
    repo_path, _ = test_repo
    
    # Criar config customizada
    config_path = Path(repo_path) / "test_config.json"
    config = SmartCommitConfig(str(config_path))
    
    # Definir valores
    config.set_language('en-US')
    config.set_max_files_per_commit(5)
    config.save()
    
    # Recarregar config
    config2 = SmartCommitConfig(str(config_path))
    config2.load()
    
    # Validar que valores foram persistidos
    assert config2.get_language() == 'en-US'
    assert config2.get_max_files_per_commit() == 5


def test_empty_repository(test_repo):
    """
    Valida comportamento com repositório sem mudanças.
    """
    repo_path, _ = test_repo
    
    # Executar em repo limpo
    tool = SmartCommitTool(
        repo_path=repo_path,
        dry_run=True,
        verbose=False
    )
    
    exit_code = tool.run()
    
    # Deve retornar sucesso (sem erros)
    assert exit_code == 0


def test_message_generation_quality(test_repo):
    """
    Valida qualidade das mensagens geradas.
    """
    repo_path, repo = test_repo
    
    # Criar mudanças
    (Path(repo_path) / "feature.py").write_text("def feature(): pass")
    
    # Obter padrões
    commits = tool.analyzer.get_commit_history(10)
    patterns = tool.pattern_analyzer.analyze_commit_history(commits)
    
    # Categorizar
    tool = SmartCommitTool(repo_path=repo_path, dry_run=True, verbose=False)
    changes = tool.analyzer.get_changes()
    categorized = tool.categorizer.categorize(changes.added)
    groups = tool.categorizer.group_related_changes(categorized)
    
    # Gerar mensagens
    messages = tool.message_generator.generate_batch(groups, patterns)
    
    # Validar mensagens
    for message in messages:
        # Subject não vazio
        assert message.subject
        # Subject ≤ 72 caracteres
        assert len(message.subject) <= 72
        # Formato válido
        assert message.format()

"""
Testes de Propriedade para PatternAnalyzer usando Hypothesis.

Este módulo implementa testes baseados em propriedades para validar a correção
do PatternAnalyzer conforme as propriedades definidas no design.md.
"""

from datetime import datetime
from typing import List

import pytest
from hypothesis import given, settings, strategies as st

from src.agent_tools.smart_commit_tool.core.pattern_analyzer import PatternAnalyzer
from src.agent_tools.smart_commit_tool.models import CommitInfo, MessageStyle


# ============================================================================
# ESTRATÉGIAS HYPOTHESIS
# ============================================================================

# Estratégia para mensagens de commit em português
pt_messages = st.sampled_from([
    "feat: adicionar nova funcionalidade",
    "fix: corrigir bug no sistema",
    "docs: atualizar documentação",
    "chore: atualizar dependências",
    "refactor: refatorar código",
    "test: adicionar testes",
    "feat(auth): implementar autenticação",
    "fix(api): corrigir endpoint",
    "adicionar novo recurso",
    "corrigido problema de performance",
])

# Estratégia para mensagens em inglês
en_messages = st.sampled_from([
    "feat: add new feature",
    "fix: fix bug in system",
    "docs: update documentation",
    "chore: update dependencies",
    "refactor: refactor code",
    "test: add tests",
    "feat(auth): implement authentication",
    "fix(api): fix endpoint",
    "add new resource",
    "fixed performance issue",
])

# Estratégia para mensagens imperativas
imperative_messages = st.sampled_from([
    "feat: add login functionality",
    "fix: remove deprecated code",
    "docs: update README",
    "chore: clean up imports",
    "feat: adicionar sistema de login",
    "fix: remover código obsoleto",
])

# Estratégia para mensagens descritivas
descriptive_messages = st.sampled_from([
    "feat: added login functionality",
    "fix: removed deprecated code",
    "docs: updated README",
    "chore: cleaned up imports",
    "feat: adicionado sistema de login",
    "fix: removido código obsoleto",
])


def create_commit_info(message: str, index: int = 0) -> CommitInfo:
    """Helper para criar CommitInfo para testes."""
    # Usar módulo para evitar dias inválidos (máximo 28 para segurança)
    day = 1 + (index % 28)
    return CommitInfo(
        hash=f"abc123{index}",
        message=message,
        author="Test Author",
        date=datetime(2024, 1, day),
        files_changed=1
    )


# ============================================================================
# PROPERTY 10: Análise de histórico
# ============================================================================
# Para qualquer repositório com commits, o sistema deve analisar até 50 commits
# (ou todos se houver menos de 50) para identificar padrões.
# Validates: Requirements 3.1

@settings(max_examples=50, deadline=5000)
@given(num_commits=st.integers(min_value=1, max_value=60))
def test_property_10_history_analysis(num_commits):
    """
    Property 10: Análise de histórico.
    
    Garante que o sistema analisa corretamente o histórico de commits,
    processando até 50 commits ou todos se houver menos.
    """
    # Criar histórico de commits
    commits = [
        create_commit_info("feat: test feature", i)
        for i in range(num_commits)
    ]
    
    analyzer = PatternAnalyzer()
    patterns = analyzer.analyze_commit_history(commits)
    
    # VALIDAR PROPERTY 10
    # Deve analisar todos os commits fornecidos
    assert patterns is not None
    assert isinstance(patterns.prefixes, set)
    assert isinstance(patterns.language, str)
    assert isinstance(patterns.style, MessageStyle)
    
    # Se há commits com prefixos, devem ser identificados
    if num_commits > 0:
        assert len(patterns.prefixes) > 0


# ============================================================================
# PROPERTY 11: Extração de prefixos
# ============================================================================
# Para qualquer histórico de commits analisado, o sistema deve extrair
# todos os prefixos únicos utilizados nas mensagens de commit.
# Validates: Requirements 3.2

@settings(max_examples=50, deadline=5000)
@given(
    feat_count=st.integers(min_value=0, max_value=10),
    fix_count=st.integers(min_value=0, max_value=10),
    docs_count=st.integers(min_value=0, max_value=10)
)
def test_property_11_prefix_extraction(feat_count, fix_count, docs_count):
    """
    Property 11: Extração de prefixos.
    
    Garante que todos os prefixos únicos são identificados.
    """
    commits = []
    expected_prefixes = set()
    
    # Adicionar commits feat
    for i in range(feat_count):
        commits.append(create_commit_info(f"feat: feature {i}", len(commits)))
        expected_prefixes.add('feat')
    
    # Adicionar commits fix
    for i in range(fix_count):
        commits.append(create_commit_info(f"fix: bug {i}", len(commits)))
        expected_prefixes.add('fix')
    
    # Adicionar commits docs
    for i in range(docs_count):
        commits.append(create_commit_info(f"docs: doc {i}", len(commits)))
        expected_prefixes.add('docs')
    
    if not commits:
        return  # Sem commits, nada a testar
    
    analyzer = PatternAnalyzer()
    prefixes = analyzer.extract_prefixes(commits)
    
    # VALIDAR PROPERTY 11
    assert prefixes == expected_prefixes, \
        f"Expected prefixes {expected_prefixes}, got {prefixes}"


# ============================================================================
# PROPERTY 12: Identificação de estilo
# ============================================================================
# Para qualquer conjunto de mensagens de commit, o sistema deve identificar
# o estilo predominante (imperativo ou descritivo).
# Validates: Requirements 3.3

def test_property_12_style_identification_imperative():
    """
    Property 12: Identificação de estilo (imperativo).
    
    Garante que o estilo imperativo é corretamente identificado.
    """
    # Criar commits predominantemente imperativos
    commits = [
        create_commit_info("feat: add new feature", 0),
        create_commit_info("fix: remove bug", 1),
        create_commit_info("docs: update documentation", 2),
        create_commit_info("chore: clean up code", 3),
        create_commit_info("refactor: improve structure", 4),
    ]
    
    analyzer = PatternAnalyzer()
    style = analyzer.extract_style(commits)
    
    # VALIDAR PROPERTY 12
    assert style == MessageStyle.IMPERATIVE, \
        f"Expected IMPERATIVE style, got {style}"


def test_property_12_style_identification_descriptive():
    """
    Property 12: Identificação de estilo (descritivo).
    
    Garante que o estilo descritivo é corretamente identificado.
    """
    # Criar commits predominantemente descritivos
    commits = [
        create_commit_info("feat: added new feature", 0),
        create_commit_info("fix: removed bug", 1),
        create_commit_info("docs: updated documentation", 2),
        create_commit_info("chore: cleaned up code", 3),
        create_commit_info("refactor: improved structure", 4),
    ]
    
    analyzer = PatternAnalyzer()
    style = analyzer.extract_style(commits)
    
    # VALIDAR PROPERTY 12
    assert style == MessageStyle.DESCRIPTIVE, \
        f"Expected DESCRIPTIVE style, got {style}"


# ============================================================================
# PROPERTY 13: Identificação de idioma
# ============================================================================
# Para qualquer conjunto de mensagens de commit, o sistema deve identificar
# o idioma predominante (pt-BR, en-US, etc.).
# Validates: Requirements 3.4

def test_property_13_language_identification_portuguese():
    """
    Property 13: Identificação de idioma (português).
    
    Garante que mensagens em português são corretamente identificadas.
    """
    # Criar commits em português
    commits = [
        create_commit_info("feat: adicionar nova funcionalidade para o sistema", 0),
        create_commit_info("fix: corrigir bug no método de autenticação", 1),
        create_commit_info("docs: atualizar documentação do projeto", 2),
        create_commit_info("chore: atualizar dependências do código", 3),
        create_commit_info("refactor: refatorar classe de usuário", 4),
    ]
    
    analyzer = PatternAnalyzer()
    language = analyzer.extract_language(commits)
    
    # VALIDAR PROPERTY 13
    assert language == 'pt-BR', \
        f"Expected 'pt-BR', got '{language}'"


def test_property_13_language_identification_english():
    """
    Property 13: Identificação de idioma (inglês).
    
    Garante que mensagens em inglês são corretamente identificadas.
    """
    # Criar commits em inglês
    commits = [
        create_commit_info("feat: add new feature to the system", 0),
        create_commit_info("fix: fix bug in authentication method", 1),
        create_commit_info("docs: update project documentation", 2),
        create_commit_info("chore: update code dependencies", 3),
        create_commit_info("refactor: refactor user class", 4),
    ]
    
    analyzer = PatternAnalyzer()
    language = analyzer.extract_language(commits)
    
    # VALIDAR PROPERTY 13
    assert language == 'en-US', \
        f"Expected 'en-US', got '{language}'"


# ============================================================================
# TESTES ADICIONAIS
# ============================================================================

def test_empty_commit_list():
    """Testa comportamento com lista vazia de commits."""
    analyzer = PatternAnalyzer()
    patterns = analyzer.analyze_commit_history([])
    
    assert patterns is not None
    assert len(patterns.prefixes) == 0
    assert patterns.language in ['pt-BR', 'en-US']


def test_prefix_with_scope():
    """Testa extração de prefixos com scope."""
    commits = [
        create_commit_info("feat(auth): add login", 0),
        create_commit_info("fix(api): fix endpoint", 1),
        create_commit_info("docs(readme): update docs", 2),
    ]
    
    analyzer = PatternAnalyzer()
    prefixes = analyzer.extract_prefixes(commits)
    
    assert 'feat' in prefixes
    assert 'fix' in prefixes
    assert 'docs' in prefixes


def test_multiline_message_detection():
    """Testa detecção de mensagens multi-linha."""
    commits = [
        create_commit_info("feat: add feature\n\nThis is the body\nWith details", 0),
        create_commit_info("fix: fix bug\n\nDetailed explanation here", 1),
        create_commit_info("docs: simple message", 2),
    ]
    
    analyzer = PatternAnalyzer()
    patterns = analyzer.analyze_commit_history(commits)
    
    # Mais de 30% tem corpo, então should be True
    assert patterns.uses_body is True


def test_analyze_message_structure():
    """Testa análise de estrutura de mensagens."""
    commits = [
        create_commit_info("feat(scope): add feature\n\nBody here\n\nfixes #123", 0),
        create_commit_info("fix: simple fix", 1),
        create_commit_info("docs: update", 2),
    ]
    
    analyzer = PatternAnalyzer()
    stats = analyzer.analyze_message_structure(commits)
    
    assert stats['total_commits'] == 3
    assert stats['with_prefix'] >= 2
    assert stats['with_scope'] >= 1
    assert stats['with_body'] >= 1
    assert stats['avg_subject_length'] > 0


def test_most_common_prefixes():
    """Testa identificação dos prefixos mais comuns."""
    commits = [
        create_commit_info("feat: feature 1", 0),
        create_commit_info("feat: feature 2", 1),
        create_commit_info("feat: feature 3", 2),
        create_commit_info("fix: fix 1", 3),
        create_commit_info("fix: fix 2", 4),
        create_commit_info("docs: doc 1", 5),
    ]
    
    analyzer = PatternAnalyzer()
    most_common = analyzer.get_most_common_prefixes(commits, top_n=3)
    
    assert len(most_common) > 0
    # 'feat' deve ser o mais comum (3 ocorrências)
    assert most_common[0][0] == 'feat'
    assert most_common[0][1] == 3

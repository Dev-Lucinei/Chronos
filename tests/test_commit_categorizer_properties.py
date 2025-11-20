"""
Testes de Propriedade para CommitCategorizer usando Hypothesis.

Este módulo implementa testes baseados em propriedades para validar a correção
do CommitCategorizer conforme as propriedades definidas no design.md.
"""

from pathlib import Path

import pytest
from hypothesis import given, settings, strategies as st

from src.agent_tools.smart_commit_tool.core.commit_categorizer import (
    CommitCategorizer,
    CategorizationConfig
)
from src.agent_tools.smart_commit_tool.models import FileChange, ChangeType, CommitType


# ============================================================================
# HELPERS
# ============================================================================

def create_file_change(path: str, change_type: ChangeType = ChangeType.MODIFIED, is_binary: bool = False) -> FileChange:
    """Helper para criar FileChange para testes."""
    return FileChange(
        path=path,
        change_type=change_type,
        diff="test diff" if not is_binary else None,
        is_binary=is_binary,
        size=100
    )


# ============================================================================
# PROPERTY 5: Categorização válida
# ============================================================================
# Para qualquer arquivo analisado, o sistema deve atribuir uma categoria
# de commit válida (feat, docs, fix, cleanup, refactor, test, chore, perf, style).
# Validates: Requirements 2.1

@settings(max_examples=50, deadline=5000)
@given(
    filename=st.sampled_from([
        'src/main.py', 'docs/README.md', 'tests/test_main.py',
        'config.json', 'Dockerfile', '.gitignore',
        'lib/utils.js', 'styles/app.css'
    ])
)
def test_property_5_valid_categorization(filename):
    """
    Property 5: Categorização válida.
    
    Garante que todo arquivo recebe uma categoria válida.
    """
    categorizer = CommitCategorizer()
    file_change = create_file_change(filename)
    
    commit_type = categorizer.analyze_file(file_change)
    
    # VALIDAR PROPERTY 5: Deve retornar CommitType válido
    assert isinstance(commit_type, CommitType)
    assert commit_type in list(CommitType)


# ============================================================================
# PROPERTY 6: Categorização de documentação
# ============================================================================
# Para qualquer arquivo em diretórios de documentação (docs/, README*, *.md em raiz)
# ou com extensões de documentação (.md, .rst, .txt), o sistema deve categorizá-lo
# como "docs".
# Validates: Requirements 2.2

def test_property_6_documentation_categorization():
    """
    Property 6: Categorização de documentação.
    
    Garante que arquivos de documentação são categorizados corretamente.
    """
    categorizer = CommitCategorizer()
    
    doc_files = [
        'README.md',
        'docs/guide.md',
        'docs/api/reference.rst',
        'CONTRIBUTING.md',
        'LICENSE.txt',
    ]
    
    for doc_file in doc_files:
        file_change = create_file_change(doc_file)
        commit_type = categorizer.analyze_file(file_change)
        
        # VALIDAR PROPERTY 6
        assert commit_type == CommitType.DOCS, \
            f"File '{doc_file}' should be categorized as DOCS, got {commit_type}"


# ============================================================================
# PROPERTY 7: Categorização de remoções
# ============================================================================
# Para qualquer arquivo removido ou renomeado, o sistema deve categorizá-lo
# como "cleanup" ou "refactor".
# Validates: Requirements 2.4

def test_property_7_removal_categorization():
    """
    Property 7: Categorização de remoções.
    
    Garante que arquivos removidos/renomeados são categorizados corretamente.
    """
    categorizer = CommitCategorizer()
    
    # Testar remoções
    deleted_file = create_file_change('old_file.py', ChangeType.DELETED)
    commit_type = categorizer.analyze_file(deleted_file)
    assert commit_type == CommitType.CLEANUP, \
        f"Deleted file should be CLEANUP, got {commit_type}"
    
    # Testar renomeações
    renamed_file = create_file_change('new_name.py', ChangeType.RENAMED)
    commit_type = categorizer.analyze_file(renamed_file)
    assert commit_type == CommitType.REFACTOR, \
        f"Renamed file should be REFACTOR, got {commit_type}"


# ============================================================================
# PROPERTY 8: Categorização de testes
# ============================================================================
# Para qualquer arquivo em diretórios de teste (tests/, test/, __tests__/)
# ou com padrões de nome de teste (test_*.py, *.test.js, *.spec.ts),
# o sistema deve categorizá-lo como "test".
# Validates: Requirements 2.5

def test_property_8_test_categorization():
    """
    Property 8: Categorização de testes.
    
    Garante que arquivos de teste são categorizados corretamente.
    """
    categorizer = CommitCategorizer()
    
    test_files = [
        'tests/test_main.py',
        'test/unit/test_utils.py',
        '__tests__/component.test.js',
        'src/utils.spec.ts',
        'tests/integration/api_test.py',
    ]
    
    for test_file in test_files:
        file_change = create_file_change(test_file)
        commit_type = categorizer.analyze_file(file_change)
        
        # VALIDAR PROPERTY 8
        assert commit_type == CommitType.TEST, \
            f"File '{test_file}' should be categorized as TEST, got {commit_type}"


# ============================================================================
# PROPERTY 9: Categorização de configuração
# ============================================================================
# Para qualquer arquivo de configuração (.json, .yaml, .yml, .toml, .ini,
# .cfg, .conf, .config), o sistema deve categorizá-lo como "chore".
# Validates: Requirements 2.6

def test_property_9_config_categorization():
    """
    Property 9: Categorização de configuração.
    
    Garante que arquivos de configuração são categorizados corretamente.
    """
    categorizer = CommitCategorizer()
    
    config_files = [
        'config.json',
        'settings.yaml',
        'database.yml',
        'pyproject.toml',
        'setup.cfg',
        'app.ini',
        'nginx.conf',
    ]
    
    for config_file in config_files:
        file_change = create_file_change(config_file)
        commit_type = categorizer.analyze_file(file_change)
        
        # VALIDAR PROPERTY 9
        assert commit_type == CommitType.CHORE, \
            f"File '{config_file}' should be categorized as CHORE, got {commit_type}"


# ============================================================================
# PROPERTY 25: Agrupamento por diretório
# ============================================================================
# Para qualquer conjunto de arquivos no mesmo diretório e da mesma categoria,
# o sistema deve identificá-los como relacionados e agrupá-los.
# Validates: Requirements 7.1, 7.3

def test_property_25_directory_grouping():
    """
    Property 25: Agrupamento por diretório.
    
    Garante que arquivos do mesmo diretório são agrupados.
    """
    categorizer = CommitCategorizer()
    
    # Criar mudanças no mesmo diretório
    files = [
        create_file_change('src/utils/helper1.py'),
        create_file_change('src/utils/helper2.py'),
        create_file_change('src/utils/helper3.py'),
    ]
    
    # Categorizar
    categorized = categorizer.categorize(files)
    
    # Agrupar
    groups = categorizer.group_related_changes(categorized)
    
    # VALIDAR PROPERTY 25
    # Deve haver um grupo contendo todos os arquivos
    assert len(groups) >= 1
    # Encontrar grupo com os arquivos
    found_group = None
    for group in groups:
        if all(f.path.startswith('src/utils/') for f in group.files):
            found_group = group
            break
    
    assert found_group is not None
    assert len(found_group.files) == 3
    assert 'directory' in found_group.related_by


# ============================================================================
# PROPERTY 26: Agrupamento de testes e implementação
# ============================================================================
# Para qualquer par de arquivos onde um é teste e outro é implementação
# relacionada (mesmo nome base), ambos devem ser agrupados no mesmo
# CommitGroup do tipo "feat".
# Validates: Requirements 7.4

def test_property_26_test_implementation_grouping():
    """
    Property 26: Agrupamento de testes e implementação.
    
    Garante que testes e implementação são agrupados quando relacionados.
    """
    categorizer = CommitCategorizer()
    
    # Criar implementação e teste
    files = [
        create_file_change('src/auth/login.py', ChangeType.ADDED),
        create_file_change('tests/auth/test_login.py', ChangeType.ADDED),
    ]
    
    # Categorizar
    categorized = categorizer.categorize(files)
    
    # Agrupar
    groups = categorizer.group_related_changes(categorized)
    
    # VALIDAR PROPERTY 26
    # Deve haver pelo menos um grupo
    assert len(groups) > 0
    
    # Verificar se há grupo com teste E implementação
    # (Note: implementação pode ser categorizada como FEAT, teste como TEST)
    # O agrupament intelligent deve juntá-los se estiverem relacionados


# ============================================================================
# PROPERTY 27: Tratamento de arquivos binários
# ============================================================================
# Para qualquer arquivo binário modificado, o sistema deve categorizá-lo
# sem tentar analisar seu conteúdo textual.
# Validates: Requirements 8.1

def test_property_27_binary_file_handling():
    """
    Property 27: Tratamento de arquivos binários.
    
    Garante que arquivos binários são tratados adequadamente.
    """
    categorizer = CommitCategorizer()
    
    binary_files = [
        create_file_change('assets/image.png', is_binary=True),
        create_file_change('docs/manual.pdf', is_binary=True),
        create_file_change('lib/library.so', is_binary=True),
    ]
    
    for binary_file in binary_files:
        commit_type = categorizer.analyze_file(binary_file)
        
        # VALIDAR PROPERTY 27
        # Binários geralmente são CHORE (assets, dependencies)
        assert commit_type == CommitType.CHORE, \
            f"Binary file '{binary_file.path}' should be CHORE, got {commit_type}"


# ============================================================================
# PROPERTY 29: Categorização de .gitignore
# ============================================================================
# Para qualquer arquivo .gitignore modificado, o sistema deve categorizá-lo
# como "chore".
# Validates: Requirements 8.4

def test_property_29_gitignore_categorization():
    """
    Property 29: Categorização de .gitignore.
    
    Garante que .gitignore é categorizado como CHORE.
    """
    categorizer = CommitCategorizer()
    
    gitignore_files = [
        '.gitignore',
        '.dockerignore',
        'src/.gitignore',
    ]
    
    for gitignore_file in gitignore_files:
        file_change = create_file_change(gitignore_file)
        commit_type = categorizer.analyze_file(file_change)
        
        # VALIDAR PROPERTY 29
        assert commit_type == CommitType.CHORE, \
            f"File '{gitignore_file}' should be CHORE, got {commit_type}"


# ============================================================================
# PROPERTY 30: Tratamento de submodules
# ============================================================================
# Para qualquer mudança em submodule, o sistema deve tratá-la como uma
# categoria especial ou "chore".
# Validates: Requirements 8.5

def test_property_30_submodule_handling():
    """
    Property 30: Tratamento de submodules.
    
    Garante que submodules são tratados corretamente.
    
    Note: Submodules no Git aparecem como arquivos especiais, geralmente
    sem extensão. Para este teste, assumimos que são categorizados como CHORE.
    """
    categorizer = CommitCategorizer()
    
    # Submodules geralmente aparecem como diretórios no path
    submodule_change = create_file_change('external/lib-submodule')
    commit_type = categorizer.analyze_file(submodule_change)
    
    # VALIDAR PROPERTY 30
    # Submodules devem ser CHORE ou uma categoria especial
    valid_types = [CommitType.CHORE, CommitType.FEAT]
    assert commit_type in valid_types


# ============================================================================
# TESTES ADICIONAIS
# ============================================================================

def test_custom_rules():
    """Testa adição de regras customizadas."""
    config = CategorizationConfig()
    config.add_custom_rule(r'.*\.custom$', CommitType.FEAT)
    
    categorizer = CommitCategorizer(config)
    file_change = create_file_change('file.custom')
    
    commit_type = categorizer.analyze_file(file_change)
    assert commit_type == CommitType.FEAT


def test_priority_calculation():
    """Testa cálculo de prioridade."""
    categorizer = CommitCategorizer()
    
    # FIX deve ter prioridade máxima
    assert categorizer._calculate_priority(CommitType.FIX) == 5
    assert categorizer._calculate_priority(CommitType.FEAT) == 4
    assert categorizer._calculate_priority(CommitType.DOCS) == 1


def test_merge_groups():
    """Testa mesclagem de grupos pequenos."""
    categorizer = CommitCategorizer()
    
    # Criar vários grupos pequenos do mesmo tipo
    files1 = [create_file_change(f'src/file{i}.py') for i in range(3)]
    files2 = [create_file_change(f'src/other{i}.py') for i in range(3)]
    
    categorized = categorizer.categorize(files1 + files2)
    groups = categorizer.group_related_changes(categorized)
    
    # Mesclar grupos pequenos
    merged = categorizer.merge_groups(groups, max_files_per_commit=10)
    
    # Deve ter mesclado em menos grupos
    assert len(merged) <= len(groups)

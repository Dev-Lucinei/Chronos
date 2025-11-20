"""
Testes para o SyntaxCorrector.

Valida correção de indentação, aspas, linhas longas e espaçamento.
"""

import tempfile
from pathlib import Path

import pytest

from src.agent_tools.script_testing.syntax_corrector import SyntaxCorrector


@pytest.fixture
def syntax_corrector():
    """Fixture que retorna uma instância do SyntaxCorrector."""
    return SyntaxCorrector()


@pytest.fixture
def temp_python_file():
    """Fixture que cria um arquivo Python temporário."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
        temp_path = Path(f.name)
    yield temp_path
    # Cleanup
    if temp_path.exists():
        temp_path.unlink()
    backup_path = temp_path.with_suffix(temp_path.suffix + '.backup')
    if backup_path.exists():
        backup_path.unlink()


def test_fix_indentation_tabs_to_spaces(syntax_corrector, temp_python_file):
    """Testa conversão de tabs para espaços."""
    # Código com tabs
    code_with_tabs = """def hello():
\tprint("Hello")
\tif True:
\t\tprint("World")
"""
    
    temp_python_file.write_text(code_with_tabs, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que tabs foram convertidos
    assert result.indentation_fixed > 0
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert '\t' not in corrected_code
    assert '    print("Hello")' in corrected_code


def test_fix_indentation_inconsistent(syntax_corrector, temp_python_file):
    """Testa correção de indentação inconsistente."""
    # Código com indentação inconsistente (2 espaços, 3 espaços)
    code_inconsistent = """def hello():
  print("Hello")
   if True:
     print("World")
"""
    
    temp_python_file.write_text(code_inconsistent, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que indentação foi corrigida
    assert result.indentation_fixed > 0
    
    # Verificar código corrigido (deve ter múltiplos de 4 espaços)
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    lines = corrected_code.split('\n')
    for line in lines:
        if line and line[0] == ' ':
            leading_spaces = len(line) - len(line.lstrip(' '))
            assert leading_spaces % 4 == 0, f"Linha com indentação não múltipla de 4: {line}"


def test_standardize_quotes(syntax_corrector, temp_python_file):
    """Testa padronização de aspas."""
    # Código com aspas duplas
    code_double_quotes = '''def hello():
    name = "World"
    message = "Hello, " + name
    return message
'''
    
    temp_python_file.write_text(code_double_quotes, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que aspas foram padronizadas
    assert result.quotes_standardized > 0
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert "'World'" in corrected_code
    assert "'Hello, '" in corrected_code


def test_standardize_quotes_preserve_when_needed(syntax_corrector, temp_python_file):
    """Testa que aspas duplas são mantidas quando necessário."""
    # Código com aspas simples dentro da string
    code_with_single_quotes = """def hello():
    message = "It's a beautiful day"
    return message
"""
    
    temp_python_file.write_text(code_with_single_quotes, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar código corrigido - aspas duplas devem ser mantidas
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert '"It\'s a beautiful day"' in corrected_code or "\"It's a beautiful day\"" in corrected_code


def test_break_long_lines(syntax_corrector, temp_python_file):
    """Testa quebra de linhas longas."""
    # Código com linha longa
    code_long_line = """def calculate():
    result = some_function(argument1, argument2, argument3, argument4, argument5, argument6, argument7)
    return result
"""
    
    temp_python_file.write_text(code_long_line, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que linhas foram quebradas
    assert result.lines_broken >= 0  # Pode ser 0 se não conseguir quebrar de forma segura
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    lines = corrected_code.split('\n')
    
    # Verificar que nenhuma linha excede muito o limite (permitir alguma margem)
    for line in lines:
        if not line.strip().startswith('#'):
            assert len(line) <= 100, f"Linha ainda muito longa: {line}"


def test_fix_spacing_operators(syntax_corrector, temp_python_file):
    """Testa ajuste de espaçamento ao redor de operadores."""
    # Código sem espaçamento adequado
    code_no_spacing = """def calculate():
    a=1
    b=2
    c=a+b
    d=a*b
    return c==d
"""
    
    temp_python_file.write_text(code_no_spacing, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que espaçamento foi corrigido
    assert result.spacing_fixed > 0
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert 'a = 1' in corrected_code
    assert 'b = 2' in corrected_code
    assert 'c = a + b' in corrected_code
    assert 'd = a * b' in corrected_code
    assert 'c == d' in corrected_code


def test_fix_spacing_commas(syntax_corrector, temp_python_file):
    """Testa ajuste de espaçamento após vírgulas."""
    # Código sem espaço após vírgulas
    code_no_comma_spacing = """def hello():
    items = [1,2,3,4,5]
    result = some_function(a,b,c)
    return items,result
"""
    
    temp_python_file.write_text(code_no_comma_spacing, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que espaçamento foi corrigido
    assert result.spacing_fixed > 0
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert '[1, 2, 3, 4, 5]' in corrected_code
    assert 'some_function(a, b, c)' in corrected_code


def test_backup_creation(syntax_corrector, temp_python_file):
    """Testa criação de backup."""
    code = """def hello():
    print("Hello")
"""
    
    temp_python_file.write_text(code, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=True)
    
    # Verificar que backup foi criado
    assert result.backup_created
    
    backup_path = temp_python_file.with_suffix(temp_python_file.suffix + '.backup')
    assert backup_path.exists()
    
    # Verificar conteúdo do backup
    backup_content = backup_path.read_text(encoding='utf-8')
    assert backup_content == code


def test_syntax_validation_after_correction(syntax_corrector, temp_python_file):
    """Testa que sintaxe permanece válida após correções."""
    code = """def hello():
\tprint("Hello")
\ta=1+2
\treturn a
"""
    
    temp_python_file.write_text(code, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que sintaxe é válida após correções
    assert result.syntax_valid_after


def test_complete_correction_workflow(syntax_corrector, temp_python_file):
    """Testa fluxo completo de correção."""
    # Código com múltiplos problemas
    code_with_issues = """def calculate(a,b,c):
\tresult=a+b+c
\tif result>10:
\t\treturn "Large"
\telse:
\t\treturn "Small"
"""
    
    temp_python_file.write_text(code_with_issues, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=True)
    
    # Verificar que correções foram aplicadas
    assert result.indentation_fixed > 0
    assert result.spacing_fixed > 0
    assert result.backup_created
    assert result.syntax_valid_after
    
    # Verificar código corrigido
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    
    # Não deve ter tabs
    assert '\t' not in corrected_code
    
    # Deve ter espaçamento adequado
    assert 'result = a + b + c' in corrected_code
    assert 'result > 10' in corrected_code
    
    # Deve ter indentação de 4 espaços
    lines = corrected_code.split('\n')
    for line in lines:
        if line and line[0] == ' ':
            leading_spaces = len(line) - len(line.lstrip(' '))
            assert leading_spaces % 4 == 0


def test_no_changes_needed(syntax_corrector, temp_python_file):
    """Testa código que já está correto."""
    # Código já formatado corretamente
    code_correct = """def hello():
    name = 'World'
    message = 'Hello, ' + name
    return message
"""
    
    temp_python_file.write_text(code_correct, encoding='utf-8')
    
    result = syntax_corrector.correct_syntax(temp_python_file, backup=False)
    
    # Verificar que poucas ou nenhuma correção foi necessária
    assert result.syntax_valid_after
    
    # Código deve permanecer praticamente o mesmo
    corrected_code = temp_python_file.read_text(encoding='utf-8')
    assert 'def hello():' in corrected_code
    assert 'return message' in corrected_code

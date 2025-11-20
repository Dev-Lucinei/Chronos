# SyntaxCorrector - Correção Automática de Sintaxe e Formatação

## Visão Geral

O `SyntaxCorrector` é um componente do sistema de teste e correção de scripts Python que corrige automaticamente problemas de sintaxe e formatação em código Python. Ele padroniza indentação, aspas, quebra linhas longas e ajusta espaçamento conforme as diretrizes do PEP 8.

## Funcionalidades

### 1. Correção de Indentação

- **Conversão de Tabs para Espaços**: Converte todos os tabs para 4 espaços
- **Padronização de Indentação**: Garante que a indentação seja múltiplo de 4 espaços
- **Correção de Indentação Inconsistente**: Ajusta indentação que não segue o padrão

**Exemplo:**
```python
# Antes
def hello():
\tprint("Hello")  # Tab
  print("World")  # 2 espaços

# Depois
def hello():
    print("Hello")  # 4 espaços
    print("World")  # 4 espaços
```

### 2. Padronização de Aspas

- **Aspas Simples como Padrão**: Converte aspas duplas para simples
- **Preservação Quando Necessário**: Mantém aspas duplas quando a string contém aspas simples
- **Respeito a Docstrings**: Não modifica docstrings

**Exemplo:**
```python
# Antes
name = "World"
message = "Hello, " + name

# Depois
name = 'World'
message = 'Hello, ' + name
```

### 3. Quebra de Linhas Longas

- **Detecção de Linhas Longas**: Identifica linhas com mais de 79 caracteres
- **Quebra Inteligente**: Quebra em vírgulas, operadores lógicos ou de comparação
- **Preservação de Legibilidade**: Mantém a estrutura lógica do código

**Estratégias de Quebra:**
1. Quebra em vírgulas (listas, argumentos de função)
2. Quebra em operadores lógicos (`and`, `or`)
3. Quebra em operadores de comparação (`==`, `!=`, `<`, `>`, etc.)

**Exemplo:**
```python
# Antes
result = some_function(arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8)

# Depois
result = some_function(
    arg1,
    arg2,
    arg3,
    arg4,
    arg5,
    arg6,
    arg7,
    arg8
)
```

### 4. Ajuste de Espaçamento

- **Espaço ao Redor de Operadores**: Adiciona espaços ao redor de operadores de atribuição, aritméticos e de comparação
- **Espaço Após Vírgulas**: Garante espaço após vírgulas
- **Remoção de Espaços Múltiplos**: Remove espaços duplicados (exceto indentação)

**Exemplo:**
```python
# Antes
a=1
b=2
c=a+b
items=[1,2,3,4,5]

# Depois
a = 1
b = 2
c = a + b
items = [1, 2, 3, 4, 5]
```

## Uso

### Uso Básico

```python
from src.agent_tools.script_testing import SyntaxCorrector

# Criar corretor
corrector = SyntaxCorrector()

# Corrigir arquivo
result = corrector.correct_syntax('script.py', backup=True)

# Exibir resultados
print(result)
print(f"Indentação corrigida: {result.indentation_fixed} linhas")
print(f"Aspas padronizadas: {result.quotes_standardized} strings")
print(f"Espaçamento corrigido: {result.spacing_fixed} linhas")
```

### Sem Backup

```python
# Corrigir sem criar backup
result = corrector.correct_syntax('script.py', backup=False)
```

### Verificar Correções Aplicadas

```python
result = corrector.correct_syntax('script.py')

# Listar todas as correções
for correction in result.corrections:
    print(f"{correction.type}: {correction.description}")
    print(f"  Linha {correction.line_number}")
    print(f"  Confiança: {correction.confidence:.0%}")
```

## Estruturas de Dados

### SyntaxCorrectionAction

Representa uma ação de correção individual:

```python
@dataclass
class SyntaxCorrectionAction:
    type: str                    # INDENTATION, QUOTES, LINE_LENGTH, SPACING
    description: str             # Descrição da correção
    file_path: Path             # Caminho do arquivo
    line_number: int            # Número da linha
    original_code: str          # Código original
    corrected_code: str         # Código corrigido
    confidence: float           # Confiança (0.0 a 1.0)
    applied: bool               # Se foi aplicada
```

### SyntaxCorrectionResult

Resultado da correção de um script:

```python
@dataclass
class SyntaxCorrectionResult:
    path: Path                      # Caminho do arquivo
    corrections: List[SyntaxCorrectionAction]  # Lista de correções
    indentation_fixed: int          # Linhas com indentação corrigida
    quotes_standardized: int        # Strings com aspas padronizadas
    lines_broken: int               # Linhas longas quebradas
    spacing_fixed: int              # Linhas com espaçamento corrigido
    backup_created: bool            # Se backup foi criado
    syntax_valid_after: bool        # Se sintaxe é válida após correções
```

## Configuração

### Parâmetros Configuráveis

```python
corrector = SyntaxCorrector()

# Alterar tamanho da indentação (padrão: 4)
corrector.indent_size = 4

# Alterar comprimento máximo de linha (padrão: 79)
corrector.max_line_length = 79
```

## Validação

O `SyntaxCorrector` valida automaticamente a sintaxe após aplicar correções:

```python
result = corrector.correct_syntax('script.py')

if result.syntax_valid_after:
    print("✓ Sintaxe válida após correções")
else:
    print("✗ Erro de sintaxe após correções")
```

## Backup

Por padrão, o corretor cria um backup antes de aplicar correções:

```python
# Backup é criado automaticamente
result = corrector.correct_syntax('script.py', backup=True)

# Arquivo de backup: script.py.backup
```

## Conformidade com PEP 8

O `SyntaxCorrector` segue as diretrizes do PEP 8:

- **Indentação**: 4 espaços por nível
- **Comprimento de Linha**: Máximo de 79 caracteres para código
- **Aspas**: Aspas simples como padrão
- **Espaçamento**: Espaços ao redor de operadores e após vírgulas
- **Tabs**: Convertidos para espaços

## Limitações

1. **Quebra de Linhas**: Nem todas as linhas longas podem ser quebradas automaticamente de forma segura
2. **Docstrings**: Docstrings não são modificadas para preservar formatação intencional
3. **Comentários**: Comentários não são modificados
4. **Strings Multilinha**: Strings multilinha não são modificadas

## Exemplos

### Exemplo Completo

```python
from pathlib import Path
from src.agent_tools.script_testing import SyntaxCorrector

# Criar corretor
corrector = SyntaxCorrector()

# Corrigir arquivo
script_path = Path('my_script.py')
result = corrector.correct_syntax(script_path, backup=True)

# Exibir estatísticas
print(f"Correções aplicadas: {len(result.corrections)}")
print(f"Indentação: {result.indentation_fixed} linhas")
print(f"Aspas: {result.quotes_standardized} strings")
print(f"Linhas longas: {result.lines_broken} quebradas")
print(f"Espaçamento: {result.spacing_fixed} linhas")

# Verificar se sintaxe é válida
if result.syntax_valid_after:
    print("✓ Código corrigido com sucesso!")
else:
    print("✗ Erro na correção")
```

### Exemplo com Múltiplos Arquivos

```python
from pathlib import Path
from src.agent_tools.script_testing import SyntaxCorrector

corrector = SyntaxCorrector()

# Corrigir múltiplos arquivos
scripts = Path('src').rglob('*.py')

for script in scripts:
    print(f"Corrigindo {script}...")
    result = corrector.correct_syntax(script, backup=True)
    print(f"  {len(result.corrections)} correções aplicadas")
```

## Demonstração

Execute o script de demonstração para ver o `SyntaxCorrector` em ação:

```bash
python examples/demo_syntax_corrector.py
```

## Testes

Execute os testes para validar a funcionalidade:

```bash
python -m pytest tests/test_syntax_corrector.py -v
```

Ou use o script de validação:

```bash
python validate_syntax_corrector.py
```

## Integração com Outros Componentes

O `SyntaxCorrector` pode ser usado em conjunto com outros componentes:

```python
from src.agent_tools.script_testing import (
    ScriptAnalyzer,
    AutoCorrector,
    SyntaxCorrector
)

# 1. Analisar sintaxe
analyzer = ScriptAnalyzer()
syntax_result = analyzer.analyze_syntax('script.py')

# 2. Corrigir imports
import_corrector = AutoCorrector()
import_result = import_corrector.correct_imports('script.py')

# 3. Corrigir sintaxe e formatação
syntax_corrector = SyntaxCorrector()
syntax_result = syntax_corrector.correct_syntax('script.py')
```

## Requisitos Atendidos

Este componente atende aos seguintes requisitos da especificação:

- **Requirement 8.1**: Padronizar indentação para 4 espaços por nível
- **Requirement 8.2**: Converter tabs para espaços
- **Requirement 8.3**: Padronizar aspas para aspas simples
- **Requirement 8.4**: Quebrar linhas com mais de 79 caracteres
- **Requirement 8.5**: Ajustar espaçamento ao redor de operadores
- **Requirement 8.6**: Validar sintaxe após correções

## Contribuindo

Para adicionar novas funcionalidades ao `SyntaxCorrector`:

1. Adicione o método de correção na classe `SyntaxCorrector`
2. Atualize o método `correct_syntax` para chamar o novo método
3. Adicione testes em `tests/test_syntax_corrector.py`
4. Atualize esta documentação

## Referências

- [PEP 8 - Style Guide for Python Code](https://www.python.org/dev/peps/pep-0008/)
- [Python AST Module](https://docs.python.org/3/library/ast.html)
- [Python Regular Expressions](https://docs.python.org/3/library/re.html)

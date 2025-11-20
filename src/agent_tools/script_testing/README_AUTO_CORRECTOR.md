# AutoCorrector - Correção Automática de Imports

## Visão Geral

O **AutoCorrector** é um componente do Sistema de Teste e Correção de Scripts que corrige automaticamente problemas de imports em código Python. Ele implementa os requisitos 7.1 a 7.6 da especificação, fornecendo correção automática de imports não utilizados, adição de imports faltantes, organização e validação pós-correção.

## Funcionalidades

### 1. Remoção de Imports Não Utilizados (Req 7.1)

Remove automaticamente imports que não são utilizados no código:

```python
# Antes
import os
import sys
import json

print('Hello World')

# Depois
print('Hello World')
```

**Características:**
- Analisa AST para identificar nomes usados no código
- Compara com imports declarados
- Remove imports com confiança >= 80%
- Preserva imports com wildcard (`from X import *`)

### 2. Adição de Imports Faltantes (Req 7.2)

Detecta nomes não definidos e adiciona imports necessários:

```python
# Antes
x = Path('/tmp')

# Depois
import pathlib

x = Path('/tmp')
```

**Características:**
- Detecta NameError potenciais
- Resolve módulo correto para nomes comuns
- Suporta mapeamento extensível de nomes para módulos
- Adiciona imports com confiança >= 80%

### 3. Organização de Imports (Req 7.3, 7.4, 7.5)

Organiza imports seguindo PEP 8:

```python
# Antes
from pathlib import Path
import sys
import requests
import os

# Depois
import os
import sys

import requests

from pathlib import Path
```

**Características:**
- Agrupa em: stdlib, third-party, local
- Ordena alfabeticamente dentro de cada grupo
- Separa grupos com linha em branco
- Converte imports relativos para absolutos quando apropriado

### 4. Validação Pós-Correção (Req 7.6)

Garante que correções preservam funcionalidade:

```python
result = corrector.correct_imports(script_path, backup=True)

assert result.syntax_valid_after  # Sintaxe válida
assert result.backup_created      # Backup criado
```

**Características:**
- Valida sintaxe após cada correção
- Cria backup antes de aplicar mudanças
- Verifica que funcionalidade foi preservada
- Permite rollback em caso de problemas

## Uso

### Uso Básico

```python
from src.agent_tools.script_testing import AutoCorrector

# Criar corretor
corrector = AutoCorrector()

# Corrigir imports de um script
result = corrector.correct_imports('script.py', backup=True)

# Verificar resultados
print(f"Imports removidos: {result.unused_imports_removed}")
print(f"Imports adicionados: {result.missing_imports_added}")
print(f"Imports organizados: {result.imports_organized}")
print(f"Sintaxe válida: {result.syntax_valid_after}")
```

### Análise de Correções

```python
# Obter detalhes das correções
for correction in result.corrections:
    if correction.applied:
        print(f"Tipo: {correction.type}")
        print(f"Descrição: {correction.description}")
        print(f"Confiança: {correction.confidence:.0%}")
        print(f"Linha: {correction.line_number}")
```

### Sem Backup

```python
# Corrigir sem criar backup (use com cuidado!)
result = corrector.correct_imports('script.py', backup=False)
```

## Classes Principais

### AutoCorrector

Classe principal que coordena todas as correções.

**Métodos:**
- `correct_imports(script_path, backup=True)`: Corrige imports de um script
- `_find_unused_imports(script_path, source_code)`: Identifica imports não utilizados
- `_find_missing_imports(script_path, source_code)`: Identifica imports faltantes
- `_organize_imports(script_path, source_code)`: Organiza e ordena imports
- `_validate_syntax(file_path)`: Valida sintaxe após correções

### CorrectionAction

Representa uma ação de correção.

**Atributos:**
- `type`: Tipo de correção (REMOVE_IMPORT, ADD_IMPORT, ORGANIZE_IMPORTS)
- `description`: Descrição da correção
- `file_path`: Caminho do arquivo
- `line_number`: Número da linha
- `original_code`: Código original
- `corrected_code`: Código corrigido
- `confidence`: Nível de confiança (0.0 a 1.0)
- `applied`: Se a correção foi aplicada

### ImportCorrectionResult

Resultado da correção de imports.

**Atributos:**
- `path`: Caminho do arquivo corrigido
- `corrections`: Lista de correções aplicadas
- `unused_imports_removed`: Número de imports removidos
- `missing_imports_added`: Número de imports adicionados
- `imports_organized`: Se imports foram organizados
- `backup_created`: Se backup foi criado
- `syntax_valid_after`: Se sintaxe permanece válida

## Algoritmos

### Detecção de Imports Não Utilizados

1. Fazer parsing do código com AST
2. Extrair todos os imports
3. Identificar nomes usados no código (ast.Name, ast.Attribute)
4. Para cada import:
   - Verificar se nome é usado
   - Se não usado e confiança >= 80%: marcar para remoção
5. Remover imports marcados

### Detecção de Imports Faltantes

1. Fazer parsing do código com AST
2. Identificar nomes usados (ast.Load)
3. Identificar nomes definidos (ast.Store, funções, classes, imports)
4. Calcular nomes não definidos = usados - definidos - builtins
5. Para cada nome não definido:
   - Resolver módulo usando mapeamento
   - Se módulo encontrado: adicionar import

### Organização de Imports

1. Extrair todos os imports do código
2. Classificar cada import:
   - Stdlib: módulos da biblioteca padrão
   - Third-party: pacotes instalados
   - Local: módulos do projeto
3. Ordenar alfabeticamente dentro de cada grupo
4. Construir seção de imports:
   - Grupo stdlib
   - Linha em branco
   - Grupo third-party
   - Linha em branco
   - Grupo local
5. Substituir seção de imports no código

## Configuração

### Mapeamento de Nomes Comuns

O AutoCorrector inclui mapeamento para nomes comuns:

```python
common_imports = {
    'Path': 'pathlib',
    'datetime': 'datetime',
    'defaultdict': 'collections',
    'List': 'typing',
    'Dict': 'typing',
    'Optional': 'typing',
    # ... mais mapeamentos
}
```

Para adicionar novos mapeamentos, estenda o método `_resolve_module_for_name()`.

### Threshold de Confiança

Correções são aplicadas apenas se confiança >= 80%:

```python
if correction.confidence >= 0.8:
    # Aplicar correção
    correction.applied = True
```

## Exemplos

### Exemplo 1: Remover Imports Não Utilizados

```python
from src.agent_tools.script_testing import AutoCorrector

corrector = AutoCorrector()
result = corrector.correct_imports('messy_script.py')

print(f"Removidos {result.unused_imports_removed} imports não utilizados")
```

### Exemplo 2: Organizar Imports

```python
# Script com imports desorganizados
code = """
from pathlib import Path
import sys
import requests
import os
"""

# Após correção:
# import os
# import sys
#
# import requests
#
# from pathlib import Path
```

### Exemplo 3: Workflow Completo

```python
from pathlib import Path
from src.agent_tools.script_testing import AutoCorrector

# Processar múltiplos scripts
scripts = Path('src').rglob('*.py')
corrector = AutoCorrector()

for script in scripts:
    result = corrector.correct_imports(script, backup=True)

    if result.corrections:
        print(f"\n{script.name}:")
        print(f"  Removidos: {result.unused_imports_removed}")
        print(f"  Adicionados: {result.missing_imports_added}")
        print(f"  Organizados: {result.imports_organized}")
```

## Limitações

1. **Imports Dinâmicos**: Não detecta imports dinâmicos (`__import__()`, `importlib.import_module()`)
2. **Imports em Strings**: Não detecta nomes em strings ou comentários
3. **Wildcard Imports**: Não remove `from X import *` (pode ser usado implicitamente)
4. **Imports Relativos Complexos**: Pode ter dificuldade com imports relativos muito aninhados
5. **Nomes Ambíguos**: Pode não resolver corretamente nomes que existem em múltiplos módulos

## Boas Práticas

1. **Sempre Criar Backup**: Use `backup=True` ao corrigir código importante
2. **Validar Testes**: Execute testes após correções para garantir funcionalidade
3. **Revisar Correções**: Revise correções antes de commit
4. **Processar em Lote**: Processe múltiplos arquivos de uma vez
5. **Usar Controle de Versão**: Tenha código em git antes de aplicar correções

## Integração

### Com ScriptAnalyzer

```python
from src.agent_tools.script_testing import ScriptAnalyzer, AutoCorrector

analyzer = ScriptAnalyzer()
corrector = AutoCorrector()

# Analisar primeiro
syntax_result = analyzer.analyze_syntax('script.py')

if syntax_result.is_valid:
    # Corrigir se sintaxe válida
    correction_result = corrector.correct_imports('script.py')
```

### Com Pipeline de Análise

```python
from pathlib import Path
from src.agent_tools.script_testing import (
    ScriptDiscovery,
    ScriptAnalyzer,
    AutoCorrector
)

# 1. Descobrir scripts
discovery = ScriptDiscovery()
scripts = discovery.discover(Path('src'))

# 2. Analisar sintaxe
analyzer = ScriptAnalyzer()
valid_scripts = []

for script in scripts:
    result = analyzer.analyze_syntax(script)
    if result.is_valid:
        valid_scripts.append(script)

# 3. Corrigir imports
corrector = AutoCorrector()

for script in valid_scripts:
    result = corrector.correct_imports(script, backup=True)
    print(f"{script.name}: {len(result.corrections)} correções")
```

## Testes

Execute os testes com:

```bash
python -m pytest tests/test_auto_corrector.py -v
```

Ou use o script de teste simples:

```bash
python test_auto_corrector_simple.py
```

## Demo

Execute a demo completa:

```bash
python examples/demo_auto_corrector.py
```

A demo mostra:
1. Correção básica de imports
2. Organização de imports (PEP 8)
3. Adição de imports faltantes
4. Workflow completo de correção

## Referências

- **PEP 8**: Style Guide for Python Code
- **Requirement 7**: Correção Automática de Imports (requirements.md)
- **Design**: AutoCorrector Component (design.md)
- **Tasks**: Fase 6 - Correção Automática de Imports (tasks.md)

## Próximos Passos

O AutoCorrector implementa a Fase 6 do projeto. As próximas fases incluem:

- **Fase 7**: Correção de Sintaxe e Formatação
- **Fase 8**: Padronização de Paths
- **Fase 9**: Otimização de Código
- **Fase 10**: Documentação e Type Hints

## Contribuindo

Para adicionar novos tipos de correção:

1. Adicione novo tipo em `CorrectionAction.type`
2. Implemente método de detecção (ex: `_find_X_issues()`)
3. Implemente método de correção (ex: `_correct_X()`)
4. Adicione ao método `correct_imports()`
5. Adicione testes em `tests/test_auto_corrector.py`

## Licença

Este componente faz parte do Agent Tools Toolkit.

# 🚀 Como Usar as Ferramentas Metodológicas

## ⚡ Início Rápido

### 1. Execute o Exemplo Prático
```bash
python exemplo_uso_ferramentas.py
```

### 2. Imports Básicos
```python
from agent_tools.methodology import (
    run_development_cycle,    # Fluxo completo
    execute_safely,          # Execução segura
    validate_implementation, # Validação
    auto_correct            # Auto-correção
)
```

## 🔄 Fluxos Principais

### Ciclo Completo de Desenvolvimento
```python
resultado = run_development_cycle(
    user_request="Criar uma API REST para usuários",
    flow_name='full-development-cycle'
)

print(f"Código final: {resultado['final_code']}")
```

### Apenas Planejamento
```python
plano = run_development_cycle(
    user_request="Sistema de autenticação",
    flow_name='spec-impact-design-tasks'
)

print(f"Plano: {plano}")
```

## 🛠️ Ferramentas Individuais

### 🔒 Execução Segura
```python
codigo = """
def fibonacci(n):
    if n <= 1: return n
    return fibonacci(n-1) + fibonacci(n-2)

print(fibonacci(10))
"""

resultado = execute_safely(codigo)
print(f"Saída: {resultado.output}")
```

### ✅ Validação
```python
validacao = validate_implementation(
    task_description="Implementar fibonacci",
    implementation_code=codigo
)

print(f"Passou: {validacao.passed}")
print(f"Score: {validacao.overall_score:.2f}")
```

### 🔧 Auto-Correção
```python
codigo_buggy = """
def dividir(a, b):
    return a / b  # Bug: divisão por zero

print(dividir(10, 0))
"""

correcao = auto_correct(
    error_info="ZeroDivisionError: division by zero",
    original_code=codigo_buggy
)

print(f"Código corrigido: {correcao.corrected_code}")
```

## 📋 Ferramentas de Planejamento

### Gerar Requisitos
```python
from agent_tools.methodology import generate_spec

spec = generate_spec("Criar sistema de tarefas")
print(spec["requirements_content"])
```

### Gerar Design
```python
from agent_tools.methodology import propose_design

design = propose_design("# Requisitos do sistema...")
print(design)
```

### Decompor Tarefas
```python
from agent_tools.methodology import decompose_into_tasks

tarefas = decompose_into_tasks("# Design técnico...")
print(tarefas)
```

## ⚙️ Configurações Avançadas

### Sandbox Personalizado
```python
from agent_tools.methodology.sandbox_executor import SandboxConfig

config = SandboxConfig(
    timeout=60,
    max_memory_mb=512,
    allowed_imports=['json', 'math', 'requests']
)

resultado = execute_safely(codigo, config=config)
```

### Validação Customizada
```python
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType

criterios = [
    ValidationCriteria(
        name="Performance",
        description="Deve executar rapidamente",
        validation_type=ValidationType.PERFORMANCE,
        weight=2.0
    )
]

validacao = validate_implementation(
    task_description="Algoritmo eficiente",
    implementation_code=codigo,
    custom_criteria=criterios
)
```

## 🎯 Casos de Uso Comuns

### Desenvolver Função
```python
# 1. Planejar
plano = run_development_cycle(
    "Implementar ordenação por merge sort",
    'spec-impact-design-tasks'
)

# 2. Implementar (manual ou gerada)
codigo = """
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    # ... implementação
"""

# 3. Validar
validacao = validate_implementation("Merge sort", codigo)

# 4. Corrigir se necessário
if not validacao.passed:
    correcao = auto_correct(validacao.summary, codigo)
    codigo = correcao.corrected_code

# 5. Testar
resultado = execute_safely(codigo)
```

### Corrigir Bug
```python
# Código com problema
codigo_problema = "..."
erro = "TypeError: ..."

# Auto-correção
correcao = auto_correct(erro, codigo_problema)

# Testar correção
if correcao.overall_confidence > 0.7:
    resultado = execute_safely(correcao.corrected_code)
    if resultado.success:
        print("Bug corrigido com sucesso!")
```

### Validar Código Existente
```python
from agent_tools.methodology.conductor import MethodologyConductor

conductor = MethodologyConductor()

resultado = conductor.execute_flow('validate-and-correct', {
    'task_description': 'Função de cálculo',
    'code': codigo_existente
})

print(f"Validação: {resultado['validation'].passed}")
if resultado['correction']:
    print(f"Código melhorado: {resultado['final_code']}")
```

## 🚨 Tratamento de Erros

```python
try:
    resultado = execute_safely(codigo)
    if not resultado.success:
        print(f"Erro: {resultado.error}")
        
        # Tentar correção
        correcao = auto_correct(resultado.error, codigo)
        if correcao.overall_confidence > 0.5:
            codigo_corrigido = correcao.corrected_code
            
except Exception as e:
    print(f"Erro inesperado: {e}")
```

## 📊 Monitoramento

```python
import logging

# Ativar logs detalhados
logging.getLogger('agent_tools.methodology').setLevel(logging.DEBUG)

# Métricas
resultado = execute_safely(codigo)
print(f"Tempo: {resultado.execution_time:.3f}s")

validacao = validate_implementation(tarefa, codigo)
print(f"Score: {validacao.overall_score:.2f}")
```

## 📚 Documentação Completa

- **Guia Detalhado**: `docs/methodology/usage_guide.md`
- **Documentação Técnica**: `docs/methodology/advanced_tools.md`
- **Exemplo Prático**: `exemplo_uso_ferramentas.py`

## 🎉 Comandos Mais Usados

```python
# Desenvolvimento completo
resultado = run_development_cycle("sua ideia", 'full-development-cycle')

# Execução rápida
resultado = execute_safely("seu código")

# Validação rápida
validacao = validate_implementation("tarefa", "código")

# Correção rápida
correcao = auto_correct("erro", "código")
```

---

**Execute `python exemplo_uso_ferramentas.py` para ver tudo funcionando!** 🚀
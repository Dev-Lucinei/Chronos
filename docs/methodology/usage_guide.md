# Guia de Uso das Ferramentas Metodológicas

## 🚀 Como Chamar as Ferramentas

### 1. Importações Básicas

```python
# Importar todas as ferramentas
from agent_tools.methodology import (
    generate_spec,
    analyze_impact,
    propose_design,
    decompose_into_tasks,
    execute_safely,
    validate_implementation,
    auto_correct,
    run_development_cycle
)

# Ou importar individualmente
from agent_tools.methodology.spec_tool import generate_spec
from agent_tools.methodology.design_tool import propose_design
from agent_tools.methodology.sandbox_executor import execute_safely
```

## 📋 Ferramentas Individuais

### 1. Spec Tool - Gerar Requisitos

```python
# Uso básico
user_request = "Criar uma API REST para gerenciar usuários"
spec_result = generate_spec(user_request)

print("Requisitos gerados:")
print(spec_result["requirements_content"])
```

### 2. Impact Analysis Tool - Analisar Impacto

```python
# Analisar impacto de mudanças
requirements = """
# Requisitos: Sistema de Autenticação
- Implementar login/logout
- Gerenciar sessões de usuário
- Validar permissões
"""

impact_result = analyze_impact(
    requirements_content=requirements,
    codebase_context="Sistema web existente com Django"
)

print(f"Nível de risco: {impact_result['risk_level']}")
print(f"Componentes impactados: {impact_result['direct_impact']}")
```

### 3. Design Tool - Gerar Design Técnico

```python
# Gerar documento de design
requirements = "# Requisitos do sistema..."
impact_analysis = {"risk_level": "medium", "direct_impact": ["auth", "database"]}

design_doc = propose_design(
    requirements_content=requirements,
    impact_analysis=impact_analysis
)

print("Design técnico:")
print(design_doc)
```

### 4. Task Decomposition Tool - Decompor em Tarefas

```python
# Decompor design em tarefas
design_document = """
# Design Técnico
## Arquitetura
Sistema em camadas com API REST...
"""

tasks_doc = decompose_into_tasks(design_document)
print("Plano de implementação:")
print(tasks_doc)

# Funcionalidades avançadas
from agent_tools.methodology.task_decomposition_tool import (
    extract_task_metadata,
    validate_task_dependencies,
    generate_task_summary
)

# Extrair metadados
tasks = extract_task_metadata(tasks_doc)
for task in tasks:
    print(f"Tarefa: {task['title']}")
    print(f"Estimativa: {task['estimation']}")
    print(f"Dependências: {task['dependencies']}")

# Validar dependências
validation = validate_task_dependencies(tasks)
if not validation['valid']:
    print("Erros nas dependências:", validation['errors'])

# Gerar resumo
summary = generate_task_summary(tasks)
print(summary)
```

### 5. Sandbox Executor - Execução Segura

```python
# Execução básica
code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

result = fibonacci(10)
print(f"Fibonacci(10) = {result}")
"""

result = execute_safely(code)
print(f"Sucesso: {result.success}")
print(f"Saída: {result.output}")
print(f"Tempo: {result.execution_time:.3f}s")

# Execução com configuração customizada
from agent_tools.methodology.sandbox_executor import SandboxConfig

config = SandboxConfig(
    timeout=60,
    max_memory_mb=256,
    allowed_imports=['json', 'math', 'datetime'],
    blocked_imports=['os', 'subprocess']
)

result = execute_safely(code, config=config)

# Execução com contexto
context = {
    'data': [1, 2, 3, 4, 5],
    'multiplier': 2
}

code_with_context = """
result = [x * multiplier for x in data]
print(f"Resultado: {result}")
"""

result = execute_safely(code_with_context, context=context)

# Execução com dependências
from agent_tools.methodology.sandbox_executor import execute_with_dependencies

code_with_deps = """
import requests
response = requests.get('https://httpbin.org/json')
print(f"Status: {response.status_code}")
"""

result = execute_with_dependencies(
    code=code_with_deps,
    dependencies=['requests']
)

# Execução de testes
from agent_tools.methodology.sandbox_executor import execute_test_suite

target_code = """
def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
"""

test_code = """
import unittest

class TestMath(unittest.TestCase):
    def test_add(self):
        self.assertEqual(add(2, 3), 5)
    
    def test_multiply(self):
        self.assertEqual(multiply(4, 5), 20)

if __name__ == '__main__':
    unittest.main()
"""

result = execute_test_suite(test_code, target_code)
print(f"Testes passaram: {result.success}")
```

### 6. Validation Tool - Validar Implementações

```python
# Validação básica
task_description = "Implementar função que calcula fatorial"
implementation = """
def factorial(n):
    '''Calcula o fatorial de n.'''
    if n <= 1:
        return 1
    return n * factorial(n-1)

# Teste
print(factorial(5))
"""

validation_result = validate_implementation(
    task_description=task_description,
    implementation_code=implementation
)

print(f"Passou: {validation_result.passed}")
print(f"Score: {validation_result.overall_score:.2f}")
print(validation_result.summary)

# Validação com critérios customizados
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType

custom_criteria = [
    ValidationCriteria(
        name="Performance adequada",
        description="Função deve executar rapidamente",
        validation_type=ValidationType.PERFORMANCE,
        required=True,
        weight=2.0
    ),
    ValidationCriteria(
        name="Documentação completa",
        description="Todas as funções devem ter docstrings",
        validation_type=ValidationType.STRUCTURAL,
        required=False,
        weight=1.0
    ),
    ValidationCriteria(
        name="Tratamento de erros",
        description="Deve validar entradas",
        validation_type=ValidationType.BEHAVIORAL,
        required=True,
        weight=1.5
    )
]

validation_result = validate_implementation(
    task_description=task_description,
    implementation_code=implementation,
    custom_criteria=custom_criteria
)

# Analisar resultados detalhados
for result in validation_result.individual_results:
    status = "✅" if result.passed else "❌"
    print(f"{status} {result.criteria_name}: {result.score:.2f}")
    print(f"   {result.message}")

# Ver recomendações
if validation_result.recommendations:
    print("\nRecomendações:")
    for rec in validation_result.recommendations:
        print(f"- {rec}")
```

### 7. Self Correction Tool - Auto-Correção

```python
# Correção básica
buggy_code = """
def divide(a, b):
    return a / b  # Sem tratamento de divisão por zero

result = divide(10, 0)
print(result)
"""

error_info = "ZeroDivisionError: division by zero"

correction_plan = auto_correct(
    error_info=error_info,
    original_code=buggy_code,
    context={'task_description': 'Implementar divisão segura'}
)

print(f"Confiança: {correction_plan.overall_confidence:.2f}")
print(f"Número de sugestões: {len(correction_plan.suggestions)}")
print("\nCódigo corrigido:")
print(correction_plan.corrected_code)

# Correção baseada em validação
validation_result = validate_implementation(
    task_description="Implementar calculadora",
    implementation_code=buggy_code
)

if not validation_result.passed:
    correction_plan = auto_correct(
        error_info=validation_result.summary,
        original_code=buggy_code,
        context={'task_description': 'Implementar calculadora'},
        validation_result=validation_result
    )
    
    print("Correções sugeridas:")
    for suggestion in correction_plan.suggestions:
        print(f"- {suggestion.description} (confiança: {suggestion.confidence:.2f})")
        print(f"  Explicação: {suggestion.explanation}")
```

## 🔄 Fluxos Integrados

### 1. Fluxo Básico de Planejamento

```python
# Fluxo: requisitos → impacto → design → tarefas
user_request = "Criar sistema de notificações por email"

result = run_development_cycle(
    user_request=user_request,
    flow_name='spec-impact-design-tasks'
)

print("Plano de implementação:")
print(result)
```

### 2. Ciclo Completo de Desenvolvimento

```python
# Fluxo completo: planejamento → implementação → validação → correção
user_request = "Implementar API de upload de arquivos com validação"

result = run_development_cycle(
    user_request=user_request,
    flow_name='full-development-cycle'
)

print("=== RESULTADOS DO CICLO COMPLETO ===")
print(f"Planejamento: {len(result['planning'])} caracteres")
print(f"Implementação gerada: {len(result['implementation'])} caracteres")
print(f"Validação passou: {result['validation'].passed}")
print(f"Score de validação: {result['validation'].overall_score:.2f}")

if result['correction']:
    print(f"Correções aplicadas: {len(result['correction'].suggestions)}")
    print("Código final corrigido disponível")
else:
    print("Nenhuma correção necessária")

print("\nCódigo final:")
print(result['final_code'])
```

### 3. Validação e Correção de Código Existente

```python
from agent_tools.methodology.conductor import MethodologyConductor

conductor = MethodologyConductor()

existing_code = """
def process_data(data):
    # Código existente com problemas
    result = []
    for item in data:
        if item > 0:
            result.append(item * 2)
    return result
"""

result = conductor.execute_flow('validate-and-correct', {
    'task_description': 'Processar lista de números positivos',
    'code': existing_code
})

print("Validação:", result['validation'].passed)
if result['correction']:
    print("Código corrigido:")
    print(result['final_code'])
```

## 🛠️ Configurações Avançadas

### Configuração do Sandbox

```python
from agent_tools.methodology.sandbox_executor import (
    SandboxConfig, 
    create_safe_config, 
    create_testing_config
)

# Configuração personalizada
custom_config = SandboxConfig(
    timeout=120,                    # 2 minutos
    max_memory_mb=1024,            # 1GB
    max_cpu_percent=90,            # 90% CPU
    allowed_imports=[
        'json', 'math', 'datetime', 'time',
        'collections', 'itertools', 'functools',
        'requests', 'pandas', 'numpy'
    ],
    blocked_imports=[
        'os', 'sys', 'subprocess', 'importlib'
    ],
    working_directory='/tmp/sandbox',
    environment_vars={
        'DEBUG': 'false',
        'API_KEY': 'test_key'
    }
)

# Configurações pré-definidas
safe_config = create_safe_config()      # Configuração segura padrão
test_config = create_testing_config()   # Configuração para testes

result = execute_safely(code, config=custom_config)
```

### Configuração de Validação

```python
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType

# Critérios para API REST
api_criteria = [
    ValidationCriteria(
        name="Endpoints documentados",
        description="Todos os endpoints devem ter docstrings",
        validation_type=ValidationType.STRUCTURAL,
        required=True,
        weight=2.0
    ),
    ValidationCriteria(
        name="Tratamento de HTTP errors",
        description="Deve tratar códigos de erro HTTP",
        validation_type=ValidationType.BEHAVIORAL,
        required=True,
        weight=2.0
    ),
    ValidationCriteria(
        name="Validação de entrada",
        description="Deve validar dados de entrada",
        validation_type=ValidationType.SECURITY,
        required=True,
        weight=1.5
    ),
    ValidationCriteria(
        name="Performance de resposta",
        description="Endpoints devem responder rapidamente",
        validation_type=ValidationType.PERFORMANCE,
        required=False,
        weight=1.0
    )
]

# Critérios para algoritmos
algorithm_criteria = [
    ValidationCriteria(
        name="Complexidade adequada",
        description="Algoritmo deve ter complexidade aceitável",
        validation_type=ValidationType.PERFORMANCE,
        required=True,
        weight=3.0
    ),
    ValidationCriteria(
        name="Casos extremos",
        description="Deve tratar casos extremos",
        validation_type=ValidationType.BEHAVIORAL,
        required=True,
        weight=2.0
    )
]
```

## 📊 Monitoramento e Debug

### Logging Detalhado

```python
import logging

# Configurar logging para debug
logging.basicConfig(level=logging.DEBUG)

# Ou configurar apenas para o módulo methodology
methodology_logger = logging.getLogger('agent_tools.methodology')
methodology_logger.setLevel(logging.DEBUG)

# Criar handler personalizado
handler = logging.StreamHandler()
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
methodology_logger.addHandler(handler)

# Agora as ferramentas vão gerar logs detalhados
result = execute_safely(code)
```

### Análise de Métricas

```python
# Métricas de execução
result = execute_safely(code)
print(f"Tempo de execução: {result.execution_time:.3f}s")
print(f"Código de saída: {result.exit_code}")
print(f"Sucesso: {result.success}")
print(f"Timestamp: {result.timestamp}")

# Métricas de validação
validation_result = validate_implementation(task, code)
print(f"Score geral: {validation_result.overall_score:.2f}")
print(f"Critérios atendidos: {sum(1 for r in validation_result.individual_results if r.passed)}")
print(f"Critérios totais: {len(validation_result.individual_results)}")

# Análise detalhada por tipo
from collections import defaultdict
by_type = defaultdict(list)
for result in validation_result.individual_results:
    # Assumindo que temos acesso ao tipo do critério
    by_type['general'].append(result)

for type_name, results in by_type.items():
    avg_score = sum(r.score for r in results) / len(results)
    print(f"{type_name}: {avg_score:.2f} média")

# Métricas de correção
correction_plan = auto_correct(error_info, code)
print(f"Confiança geral: {correction_plan.overall_confidence:.2f}")
print(f"Sugestões por tipo:")
from collections import Counter
types = Counter(s.correction_type.value for s in correction_plan.suggestions)
for correction_type, count in types.items():
    print(f"  {correction_type}: {count}")
```

## 🎯 Casos de Uso Práticos

### Caso 1: Desenvolvimento de Função Matemática

```python
# 1. Definir requisitos
request = "Implementar função que calcula números primos até N"

# 2. Gerar planejamento
planning = run_development_cycle(request, 'spec-impact-design-tasks')

# 3. Implementar (simulado)
implementation = """
def sieve_of_eratosthenes(n):
    '''Calcula números primos até n usando Crivo de Eratóstenes.'''
    if n < 2:
        return []
    
    primes = [True] * (n + 1)
    primes[0] = primes[1] = False
    
    for i in range(2, int(n**0.5) + 1):
        if primes[i]:
            for j in range(i*i, n + 1, i):
                primes[j] = False
    
    return [i for i in range(2, n + 1) if primes[i]]

# Teste
result = sieve_of_eratosthenes(30)
print(f"Primos até 30: {result}")
"""

# 4. Validar
validation = validate_implementation(request, implementation)
print(f"Validação: {validation.passed} (score: {validation.overall_score:.2f})")

# 5. Testar execução
exec_result = execute_safely(implementation)
print(f"Execução: {exec_result.success}")
print(f"Saída: {exec_result.output}")
```

### Caso 2: Correção de Bug

```python
# Código com bug
buggy_code = """
def binary_search(arr, target):
    left, right = 0, len(arr)  # Bug: deveria ser len(arr) - 1
    
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    
    return -1

# Teste
arr = [1, 3, 5, 7, 9]
result = binary_search(arr, 7)
print(f"Posição de 7: {result}")
"""

# Simular erro
error_info = "IndexError: list index out of range"

# Auto-correção
correction = auto_correct(
    error_info=error_info,
    original_code=buggy_code,
    context={'task_description': 'Implementar busca binária'}
)

print("Código corrigido:")
print(correction.corrected_code)

# Validar correção
validation = validate_implementation(
    "Implementar busca binária",
    correction.corrected_code
)
print(f"Correção validada: {validation.passed}")
```

### Caso 3: Desenvolvimento de API

```python
# Requisitos para API
api_request = """
Criar API REST para gerenciar tarefas:
- GET /tasks - listar tarefas
- POST /tasks - criar tarefa
- PUT /tasks/{id} - atualizar tarefa
- DELETE /tasks/{id} - deletar tarefa
- Validação de dados
- Tratamento de erros HTTP
"""

# Ciclo completo
result = run_development_cycle(api_request, 'full-development-cycle')

# Analisar resultado
print("=== DESENVOLVIMENTO DE API ===")
print(f"Planejamento gerado: {len(result['planning'])} chars")
print(f"Implementação: {len(result['implementation'])} chars")
print(f"Validação passou: {result['validation'].passed}")

if result['correction']:
    print("Correções aplicadas:")
    for suggestion in result['correction'].suggestions:
        print(f"- {suggestion.description}")

print("\nCódigo final da API:")
print(result['final_code'][:500] + "..." if len(result['final_code']) > 500 else result['final_code'])
```

## 🚨 Tratamento de Erros

### Erros Comuns e Soluções

```python
try:
    # Execução que pode falhar
    result = execute_safely(code)
    if not result.success:
        print(f"Erro na execução: {result.error}")
        
        # Tentar correção automática
        correction = auto_correct(result.error, code)
        if correction.overall_confidence > 0.7:
            print("Aplicando correção automática...")
            corrected_result = execute_safely(correction.corrected_code)
            if corrected_result.success:
                print("Correção bem-sucedida!")
            
except Exception as e:
    print(f"Erro inesperado: {e}")
    # Log do erro para debug
    logging.error(f"Erro no sistema metodológico: {e}", exc_info=True)

# Validação com fallback
try:
    validation = validate_implementation(task, code)
except Exception as e:
    print(f"Erro na validação: {e}")
    # Usar validação básica
    basic_result = execute_safely(code)
    validation_passed = basic_result.success
    print(f"Validação básica: {validation_passed}")
```

## 📚 Referência Rápida

### Comandos Essenciais

```python
# Fluxo completo mais comum
result = run_development_cycle(
    "Sua solicitação aqui",
    'full-development-cycle'
)

# Execução segura
result = execute_safely("seu código aqui")

# Validação rápida
validation = validate_implementation("tarefa", "código")

# Correção automática
correction = auto_correct("erro", "código")
```

### Imports Necessários

```python
# Imports básicos
from agent_tools.methodology import (
    run_development_cycle,
    execute_safely,
    validate_implementation,
    auto_correct
)

# Imports avançados
from agent_tools.methodology.sandbox_executor import SandboxConfig
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType
from agent_tools.methodology.conductor import MethodologyConductor
```

Este guia cobre todos os aspectos de uso das ferramentas metodológicas. Para mais detalhes, consulte a documentação técnica em `docs/methodology/advanced_tools.md`.

---

*Guia de Uso das Ferramentas Metodológicas - Versão 1.0*
*Última atualização: Dezembro 2024*
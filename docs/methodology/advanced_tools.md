# Ferramentas Metodológicas Avançadas

## Visão Geral

O sistema metodológico do Agent Tools Toolkit foi expandido com 4 novas ferramentas avançadas que completam o ciclo de desenvolvimento automatizado:

- **Design Tool**: Geração de documentos de design técnico
- **Task Decomposition Tool**: Decomposição de design em tarefas executáveis
- **Sandbox Executor**: Execução segura de código
- **Validation Tool**: Validação automática de implementações
- **Self Correction Tool**: Auto-correção baseada em erros

## 🎨 Design Tool

### Funcionalidade
Gera documentos de design técnico estruturados baseados em requisitos e análise de impacto.

### API
```python
from agent_tools.methodology import propose_design

design_doc = propose_design(
    requirements_content="# Requisitos...",
    impact_analysis={"direct_impact": ["component1"], "risk_level": "medium"}
)
```

### Estrutura do Documento Gerado
- **Visão Geral**: Resumo da solução proposta
- **Arquitetura**: Descrição da arquitetura escolhida
- **Componentes**: Detalhamento dos componentes principais
- **Interfaces**: APIs e interfaces entre componentes
- **Fluxo de Dados**: Como os dados fluem pelo sistema
- **Considerações Técnicas**: Decisões técnicas importantes

### Exemplo de Uso
```python
requirements = """
# Requisitos: Sistema de Validação JSON
- Validar sintaxe JSON
- Validar contra schema opcional
- Suportar múltiplos arquivos
- Gerar relatórios de erro
"""

design = propose_design(requirements)
print(design)
```

## 📋 Task Decomposition Tool

### Funcionalidade
Decompõe documentos de design em tarefas executáveis e sequenciais com estimativas e dependências.

### API
```python
from agent_tools.methodology import decompose_into_tasks

tasks_doc = decompose_into_tasks(design_document)
```

### Funcionalidades Avançadas
```python
from agent_tools.methodology.task_decomposition_tool import (
    extract_task_metadata,
    validate_task_dependencies,
    generate_task_summary
)

# Extrair metadados das tarefas
tasks = extract_task_metadata(tasks_doc)

# Validar dependências
validation = validate_task_dependencies(tasks)

# Gerar resumo
summary = generate_task_summary(tasks)
```

### Estrutura das Tarefas Geradas
```markdown
# Plano de Implementação

## Fase 1: Preparação
- [ ] 1.1 Configurar estrutura do projeto
  - Criar diretórios necessários
  - _Estimativa: 2-4 horas_
  - _Dependências: Nenhuma_

- [ ] 1.2 Implementar modelos de dados
  - Definir classes principais
  - _Estimativa: 4-6 horas_
  - _Dependências: 1.1_
```

## 🔒 Sandbox Executor

### Funcionalidade
Executa código Python de forma segura em ambiente isolado com controle de recursos e monitoramento de segurança.

### API Básica
```python
from agent_tools.methodology import execute_safely, create_safe_config

# Execução básica
result = execute_safely("""
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

print(fibonacci(10))
""")

print(f"Sucesso: {result.success}")
print(f"Saída: {result.output}")
print(f"Tempo: {result.execution_time:.3f}s")
```

### Configuração Avançada
```python
from agent_tools.methodology.sandbox_executor import SandboxConfig

config = SandboxConfig(
    timeout=30,                    # Timeout em segundos
    max_memory_mb=512,            # Limite de memória
    max_cpu_percent=80,           # Limite de CPU
    allowed_imports=['json', 'math', 'datetime'],
    blocked_imports=['os', 'subprocess', 'sys'],
    working_directory="/tmp/sandbox",
    environment_vars={'DEBUG': 'false'}
)

result = execute_safely(code, config=config)
```

### Execução com Dependências
```python
from agent_tools.methodology.sandbox_executor import execute_with_dependencies

result = execute_with_dependencies(
    code="""
import requests
response = requests.get('https://api.github.com')
print(response.status_code)
""",
    dependencies=['requests']
)
```

### Execução de Testes
```python
from agent_tools.methodology.sandbox_executor import execute_test_suite

target_code = """
def add(a, b):
    return a + b
"""

test_code = """
import unittest

class TestAdd(unittest.TestCase):
    def test_add_positive(self):
        self.assertEqual(add(2, 3), 5)
    
    def test_add_negative(self):
        self.assertEqual(add(-1, 1), 0)

if __name__ == '__main__':
    unittest.main()
"""

result = execute_test_suite(test_code, target_code)
```

### Configurações Pré-definidas
```python
from agent_tools.methodology import create_safe_config, create_testing_config

# Configuração segura padrão
safe_config = create_safe_config()

# Configuração para testes (mais permissiva)
test_config = create_testing_config()
```

## ✅ Validation Tool

### Funcionalidade
Valida se implementações atendem aos requisitos especificados usando múltiplas estratégias de validação.

### API Básica
```python
from agent_tools.methodology import validate_implementation

result = validate_implementation(
    task_description="Implementar função fibonacci",
    implementation_code="""
def fibonacci(n):
    '''Calcula o n-ésimo número de Fibonacci.'''
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
""",
    requirements="Deve ter documentação e tratar casos base"
)

print(f"Passou: {result.passed}")
print(f"Score: {result.overall_score:.2f}")
print(result.summary)
```

### Critérios de Validação Customizados
```python
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType

custom_criteria = [
    ValidationCriteria(
        name="Performance adequada",
        description="Função deve executar em menos de 1 segundo",
        validation_type=ValidationType.PERFORMANCE,
        required=True,
        weight=2.0
    ),
    ValidationCriteria(
        name="Tratamento de erros",
        description="Deve tratar entradas inválidas",
        validation_type=ValidationType.BEHAVIORAL,
        required=False,
        weight=1.5
    )
]

result = validate_implementation(
    task_description="Implementar calculadora",
    implementation_code=code,
    custom_criteria=custom_criteria
)
```

### Tipos de Validação
- **FUNCTIONAL**: Validação funcional (execução, comportamento esperado)
- **STRUCTURAL**: Validação estrutural (sintaxe, documentação, organização)
- **BEHAVIORAL**: Validação comportamental (tratamento de erros, edge cases)
- **PERFORMANCE**: Validação de performance (tempo de execução, uso de recursos)
- **SECURITY**: Validação de segurança (padrões inseguros, vulnerabilidades)

### Resultado da Validação
```python
# Resultado individual
for result in validation_result.individual_results:
    print(f"{result.criteria_name}: {result.passed} ({result.score:.2f})")
    print(f"  Mensagem: {result.message}")

# Recomendações para melhoria
if validation_result.recommendations:
    for rec in validation_result.recommendations:
        print(f"- {rec}")
```

## 🔧 Self Correction Tool

### Funcionalidade
Analisa erros e falhas em implementações e gera correções automáticas ou sugestões de melhoria.

### API Básica
```python
from agent_tools.methodology import auto_correct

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
    context={'task_description': 'Implementar função de divisão segura'}
)

print(f"Confiança: {correction_plan.overall_confidence:.2f}")
print(f"Código corrigido:\n{correction_plan.corrected_code}")
```

### Correção com Resultado de Validação
```python
# Primeiro validar
validation_result = validate_implementation(task_description, code)

# Depois corrigir baseado na validação
correction_plan = auto_correct(
    error_info=validation_result.summary,
    original_code=code,
    context={'task_description': task_description},
    validation_result=validation_result
)
```

### Tipos de Correção
- **SYNTAX_FIX**: Correção de sintaxe
- **LOGIC_FIX**: Correção de lógica
- **PERFORMANCE_FIX**: Otimização de performance
- **SECURITY_FIX**: Correção de segurança
- **STYLE_FIX**: Melhoria de estilo
- **DOCUMENTATION_FIX**: Melhoria de documentação

### Análise das Sugestões
```python
for suggestion in correction_plan.suggestions:
    print(f"Tipo: {suggestion.correction_type.value}")
    print(f"Descrição: {suggestion.description}")
    print(f"Confiança: {suggestion.confidence:.2f}")
    print(f"Explicação: {suggestion.explanation}")
    print(f"Código corrigido:\n{suggestion.corrected_code}")
    print("-" * 40)
```

## 🔄 Fluxos Integrados

### Ciclo Completo de Desenvolvimento
```python
from agent_tools.methodology import run_development_cycle

result = run_development_cycle(
    user_request="Criar validador de JSON com schema",
    flow_name='full-development-cycle'
)

# Resultado contém:
# - planning: Documento de tarefas
# - implementation: Código gerado
# - validation: Resultado da validação
# - correction: Plano de correção (se necessário)
# - final_code: Código final corrigido
```

### Validação e Correção de Código Existente
```python
from agent_tools.methodology.conductor import MethodologyConductor

conductor = MethodologyConductor()

result = conductor.execute_flow('validate-and-correct', {
    'task_description': 'Implementar calculadora',
    'code': existing_code
})
```

## 📊 Métricas e Monitoramento

### Métricas de Execução
```python
# Sandbox Executor
print(f"Tempo de execução: {result.execution_time:.3f}s")
print(f"Código de saída: {result.exit_code}")
print(f"Uso de recursos: {result.resource_usage}")

# Validation Tool
print(f"Score geral: {validation_result.overall_score:.2f}")
print(f"Critérios atendidos: {sum(1 for r in validation_result.individual_results if r.passed)}")

# Self Correction Tool
print(f"Confiança das correções: {correction_plan.overall_confidence:.2f}")
print(f"Número de sugestões: {len(correction_plan.suggestions)}")
```

### Logging e Debug
```python
import logging

# Configurar logging detalhado
logging.getLogger('agent_tools.methodology').setLevel(logging.DEBUG)

# Logs típicos:
# INFO: Iniciando execução segura de código
# INFO: Iniciando validação de implementação
# INFO: Iniciando processo de auto-correção
# WARNING: Código não é seguro: Import bloqueado detectado
```

## 🛡️ Segurança e Limitações

### Sandbox Executor
- **Isolamento**: Execução em processo separado
- **Timeouts**: Controle de tempo de execução
- **Imports Bloqueados**: Lista de imports perigosos
- **Validação de Código**: Análise estática antes da execução
- **Limitações de Recursos**: Controle de CPU e memória

### Validation Tool
- **Execução Segura**: Usa sandbox para testes funcionais
- **Análise Estática**: Parsing AST para validação estrutural
- **IA Assistida**: Validação inteligente para casos complexos
- **Fallbacks**: Critérios padrão quando IA não está disponível

### Self Correction Tool
- **Análise de Padrões**: Detecção de erros comuns
- **Confiança Graduada**: Sistema de confiança para correções
- **Validação Cruzada**: Integração com validation tool
- **Preservação de Código**: Não aplica correções de baixa confiança

## 🚀 Exemplos Práticos

### Exemplo 1: Desenvolvimento de Função Matemática
```python
from agent_tools.methodology import run_development_cycle

request = "Implementar função que calcula fatorial com validação de entrada"
result = run_development_cycle(request, 'full-development-cycle')

print("Código final:")
print(result['final_code'])
```

### Exemplo 2: Correção de Código Buggy
```python
from agent_tools.methodology import auto_correct

buggy_code = """
def factorial(n):
    if n == 0:
        return 1
    return n * factorial(n-1)  # Sem validação de entrada negativa

print(factorial(-5))  # Vai causar recursão infinita
"""

correction = auto_correct(
    error_info="RecursionError: maximum recursion depth exceeded",
    original_code=buggy_code
)

print("Código corrigido:")
print(correction.corrected_code)
```

### Exemplo 3: Validação Customizada
```python
from agent_tools.methodology.validation_tool import ValidationCriteria, ValidationType

# Critérios específicos para API
api_criteria = [
    ValidationCriteria(
        name="Documentação de API",
        description="Endpoints devem ter docstrings com exemplos",
        validation_type=ValidationType.STRUCTURAL,
        weight=2.0
    ),
    ValidationCriteria(
        name="Tratamento de HTTP errors",
        description="Deve tratar códigos de erro HTTP apropriadamente",
        validation_type=ValidationType.BEHAVIORAL,
        weight=1.5
    )
]

result = validate_implementation(
    task_description="Implementar cliente de API REST",
    implementation_code=api_code,
    custom_criteria=api_criteria
)
```

## 📚 Integração com Sistema Existente

As novas ferramentas se integram perfeitamente com o sistema existente:

1. **Spec Tool** → **Impact Analysis** → **Design Tool** → **Task Decomposition**
2. **Sandbox Executor** para execução segura durante desenvolvimento
3. **Validation Tool** para garantir qualidade
4. **Self Correction Tool** para melhoria contínua

O sistema agora oferece um ciclo completo de desenvolvimento automatizado, desde a concepção até a implementação validada e corrigida.

---

*Documentação das Ferramentas Metodológicas Avançadas - Versão 1.0*
*Última atualização: Dezembro 2024*
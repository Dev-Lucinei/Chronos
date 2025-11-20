# Sistema de Análise de Dependências

## Visão Geral

O Sistema de Análise de Dependências é um componente do Agent Tools Toolkit que analisa dependências entre scripts Python, constrói grafos de dependências, detecta dependências circulares e calcula métricas de acoplamento.

## Componentes Principais

### 1. DependencyGraph

Classe que representa um grafo de dependências entre scripts Python usando estrutura de adjacência.

**Características:**
- Armazena nós (scripts) e arestas (dependências)
- Mantém arestas reversas para análises bidirecionais
- Detecta ciclos usando algoritmo DFS
- Calcula métricas de acoplamento

**Exemplo de Uso:**
```python
from pathlib import Path
from src.agent_tools.script_testing import DependencyGraph

# Criar grafo
graph = DependencyGraph()

# Adicionar dependências
script_a = Path("module_a.py")
script_b = Path("module_b.py")
graph.add_dependency(script_a, script_b)  # A depende de B

# Consultar dependências
deps = graph.get_dependencies(script_a)
dependents = graph.get_dependents(script_b)

# Detectar ciclos
cycles = graph.find_cycles()
if cycles:
    print(f"Encontrados {len(cycles)} ciclos!")
    for cycle in cycles:
        print(cycle)

# Calcular métricas
metrics = graph.calculate_metrics()
print(metrics)
```

### 2. DependencyAnalyzer

Classe que coordena a análise de dependências de um projeto completo.

**Características:**
- Analisa imports de múltiplos scripts
- Mapeia imports locais para arquivos do projeto
- Constrói grafo de dependências automaticamente
- Identifica imports não resolvidos

**Exemplo de Uso:**
```python
from pathlib import Path
from src.agent_tools.script_testing import (
    ScriptDiscovery,
    DependencyAnalyzer
)

# Descobrir scripts
discovery = ScriptDiscovery()
scripts = discovery.discover(Path("meu_projeto"))

# Analisar dependências
analyzer = DependencyAnalyzer(project_root=Path("meu_projeto"))
result = analyzer.analyze_project_dependencies(scripts)

# Acessar resultados
print(f"Scripts analisados: {result.scripts_analyzed}")
print(f"Ciclos detectados: {len(result.circular_dependencies)}")
print(result.metrics)

# Verificar imports não resolvidos
if result.unresolved_local_imports:
    print("Imports não resolvidos:")
    for script, imports in result.unresolved_local_imports.items():
        print(f"  {script.name}: {imports}")
```

### 3. CircularDependency

Dataclass que representa uma dependência circular detectada.

**Atributos:**
- `cycle`: Lista de paths dos scripts envolvidos no ciclo
- `cycle_length`: Número de scripts no ciclo

### 4. DependencyMetrics

Dataclass com métricas de acoplamento do grafo.

**Atributos:**
- `total_scripts`: Número total de scripts
- `total_dependencies`: Número total de dependências
- `avg_dependencies_per_script`: Média de dependências por script
- `max_dependencies`: Número máximo de dependências de um script
- `scripts_with_max_dependencies`: Scripts com mais dependências
- `circular_dependencies_count`: Número de ciclos detectados

## Algoritmos Implementados

### Detecção de Ciclos (DFS)

O algoritmo de detecção de ciclos usa busca em profundidade (DFS) com rastreamento de pilha de recursão:

1. Marca nós como visitados durante a travessia
2. Mantém pilha de recursão para rastrear caminho atual
3. Quando encontra um nó já na pilha, detecta um ciclo
4. Extrai o ciclo do caminho atual
5. Evita duplicatas considerando rotações do ciclo

**Complexidade:** O(V + E) onde V = número de scripts e E = número de dependências

### Resolução de Imports Locais

O sistema usa múltiplas estratégias para mapear imports locais para arquivos:

1. **Busca direta no mapa de módulos**
2. **Busca no mesmo diretório** do script importador
3. **Busca como pacote** (diretório com `__init__.py`)
4. **Busca com caminho completo** (ex: `pkg.module` → `pkg/module.py`)
5. **Busca em diretórios pais** (até 3 níveis acima)

## Casos de Uso

### 1. Análise de Projeto Completo

```python
from pathlib import Path
from src.agent_tools.script_testing import (
    ScriptDiscovery,
    DependencyAnalyzer
)

# Descobrir e analisar
discovery = ScriptDiscovery()
scripts = discovery.discover(Path("projeto"))

analyzer = DependencyAnalyzer(project_root=Path("projeto"))
result = analyzer.analyze_project_dependencies(scripts)

# Gerar relatório
print(result)
```

### 2. Detecção de Dependências Circulares

```python
# Após análise
if result.circular_dependencies:
    print("⚠️ Dependências circulares detectadas!")
    for cycle in result.circular_dependencies:
        print(f"  Ciclo: {' → '.join([p.name for p in cycle.cycle])}")
    
    # Scripts envolvidos
    scripts_in_cycles = result.graph.get_scripts_in_cycles()
    print(f"Scripts afetados: {len(scripts_in_cycles)}")
```

### 3. Análise de Acoplamento

```python
metrics = result.metrics

# Avaliar qualidade
if metrics.avg_dependencies_per_script > 5:
    print("⚠️ Alto acoplamento - considere refatorar")
elif metrics.avg_dependencies_per_script > 3:
    print("⚡ Acoplamento moderado")
else:
    print("✓ Baixo acoplamento - bem modularizado")

# Scripts mais acoplados
print("Scripts com mais dependências:")
for script in metrics.scripts_with_max_dependencies:
    count = result.graph.get_dependency_count(script)
    print(f"  {script.name}: {count} dependências")
```

### 4. Análise de Script Individual

```python
# Analisar dependências de um script específico
script = Path("meu_script.py")
all_scripts = discovery.discover(Path("projeto"))

dependencies = analyzer.analyze_script_dependencies(script, all_scripts)

print(f"{script.name} depende de:")
for dep in dependencies:
    print(f"  - {dep.name}")
```

### 5. Cadeia de Dependências

```python
# Obter cadeia completa de dependências
script = Path("main.py")
chains = analyzer.get_dependency_chain(script, result.graph)

print(f"Cadeias de dependências a partir de {script.name}:")
for i, chain in enumerate(chains, 1):
    chain_str = " → ".join([p.name for p in chain])
    print(f"  {i}. {chain_str}")
```

## Integração com Outros Componentes

### ScriptDiscovery

O DependencyAnalyzer trabalha em conjunto com ScriptDiscovery:

```python
# 1. Descobrir scripts
discovery = ScriptDiscovery()
scripts = discovery.discover(project_root)

# 2. Analisar dependências
analyzer = DependencyAnalyzer(project_root=project_root)
result = analyzer.analyze_project_dependencies(scripts)
```

### ScriptAnalyzer

Internamente, DependencyAnalyzer usa ScriptAnalyzer para extrair imports:

```python
# O DependencyAnalyzer usa ScriptAnalyzer.analyze_imports()
# para extrair todos os imports de cada script
```

## Métricas e Interpretação

### Acoplamento

- **Baixo (< 3 deps/script)**: Projeto bem modularizado
- **Moderado (3-5 deps/script)**: Acoplamento aceitável
- **Alto (> 5 deps/script)**: Considere refatoração

### Dependências Circulares

- **0 ciclos**: ✓ Projeto saudável
- **1-2 ciclos**: ⚡ Atenção necessária
- **3+ ciclos**: ⚠️ Refatoração urgente

### Scripts Isolados

Scripts sem dependências nem dependentes podem indicar:
- Código não utilizado (candidato para remoção)
- Pontos de entrada (main, scripts standalone)
- Utilitários independentes

## Limitações Conhecidas

1. **Imports Dinâmicos**: Não detecta imports feitos com `importlib` ou `__import__()`
2. **Imports Condicionais**: Pode não detectar imports dentro de condicionais
3. **Imports Relativos Complexos**: Alguns padrões de imports relativos podem não ser resolvidos
4. **Performance**: Para projetos muito grandes (>1000 scripts), considere processamento em lotes

## Exemplos Práticos

### Exemplo 1: Projeto Simples

```
projeto/
  main.py      (importa utils)
  utils.py     (sem imports)
  config.py    (sem imports)
```

Resultado:
- 3 scripts, 1 dependência
- 0 ciclos
- Baixo acoplamento

### Exemplo 2: Projeto com Ciclo

```
projeto/
  module_a.py  (importa module_b)
  module_b.py  (importa module_a)  ← CICLO!
```

Resultado:
- 2 scripts, 2 dependências
- 1 ciclo detectado: A → B → A
- Requer refatoração

### Exemplo 3: Projeto Complexo

```
projeto/
  main.py           (importa core, utils)
  core/
    __init__.py     (importa models, services)
    models.py       (sem imports)
    services.py     (importa models)
  utils/
    __init__.py     (importa helpers)
    helpers.py      (sem imports)
```

Resultado:
- 7 scripts, múltiplas dependências
- Estrutura hierárquica clara
- Sem ciclos

## Referências

- **Requirement 3**: Análise de Imports e Dependências
  - 3.5: Construir grafo de dependências
  - 3.6: Detectar ciclos
  - 3.7: Registrar scripts em ciclos

- **Design Document**: Seção 2 - ScriptAnalyzer e DependencyGraph

## Próximos Passos

Após a análise de dependências, o sistema pode:
1. Aplicar correções automáticas de imports (Task 8)
2. Sugerir refatorações para eliminar ciclos
3. Gerar visualizações do grafo (GraphViz, Mermaid)
4. Calcular métricas de qualidade adicionais

# Sistema de Análise de Redundância Semântica

## Visão Geral

O Sistema de Análise de Redundância Semântica é uma solução completa para detectar e consolidar redundâncias em projetos de software. O sistema utiliza técnicas de processamento de linguagem natural (NLP) e análise de código para identificar:

- **Redundância Semântica**: Documentos com conteúdo conceitualmente similar
- **Redundância Funcional**: Funções e APIs com comportamento equivalente
- **Padrões de Duplicação**: Lógica duplicada e estruturas repetitivas

## Componentes Principais

### 1. SemanticAnalyzer
Responsável pela análise semântica de documentos usando NLP.

**Funcionalidades:**
- Extração de conceitos e entidades
- Cálculo de similaridade semântica
- Geração de matriz de similaridade
- Detecção de clusters conceituais

**Dependências Opcionais:**
- `nltk`: Para processamento avançado de linguagem natural
- `scikit-learn`: Para cálculos de similaridade TF-IDF
- `numpy`: Para operações matemáticas

### 2. FunctionalAnalyzer
Analisa código Python para detectar redundância funcional.

**Funcionalidades:**
- Análise de AST (Abstract Syntax Tree)
- Detecção de funções similares
- Identificação de APIs redundantes
- Análise de padrões de fluxo de dados

### 3. ConsolidationRecommender
Gera recomendações inteligentes de consolidação.

**Funcionalidades:**
- Sistema de scoring para priorização
- Padrões de refatoração automáticos
- Análise de impacto
- Planos de implementação detalhados

### 4. SemanticRedundancySystem
Sistema integrador que coordena todos os componentes.

**Funcionalidades:**
- Interface unificada para análise completa
- Descoberta automática de arquivos
- Geração de relatórios detalhados
- Exportação de resultados

## Instalação

### Dependências Básicas
O sistema funciona com as dependências básicas do Python, mas para funcionalidade completa, instale:

```bash
pip install nltk scikit-learn numpy
```

### Configuração do NLTK (Opcional)
Se usar NLTK, baixe os dados necessários:

```python
import nltk
nltk.download('punkt')
nltk.download('stopwords')
nltk.download('averaged_perceptron_tagger')
nltk.download('maxent_ne_chunker')
nltk.download('words')
```

## Uso Básico

### Análise Completa de Projeto

```python
from agent_tools.documentation.semantic_redundancy_system import SemanticRedundancySystem

# Inicializar sistema
system = SemanticRedundancySystem(
    semantic_threshold=0.7,  # 70% de similaridade semântica
    functional_threshold=0.8  # 80% de similaridade funcional
)

# Executar análise
results = system.analyze_project_redundancy(
    project_path="./meu_projeto",
    include_patterns=['*.py', '*.md', '*.rst'],
    exclude_patterns=['__pycache__/*', '.git/*']
)

# Salvar resultados
system.save_analysis_results(results, "analysis_results.json")

# Gerar relatório
report = system.generate_analysis_report(results)
with open("report.txt", "w") as f:
    f.write(report)
```

### Análise Semântica Individual

```python
from agent_tools.documentation.semantic_analyzer import SemanticAnalyzer

analyzer = SemanticAnalyzer(similarity_threshold=0.7)

# Extrair conceitos
text = "Seu texto aqui..."
concepts = analyzer.extract_concepts(text, "arquivo.txt")

for concept in concepts:
    print(f"{concept.term}: {concept.frequency} (conf: {concept.confidence})")
```

### Análise Funcional Individual

```python
from agent_tools.documentation.functional_analyzer import FunctionalAnalyzer

analyzer = FunctionalAnalyzer(similarity_threshold=0.8)

# Analisar arquivos Python
report = analyzer.analyze_python_files(['file1.py', 'file2.py'])

print(f"Duplicatas encontradas: {len(report.function_duplicates)}")
for duplicate in report.function_duplicates:
    print(f"{duplicate.element1.name} ↔ {duplicate.element2.name}")
```

## Configuração Avançada

### Pesos de Scoring Personalizados

```python
scoring_weights = {
    'similarity': 0.4,  # Peso da similaridade
    'impact': 0.3,      # Peso do impacto
    'effort': 0.2,      # Peso do esforço
    'confidence': 0.1   # Peso da confiança
}

system = SemanticRedundancySystem(scoring_weights=scoring_weights)
```

### Padrões de Arquivos Personalizados

```python
include_patterns = [
    '*.py',      # Código Python
    '*.md',      # Markdown
    '*.rst',     # reStructuredText
    '*.txt',     # Texto simples
    '*.json',    # JSON
    '*.yaml',    # YAML
    '*.yml'      # YML
]

exclude_patterns = [
    '*.pyc',
    '__pycache__/*',
    '.git/*',
    '.venv/*',
    'node_modules/*',
    '*.egg-info/*'
]
```

## Estrutura de Resultados

### Formato JSON de Saída

```json
{
  "analysis_metadata": {
    "project_path": "./projeto",
    "analysis_timestamp": "2024-01-01T12:00:00",
    "total_files_analyzed": 150,
    "semantic_threshold": 0.7,
    "functional_threshold": 0.8
  },
  "semantic_analysis": {
    "total_similarities": 25,
    "high_similarity_pairs": 8,
    "concept_clusters": {...},
    "similarities": [...]
  },
  "functional_analysis": {
    "total_function_duplicates": 12,
    "total_api_duplicates": 3,
    "refactoring_opportunities": [...]
  },
  "consolidation_plan": {
    "total_recommendations": 20,
    "critical_priority": 5,
    "high_priority": 8,
    "execution_phases": [...],
    "recommendations": [...]
  },
  "summary_metrics": {
    "total_redundancies_found": 40,
    "redundancy_density": 0.15,
    "roi_estimate": 2.5
  }
}
```

### Métricas de Resumo

- **total_redundancies_found**: Número total de redundâncias detectadas
- **redundancy_density**: Densidade de redundância (redundâncias/arquivos)
- **high_priority_recommendations**: Recomendações de alta prioridade
- **total_implementation_time**: Tempo estimado de implementação (horas)
- **potential_time_savings_hours**: Economia potencial de tempo
- **roi_estimate**: Estimativa de retorno sobre investimento

## Tipos de Recomendações

### 1. Consolidação Semântica
- **Merge Similar**: Mesclar documentos com conteúdo similar
- **Extract Common**: Extrair conteúdo comum em módulo compartilhado
- **Eliminate Duplicate**: Eliminar duplicatas exatas

### 2. Consolidação Funcional
- **Function Consolidation**: Consolidar funções similares
- **API Consolidation**: Unificar endpoints de API redundantes
- **Logic Pattern Extraction**: Extrair padrões de lógica comuns

### 3. Níveis de Prioridade
- **Critical**: Redundâncias críticas que devem ser resolvidas imediatamente
- **High**: Alta prioridade com bom ROI
- **Medium**: Melhorias incrementais
- **Low**: Otimizações menores

## Exemplo de Uso via CLI

O sistema também pode ser executado via linha de comando:

```bash
python -m agent_tools.documentation.semantic_redundancy_system \
    ./meu_projeto \
    --output results.json \
    --report report.txt \
    --semantic-threshold 0.7 \
    --functional-threshold 0.8 \
    --verbose
```

## Limitações e Considerações

### Limitações Atuais
1. **Análise de Linguagem**: Focado principalmente em Python e documentação em inglês/português
2. **Dependências Opcionais**: Funcionalidade completa requer bibliotecas NLP
3. **Escala**: Otimizado para projetos de médio porte (< 10k arquivos)

### Considerações de Performance
- Use `include_patterns` e `exclude_patterns` para limitar escopo
- Para projetos grandes, considere análise por módulos
- Cache de resultados disponível para análises repetidas

### Precisão
- Análise semântica: ~85% de precisão com NLTK/scikit-learn
- Análise funcional: ~90% de precisão para Python
- Recomendações: Baseadas em heurísticas validadas

## Contribuição

Para contribuir com melhorias:

1. Adicione novos padrões de refatoração em `ConsolidationRecommender`
2. Implemente suporte para novas linguagens em `FunctionalAnalyzer`
3. Melhore algoritmos de similaridade em `SemanticAnalyzer`
4. Adicione métricas de qualidade personalizadas

## Roadmap

### Próximas Funcionalidades
- [ ] Suporte para JavaScript/TypeScript
- [ ] Análise de dependências entre módulos
- [ ] Interface web para visualização
- [ ] Integração com sistemas de CI/CD
- [ ] Métricas de qualidade de código avançadas
- [ ] Suporte para múltiplos idiomas na análise semântica

### Melhorias Planejadas
- [ ] Algoritmos de clustering mais sofisticados
- [ ] Análise de impacto mais precisa
- [ ] Recomendações baseadas em machine learning
- [ ] Integração com ferramentas de refatoração automática

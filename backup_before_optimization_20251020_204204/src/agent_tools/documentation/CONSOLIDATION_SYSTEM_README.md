# Sistema de Consolidação de Documentos Fragmentados

## Visão Geral

Este sistema implementa critérios algorítmicos para consolidação de documentos fragmentados, conforme especificado na tarefa 9 do projeto de organização profissional da documentação.

## Componentes Implementados

### 1. Algoritmos de Clustering (`document_clustering.py`)
- **K-means clustering** para agrupamento de documentos similares
- **Clustering hierárquico** para identificar estruturas naturais
- **Topic modeling com LDA** (Latent Dirichlet Allocation) para análise semântica
- **Análise de cross-references** para identificar relacionamentos
- **Seleção automática** do melhor método baseado nos dados

### 2. Métricas de Coerência (`coherence_metrics.py`)
- **Coerência de tópicos** baseada em sobreposição de conteúdo
- **Similaridade de audiência** para identificar público-alvo comum
- **Alinhamento de propósito** para documentos com objetivos similares
- **Análise de burden de manutenção** por fragmentação
- **Score geral de coerência** combinando todas as métricas

### 3. Recomendações de Merge (`merge_recommendations.py`)
- **Sistema de scoring** para priorizar consolidações (threshold 60%)
- **Estimativa de esforço** e impacto para merges propostos
- **Estruturas de documentos unificados** otimizadas
- **Análise de impacto** incluindo riscos e benefícios
- **Roadmap de implementação** com fases priorizadas

### 4. Sistema Integrado (`document_consolidation_system.py`)
- **Orquestração completa** de todos os componentes
- **Análise abrangente** com relatórios detalhados
- **Priorização automática** de implementação
- **Estimativa de impacto geral** das consolidações

## Funcionalidades Principais

### Detecção Algorítmica
- ✅ **Clustering automático** com múltiplos algoritmos
- ✅ **Análise semântica** usando NLP e TF-IDF
- ✅ **Detecção de fragmentação** baseada em métricas quantificáveis
- ✅ **Identificação de relacionamentos** entre documentos

### Métricas de Qualidade
- ✅ **Score de coerência** (0.0 - 1.0)
- ✅ **Taxa de fragmentação** baseada em clusters isolados
- ✅ **Burden de manutenção** considerando estrutura e nomenclatura
- ✅ **Impacto estimado** das consolidações propostas

### Recomendações Inteligentes
- ✅ **Priorização automática** (alta/média/baixa prioridade)
- ✅ **Estimativa de esforço** (baixo/médio/alto)
- ✅ **Análise de riscos** (links quebrados, perda de conteúdo)
- ✅ **Estruturas unificadas** com seções organizadas

## Uso do Sistema

### Teste Básico
```bash
python src/agent_tools/documentation/test_consolidation_basic.py
```

### CLI Completo (requer dependências)
```bash
# Instalar dependências completas
pip install numpy scikit-learn nltk

# Executar análise com dados de exemplo
python src/agent_tools/documentation/consolidation_cli.py --demo

# Analisar diretório específico
python src/agent_tools/documentation/consolidation_cli.py --directory docs/ --output report.md
```

### Uso Programático
```python
from agent_tools.documentation.document_consolidation_system import analyze_document_consolidation
from agent_tools.documentation.models import DocumentInfo, DocumentType, CategoryType
from datetime import datetime

# Criar documentos
documents = [
    (DocumentInfo(
        path="doc1.md",
        title="Document 1",
        doc_type=DocumentType.USER_GUIDE,
        category=CategoryType.USER,
        last_modified=datetime.now(),
        size=1000
    ), "conteúdo do documento 1"),
    # ... mais documentos
]

# Executar análise
result = analyze_document_consolidation(documents, consolidation_threshold=0.6)

# Acessar resultados
print(f"Coerência geral: {result.coherence_analysis.coherence_score.overall_coherence:.3f}")
print(f"Recomendações de alta prioridade: {len(result.merge_recommendations.high_priority_merges)}")
```

## Dependências

### Obrigatórias (Python padrão)
- `logging`, `typing`, `dataclasses`, `collections`, `pathlib`, `datetime`

### Opcionais (funcionalidade completa)
- `numpy` - Operações matemáticas avançadas
- `scikit-learn` - Algoritmos de machine learning
- `nltk` - Processamento de linguagem natural

### Fallback
O sistema funciona sem as dependências opcionais, usando:
- Clustering básico por tipo de documento
- Métricas de coerência simplificadas
- Análise textual básica com regex

## Arquivos Criados

1. `document_clustering.py` - Algoritmos de clustering
2. `coherence_metrics.py` - Métricas de coerência informacional
3. `merge_recommendations.py` - Sistema de recomendações de merge
4. `document_consolidation_system.py` - Sistema integrado
5. `consolidation_cli.py` - Interface de linha de comando
6. `test_consolidation_basic.py` - Testes básicos
7. `example_consolidation_analysis.py` - Exemplo de uso

## Resultados de Teste

✅ **Imports funcionando** - Todos os módulos carregam corretamente
✅ **Sistema inicializado** - Engines de clustering, coerência e recomendações
✅ **Análise executada** - Processamento completo de documentos de teste
✅ **Resultados gerados** - Clusters, scores de coerência e recomendações

### Exemplo de Saída
```
- Clusters encontrados: 1
- Coerência geral: 0.758
- Recomendações: 1
- Prioridade: low
```

## Conformidade com Requisitos

### Requisito 4.1 ✅
- Implementados algoritmos de clustering (K-means, hierárquico)
- Topic modeling com LDA para agrupamento semântico
- Análise de cross-references entre documentos

### Requisito 4.2 ✅
- Cálculo de coherence score baseado em sobreposição de tópicos
- Métricas de similaridade de audiência e propósito
- Análise quantificável de burden de manutenção

### Requisito 4.3 ✅
- Sistema de scoring para priorizar consolidações (threshold 60%)
- Estimativa de esforço e impacto para merges propostos
- Estruturas de documentos unificados otimizadas

## Status da Implementação

🎯 **TAREFA 9 COMPLETA** - Todos os subtasks implementados e testados:
- ✅ 9.1 Algoritmos de clustering de documentos
- ✅ 9.2 Métricas de coerência informacional  
- ✅ 9.3 Recomendações de merge com análise de impacto

O sistema está pronto para uso e atende a todos os requisitos especificados na documentação do projeto.
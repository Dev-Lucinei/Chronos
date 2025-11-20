# Sistema de Cross-References

## Visão Geral

O sistema de cross-references implementa funcionalidades avançadas de navegação e descoberta de conteúdo no portal de documentação, permitindo links automáticos entre documentos relacionados, referências bidirecionais e sugestões inteligentes de conteúdo.

## Funcionalidades Implementadas

### 1. Detecção Automática de Links

- **Links Markdown**: Detecta automaticamente links `[texto](arquivo.md)` entre documentos
- **Referências de Arquivos**: Identifica menções a arquivos como `arquivo.py` no texto
- **Resolução de Caminhos**: Resolve caminhos relativos e absolutos automaticamente

### 2. Referências Bidirecionais

- **Backlinks**: Mostra quais documentos referenciam o documento atual
- **Contexto**: Preserva o contexto textual onde a referência aparece
- **Navegação Reversa**: Permite navegação bidirecional entre documentos

### 3. Sugestões de Documentos Relacionados

- **Análise de Similaridade**: Calcula similaridade baseada em palavras-chave compartilhadas
- **Categorização**: Considera categoria e tipo de documento para sugestões
- **Dependências**: Identifica relacionamentos através de dependências explícitas
- **Score de Confiança**: Atribui scores de confiança para cada sugestão

## Arquitetura

### Componentes Principais

```
CrossReferenceSystem
├── CrossReference (modelo de dados)
├── RelatedDocument (documento relacionado)
├── BacklinkInfo (informação de backlink)
└── CrossReferenceManager (gerenciador de alto nível)
```

### Classes Implementadas

#### `CrossReferenceSystem`
- Análise de documentos para cross-references
- Extração de palavras-chave
- Cálculo de similaridade entre documentos
- Geração de markdown com cross-references

#### `CrossReferenceManager`
- Gerenciamento de alto nível do sistema
- Operações em lote
- Cache de dados
- Relatórios e exportação

#### `CrossReference`
- Modelo de dados para referências
- Tipos: 'explicit', 'implicit', 'related'
- Score de confiança
- Contexto textual

#### `RelatedDocument`
- Documento relacionado com score de similaridade
- Palavras-chave compartilhadas
- Tipo de relacionamento

#### `BacklinkInfo`
- Informações sobre backlinks
- Documento de origem
- Texto do link e contexto

## Integração com o Portal

### Portal de Documentação

O sistema está integrado ao `DocumentationPortal`:

```python
# Inicialização automática
portal = DocumentationPortal("docs", inventory)
portal.initialize_cross_references()

# Páginas com cross-references
page = portal.create_page(path, title, content)
# Automaticamente inclui seção de cross-references
```

### Metadados de Página

Cada página gerada inclui metadados de cross-references:

```python
page.metadata = {
    'cross_references': [...],
    'backlinks': [...],
    'related_documents': [...]
}
```

## Algoritmos

### Extração de Palavras-chave

1. Remove sintaxe markdown
2. Normaliza texto para minúsculas
3. Extrai palavras de 3+ caracteres
4. Remove stop words comuns
5. Seleciona top 50 palavras por frequência

### Cálculo de Similaridade

```python
def calculate_similarity(doc1, doc2):
    # Similaridade Jaccard
    jaccard = intersection / union
    
    # Boosts por categoria/tipo
    category_boost = 0.2 if same_category else 0.0
    type_boost = 0.1 if same_type else 0.0
    dependency_boost = 0.3 if has_dependency else 0.0
    
    return min(1.0, jaccard + category_boost + type_boost + dependency_boost)
```

### Detecção de Links Explícitos

- **Regex Markdown**: `\[([^\]]+)\]\(([^)]+)\)`
- **Regex Arquivos**: `` `([^`]+\.(py|md|txt|json|yaml|yml))` ``
- **Resolução de Caminhos**: Tenta múltiplas estratégias de resolução

## Uso

### Inicialização Básica

```python
from agent_tools.documentation import CrossReferenceSystem, DocumentationInventory

# Criar inventário
inventory = DocumentationInventory()
# ... adicionar documentos

# Inicializar sistema
cross_ref = CrossReferenceSystem(inventory, "docs")
analysis = cross_ref.analyze_all_documents()
```

### Uso Avançado com Manager

```python
from agent_tools.documentation import CrossReferenceManager

# Inicializar manager
manager = CrossReferenceManager("docs", "cache.json")
manager.initialize(inventory)

# Gerar relatório
report = manager.generate_cross_reference_report()

# Exportar grafo
graph = manager.export_cross_reference_graph()

# Documentos aprimorados
manager.generate_enhanced_documents("enhanced_docs/")
```

### Integração com Portal

```python
from agent_tools.documentation import DocumentationPortal

portal = DocumentationPortal("docs", inventory)

# Inicializar cross-references
portal.initialize_cross_references()

# Obter relacionamentos
relationships = portal.get_document_relationships("path/to/doc.md")

# Sitemap com cross-references
sitemap = portal.generate_sitemap_with_references()
```

## Saídas Geradas

### Seção de Cross-References em Documentos

```markdown
## Cross-References

### Referenced Documents
- [Documento Relacionado](path/to/doc.md)

### Referenced By
- [Documento que Referencia](path/to/source.md)

### Related Documents
- [Documento Similar](path/to/similar.md) (similarity: 0.75)
```

### Relatório de Conectividade

```json
{
  "summary": {
    "total_documents": 10,
    "total_explicit_references": 25,
    "total_implicit_references": 15,
    "average_connectivity": 4.2
  },
  "document_statistics": [...]
}
```

### Dados do Grafo

```json
{
  "nodes": [
    {
      "id": "path/to/doc.md",
      "label": "Título do Documento",
      "category": "technical",
      "size": 5
    }
  ],
  "edges": [
    {
      "source": "doc1.md",
      "target": "doc2.md",
      "type": "explicit",
      "weight": 1.0
    }
  ]
}
```

## Performance

### Otimizações Implementadas

- **Cache de Palavras-chave**: Evita reprocessamento de conteúdo
- **Análise Incremental**: Suporte para atualizações de documentos específicos
- **Limites de Resultados**: Top 10 relacionados, top 50 palavras-chave
- **Cache de Dados**: Serialização JSON para persistência

### Complexidade

- **Extração de Palavras-chave**: O(n) por documento
- **Cálculo de Similaridade**: O(n²) para todos os pares
- **Detecção de Links**: O(n) por documento
- **Geração de Relatórios**: O(n) linear

## Requisitos Atendidos

✅ **Requisito 2.3**: Criar links automáticos entre documentos relacionados
✅ **Referências Bidirecionais**: Sistema completo de backlinks
✅ **Sugestões de Relacionados**: Algoritmo de similaridade implementado
✅ **Integração com Portal**: Cross-references automáticos nas páginas

## Arquivos Implementados

- `src/agent_tools/documentation/cross_references.py` - Sistema principal
- `src/agent_tools/documentation/cross_reference_manager.py` - Gerenciador
- Integração em `src/agent_tools/documentation/portal.py`
- Atualização em `src/agent_tools/documentation/__init__.py`

## Testes

O sistema foi testado com:
- Documentos markdown com links explícitos
- Referências de arquivos em código
- Análise de similaridade de conteúdo
- Geração de relatórios e exportação
- Integração com portal de documentação

Todos os testes passaram com sucesso, confirmando a funcionalidade completa do sistema.
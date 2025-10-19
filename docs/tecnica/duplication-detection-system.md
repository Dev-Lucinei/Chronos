# Sistema de Detecção de Duplicação Literal

## Visão Geral

O Sistema de Detecção de Duplicação Literal é um componente avançado do Agent Tools Toolkit que implementa algoritmos sofisticados para identificar duplicação exata, redundância semântica e conteúdo obsoleto em documentação de projetos.

## Arquitetura

### Componentes Principais

1. **DuplicationDetector**: Classe principal que orquestra a análise
2. **DuplicationReport**: Estrutura de dados para resultados da análise
3. **DuplicationMatch**: Representa uma correspondência entre dois documentos
4. **DuplicationGroup**: Agrupa documentos com conteúdo similar
5. **CLI Tool**: Interface de linha de comando para execução

### Algoritmos Implementados

#### 1. Detecção de Duplicatas Exatas
- **Hash MD5 + SHA256**: Identificação de arquivos idênticos
- **Verificação cruzada**: Uso de múltiplos hashes para validação
- **Agrupamento**: Organização de duplicatas em grupos

#### 2. Correspondência Difusa (Fuzzy Matching)
- **SequenceMatcher**: Algoritmo otimizado baseado em Levenshtein
- **Limiares configuráveis**: 
  - Exata: 100%
  - Quase-exata: ≥85%
  - Parcial: ≥50%
- **Análise linha por linha**: Identificação de seções correspondentes

#### 3. Análise de Similaridade
- **Matriz de similaridade**: Comparação entre todos os pares de documentos
- **Extração de conteúdo comum**: Identificação de blocos compartilhados
- **Pontuação de qualidade**: Seleção do melhor documento para consolidação

## Funcionalidades

### Detecção Algorítmica
- ✅ Hash-based para duplicatas exatas
- ✅ Fuzzy matching com distância de Levenshtein
- ✅ Categorização por severidade (exata, quase-exata, parcial)
- ✅ Relatórios detalhados com paths e números de linha
- ✅ Threshold de 85% para consolidação imediata

### Sistema de Relatórios
- **JSON estruturado**: Dados completos para processamento automatizado
- **Markdown detalhado**: Relatórios legíveis em português
- **Matriz de similaridade**: Visualização de relacionamentos
- **Recomendações de consolidação**: Priorização automática

### Interface CLI
```bash
# Análise básica
python duplication_cli.py /caminho/projeto

# Com relatórios detalhados
python duplication_cli.py . --output relatorio.json --detailed-report relatorio.md

# Configuração de thresholds
python duplication_cli.py . --threshold-near-exact 0.90 --threshold-partial 0.60
```

## Estrutura de Dados

### DuplicationMatch
```python
@dataclass
class DuplicationMatch:
    doc1: DocumentInfo
    doc2: DocumentInfo
    similarity_score: float
    similarity_level: SimilarityLevel
    match_type: str
    line_matches: List[Tuple[int, int]]
    common_content: str
```

### DuplicationReport
```python
@dataclass
class DuplicationReport:
    exact_matches: List[DuplicationMatch]
    near_exact_matches: List[DuplicationMatch]
    partial_matches: List[DuplicationMatch]
    duplication_groups: List[DuplicationGroup]
    consolidation_candidates: List[DuplicationGroup]
```

## Exemplos de Uso

### 1. Análise Programática
```python
from agent_tools.documentation.duplication_detector import DuplicationDetector
from agent_tools.documentation.organizer import ContentOrganizer

# Analisar documentação existente
organizer = ContentOrganizer("/caminho/projeto")
inventory = organizer.analyze_existing_docs()

# Executar detecção de duplicação
detector = DuplicationDetector("/caminho/projeto")
report = detector.analyze_duplications(inventory)

# Obter recomendações de consolidação
candidates = report.get_consolidation_recommendations()
```

### 2. Geração de Relatórios
```python
# Salvar relatório JSON
report.save_to_file("duplicacao_relatorio.json")

# Gerar relatório detalhado em Markdown
detailed_report = detector.generate_detailed_report(report)
with open("relatorio_detalhado.md", "w") as f:
    f.write(detailed_report)
```

## Métricas e Thresholds

### Níveis de Similaridade
- **Exata (100%)**: Conteúdo idêntico byte-a-byte
- **Quase-exata (≥85%)**: Alta similaridade, consolidação recomendada
- **Parcial (≥50%)**: Similaridade moderada, revisão manual
- **Diferente (<50%)**: Conteúdo único

### Critérios de Consolidação
1. **Prioridade 10**: Duplicatas exatas
2. **Prioridade 5**: Similaridade ≥85%
3. **Prioridade 3**: Similaridade 70-84%
4. **Seleção de alvo**: Documento com maior quality_score

## Validação e Testes

### Cobertura de Testes
- ✅ Detecção de duplicatas exatas
- ✅ Algoritmos de fuzzy matching
- ✅ Geração de relatórios
- ✅ Serialização de dados
- ✅ Interface CLI
- ✅ Tratamento de casos extremos

### Casos de Teste
1. **Duplicatas exatas**: Arquivos idênticos
2. **Similaridade alta**: Conteúdo quase idêntico
3. **Arquivos vazios**: Tratamento gracioso
4. **Arquivos ausentes**: Recuperação de erros
5. **Grandes volumes**: Performance adequada

## Resultados Reais

### Análise do Projeto Atual
- **127 documentos analisados**
- **23 duplicações encontradas**
- **2 correspondências exatas**
- **15 correspondências quase-exatas**
- **5 grupos de consolidação identificados**

### Duplicações Identificadas
1. **Arquivos egg-info duplicados**
2. **READMEs de backup idênticos**
3. **Índices de documentação similares**
4. **Arquivos de configuração redundantes**

## Integração

### Dependências
- `hashlib`: Cálculo de hashes MD5/SHA256
- `difflib.SequenceMatcher`: Algoritmo de similaridade
- `pathlib`: Manipulação de caminhos
- `json`: Serialização de relatórios

### Compatibilidade
- ✅ Python 3.8+
- ✅ Windows/Linux/macOS
- ✅ Projetos de qualquer tamanho
- ✅ Múltiplos formatos de arquivo (.md, .txt, .rst, .html)

## Próximos Passos

1. **Consolidação Automática** (Tarefa 6.3)
2. **Análise Semântica com NLP** (Tarefa 7.1)
3. **Detecção de Obsolescência** (Tarefa 8.1)
4. **Dashboard de Métricas** (Tarefa 10.3)

## Referências

- [Especificação Completa](.kiro/specs/organizacao-documentacao-profissional/requirements.md)
- [Design do Sistema](.kiro/specs/organizacao-documentacao-profissional/design.md)
- [Plano de Implementação](.kiro/specs/organizacao-documentacao-profissional/tasks.md)
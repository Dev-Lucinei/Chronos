# Sistema de Detecção de Duplicação Literal

## Visão Geral

O Sistema de Detecção de Duplicação Literal é uma solução avançada para identificar, analisar e consolidar documentos duplicados em projetos de documentação. O sistema utiliza algoritmos hash-based, fuzzy matching e análise de similaridade textual para detectar duplicações com diferentes níveis de precisão.

## Arquitetura

### Componentes Principais

1. **DuplicationDetector** (`src/agent_tools/documentation/duplication_detector.py`)
   - Motor principal de detecção de duplicações
   - Implementa algoritmos MD5/SHA256 para duplicatas exatas
   - Utiliza SequenceMatcher para fuzzy matching
   - Calcula distância de Levenshtein para similaridade textual

2. **ConsolidationEngine** (`src/agent_tools/documentation/consolidation_engine.py`)
   - Sistema de consolidação automática com backup
   - Merge inteligente preservando conteúdo único
   - Validação pós-consolidação e rollback

3. **CLI Tools**
   - `duplication_cli.py`: Interface para detecção e relatórios
   - `consolidation_cli.py`: Interface para consolidação automática

## Funcionalidades

### Detecção de Duplicação

#### Algoritmos Implementados

1. **Hash-based (Duplicatas Exatas)**
   ```python
   # MD5 + SHA256 para verificação dupla
   md5_hash = hashlib.md5(content.encode('utf-8')).hexdigest()
   sha256_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()
   combined_hash = f"{md5_hash}:{sha256_hash}"
   ```

2. **Fuzzy Matching (Similaridade)**
   ```python
   # SequenceMatcher para cálculo de similaridade
   similarity = SequenceMatcher(None, content1, content2).ratio()
   ```

3. **Análise de Linha**
   ```python
   # Correspondência linha por linha
   line_matches = self._find_line_matches(content1, content2)
   ```

#### Níveis de Similaridade

- **Exata (100%)**: Conteúdo idêntico
- **Quase Exata (≥85%)**: Alta similaridade, candidato à consolidação
- **Parcial (≥50%)**: Similaridade moderada, requer revisão manual
- **Diferente (<50%)**: Conteúdo único

### Sistema de Relatórios

#### Tipos de Relatório

1. **Relatório JSON** (`duplication_report.json`)
   - Dados estruturados para processamento automático
   - Matriz de similaridade completa
   - Metadados de análise

2. **Relatório Markdown** (detalhado)
   - Resumo executivo
   - Recomendações de consolidação
   - Análise detalhada por grupo

#### Estrutura do Relatório

```json
{
  "exact_matches": [...],
  "near_exact_matches": [...],
  "partial_matches": [...],
  "duplication_groups": [...],
  "consolidation_candidates": [...],
  "total_documents_analyzed": 129,
  "total_duplications_found": 23
}
```

### Sistema de Consolidação

#### Estratégias de Merge

1. **Merge Exato**
   - Remove duplicatas idênticas
   - Mantém arquivo com maior qualidade
   - Backup automático

2. **Merge Inteligente**
   - Preserva seções únicas
   - Combina conteúdo complementar
   - Adiciona cabeçalhos de origem

#### Processo de Consolidação

1. **Análise**: Detecta duplicações
2. **Planejamento**: Cria plano de consolidação
3. **Backup**: Cria backups de segurança
4. **Execução**: Realiza merge preservando conteúdo único
5. **Validação**: Verifica integridade pós-consolidação
6. **Rollback**: Disponível em caso de problemas

## Uso

### Detecção de Duplicações

```bash
# Análise básica
python src/agent_tools/documentation/duplication_cli.py /caminho/projeto

# Análise detalhada com relatório
python src/agent_tools/documentation/duplication_cli.py /caminho/projeto \
  --output duplication_report.json \
  --detailed-report detailed_report.md \
  --verbose
```

### Consolidação Automática

```bash
# Simulação (dry-run)
python src/agent_tools/documentation/consolidation_cli.py /caminho/projeto --dry-run

# Execução real
python src/agent_tools/documentation/consolidation_cli.py /caminho/projeto --execute

# Rollback se necessário
python src/agent_tools/documentation/consolidation_cli.py /caminho/projeto \
  --rollback /caminho/backup
```

### Uso Programático

```python
from agent_tools.documentation.duplication_detector import DuplicationDetector
from agent_tools.documentation.consolidation_engine import ConsolidationEngine
from agent_tools.documentation.organizer import ContentOrganizer

# Análise de documentação
organizer = ContentOrganizer("/caminho/projeto")
inventory = organizer.analyze_existing_docs()

# Detecção de duplicações
detector = DuplicationDetector("/caminho/projeto")
report = detector.analyze_duplications(inventory)

# Consolidação
engine = ConsolidationEngine("/caminho/projeto")
plan = engine.create_consolidation_plan(report)
results = engine.execute_consolidation(plan, dry_run=False)
```

## Configuração

### Thresholds de Similaridade

```python
detector = DuplicationDetector("/caminho/projeto")
detector.exact_threshold = 1.0      # 100% para exatas
detector.near_exact_threshold = 0.85 # 85% para consolidação
detector.partial_threshold = 0.50    # 50% para relatório
```

### Opções de Consolidação

- `--threshold-consolidation`: Threshold mínimo para consolidação (padrão: 0.85)
- `--backup-dir`: Diretório personalizado para backups
- `--force`: Pular confirmações (usar com cuidado)

## Segurança e Backup

### Sistema de Backup

- **Backup automático**: Criado antes de qualquer consolidação
- **Estrutura preservada**: Mantém hierarquia de diretórios
- **Timestamp único**: Evita conflitos entre backups
- **Rollback completo**: Restauração total em caso de problemas

### Validação de Integridade

- **Verificação de existência**: Confirma que arquivos alvo existem
- **Validação de conteúdo**: Verifica que arquivos não estão corrompidos
- **Relatório de integridade**: Detalha status de cada operação

## Testes

### Cobertura de Testes

- **29 testes aprovados** cobrindo toda funcionalidade
- **Testes unitários**: Algoritmos individuais
- **Testes de integração**: Fluxo completo
- **Testes de erro**: Tratamento de casos extremos

### Executar Testes

```bash
# Todos os testes de duplicação
python -m pytest tests/test_duplication_detector.py -v

# Todos os testes de consolidação
python -m pytest tests/test_consolidation_engine.py -v

# Cobertura completa
python -m pytest tests/ --cov=agent_tools.documentation --cov-report=html
```

## Métricas de Performance

### Resultados no Projeto Atual

- **Documentos analisados**: 129
- **Duplicações encontradas**: 23
- **Duplicatas exatas**: 2
- **Quase exatas (≥85%)**: 15
- **Parciais (≥50%)**: 6
- **Grupos de consolidação**: 5
- **Economia estimada**: 19.370 bytes

### Otimizações

- **Cache de conteúdo**: Evita releituras desnecessárias
- **Processamento em lote**: Análise eficiente de grandes volumes
- **Algoritmos otimizados**: SequenceMatcher para performance
- **Limite de resultados**: Evita relatórios excessivamente grandes

## Limitações e Considerações

### Limitações Atuais

- **Formatos suportados**: Apenas arquivos de texto (.md, .txt, .rst, .html)
- **Encoding**: UTF-8 com fallback para ignore em caso de erro
- **Tamanho de arquivo**: Sem limite específico, mas performance pode degradar
- **Idioma**: Otimizado para português, mas funciona com outros idiomas

### Considerações de Uso

- **Backup obrigatório**: Sempre criar backups antes de consolidação
- **Revisão manual**: Verificar recomendações antes de executar
- **Teste incremental**: Usar dry-run antes de execução real
- **Monitoramento**: Acompanhar logs durante consolidação

## Roadmap Futuro

### Melhorias Planejadas

1. **Suporte a mais formatos**: PDF, DOC, DOCX
2. **Interface web**: Dashboard para análise visual
3. **Integração Git**: Detecção baseada em histórico
4. **ML/AI**: Detecção semântica de duplicação
5. **Performance**: Processamento paralelo para grandes volumes

### Extensibilidade

O sistema foi projetado com arquitetura modular permitindo:

- **Novos algoritmos**: Interface plugável para detectores
- **Formatos customizados**: Extensão para novos tipos de arquivo
- **Estratégias de merge**: Algoritmos personalizados de consolidação
- **Relatórios customizados**: Templates e formatos adicionais

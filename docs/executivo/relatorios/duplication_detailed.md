# Relatório de Detecção de Duplicação Literal
**Data da Análise:** 2025-10-20 14:51:28
**Documentos Analisados:** 139
**Duplicações Encontradas:** 23

## Resumo Executivo
- **Duplicatas Exatas:** 2
- **Duplicatas Quase Exatas (≥85%):** 14
- **Duplicatas Parciais (≥50%):** 7
- **Grupos de Consolidação:** 5
- **Candidatos para Consolidação Imediata:** 5

## Recomendações de Consolidação Imediata (≥85% Similaridade)
### Grupo 1: exact_duplicate
**Prioridade:** 10
**Documento Alvo:** `agent_tools_toolkit.egg-info\top_level.txt`
**Documentos para Consolidar:**
- `src\agent_tools_toolkit.egg-info\top_level.txt` (Qualidade: 4.0)

### Grupo 2: exact_duplicate
**Prioridade:** 10
**Documento Alvo:** `scripts\README.md`
**Documentos para Consolidar:**
- `scripts\backups\backup_20251015_231842\README.md` (Qualidade: 100.0)

### Grupo 3: similarity_cluster
**Prioridade:** 5
**Documento Alvo:** `docs\contribuicao\index.md`
**Documentos para Consolidar:**
- `docs\contributing\index.md` (Qualidade: 65.0)
- `docs\index.md` (Qualidade: 65.0)
- `docs\especificacoes\index.md` (Qualidade: 65.0)
- `docs\executivo\index.md` (Qualidade: 65.0)
- `docs\tecnica\index.md` (Qualidade: 65.0)
- `docs\usuario\index.md` (Qualidade: 65.0)

### Grupo 4: similarity_cluster
**Prioridade:** 5
**Documento Alvo:** `agent_tools_toolkit.egg-info\top_level.txt`
**Documentos para Consolidar:**
- `src\agent_tools_toolkit.egg-info\top_level.txt` (Qualidade: 4.0)

### Grupo 5: similarity_cluster
**Prioridade:** 5
**Documento Alvo:** `scripts\README.md`
**Documentos para Consolidar:**
- `scripts\backups\backup_20251015_231842\README.md` (Qualidade: 100.0)

## Duplicatas Exatas
### Match 1
- **Arquivo 1:** `agent_tools_toolkit.egg-info\top_level.txt`
- **Arquivo 2:** `src\agent_tools_toolkit.egg-info\top_level.txt`
- **Similaridade:** 100.0%
- **Linhas Correspondentes:** 1

### Match 2
- **Arquivo 1:** `scripts\README.md`
- **Arquivo 2:** `scripts\backups\backup_20251015_231842\README.md`
- **Similaridade:** 100.0%
- **Linhas Correspondentes:** 50

## Duplicatas Quase Exatas (≥85%)
### Match 1
- **Arquivo 1:** `docs\contribuicao\index.md`
- **Arquivo 2:** `docs\contributing\index.md`
- **Similaridade:** 91.7%
- **Linhas Correspondentes:** 24
- **Primeiras Linhas Correspondentes:**
  - Linha 1 ↔ Linha 28
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9

### Match 2
- **Arquivo 1:** `docs\contribuicao\index.md`
- **Arquivo 2:** `docs\especificacoes\index.md`
- **Similaridade:** 92.2%
- **Linhas Correspondentes:** 24
- **Primeiras Linhas Correspondentes:**
  - Linha 1 ↔ Linha 28
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9

### Match 3
- **Arquivo 1:** `docs\contribuicao\index.md`
- **Arquivo 2:** `docs\executivo\index.md`
- **Similaridade:** 90.1%
- **Linhas Correspondentes:** 24
- **Primeiras Linhas Correspondentes:**
  - Linha 1 ↔ Linha 28
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9

### Match 4
- **Arquivo 1:** `docs\contribuicao\index.md`
- **Arquivo 2:** `docs\tecnica\index.md`
- **Similaridade:** 87.7%
- **Linhas Correspondentes:** 24
- **Primeiras Linhas Correspondentes:**
  - Linha 1 ↔ Linha 28
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9

### Match 5
- **Arquivo 1:** `docs\contribuicao\index.md`
- **Arquivo 2:** `docs\usuario\index.md`
- **Similaridade:** 87.5%
- **Linhas Correspondentes:** 24
- **Primeiras Linhas Correspondentes:**
  - Linha 1 ↔ Linha 33
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 9
  - Linha 9 ↔ Linha 10

### Match 6
- **Arquivo 1:** `docs\contributing\index.md`
- **Arquivo 2:** `docs\especificacoes\index.md`
- **Similaridade:** 91.5%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 7
- **Arquivo 1:** `docs\contributing\index.md`
- **Arquivo 2:** `docs\executivo\index.md`
- **Similaridade:** 90.0%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 8
- **Arquivo 1:** `docs\contributing\index.md`
- **Arquivo 2:** `docs\tecnica\index.md`
- **Similaridade:** 87.3%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 9
- **Arquivo 1:** `docs\contributing\index.md`
- **Arquivo 2:** `docs\usuario\index.md`
- **Similaridade:** 87.9%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 9
  - Linha 9 ↔ Linha 10
  - Linha 10 ↔ Linha 11

### Match 10
- **Arquivo 1:** `docs\especificacoes\index.md`
- **Arquivo 2:** `docs\executivo\index.md`
- **Similaridade:** 92.6%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 11
- **Arquivo 1:** `docs\especificacoes\index.md`
- **Arquivo 2:** `docs\tecnica\index.md`
- **Similaridade:** 88.7%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 12
- **Arquivo 1:** `docs\especificacoes\index.md`
- **Arquivo 2:** `docs\usuario\index.md`
- **Similaridade:** 89.4%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 9
  - Linha 9 ↔ Linha 10
  - Linha 10 ↔ Linha 11

### Match 13
- **Arquivo 1:** `docs\executivo\index.md`
- **Arquivo 2:** `docs\tecnica\index.md`
- **Similaridade:** 88.7%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 8
  - Linha 9 ↔ Linha 9
  - Linha 10 ↔ Linha 10

### Match 14
- **Arquivo 1:** `docs\executivo\index.md`
- **Arquivo 2:** `docs\usuario\index.md`
- **Similaridade:** 89.0%
- **Linhas Correspondentes:** 23
- **Primeiras Linhas Correspondentes:**
  - Linha 5 ↔ Linha 5
  - Linha 7 ↔ Linha 7
  - Linha 8 ↔ Linha 9
  - Linha 9 ↔ Linha 10
  - Linha 10 ↔ Linha 11

## Matriz de Similaridade por Grupo
### Grupo 1
| Documento 1 | Documento 2 | Similaridade |
|-------------|-------------|--------------|
| `top_level.txt` | `top_level.txt` | 100.0% |

### Grupo 2
| Documento 1 | Documento 2 | Similaridade |
|-------------|-------------|--------------|
| `README.md` | `README.md` | 100.0% |

### Grupo 3
| Documento 1 | Documento 2 | Similaridade |
|-------------|-------------|--------------|
| `index.md` | `index.md` | 79.2% |
| `index.md` | `index.md` | 78.6% |
| `index.md` | `index.md` | 81.1% |
| `index.md` | `index.md` | 78.7% |
| `index.md` | `index.md` | 76.9% |
| `index.md` | `index.md` | 77.4% |
| `index.md` | `index.md` | 91.7% |
| `index.md` | `index.md` | 92.2% |
| `index.md` | `index.md` | 90.1% |
| `index.md` | `index.md` | 87.7% |
| `index.md` | `index.md` | 87.5% |
| `index.md` | `index.md` | 91.5% |
| `index.md` | `index.md` | 90.0% |
| `index.md` | `index.md` | 87.3% |
| `index.md` | `index.md` | 87.9% |
| `index.md` | `index.md` | 92.6% |
| `index.md` | `index.md` | 88.7% |
| `index.md` | `index.md` | 89.4% |
| `index.md` | `index.md` | 88.7% |
| `index.md` | `index.md` | 89.0% |
| `index.md` | `index.md` | 82.1% |

### Grupo 4
| Documento 1 | Documento 2 | Similaridade |
|-------------|-------------|--------------|
| `top_level.txt` | `top_level.txt` | 100.0% |

### Grupo 5
| Documento 1 | Documento 2 | Similaridade |
|-------------|-------------|--------------|
| `README.md` | `README.md` | 100.0% |

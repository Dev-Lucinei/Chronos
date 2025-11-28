# Configuração de Limites de Complexidade

## Visão Geral

Este documento descreve a configuração do sistema de verificação de complexidade de código implementado no projeto Agent Tools Toolkit.

## Componentes Implementados

### 1. Radon - Ferramenta de Análise de Complexidade

**Instalação:**
```bash
pip install radon
```

**Uso básico:**
```bash
# Análise de complexidade ciclomática
radon cc src/ -a

# Análise com formato JSON
radon cc src/ -j -a
```

**Adicionado ao requirements.txt:**
```
radon>=6.0.1
```

### 2. Script de Verificação de Complexidade

**Localização:** `scripts/check_complexity.py`

**Funcionalidades:**
- Verifica complexidade ciclomática (limite padrão: 10)
- Verifica complexidade cognitiva aproximada (limite padrão: 15)
- Gera relatórios em formato texto ou JSON
- Retorna código de erro se limites forem excedidos
- Agrupa problemas por arquivo
- Calcula métricas agregadas (média, total de blocos)

**Uso:**
```bash
# Análise básica
python scripts/check_complexity.py src/

# Com limites personalizados
python scripts/check_complexity.py src/ --cyclomatic-limit=10 --cognitive-limit=15

# Gerar relatório JSON
python scripts/check_complexity.py src/ --format=json --output=complexity_report.json

# Analisar diretório específico
python scripts/check_complexity.py src/agent_tools/core
```

**Exemplo de saída (texto):**
```
================================================================================
RELATÓRIO DE COMPLEXIDADE DE CÓDIGO
================================================================================

Arquivos analisados: 13
Total de blocos: 189
Complexidade média: 2.52

Status: ✗ FALHOU

4 problema(s) encontrado(s):
--------------------------------------------------------------------------------

src\agent_tools\core\agent_presenter.py:
  Linha 209: run (complexidade ciclomática: 11, rank: C)

src\agent_tools\core\orchestrator.py:
  Linha 215: _process_context_files (complexidade ciclomática: 14, rank: C)
  Linha 308: detect_and_load_file_parameters (complexidade ciclomática: 15, rank: C)

================================================================================
```

**Exemplo de saída (JSON):**
```json
{
  "total_blocks": 189,
  "average_complexity": 2.52,
  "issues": [
    {
      "file": "src\\agent_tools\\core\\agent_presenter.py",
      "function": "run",
      "line": 209,
      "complexity": 11,
      "rank": "C",
      "limit_exceeded": "cyclomatic"
    }
  ],
  "files_analyzed": 13,
  "passed": false
}
```

### 3. Pipeline CI/CD

**Localização:** `.github/workflows/ci.yml`

**Jobs configurados:**

#### quality-checks
Executa verificações de qualidade em múltiplas versões do Python (3.8, 3.9, 3.10):

1. **Flake8** - Verificação de estilo de código
   ```bash
   flake8 src/ --max-line-length=100 --max-complexity=10 --statistics
   ```

2. **Pylint** - Análise estática
   ```bash
   pylint src/ --fail-under=8.0 --rcfile=.pylintrc
   ```

3. **Mypy** - Verificação de tipos
   ```bash
   mypy src/ --config-file=mypy.ini
   ```

4. **Radon** - Verificação de complexidade
   ```bash
   python scripts/check_complexity.py src/ --cyclomatic-limit=10 --cognitive-limit=15
   ```

5. **Pytest** - Testes com cobertura
   ```bash
   pytest tests/ --cov=src --cov-report=xml --cov-report=term --cov-report=html -v
   ```

#### pre-commit-checks
Executa todos os hooks de pre-commit configurados.

#### build-status
Verifica o status geral do build e falha se alguma verificação falhar.

**Artefatos gerados:**
- Relatórios de cobertura (HTML)
- Relatórios de complexidade (JSON)
- Logs de execução

**Triggers:**
- Push para branches `main` ou `develop`
- Pull requests para branches `main` ou `develop`

## Limites Configurados

### Complexidade Ciclomática
**Limite:** 10

A complexidade ciclomática mede o número de caminhos independentes através do código. Um limite de 10 garante que funções permaneçam simples e testáveis.

**Classificação Radon:**
- A: 1-5 (Baixa complexidade)
- B: 6-10 (Complexidade moderada)
- C: 11-20 (Complexidade alta)
- D: 21-30 (Complexidade muito alta)
- E: 31-40 (Complexidade extrema)
- F: 41+ (Complexidade crítica)

### Complexidade Cognitiva
**Limite:** 15

A complexidade cognitiva mede o quão difícil é entender o código. É aproximada pela complexidade ciclomática no nosso sistema.

## Integração com o Fluxo de Desenvolvimento

### Durante o Desenvolvimento
```bash
# Verificar complexidade antes de commit
python scripts/check_complexity.py src/

# Verificar arquivo específico
python scripts/check_complexity.py src/agent_tools/core/agent_presenter.py
```

### Durante o CI/CD
O pipeline automaticamente:
1. Executa todas as verificações de qualidade
2. Gera relatórios de complexidade
3. Falha o build se limites forem excedidos
4. Arquiva relatórios para análise posterior

### Tratamento de Falhas
Se o script de complexidade detectar problemas:
1. Retorna código de erro 1
2. Lista todos os problemas encontrados
3. Agrupa por arquivo para facilitar correção
4. Fornece linha, função e nível de complexidade

## Benefícios

1. **Manutenibilidade:** Código mais simples é mais fácil de manter
2. **Testabilidade:** Funções simples são mais fáceis de testar
3. **Legibilidade:** Código menos complexo é mais fácil de entender
4. **Qualidade:** Detecção precoce de código complexo
5. **Automação:** Verificação automática em cada commit/PR

## Próximos Passos

1. Refatorar funções que excedem os limites
2. Adicionar verificação de complexidade ao pre-commit
3. Configurar alertas para complexidade crescente
4. Estabelecer metas de redução de complexidade
5. Documentar padrões de refatoração

## Referências

- [Radon Documentation](https://radon.readthedocs.io/)
- [Cyclomatic Complexity](https://en.wikipedia.org/wiki/Cyclomatic_complexity)
- [Cognitive Complexity](https://www.sonarsource.com/docs/CognitiveComplexity.pdf)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)

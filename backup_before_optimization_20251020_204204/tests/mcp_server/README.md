# Suíte de Testes do Servidor MCP

Esta documentação descreve a suíte de testes abrangente para o servidor MCP (Model Context Protocol) do projeto agent_tools.

## Visão Geral

A suíte de testes está organizada em duas categorias principais:

1. **Testes Unitários** - Testam componentes individuais isoladamente
2. **Testes de Integração End-to-End** - Testam o fluxo completo do sistema

## Estrutura dos Testes

```
tests/mcp_server/
├── __init__.py                          # Inicialização do pacote de testes
├── test_tool_registry_unit.py           # Testes unitários do ToolRegistry
├── test_tool_executor_unit.py           # Testes unitários do ToolExecutor
├── test_integration_end_to_end.py       # Testes de integração completos
├── test_runner.py                       # Script para executar todos os testes
├── pytest.ini                          # Configuração do pytest
└── README.md                           # Esta documentação
```

## Componentes Testados

### 1. ToolRegistry (`test_tool_registry_unit.py`)

**Funcionalidades testadas:**
- Inicialização e configuração do registry
- Registro manual de ferramentas
- Descoberta dinâmica de ferramentas
- Cache e TTL (Time To Live)
- Validação de ferramentas
- Thread safety
- Callbacks de refresh
- Limpeza de recursos

**Cenários de teste:**
- Registro e recuperação de ferramentas
- Expiração e refresh de cache
- Descoberta automática com mocks
- Execução concorrente segura
- Tratamento de erros de import

### 2. ToolExecutor (`test_tool_executor_unit.py`)

**Funcionalidades testadas:**
- Execução dinâmica de ferramentas
- Validação e conversão de parâmetros
- Controle de timeout e recursos
- Formatação de resultados
- Tratamento de erros
- Monitoramento de performance

**Componentes testados:**
- `ParameterValidator` - Validação e conversão de tipos
- `ResourceMonitor` - Monitoramento de CPU e memória
- `ExecutionContext` - Controle de timeout e execução
- `ToolExecutor` - Orquestração completa

### 3. Integração End-to-End (`test_integration_end_to_end.py`)

**Cenários testados:**
- Fluxo completo de descoberta → registro → execução
- Simulação de requisições do Gemini CLI
- Tratamento de erros em todos os níveis
- Execução concorrente e thread safety
- Monitoramento de recursos integrado
- Recuperação de falhas
- Limpeza de memória

## Como Executar os Testes

### Opção 1: Script Automatizado (Recomendado)

```bash
# Executa toda a suíte com relatório detalhado
python tests/mcp_server/test_runner.py
```

### Opção 2: Pytest Direto

```bash
# Todos os testes do MCP server
pytest tests/mcp_server/ -v

# Apenas testes unitários
pytest tests/mcp_server/test_*_unit.py -v

# Apenas testes de integração
pytest tests/mcp_server/test_integration_end_to_end.py -v

# Com cobertura de código
pytest tests/mcp_server/ --cov=src/mcp_server --cov-report=html
```

### Opção 3: Testes Específicos

```bash
# Testa apenas o ToolRegistry
pytest tests/mcp_server/test_tool_registry_unit.py::TestToolRegistry -v

# Testa apenas validação de parâmetros
pytest tests/mcp_server/test_tool_executor_unit.py::TestParameterValidator -v

# Testa cenários de falha
pytest tests/mcp_server/test_integration_end_to_end.py::TestMCPServerFailureScenarios -v
```

## Dependências de Teste

As seguintes dependências são necessárias para executar os testes:

```bash
pip install pytest pytest-cov pytest-xdist psutil fastapi
```

## Configuração de Ambiente

### Variáveis de Ambiente

```bash
# Opcional: Configurar nível de log para testes
export LOG_LEVEL=DEBUG

# Opcional: Diretório temporário para testes
export TEMP_DIR=/tmp/mcp_tests
```

### Estrutura de Diretórios

Os testes assumem a seguinte estrutura do projeto:

```
projeto/
├── src/
│   └── mcp_server/
│       ├── __init__.py
│       ├── tool_registry.py
│       ├── tool_executor.py
│       ├── discovery.py
│       ├── models.py
│       └── validator.py
└── tests/
    └── mcp_server/
        └── (arquivos de teste)
```

## Interpretação dos Resultados

### Códigos de Saída

- `0` - Todos os testes passaram
- `1` - Alguns testes falharam
- `2` - Erro de configuração ou dependências

### Relatório de Cobertura

O relatório HTML de cobertura é gerado em `htmlcov/index.html` quando executado com `--cov-report=html`.

**Metas de cobertura:**
- **Mínimo aceitável:** 70%
- **Recomendado:** 85%
- **Ideal:** 95%

### Métricas de Performance

Os testes coletam as seguintes métricas:

- **Tempo de execução** por teste
- **Uso de memória** durante execução
- **Taxa de sucesso** por categoria
- **Throughput** de execução de ferramentas

## Cenários de Teste Detalhados

### Testes de Descoberta Dinâmica

1. **Descoberta básica** - Escaneia diretórios e encontra ferramentas
2. **Tratamento de erros** - Lida com arquivos malformados
3. **Refresh automático** - Detecta novas ferramentas adicionadas
4. **Cache TTL** - Respeita tempo de vida do cache

### Testes de Validação de Parâmetros

1. **Conversão de tipos** - String → int, bool, array, object
2. **Parâmetros obrigatórios** - Detecta parâmetros faltando
3. **Tipos não suportados** - Rejeita tipos inválidos
4. **JSON parsing** - Converte strings JSON para objetos

### Testes de Execução

1. **Execução bem-sucedida** - Fluxo normal de execução
2. **Timeout** - Cancela execuções longas
3. **Erros de função** - Captura exceções das ferramentas
4. **Validação de assinatura** - Corresponde argumentos com parâmetros

### Testes de Integração

1. **Simulação Gemini CLI** - Replica requisições reais
2. **Execução concorrente** - Múltiplas ferramentas simultâneas
3. **Recuperação de falhas** - Sistema continua após erros
4. **Limpeza de recursos** - Memória é liberada adequadamente

## Troubleshooting

### Problemas Comuns

**Erro: "ModuleNotFoundError: No module named 'src'"**
```bash
# Solução: Execute a partir da raiz do projeto
cd /caminho/para/projeto
python tests/mcp_server/test_runner.py
```

**Erro: "ImportError: cannot import name 'ToolRegistry'"**
```bash
# Solução: Verifique se o PYTHONPATH inclui src/
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

**Testes lentos ou timeout**
```bash
# Solução: Execute com timeout maior
pytest tests/mcp_server/ --timeout=600
```

### Debug de Testes

```bash
# Executa com output detalhado
pytest tests/mcp_server/ -v -s --tb=long

# Para em primeira falha
pytest tests/mcp_server/ -x

# Executa apenas testes que falharam na última execução
pytest tests/mcp_server/ --lf
```

## Contribuindo com Testes

### Adicionando Novos Testes

1. **Testes unitários** - Adicione em `test_*_unit.py`
2. **Testes de integração** - Adicione em `test_integration_end_to_end.py`
3. **Novos componentes** - Crie novo arquivo `test_<componente>_unit.py`

### Convenções

- Use fixtures do pytest para setup/teardown
- Nomeie testes descritivamente: `test_<funcionalidade>_<cenário>`
- Documente cenários complexos com docstrings
- Use mocks para dependências externas
- Teste casos de sucesso E falha

### Exemplo de Teste

```python
def test_tool_execution_with_timeout(self, executor, mock_registry):
    """Testa execução de ferramenta com timeout configurado."""
    # Arrange
    def slow_function():
        time.sleep(10)
        return "never reached"
    
    mock_registry.get_tool_function.return_value = slow_function
    config = ExecutionConfig(timeout_seconds=0.1)
    
    # Act
    result = executor.execute_tool("slow_tool", {}, config)
    
    # Assert
    assert result.status == ExecutionStatus.TIMEOUT
    assert "timeout" in result.error_message.lower()
```

## Automação e CI/CD

### GitHub Actions

```yaml
name: MCP Server Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.8
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run MCP tests
        run: python tests/mcp_server/test_runner.py
```

### Hooks de Pre-commit

```bash
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: mcp-tests
        name: MCP Server Tests
        entry: python tests/mcp_server/test_runner.py
        language: system
        pass_filenames: false
```

## Métricas e Monitoramento

### Métricas Coletadas

- **Cobertura de código** por módulo
- **Tempo de execução** por categoria de teste
- **Taxa de sucesso** histórica
- **Performance** de execução de ferramentas

### Alertas

- Cobertura abaixo de 70%
- Testes falhando por mais de 24h
- Performance degradada (>50% mais lenta)
- Vazamentos de memória detectados

---

Para mais informações, consulte a documentação do projeto ou abra uma issue no repositório.
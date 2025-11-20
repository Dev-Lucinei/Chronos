# ErrorDetector - Detecção de Erros de Runtime

## Visão Geral

O `ErrorDetector` é um componente do sistema de teste e correção de scripts Python que detecta erros de runtime através da execução isolada de scripts em subprocess com timeout de segurança.

## Funcionalidades

### Principais Características

- **Execução Isolada**: Executa scripts em subprocess separado para isolamento
- **Captura Completa**: Captura stdout, stderr, exit code e tempo de execução
- **Timeout de Segurança**: Implementa timeout configurável (padrão: 30s) para prevenir execuções infinitas
- **Classificação de Erros**: Classifica erros em tipos específicos (runtime, import, syntax, timeout, etc.)
- **Análise de Traceback**: Extrai informações detalhadas de exceções e tracebacks
- **Processamento em Lote**: Suporta análise de múltiplos scripts

### Tipos de Erros Detectados

- `TIMEOUT`: Execução excedeu o tempo limite
- `RUNTIME_ERROR`: Erros de runtime genéricos (ValueError, TypeError, etc.)
- `IMPORT_ERROR`: Erros de importação de módulos
- `SYNTAX_ERROR`: Erros de sintaxe detectados durante execução
- `PERMISSION_ERROR`: Erros de permissão de arquivo
- `FILE_NOT_FOUND`: Arquivo não encontrado
- `UNKNOWN`: Erros não classificados

## Uso Básico

### Exemplo Simples

```python
from pathlib import Path
from agent_tools.script_testing import ErrorDetector

# Criar detector com timeout de 30 segundos
detector = ErrorDetector(timeout=30)

# Detectar erros em um script
result = detector.detect_runtime_errors("meu_script.py")

# Verificar resultado
if result.success:
    print(f"✓ Script executado com sucesso em {result.execution_time:.2f}s")
else:
    print(f"✗ Script falhou com {len(result.errors)} erro(s)")
    for error in result.errors:
        print(f"  - {error.error_type.value}: {error.error_message}")
```

### Análise de Múltiplos Scripts

```python
from agent_tools.script_testing import ErrorDetector

detector = ErrorDetector()

# Lista de scripts a analisar
scripts = ["script1.py", "script2.py", "script3.py"]

# Detectar erros em todos os scripts
results = detector.detect_multiple(scripts)

# Filtrar resultados
successful = detector.get_successful_scripts(results)
failed = detector.get_failed_scripts(results)

print(f"Sucesso: {len(successful)}, Falha: {len(failed)}")
```

### Agrupamento por Tipo de Erro

```python
from agent_tools.script_testing import ErrorDetector, ErrorType

detector = ErrorDetector()
results = detector.detect_multiple(scripts)

# Agrupar erros por tipo
errors_by_type = detector.get_errors_by_type(results)

for error_type, error_results in errors_by_type.items():
    print(f"{error_type.value}: {len(error_results)} script(s)")
```

## Classes e Estruturas de Dados

### ErrorDetector

Classe principal para detecção de erros de runtime.

**Métodos:**

- `__init__(timeout: int = 30)`: Inicializa o detector
- `detect_runtime_errors(script_path, timeout=None)`: Detecta erros em um script
- `detect_multiple(script_paths, timeout=None)`: Detecta erros em múltiplos scripts
- `get_failed_scripts(results)`: Filtra scripts que falharam
- `get_successful_scripts(results)`: Filtra scripts bem-sucedidos
- `get_timed_out_scripts(results)`: Filtra scripts com timeout
- `get_errors_by_type(results)`: Agrupa resultados por tipo de erro

### RuntimeErrorResult

Resultado da execução e detecção de erros.

**Atributos:**

- `path`: Caminho do script executado
- `success`: True se execução foi bem-sucedida
- `exit_code`: Código de saída do processo
- `stdout`: Saída padrão capturada
- `stderr`: Saída de erro capturada
- `execution_time`: Tempo de execução em segundos
- `errors`: Lista de erros detectados
- `timed_out`: True se excedeu timeout

### RuntimeErrorInfo

Informações detalhadas sobre um erro detectado.

**Atributos:**

- `error_type`: Tipo do erro (ErrorType)
- `exception_type`: Nome da classe da exceção
- `error_message`: Mensagem de erro
- `traceback`: Traceback completo
- `line_number`: Número da linha (se disponível)

### ErrorType

Enumeração dos tipos de erros detectados.

**Valores:**

- `TIMEOUT`: Timeout de execução
- `RUNTIME_ERROR`: Erro de runtime genérico
- `IMPORT_ERROR`: Erro de importação
- `SYNTAX_ERROR`: Erro de sintaxe
- `PERMISSION_ERROR`: Erro de permissão
- `FILE_NOT_FOUND`: Arquivo não encontrado
- `UNKNOWN`: Erro desconhecido

## Exemplos Avançados

### Timeout Customizado

```python
detector = ErrorDetector(timeout=60)  # 60 segundos

# Ou especificar timeout por execução
result = detector.detect_runtime_errors("script.py", timeout=10)
```

### Análise de Stdout/Stderr

```python
result = detector.detect_runtime_errors("script.py")

if result.stdout:
    print("Saída padrão:")
    print(result.stdout)

if result.stderr:
    print("Saída de erro:")
    print(result.stderr)
```

### Extração de Informações de Erro

```python
result = detector.detect_runtime_errors("script.py")

for error in result.errors:
    print(f"Tipo: {error.error_type.value}")
    print(f"Exceção: {error.exception_type}")
    print(f"Mensagem: {error.error_message}")
    
    if error.line_number:
        print(f"Linha: {error.line_number}")
    
    if error.traceback:
        print("Traceback:")
        print(error.traceback)
```

### Estatísticas de Execução

```python
results = detector.detect_multiple(scripts)

total = len(results)
successful = len(detector.get_successful_scripts(results))
failed = len(detector.get_failed_scripts(results))
timed_out = len(detector.get_timed_out_scripts(results))

print(f"Total: {total}")
print(f"Sucesso: {successful} ({successful/total*100:.1f}%)")
print(f"Falha: {failed} ({failed/total*100:.1f}%)")
print(f"Timeout: {timed_out} ({timed_out/total*100:.1f}%)")
```

## Integração com Outros Componentes

### Com ScriptDiscovery

```python
from agent_tools.script_testing import ScriptDiscovery, ErrorDetector

# Descobrir scripts
discovery = ScriptDiscovery()
scripts = discovery.discover("meu_projeto")

# Detectar erros
detector = ErrorDetector()
results = detector.detect_multiple(scripts)
```

### Com ScriptAnalyzer

```python
from agent_tools.script_testing import ScriptAnalyzer, ErrorDetector

analyzer = ScriptAnalyzer()
detector = ErrorDetector()

# Primeiro validar sintaxe
syntax_result = analyzer.analyze_syntax("script.py")

# Se sintaxe válida, testar execução
if syntax_result.is_valid:
    runtime_result = detector.detect_runtime_errors("script.py")
```

## Requisitos Atendidos

Este componente atende aos seguintes requisitos da especificação:

- **Req 5.1**: Execução de scripts em processo isolado
- **Req 5.2**: Captura de stdout, stderr e exit code
- **Req 5.3**: Captura de tipo de exceção, mensagem e traceback
- **Req 5.4**: Registro de scripts com erro de runtime
- **Req 5.5**: Timeout de 30 segundos para execução
- **Req 5.6**: Terminação de processo em caso de timeout

## Limitações e Considerações

### Isolamento

- O subprocess herda o ambiente Python atual
- Para isolamento completo, considere usar virtualenv ou containers

### Performance

- Execução de scripts pode ser lenta para projetos grandes
- Considere usar processamento paralelo para múltiplos scripts

### Timeout

- Scripts com operações de I/O podem não respeitar timeout imediatamente
- Timeout é aplicado no nível do processo, não de operações individuais

### Segurança

- Scripts maliciosos podem afetar o sistema
- Use em ambiente controlado ou com permissões restritas

## Exemplos de Uso

Veja o arquivo `examples/demo_error_detector.py` para uma demonstração completa.

## Testes

Execute os testes com:

```bash
python -m pytest tests/test_error_detector.py -v
```

Ou use o script de validação:

```bash
python validate_error_detector.py
```

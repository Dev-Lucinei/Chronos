# BatchProcessor - Referência da API

## Classe BatchProcessor

### Construtor

```python
BatchProcessor(config: OptimizationConfig)
```

Inicializa o processador de lotes com configuração específica.

**Parâmetros:**
- `config` (OptimizationConfig): Configuração de otimização global

**Atributos:**
- `config`: Configuração de otimização
- `logger`: Logger para operações de debug e monitoramento

---

## Métodos Públicos

### create_optimized_batch_plan

```python
create_optimized_batch_plan(
    files: List[Path], 
    target_batch_size: int = None
) -> List[List[Path]]
```

Cria plano de lotes otimizado baseado no tamanho dos arquivos.

**Parâmetros:**
- `files`: Lista de caminhos de arquivos para processar
- `target_batch_size`: Tamanho alvo do lote (opcional)

**Retorno:**
- Lista de lotes, onde cada lote é uma lista de arquivos

**Exceções:**
- Não lança exceções diretamente, mas registra warnings para arquivos inacessíveis

**Exemplo:**
```python
files = [Path("a.txt"), Path("b.txt"), Path("c.txt")]
batches = processor.create_optimized_batch_plan(files, target_batch_size=2)
# Resultado: [[Path("a.txt"), Path("b.txt")], [Path("c.txt")]]
```

### create_batch_plan

```python
create_batch_plan(
    files: List[Path], 
    batch_size: int = None
) -> List[List[Path]]
```

Cria plano de lotes simples com tamanho fixo (método legado).

**Parâmetros:**
- `files`: Lista de caminhos de arquivos
- `batch_size`: Tamanho do lote (opcional)

**Retorno:**
- Lista de lotes de tamanho fixo

### process_all_batches

```python
process_all_batches(
    files: List[Path], 
    batch_config: BatchConfig
) -> ProcessingResult
```

Processa todos os arquivos em múltiplos lotes com consolidação final.

**Parâmetros:**
- `files`: Lista de arquivos para processar
- `batch_config`: Configuração específica do processamento em lotes

**Retorno:**
- `ProcessingResult` com resultados consolidados

**Exemplo:**
```python
config = BatchConfig(
    batch_size=5,
    parallel_processing=True,
    max_concurrent_batches=2
)
result = processor.process_all_batches(files, config)
print(f"Processados {result.metadata['total_files']} arquivos")
```

### process_batch

```python
process_batch(
    batch: List[Path], 
    batch_config: BatchConfig
) -> ProcessingResult
```

Processa um único lote de arquivos.

**Parâmetros:**
- `batch`: Lista de arquivos do lote
- `batch_config`: Configuração do lote

**Retorno:**
- `ProcessingResult` para o lote específico

---

## Métodos Privados

### _create_balanced_batches

```python
_create_balanced_batches(
    file_sizes: List[Tuple[Path, int]], 
    target_batch_size: int
) -> List[List[Path]]
```

Algoritmo interno para criar lotes balanceados baseados no tamanho.

### _get_max_batch_size_bytes

```python
_get_max_batch_size_bytes() -> int
```

Calcula tamanho máximo em bytes para um lote (padrão: 1MB).

### _process_batches_sequential

```python
_process_batches_sequential(
    batches: List[List[Path]], 
    batch_config: BatchConfig
) -> List[ProcessingResult]
```

Processa lotes sequencialmente com pausas entre eles.

### _process_batches_parallel

```python
_process_batches_parallel(
    batches: List[List[Path]], 
    batch_config: BatchConfig
) -> List[ProcessingResult]
```

Processa lotes em paralelo usando ThreadPoolExecutor.

### _consolidate_batch_results

```python
_consolidate_batch_results(
    batch_results: List[ProcessingResult]
) -> str
```

Consolida resultados de múltiplos lotes em formato estruturado.

### _process_sequential

```python
_process_sequential(
    batch_content: List[Dict[str, Any]], 
    batch_config: BatchConfig
) -> str
```

Processa conteúdo de um lote sequencialmente.

### _process_parallel

```python
_process_parallel(
    batch_content: List[Dict[str, Any]], 
    batch_config: BatchConfig
) -> str
```

Processa conteúdo de um lote em paralelo.

### _process_single_item

```python
_process_single_item(
    item: Dict[str, Any], 
    batch_config: BatchConfig
) -> Dict[str, Any]
```

Processa um item individual dentro de um lote.

### _consolidate_results

```python
_consolidate_results(
    results: List[Dict[str, Any]], 
    batch_config: BatchConfig
) -> str
```

Consolida resultados de itens dentro de um lote.

---

## Estruturas de Dados

### BatchConfig

```python
@dataclass
class BatchConfig:
    batch_size: int                    # Tamanho do lote
    overlap_size: int = 0              # Sobreposição entre lotes
    parallel_processing: bool = False  # Processamento paralelo
    max_concurrent_batches: int = 3    # Máximo de lotes simultâneos
    preserve_order: bool = True        # Preservar ordem dos resultados
```

### ProcessingResult

```python
@dataclass
class ProcessingResult:
    processed_content: str             # Conteúdo processado
    original_size: int                 # Tamanho original em bytes
    processed_size: int                # Tamanho processado em bytes
    compression_ratio: float           # Taxa de compressão
    processing_time: float             # Tempo em segundos
    strategy_used: ProcessingType      # Estratégia utilizada
    cache_hit: bool = False            # Se foi hit de cache
    metadata: Dict[str, Any] = {}      # Metadados adicionais
    created_at: datetime = now()       # Timestamp de criação
```

---

## Códigos de Erro

### Metadados de Erro

Quando ocorrem erros, o campo `metadata` do `ProcessingResult` pode conter:

```python
{
    'error': 'Descrição do erro',
    'batch_index': 1,                  # Índice do lote com erro
    'failed_files': ['file1.txt'],     # Arquivos que falharam
    'partial_success': True            # Se houve sucesso parcial
}
```

### Tipos de Erro Comuns

1. **Arquivo não encontrado**: `FileNotFoundError`
2. **Permissão negada**: `PermissionError`
3. **Erro de encoding**: `UnicodeDecodeError`
4. **Memória insuficiente**: `MemoryError`
5. **Timeout**: `TimeoutError`

---

## Configurações Avançadas

### Otimização de Performance

```python
# Para muitos arquivos pequenos
config = BatchConfig(
    batch_size=50,
    parallel_processing=True,
    max_concurrent_batches=4
)

# Para arquivos médios
config = BatchConfig(
    batch_size=20,
    parallel_processing=True,
    max_concurrent_batches=2
)

# Para recursos limitados
config = BatchConfig(
    batch_size=10,
    parallel_processing=False,
    max_concurrent_batches=1
)
```

### Configuração de Logging

```python
import logging

# Configurar nível de log
logging.getLogger('agent_tools.optimization.processing_strategies').setLevel(logging.INFO)

# Log personalizado
logger = logging.getLogger(__name__)
processor = BatchProcessor(config)
processor.logger = logger
```

---

## Padrões de Uso

### Padrão Básico

```python
# 1. Configurar
config = OptimizationConfig()
processor = BatchProcessor(config)

# 2. Definir lotes
batch_config = BatchConfig(batch_size=10, parallel_processing=True)

# 3. Processar
result = processor.process_all_batches(files, batch_config)

# 4. Verificar resultado
if 'error' not in result.metadata:
    print(f"Sucesso: {result.processed_size} bytes processados")
else:
    print(f"Erro: {result.metadata['error']}")
```

### Padrão com Tratamento de Erro

```python
try:
    result = processor.process_all_batches(files, batch_config)
    
    if result.metadata.get('error'):
        logger.error(f"Erro no processamento: {result.metadata['error']}")
        return None
    
    # Verificar se houve sucessos parciais
    if result.metadata.get('partial_success'):
        logger.warning("Processamento parcial - alguns arquivos falharam")
    
    return result
    
except Exception as e:
    logger.error(f"Erro crítico no BatchProcessor: {e}")
    return None
```

### Padrão com Monitoramento

```python
import time

start_time = time.time()
result = processor.process_all_batches(files, batch_config)

# Métricas
total_time = time.time() - start_time
files_per_second = len(files) / total_time
compression_ratio = result.compression_ratio

print(f"Performance:")
print(f"  Arquivos/segundo: {files_per_second:.2f}")
print(f"  Taxa de compressão: {compression_ratio:.2f}")
print(f"  Tempo total: {total_time:.2f}s")
```

---

## Compatibilidade

- **Python**: 3.7+
- **Dependências**: 
  - `concurrent.futures` (built-in)
  - `pathlib` (built-in)
  - `typing` (built-in)
- **Sistemas Operacionais**: Windows, Linux, macOS
- **Limitações**: Requer permissões de leitura nos arquivos

---

*Referência da API - Versão 1.0*
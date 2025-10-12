# API do Sistema de Cache - Agent Tools Toolkit

**Data**: 10 de Dezembro de 2025  
**Versão**: 2.1.0  
**Módulo**: `src.agent_tools.optimization.cache_manager`

## 📋 Visão Geral

O sistema de cache do Agent Tools Toolkit implementa um cache híbrido (memória + disco) com chaves baseadas em hash MD5 do conteúdo dos arquivos, TTL configurável e limpeza automática.

## 🏗️ Arquitetura do Cache

### 🔄 **Fluxo de Cache**
```mermaid
graph TB
    A[Solicitação de Cache] --> B{Cache em Memória?}
    B -->|Sim| C[Retornar Resultado]
    B -->|Não| D{Cache em Disco?}
    D -->|Sim| E[Carregar para Memória]
    E --> F[Retornar Resultado]
    D -->|Não| G[Processar Dados]
    G --> H[Armazenar em Cache]
    H --> I[Retornar Resultado]
```

### 🧠 **Estratégia de Cache**
- **Nível 1**: Cache em memória (rápido, limitado)
- **Nível 2**: Cache em disco (persistente, maior capacidade)
- **Promoção**: Dados do disco são promovidos para memória quando acessados
- **Expiração**: TTL configurável com limpeza automática
- **Invalidação**: Suporte a padrões com wildcards

## 📚 API Reference

### 🏗️ **CacheManager**

#### **Construtor**
```python
def __init__(self, config: OptimizationConfig)
```

**Parâmetros**:
- `config`: Configuração de otimização com parâmetros de cache

**Exemplo**:
```python
from src.agent_tools.optimization.cache_manager import CacheManager
from src.agent_tools.optimization.models import OptimizationConfig

config = OptimizationConfig(
    cache_enabled=True,
    cache_ttl_hours=24,
    cache_max_size_mb=100
)
cache_manager = CacheManager(config)
```

#### **Métodos Principais**

##### `get_cached_result(cache_key: str) -> Optional[ProcessingResult]`

Recupera resultado do cache usando a chave fornecida.

**Parâmetros**:
- `cache_key`: Chave de cache (geralmente hash MD5)

**Retorna**:
- `ProcessingResult` se encontrado e válido
- `None` se não encontrado ou expirado

**Exemplo**:
```python
result = cache_manager.get_cached_result("abc123def456")
if result:
    print(f"Cache hit! Conteúdo: {result.processed_content[:100]}...")
else:
    print("Cache miss - processamento necessário")
```

##### `store_result(cache_key: str, result: ProcessingResult, ttl_hours: Optional[int] = None) -> None`

Armazena resultado no cache.

**Parâmetros**:
- `cache_key`: Chave de cache
- `result`: Resultado do processamento para armazenar
- `ttl_hours`: TTL personalizado em horas (opcional)

**Exemplo**:
```python
from src.agent_tools.optimization.models import ProcessingResult, ProcessingType

result = ProcessingResult(
    processed_content="conteúdo processado",
    original_size=1000,
    processed_size=500,
    compression_ratio=0.5,
    processing_time=2.5,
    strategy_used=ProcessingType.SUMMARY
)

cache_manager.store_result("abc123def456", result, ttl_hours=48)
```

##### `invalidate_cache(pattern: str = "*") -> int`

Invalida entradas de cache que correspondem ao padrão.

**Parâmetros**:
- `pattern`: Padrão para correspondência (suporta * como wildcard)

**Retorna**:
- Número de entradas invalidadas

**Exemplos**:
```python
# Invalidar todo o cache
total = cache_manager.invalidate_cache("*")
print(f"Invalidadas {total} entradas")

# Invalidar entradas específicas
count = cache_manager.invalidate_cache("project_*")
print(f"Invalidadas {count} entradas de projeto")
```

##### `get_cache_stats() -> CacheStats`

Retorna estatísticas atuais do cache.

**Retorna**:
- `CacheStats` com informações sobre uso do cache

**Exemplo**:
```python
stats = cache_manager.get_cache_stats()
print(f"Entradas: {stats.total_entries}")
print(f"Tamanho: {stats.total_size_mb:.2f}MB")
print(f"Uso de memória: {stats.memory_usage_mb:.2f}MB")
print(f"Uso de disco: {stats.disk_usage_mb:.2f}MB")
```

##### `cleanup_expired_entries() -> int`

Remove entradas de cache expiradas.

**Retorna**:
- Número de entradas removidas

**Exemplo**:
```python
removed = cache_manager.cleanup_expired_entries()
print(f"Removidas {removed} entradas expiradas")
```

##### `generate_cache_key(data_context: DataContext) -> str`

Gera chave de cache baseada no contexto de dados.

**Parâmetros**:
- `data_context`: Contexto com informações dos arquivos

**Retorna**:
- String com hash MD5 para usar como chave de cache

**Exemplo**:
```python
from src.agent_tools.optimization.models import DataContext
from pathlib import Path

data_context = DataContext(
    files=[Path("file1.py"), Path("file2.py")],
    total_size=2000,
    file_types={"py": 2},
    estimated_tokens=500
)

cache_key = cache_manager.generate_cache_key(data_context)
print(f"Chave de cache: {cache_key}")  # Output: "a1b2c3d4e5f6..."
```

##### `generate_content_hash(content: str) -> str`

Gera hash MD5 do conteúdo fornecido.

**Parâmetros**:
- `content`: Conteúdo para gerar hash

**Retorna**:
- Hash MD5 do conteúdo

**Exemplo**:
```python
content = "Este é o conteúdo para hash"
hash_value = cache_manager.generate_content_hash(content)
print(f"Hash: {hash_value}")  # Output: "1a2b3c4d5e6f..."
```

## 📊 Modelos de Dados

### 🏷️ **CacheEntry**

Representa uma entrada de cache com metadados.

```python
@dataclass
class CacheEntry:
    key: str                    # Chave de cache
    content: str               # Conteúdo armazenado (JSON)
    size: int                  # Tamanho em bytes
    created_at: datetime       # Data de criação
    last_accessed: datetime    # Último acesso
    access_count: int = 0      # Contador de acessos
    ttl_hours: int = 24        # TTL em horas
    
    def is_expired(self) -> bool
    def touch(self) -> None
```

### 📈 **CacheStats**

Estatísticas do sistema de cache.

```python
@dataclass
class CacheStats:
    total_entries: int = 0      # Total de entradas
    total_size_mb: float = 0.0  # Tamanho total em MB
    hit_rate: float = 0.0       # Taxa de acerto
    expired_entries: int = 0    # Entradas expiradas
    memory_usage_mb: float = 0.0 # Uso de memória em MB
    disk_usage_mb: float = 0.0  # Uso de disco em MB
    
    def to_dict(self) -> Dict[str, Any]
```

### ⚙️ **OptimizationConfig**

Configuração do sistema de cache.

```python
@dataclass
class OptimizationConfig:
    # Cache
    cache_enabled: bool = True
    cache_ttl_hours: int = 24
    cache_max_size_mb: int = 100
    cache_directory: str = ".optimization_cache"
    
    # Outros parâmetros de otimização...
```

## 🔧 Configuração

### 📄 **Arquivo de Configuração**

O cache é configurado através do arquivo `src/agent_tools/config/optimization_config.json`:

```json
{
    "cache_enabled": true,
    "cache_ttl_hours": 24,
    "cache_max_size_mb": 100,
    "cache_directory": ".optimization_cache"
}
```

### ⚙️ **Parâmetros de Cache**

| Parâmetro | Tipo | Padrão | Descrição |
|-----------|------|--------|-----------|
| `cache_enabled` | bool | true | Habilita/desabilita o cache |
| `cache_ttl_hours` | int | 24 | TTL padrão em horas |
| `cache_max_size_mb` | int | 100 | Limite de memória em MB |
| `cache_directory` | str | ".optimization_cache" | Diretório do cache em disco |

## 💡 Exemplos de Uso

### 🚀 **Uso Básico**

```python
from src.agent_tools.optimization.cache_manager import CacheManager
from src.agent_tools.optimization.models import OptimizationConfig, ProcessingResult, ProcessingType

# Configurar cache
config = OptimizationConfig(cache_enabled=True)
cache = CacheManager(config)

# Verificar se resultado está em cache
cache_key = "meu_projeto_v1"
result = cache.get_cached_result(cache_key)

if result:
    print("✅ Cache hit!")
    print(f"Conteúdo: {result.processed_content}")
else:
    print("❌ Cache miss - processando...")
    
    # Processar dados (simulado)
    processed_content = "resultado do processamento..."
    
    # Criar resultado
    result = ProcessingResult(
        processed_content=processed_content,
        original_size=1000,
        processed_size=800,
        compression_ratio=0.2,
        processing_time=5.0,
        strategy_used=ProcessingType.SUMMARY
    )
    
    # Armazenar em cache
    cache.store_result(cache_key, result)
    print("✅ Resultado armazenado em cache")
```

### 🔍 **Monitoramento de Cache**

```python
# Obter estatísticas
stats = cache.get_cache_stats()
print(f"📊 Estatísticas do Cache:")
print(f"   Entradas: {stats.total_entries}")
print(f"   Tamanho total: {stats.total_size_mb:.2f}MB")
print(f"   Memória: {stats.memory_usage_mb:.2f}MB")
print(f"   Disco: {stats.disk_usage_mb:.2f}MB")

# Limpeza de entradas expiradas
removed = cache.cleanup_expired_entries()
print(f"🧹 Removidas {removed} entradas expiradas")

# Invalidar cache específico
invalidated = cache.invalidate_cache("projeto_*")
print(f"🗑️ Invalidadas {invalidated} entradas de projeto")
```

### 🔑 **Geração de Chaves**

```python
from src.agent_tools.optimization.models import DataContext
from pathlib import Path

# Gerar chave baseada em arquivos
data_context = DataContext(
    files=[Path("src/main.py"), Path("src/utils.py")],
    total_size=5000,
    file_types={"py": 2},
    estimated_tokens=1200
)

cache_key = cache.generate_cache_key(data_context)
print(f"🔑 Chave gerada: {cache_key}")

# Gerar chave baseada em conteúdo
content = "def hello(): return 'world'"
content_hash = cache.generate_content_hash(content)
print(f"🔑 Hash do conteúdo: {content_hash}")
```

## 🚨 Tratamento de Erros

### ⚠️ **Erros Comuns**

1. **Cache Desabilitado**
   ```python
   # Métodos retornam None ou 0 quando cache está desabilitado
   if not config.cache_enabled:
       return None
   ```

2. **Arquivo Corrompido**
   ```python
   # Cache manager remove automaticamente arquivos corrompidos
   try:
       with open(cache_file, 'rb') as f:
           data = pickle.load(f)
   except (OSError, pickle.PickleError):
       cache_file.unlink()  # Remove arquivo corrompido
   ```

3. **Limite de Memória Excedido**
   ```python
   # Remoção automática LRU quando limite é excedido
   if current_size > self.config.cache_max_size_mb:
       self._enforce_memory_limits()
   ```

## 🔧 Manutenção

### 🧹 **Limpeza Automática**

O cache implementa limpeza automática:
- **Entradas expiradas**: Removidas automaticamente ao acessar
- **Limite de memória**: Remoção LRU quando excede limite
- **Arquivos corrompidos**: Removidos automaticamente

### 📊 **Monitoramento**

Para monitorar o cache em produção:

```python
import time

def monitor_cache(cache_manager, interval=60):
    """Monitora cache a cada intervalo especificado."""
    while True:
        stats = cache_manager.get_cache_stats()
        print(f"[{datetime.now()}] Cache: {stats.total_entries} entradas, "
              f"{stats.memory_usage_mb:.1f}MB memória, "
              f"{stats.disk_usage_mb:.1f}MB disco")
        
        # Limpeza periódica
        removed = cache_manager.cleanup_expired_entries()
        if removed > 0:
            print(f"[{datetime.now()}] Limpeza: {removed} entradas removidas")
        
        time.sleep(interval)
```

## 🔗 Integração

### 🔌 **Integração com AgentPresenter**

O cache é automaticamente integrado ao `AgentPresenter`:

```python
# Em src/agent_tools/core/agent_presenter.py
self.optimization_config = load_optimization_config()
self.data_volume_manager = DataVolumeManager(self.optimization_config)
# DataVolumeManager usa CacheManager internamente
```

### 🛠️ **Integração com Ferramentas**

As ferramentas podem usar o cache diretamente:

```python
def my_tool_function(data):
    cache_key = generate_cache_key(data)
    
    # Verificar cache
    cached_result = cache_manager.get_cached_result(cache_key)
    if cached_result:
        return cached_result.processed_content
    
    # Processar se não estiver em cache
    result = process_data(data)
    
    # Armazenar resultado
    cache_manager.store_result(cache_key, result)
    return result.processed_content
```

---

**✅ Sistema de cache totalmente implementado e funcional!**

*Para mais informações, consulte o [Guia de Implementações](../developer_guide/IMPLEMENTATION_GUIDE.md).*
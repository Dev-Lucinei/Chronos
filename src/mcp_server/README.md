# Servidor MCP Dinâmico - Agent Tools

## Visão Geral

O **Servidor MCP Dinâmico** é um componente do Agent Tools Toolkit que expõe automaticamente todas as ferramentas do projeto via **Model Context Protocol (MCP)** para integração com o Gemini CLI e outras ferramentas compatíveis.

### 🎯 Características Principais

- **🔍 Descoberta Automática**: Escaneia e registra ferramentas automaticamente
- **⚡ Cache Inteligente**: Sistema de cache com TTL para performance otimizada  
- **📁 Monitoramento de Arquivos**: Detecta mudanças e atualiza automaticamente
- **🛡️ Robustez**: Fallbacks para cenários de erro e imports problemáticos
- **🔧 API Completa**: Endpoints MCP para listagem e execução de ferramentas

## Status Atual

### ✅ Implementado (v0.2.0)

- **Sistema de Descoberta Dinâmica**: 34 ferramentas descobertas automaticamente
- **ToolRegistry Dinâmico**: Cache inteligente com TTL de 5 minutos
- **Servidor FastAPI**: Endpoints MCP funcionais
- **Monitoramento de Arquivos**: Refresh automático via watchdog
- **Error Handling**: Placeholders para ferramentas com problemas de import

### 📊 Métricas Atuais

```
✅ Total de ferramentas: 35 (1 manual + 34 dinâmicas)
✅ Ferramentas funcionais: 10 (com execução completa)
✅ Ferramentas com metadados: 24 (placeholders para imports com erro)
✅ Tempo de descoberta: ~2-3 segundos
✅ Cache hit rate: >95%
```

## Instalação e Configuração

### Pré-requisitos

```bash
# Instalar dependências
pip install -r requirements.txt

# Dependências principais:
# - fastapi
# - uvicorn[standard] 
# - watchdog
# - pydantic
```

### Inicialização

```bash
# Método 1: Via uvicorn (recomendado)
uvicorn src.mcp_server.main:app --port 8000 --reload

# Método 2: Via Python
python -c "
import sys; sys.path.insert(0, 'src')
from mcp_server.main import app
import uvicorn
uvicorn.run(app, host='0.0.0.0', port=8000)
"
```

### Teste Rápido

```bash
# Testar descoberta de ferramentas
python -c "
import sys; sys.path.insert(0, 'src')
from mcp_server.tool_registry import tool_registry
print(f'Ferramentas descobertas: {len(tool_registry.get_all_definitions())}')
"

# Testar servidor (em outro terminal)
curl http://localhost:8000/
```

## Arquitetura

### Componentes Principais

```
src/mcp_server/
├── discovery.py          # Sistema de descoberta dinâmica
├── tool_registry.py      # Registry com cache inteligente  
├── main.py              # Servidor FastAPI
├── models.py            # Modelos Pydantic
└── tools/
    └── echo.py          # Ferramenta de teste
```

### Fluxo de Funcionamento

```mermaid
graph TD
    A[Inicialização] --> B[ToolDiscovery]
    B --> C[Escanear agent_tools/]
    C --> D[Extrair Metadados]
    D --> E[ToolRegistry]
    E --> F[Cache TTL]
    F --> G[Servidor MCP]
    G --> H[Endpoints API]
    
    I[File Watcher] --> J[Detectar Mudanças]
    J --> K[Refresh Automático]
    K --> E
```

## API Endpoints

### GET `/` - Listar Ferramentas

Retorna todas as ferramentas descobertas com seus metadados.

**Resposta:**
```json
[
  {
    "name": "create_action_plan",
    "description": "Gera plano de ação usando análise inteligente de contexto",
    "parameters": [
      {
        "name": "task_description",
        "type": "string", 
        "description": "Descrição da tarefa"
      }
    ]
  }
]
```

### POST `/tools/{tool_name}` - Executar Ferramenta

Executa uma ferramenta específica com os parâmetros fornecidos.

**Requisição:**
```json
{
  "args": {
    "task_description": "Criar plano para implementar autenticação",
    "project_path": "/path/to/project"
  }
}
```

**Resposta:**
```json
{
  "result": "# Plano de Ação\n\n## Objetivos\n..."
}
```

## Ferramentas Descobertas

### 🛠️ Ferramentas Funcionais (10)

Ferramentas com execução completa disponível:

- `echo_tool` - Ferramenta de teste
- `create_action_plan` - Geração de planos de ação
- `analyze_code_quality` - Análise de qualidade de código
- `generate_spec` - Geração de especificações
- `decompose_into_tasks` - Decomposição em tarefas
- `validate_implementation` - Validação de implementações
- `execute_safely` - Execução segura de código
- `ensure_dir_exists` - Utilitários de diretório
- `save_checkpoint` - Sistema de checkpoints
- E mais...

### 📋 Ferramentas com Metadados (24)

Ferramentas com metadados disponíveis mas execução limitada devido a imports:

- `propose_architecture` - Proposta de arquitetura
- `analyze_existing_architecture` - Análise de arquitetura
- `generate_project_documentation` - Documentação de projeto
- `create_requirements_spec` - Especificações de requisitos
- `scaffold_test_file` - Geração de testes
- E mais...

## Configuração Avançada

### ToolRegistry Personalizado

```python
from mcp_server.tool_registry import ToolRegistry

# Registry com configurações customizadas
registry = ToolRegistry(
    cache_ttl=600,        # Cache de 10 minutos
    auto_refresh=True     # Monitoramento automático
)

# Informações do cache
cache_info = registry.get_cache_info()
print(f"Cache válido: {cache_info['cache_valid']}")

# Refresh manual
count = registry.force_refresh()
print(f"Ferramentas atualizadas: {count}")
```

### Descoberta Personalizada

```python
from mcp_server.discovery import ToolDiscovery

# Descoberta com caminhos customizados
discovery = ToolDiscovery(scan_paths=[
    "src/agent_tools/tools",
    "src/agent_tools/methodology", 
    "custom/tools/path"
])

# Escanear manualmente
tools = discovery.scan_directories()
print(f"Descobertas: {len(tools)} ferramentas")
```

## Monitoramento e Debug

### Logs Estruturados

O sistema gera logs detalhados para monitoramento:

```
INFO - Descobertas 34 ferramentas
INFO - Refresh dinâmico concluído: 10 ferramentas funcionais, 34 total
INFO - Mudanças detectadas no sistema de arquivos, atualizando ferramentas...
ERROR - Erro ao carregar módulo: attempted relative import with no known parent package
```

### Informações de Cache

```python
# Obter informações detalhadas do cache
cache_info = tool_registry.get_cache_info()
print(f"""
Cache Status:
- Total de ferramentas: {cache_info['total_tools']}
- Cache válido: {cache_info['cache_valid']}
- Último refresh: {cache_info['last_refresh']}
- TTL: {cache_info['cache_ttl']}s
""")
```

### Health Check

```bash
# Verificar saúde do servidor
curl http://localhost:8000/

# Verificar ferramenta específica
curl -X POST http://localhost:8000/tools/echo_tool \
  -H "Content-Type: application/json" \
  -d '{"args": {"text": "Health check"}}'
```

## Troubleshooting

### Problemas Comuns

**1. Erro "No module named 'watchdog'"**
```bash
pip install watchdog
```

**2. Ferramentas não descobertas**
```python
# Verificar caminhos de escaneamento
from mcp_server.discovery import ToolDiscovery
discovery = ToolDiscovery()
print(f"Caminhos: {discovery.scan_paths}")

# Forçar refresh
from mcp_server.tool_registry import tool_registry
count = tool_registry.force_refresh()
print(f"Ferramentas atualizadas: {count}")
```

**3. Imports com erro**
- **Causa**: Agent_tools usa imports relativos complexos
- **Solução**: Sistema de fallback já implementado
- **Status**: Metadados disponíveis, execução pode ser limitada

**4. Cache não atualizando**
```python
# Verificar TTL e forçar refresh
cache_info = tool_registry.get_cache_info()
if not cache_info['cache_valid']:
    tool_registry.force_refresh()
```

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Logs detalhados de descoberta e cache
from mcp_server.tool_registry import tool_registry
tools = tool_registry.get_all_definitions()
```

## Roadmap

### 🔄 Próximas Versões

**v0.3.0 - Sistema de Validação**
- [ ] Validação de metadados de ferramentas
- [ ] Verificação de compatibilidade MCP
- [ ] Logs detalhados para ferramentas inválidas

**v0.4.0 - Executor Genérico**
- [ ] ToolExecutor com execução dinâmica
- [ ] Validação de parâmetros de entrada
- [ ] Sistema de timeout e controle de recursos

**v0.5.0 - Integração Gemini CLI**
- [ ] Configuração automática para Gemini CLI
- [ ] Scripts de inicialização
- [ ] Documentação de integração completa

## Contribuição

### Adicionando Novas Ferramentas

1. **Automático**: Adicione arquivos `.py` em `src/agent_tools/tools/` ou `src/agent_tools/methodology/`
2. **Manual**: Use `tool_registry.register_tool(definition, function)`

### Estrutura de Ferramenta

```python
def minha_ferramenta(param1: str, param2: int = 10) -> str:
    """
    Descrição da ferramenta que aparecerá nos metadados.
    
    Args:
        param1: Descrição do primeiro parâmetro
        param2: Descrição do segundo parâmetro
        
    Returns:
        Resultado da ferramenta
    """
    return f"Processado: {param1} com {param2}"
```

### Testes

```bash
# Testar descoberta
python -c "
import sys; sys.path.insert(0, 'src')
from mcp_server.discovery import ToolDiscovery
discovery = ToolDiscovery()
tools = discovery.scan_directories()
print(f'✅ {len(tools)} ferramentas descobertas')
"

# Testar registry
python -c "
import sys; sys.path.insert(0, 'src')  
from mcp_server.tool_registry import ToolRegistry
registry = ToolRegistry(auto_refresh=False)
print(f'✅ {len(registry.get_all_definitions())} ferramentas no registry')
"
```

## Licença

Este projeto faz parte do Agent Tools Toolkit. Consulte o arquivo LICENSE na raiz do projeto para detalhes.
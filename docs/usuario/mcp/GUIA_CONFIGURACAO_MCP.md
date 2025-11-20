# Guia de Configuração MCP - Agent Tools Toolkit

Este guia mostra como configurar as ferramentas do seu projeto para usar no MCP (Model Context Protocol).

## 1. Configuração Atual

Seu projeto já possui uma configuração MCP básica em `.kiro/settings/mcp.json`:

```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server_fixed_issues.py"],
      "env": {
        "GEMINI_API_KEY": "${GEMINI_API_KEY}",
        "FASTMCP_LOG_LEVEL": "INFO",
        "PYTHONPATH": "src;src/agent_tools;."
      },
      "disabled": false,
      "autoApprove": [
        "echo_tool",
        "list_discovered_tools",
        "diagnose_discovery_issues"
      ]
    }
  }
}
```

## 2. Correção da Configuração

O arquivo referenciado (`mcp_server_fixed_issues.py`) não existe. Vamos corrigir isso:

### Opção 1: Usar o servidor HTTP existente
```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["start_mcp_server.py"],
      "env": {
        "GEMINI_API_KEY": "${GEMINI_API_KEY}",
        "FASTMCP_LOG_LEVEL": "INFO",
        "PYTHONPATH": "src;src/agent_tools;."
      },
      "disabled": false,
      "autoApprove": [
        "echo_tool",
        "list_discovered_tools",
        "diagnose_discovery_issues"
      ]
    }
  }
}
```

### Opção 2: Usar o servidor MCP direto
```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server.py"],
      "env": {
        "GEMINI_API_KEY": "${GEMINI_API_KEY}",
        "FASTMCP_LOG_LEVEL": "INFO",
        "PYTHONPATH": "src;src/agent_tools;."
      },
      "disabled": false,
      "autoApprove": [
        "echo_tool",
        "list_discovered_tools",
        "diagnose_discovery_issues"
      ]
    }
  }
}
```

## 3. Configuração das Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# API Keys
GEMINI_API_KEY=sua_chave_api_aqui

# MCP Configuration
FASTMCP_LOG_LEVEL=INFO
PYTHONPATH=src;src/agent_tools;.

# Server Configuration
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000
```

## 4. Ferramentas Disponíveis

Seu projeto possui várias ferramentas organizadas em módulos:

### Ferramentas de Metodologia (`src/agent_tools/methodology/`)
- `design_tool.py` - Ferramenta de design
- `spec_tool.py` - Geração de especificações
- `task_decomposition_tool.py` - Decomposição de tarefas
- `validation_tool.py` - Validação de código
- `impact_analysis_tool.py` - Análise de impacto

### Ferramentas de Documentação (`src/agent_tools/documentation/`)
- `organizer.py` - Organizador de documentação
- `template_engine.py` - Motor de templates
- `consolidation_engine.py` - Consolidação de documentos
- `semantic_analyzer.py` - Análise semântica

### Ferramentas de Qualidade (`src/agent_tools/tools/`)
- `quality_tool.py` - Análise de qualidade
- `testing_tool.py` - Ferramentas de teste
- `planning_tool.py` - Planejamento de projetos

## 5. Configuração para Diferentes Clientes MCP

### Para Claude Desktop
Adicione ao arquivo de configuração do Claude (`~/.claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["c:\\Users\\lucin\\Downloads\\6. Scripts\\K@-75\\mcp_server.py"],
      "env": {
        "GEMINI_API_KEY": "sua_chave_api_aqui",
        "PYTHONPATH": "c:\\Users\\lucin\\Downloads\\6. Scripts\\K@-75\\src"
      }
    }
  }
}
```

### Para Cline (VS Code)
Adicione ao arquivo de configuração do Cline:

```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "c:\\Users\\lucin\\Downloads\\6. Scripts\\K@-75",
      "env": {
        "GEMINI_API_KEY": "${GEMINI_API_KEY}",
        "PYTHONPATH": "src"
      }
    }
  }
}
```

## 6. Testando a Configuração

### Teste 1: Verificar dependências
```bash
cd "c:\Users\lucin\Downloads\6. Scripts\K@-75"
pip install -r requirements.txt
```

### Teste 2: Executar servidor MCP
```bash
python mcp_server.py
```

### Teste 3: Testar conectividade
```bash
python start_mcp_server.py --test-only
```

### Teste 4: Iniciar servidor HTTP
```bash
python start_mcp_server.py --host localhost --port 8000
```

## 7. Descoberta Automática de Ferramentas

O sistema possui descoberta automática de ferramentas. Para adicionar novas ferramentas:

1. Crie um arquivo Python no diretório apropriado
2. Defina funções com docstrings descritivas
3. Use type hints para parâmetros
4. O sistema descobrirá automaticamente

Exemplo de ferramenta:

```python
def minha_ferramenta(texto: str, opcoes: dict = None) -> str:
    """
    Descrição da minha ferramenta.
    
    Args:
        texto: Texto de entrada
        opcoes: Opções adicionais (opcional)
    
    Returns:
        Resultado processado
    """
    # Implementação da ferramenta
    return f"Processado: {texto}"
```

## 8. Monitoramento e Logs

### Logs do servidor
Os logs são salvos em `servidor.log` e exibidos no console.

### Verificação de saúde
Acesse `http://localhost:8000/health` para verificar o status do servidor.

### Lista de ferramentas
Acesse `http://localhost:8000/` para ver todas as ferramentas disponíveis.

## 9. Solução de Problemas Comuns

### Erro: "Ferramenta não encontrada"
- Verifique se o arquivo da ferramenta existe
- Confirme que a função está definida corretamente
- Reinicie o servidor MCP

### Erro: "Módulo não encontrado"
- Verifique o PYTHONPATH
- Confirme que todas as dependências estão instaladas
- Verifique a estrutura de diretórios

### Erro: "Servidor não responde"
- Verifique se a porta está livre
- Confirme que não há firewall bloqueando
- Teste com `telnet localhost 8000`

## 10. Próximos Passos

1. **Corrigir configuração MCP**: Atualizar `.kiro/settings/mcp.json`
2. **Testar ferramentas**: Executar testes de cada ferramenta
3. **Documentar APIs**: Criar documentação das ferramentas
4. **Otimizar performance**: Implementar cache e otimizações
5. **Adicionar monitoramento**: Implementar métricas e alertas

## 11. Comandos Úteis

```bash
# Iniciar servidor MCP
python mcp_server.py

# Iniciar servidor HTTP com reload
python start_mcp_server.py --reload

# Testar configuração
python start_mcp_server.py --test-only

# Executar testes
python -m pytest tests/mcp_server/

# Verificar estrutura do projeto
python check_project.py
```

Este guia fornece uma base sólida para configurar e usar as ferramentas do seu projeto com MCP. Ajuste as configurações conforme necessário para seu ambiente específico.
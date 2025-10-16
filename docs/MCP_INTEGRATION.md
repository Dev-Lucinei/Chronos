# Integração MCP (Model Context Protocol) com Kiro IDE

## Visão Geral

Este documento descreve a implementação e configuração do servidor MCP que permite integrar as ferramentas do Agent Tools Toolkit com o Kiro IDE através do Model Context Protocol.

## Arquitetura

### Componentes Principais

1. **Servidor MCP Real** (`mcp_server_real.py`)
   - Implementa o protocolo MCP usando a biblioteca oficial `mcp`
   - Comunicação via stdio (entrada/saída padrão)
   - Suporte a 3 ferramentas principais

2. **Configuração Kiro IDE** (`.kiro/settings/mcp.json`)
   - Define o servidor MCP para o Kiro IDE
   - Configuração de auto-aprovação de ferramentas
   - Variáveis de ambiente necessárias

3. **Scripts de Inicialização**
   - `mcp_server_real.py` - Servidor MCP funcional
   - `start_mcp_minimal.py` - Servidor HTTP alternativo (porta 8001)
   - `test_mcp_server.py` - Script de testes

## Ferramentas Disponíveis

### 1. echo_tool
- **Descrição**: Ferramenta de teste que retorna o texto fornecido
- **Parâmetros**: `text` (string) - Texto a ser repetido
- **Uso**: Teste de conectividade e funcionamento básico

### 2. analyze_quality
- **Descrição**: Analisa a qualidade do código em um diretório
- **Parâmetros**: `path` (string) - Caminho do diretório para análise
- **Funcionalidades**:
  - Conta arquivos Python no diretório
  - Fornece recomendações de qualidade
  - Análise de estrutura do projeto

### 3. generate_documentation
- **Descrição**: Gera documentação para o projeto
- **Parâmetros**: `path` (string) - Caminho do projeto
- **Funcionalidades**:
  - Cria estrutura de documentação padrão
  - Seções: Visão Geral, Estrutura, Instalação, Uso, API, Contribuição

## Configuração

### Arquivo de Configuração MCP

```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server_real.py"],
      "env": {
        "GEMINI_API_KEY": "${GEMINI_API_KEY}",
        "FASTMCP_LOG_LEVEL": "INFO",
        "PYTHONPATH": "src;src/agent_tools;."
      },
      "disabled": false,
      "autoApprove": [
        "echo_tool",
        "analyze_quality",
        "generate_documentation"
      ]
    }
  }
}
```

### Variáveis de Ambiente

- `GEMINI_API_KEY`: Chave da API Google Gemini (configurada em `.env`)
- `FASTMCP_LOG_LEVEL`: Nível de log (INFO, DEBUG, ERROR)
- `PYTHONPATH`: Caminhos Python necessários para imports

## Instalação e Uso

### Pré-requisitos

```bash
# Instalar dependências MCP
pip install mcp

# Dependências já existentes no projeto
pip install -r requirements.txt
```

### Inicialização

```bash
# Método 1: Servidor MCP real (recomendado)
python mcp_server_real.py

# Método 2: Servidor HTTP alternativo
python start_mcp_minimal.py

# Teste de funcionamento
python test_mcp_server.py
```

### Uso no Kiro IDE

1. **Verificar Conexão**:
   - Command Palette → "MCP Server View"
   - Verificar se "agent-tools-toolkit" aparece como conectado

2. **Usar Ferramentas no Chat**:
   ```
   Gere documentação para meu projeto
   Analise a qualidade do código no diretório src
   Ecoe uma mensagem de teste
   ```

## Resolução de Problemas

### Problemas Comuns

1. **Imports Circulares**:
   - Solução: Servidor MCP real evita discovery automático
   - Ferramentas são registradas manualmente

2. **Timeout de Conexão**:
   - Verificar se o servidor está rodando
   - Confirmar configuração em `.kiro/settings/mcp.json`

3. **Erro de Encoding (Windows)**:
   - Evitar caracteres Unicode em prints
   - Usar encoding UTF-8 quando necessário

### Logs e Debugging

- Logs do servidor MCP aparecem no "MCP Logs" do Kiro IDE
- Usar `FASTMCP_LOG_LEVEL=DEBUG` para mais detalhes
- Testar ferramentas individualmente com `test_mcp_server.py`

## Arquivos Relacionados

### Principais
- `mcp_server_real.py` - Servidor MCP funcional
- `.kiro/settings/mcp.json` - Configuração Kiro IDE
- `GUIA_CONEXAO_MCP_KIRO.md` - Guia de configuração

### Alternativos/Testes
- `start_mcp_minimal.py` - Servidor HTTP (porta 8001)
- `start_mcp_simple.py` - Servidor com discovery automático
- `fix_imports_and_start.py` - Servidor com correção de imports
- `test_mcp_server.py` - Script de testes

### Configuração
- `src/mcp_server_minimal/` - Implementação HTTP alternativa
- `src/mcp_server/` - Sistema de discovery original (com problemas de imports)

## Status Atual

✅ **Funcionando**:
- Servidor MCP real com protocolo correto
- 3 ferramentas funcionais e testadas
- Integração completa com Kiro IDE
- Auto-aprovação configurada

⚠️ **Limitações**:
- Apenas 3 ferramentas (das 43 originais)
- Discovery automático desabilitado para evitar imports circulares
- Algumas ferramentas complexas não incluídas

## Próximos Passos

1. **Expansão Gradual**: Adicionar mais ferramentas uma por vez
2. **Resolução de Imports**: Corrigir imports circulares nas ferramentas originais
3. **Testes Automatizados**: Criar suite de testes para todas as ferramentas
4. **Documentação de Ferramentas**: Documentar cada ferramenta individualmente
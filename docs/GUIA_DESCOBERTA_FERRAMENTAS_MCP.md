# Guia: Como Descobrir Ferramentas MCP Disponíveis

## 📊 Status Atual (Testado)

### ✅ Configurações Funcionais
- **Kiro IDE**: 1 servidor, 6 ferramentas auto-aprovadas
- **VS Code**: 1 servidor configurado
- **Gemini CLI**: 1 servidor configurado
- **Servidor HTTP**: 42 ferramentas descobertas (porta 8000)

### 🎯 Ferramentas Principais Confirmadas
1. **echo_tool** - Teste de conectividade
2. **analyze_quality** - Análise de qualidade de código  
3. **generate_documentation** - Geração de documentação
4. **self_correction_tool** - Auto-correção de código
5. **create_action_plan** - Criação de planos de ação
6. **analyze_architecture** - Análise de arquitetura

## 🔍 Como Descobrir em Cada Ambiente

### 1. 🎨 Kiro IDE

#### Método A: MCP Server View
```
1. Ctrl+Shift+P → "MCP Server View"
2. Selecione "agent-tools-toolkit"
3. Visualize lista completa de ferramentas
```

#### Método B: Chat Direto
```
Liste todas as ferramentas MCP disponíveis
Quais ferramentas posso usar?
Mostre as capacidades do servidor MCP
```

#### Método C: Teste Direto
- Use qualquer ferramenta para confirmar funcionamento
- Exemplo: "Use echo_tool para testar conexão"

### 2. 💻 VS Code

#### Método A: Google Gemini Extension
```
1. Abra painel Google Gemini (Ctrl+Shift+P → "Google Gemini")
2. Procure seção "Tools" ou "MCP"
3. Visualize ferramentas conectadas
```

#### Método B: MCP Gallery
```
1. Ctrl+Shift+P → "MCP: Show Servers"
2. Selecione "agent-tools-toolkit"  
3. Visualize ferramentas disponíveis
```

#### Método C: Command Palette
```
1. Ctrl+Shift+P → "Chat: Open MCP"
2. Selecione servidor MCP
3. Liste ferramentas disponíveis
```

### 3. 🌟 Gemini CLI

#### Comandos Disponíveis
```bash
# Listar servidores MCP
gemini mcp list

# Listar ferramentas de um servidor específico
gemini mcp tools agent-tools-toolkit

# Testar conectividade com servidor
gemini mcp test agent-tools-toolkit

# Usar via chat
gemini chat "Liste as ferramentas MCP disponíveis"
```

### 4. 🌐 Servidor HTTP (Desenvolvimento)

#### Via Browser
```
http://127.0.0.1:8000/
```

#### Via cURL
```bash
curl http://127.0.0.1:8000/
```

#### Via Python
```python
import requests
response = requests.get("http://127.0.0.1:8000/")
tools = response.json()
print(f"Ferramentas disponíveis: {len(tools)}")
```

## 🧪 Script de Teste Automático

Execute o script de descoberta:
```bash
python test_mcp_tools_discovery.py
```

**Saída esperada:**
- ✅ Configurações de todos os IDEs
- ✅ Status dos servidores
- ✅ Lista de ferramentas disponíveis
- ✅ Instruções de uso para cada ambiente

## 📋 Ferramentas por Categoria

### 🔧 Desenvolvimento
- `echo_tool` - Teste de conectividade
- `self_correction_tool` - Auto-correção de código
- `analyze_quality` - Análise de qualidade

### 📐 Arquitetura
- `analyze_architecture` - Análise de arquitetura
- `create_action_plan` - Planejamento de projetos

### 📚 Documentação
- `generate_documentation` - Geração de documentação

### 🔍 Análise (Servidor HTTP)
- 42 ferramentas adicionais descobertas
- Inclui ferramentas de metodologia, otimização, etc.

## 💡 Dicas de Uso

### Para Kiro IDE
```
# Teste rápido
Use echo_tool para dizer "Kiro funcionando!"

# Análise de projeto
Analise a qualidade do código no diretório src

# Documentação
Gere documentação para este projeto
```

### Para VS Code
```
# Via Google Gemini Extension
"Use echo_tool to test VS Code MCP connection"
"Analyze code quality in src directory"
"Generate documentation for this project"
```

### Para Gemini CLI
```bash
# Teste direto
gemini chat "Use echo_tool para testar conexão"

# Análise
gemini chat "Analise a qualidade do código no diretório src"
```

## ⚠️ Troubleshooting

### Ferramentas não aparecem
1. Verifique se o servidor MCP está rodando
2. Confirme configurações em cada IDE
3. Reinicie o IDE após mudanças de configuração

### Erro de conexão
1. Verifique se `python mcp_server_real.py` está executando
2. Confirme caminhos nas configurações
3. Teste conectividade com script de descoberta

### Ferramentas não funcionam
1. Verifique API key do Gemini
2. Confirme variáveis de ambiente
3. Teste com `echo_tool` primeiro

## 🎯 Resumo Executivo

**Status**: ✅ **Totalmente Funcional**
- **3 IDEs configurados** (Kiro, VS Code, Gemini CLI)
- **6+ ferramentas principais** disponíveis
- **42 ferramentas** no servidor HTTP de desenvolvimento
- **Scripts de teste** para verificação automática

Todas as ferramentas estão disponíveis e funcionais nos três ambientes!
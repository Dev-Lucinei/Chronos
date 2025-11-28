# Configuração MCP no VS Code - Guia Personalizado

## 🎯 Configuração Atual Detectada

Baseado nas suas configurações do VS Code, você já tem:
- ✅ Extensão Google Gemini instalada
- ✅ MCP Gallery habilitado
- ✅ Configurações customizadas de ferramentas

## 🔧 Configuração Otimizada

### 1. Arquivos Criados/Atualizados

#### `.vscode/mcp.json` (Configuração MCP padrão)
```json
{
  "mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server_real.py"],
      "cwd": "${workspaceFolder}",
      "env": {
        "GEMINI_API_KEY": "AIzaSyAJEsfBU09xeSxPfJdsdOBKE63fIrx5Ktg",
        "FASTMCP_LOG_LEVEL": "INFO",
        "PYTHONPATH": "src;src/agent_tools;."
      }
    }
  }
}
```

#### `.vscode/settings.json` (Configuração específica do workspace)
- Configuração para Google Gemini Tools
- Configuração MCP integrada
- Suporte ao seu servidor personalizado

### 2. Configuração no seu settings.json global

Adicione estas linhas ao seu `settings.json` global do VS Code:

```json
{
  "chat.mcp.gallery.enabled": true,
  "google.gemini.tools.toolMode": "ENABLED",
  "google.gemini.tools.customToolSource": {
    "mcpServer": {
      "command": ["python", "mcp_server_real.py"],
      "cwd": "C:\\Users\\lucin\\Downloads\\6. Scripts\\K@-75",
      "env": {
        "GEMINI_API_KEY": "AIzaSyAJEsfBU09xeSxPfJdsdOBKE63fIrx5Ktg"
      }
    }
  }
}
```

## 📋 Passos para Ativar

### Passo 1: Reiniciar VS Code
```
1. Feche completamente o VS Code
2. Abra novamente no diretório do projeto
3. Aguarde as extensões carregarem
```

### Passo 2: Verificar Servidor MCP
```bash
# Certifique-se de que o servidor está rodando
python mcp_server_real.py
```

### Passo 3: Testar no VS Code

#### Opção A: Via Google Gemini Extension
1. Abra o painel do Google Gemini (Ctrl+Shift+P → "Google Gemini")
2. Verifique se as ferramentas MCP aparecem
3. Teste com: "Use echo_tool para testar conexão"

#### Opção B: Via Chat MCP
1. Abra Command Palette (Ctrl+Shift+P)
2. Digite "Chat: Open MCP"
3. Selecione "agent-tools-toolkit"
4. Teste as ferramentas

### Passo 4: Verificar Conexão
No painel de saída do VS Code:
1. Vá para "Output" (View → Output)
2. Selecione "MCP" ou "Google Gemini" no dropdown
3. Verifique se há mensagens de conexão bem-sucedida

## 🧪 Testes de Funcionamento

### Teste 1: Echo Tool
```
Prompt: "Use a ferramenta echo_tool para dizer 'VS Code MCP funcionando!'"
Resultado esperado: "Echo: VS Code MCP funcionando!"
```

### Teste 2: Análise de Qualidade
```
Prompt: "Analise a qualidade do código no diretório src"
Resultado esperado: Relatório com estatísticas dos arquivos Python
```

### Teste 3: Documentação
```
Prompt: "Gere documentação para este projeto"
Resultado esperado: Estrutura de documentação com seções organizadas
```

## ⚠️ Troubleshooting

### Problema: Servidor não conecta
**Solução**:
1. Verifique se `python mcp_server_real.py` está rodando
2. Confirme o caminho no `cwd` das configurações
3. Reinicie o VS Code

### Problema: Ferramentas não aparecem
**Solução**:
1. Verifique se a extensão Google Gemini está ativa
2. Confirme se `chat.mcp.gallery.enabled` está `true`
3. Recarregue a janela (Ctrl+Shift+P → "Developer: Reload Window")

### Problema: Erro de API Key
**Solução**:
1. Confirme se a GEMINI_API_KEY está correta
2. Verifique se não há caracteres extras na chave
3. Teste a chave diretamente no terminal

## 🎯 Configuração Específica para suas Extensões

Baseado nas suas configurações, você também tem:
- **Cline/Claude Dev**: Pode usar a mesma configuração MCP
- **Amazon Q**: Compatível com MCP
- **Continue**: Pode integrar com o servidor MCP

### Para Cline/Claude Dev:
Adicione ao settings.json:
```json
{
  "roo-cline.mcpServers": {
    "agent-tools-toolkit": {
      "command": "python",
      "args": ["mcp_server_real.py"]
    }
  }
}
```

## ✅ Status Final

Após seguir estes passos, você terá:
- ✅ Servidor MCP integrado ao VS Code
- ✅ 3 ferramentas disponíveis (echo, quality, documentation)
- ✅ Compatibilidade com Google Gemini Extension
- ✅ Configuração otimizada para seu ambiente Windows

O servidor MCP estará disponível em todas as extensões compatíveis do seu VS Code!

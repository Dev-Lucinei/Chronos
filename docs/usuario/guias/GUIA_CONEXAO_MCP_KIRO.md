# Guia: Conectando Servidor MCP no Kiro IDE

## Configuração Realizada

✅ **Arquivo de configuração MCP criado**: `.kiro/settings/mcp.json`
✅ **Servidor MCP funcionando**: `start_mcp_simple.py`
✅ **Variáveis de ambiente configuradas**: `.env` com GEMINI_API_KEY
✅ **43 ferramentas descobertas e funcionais**
✅ **Imports relativos corrigidos**

## Passos para Conectar

### 1. Iniciar o Servidor MCP

**Servidor MCP (único necessário):**
```bash
python mcp_server_real.py
```

**Teste de funcionamento:**
```bash
python test_mcp_server.py
```

O servidor será iniciado na porta 8000 e estará disponível em `http://127.0.0.1:8000`

### 2. Verificar Conexão no Kiro IDE

1. **Abra o Command Palette** no Kiro IDE (Ctrl+Shift+P)
2. **Procure por "MCP"** e selecione uma das opções:
   - "MCP Server View" - para ver servidores conectados
   - "Open Kiro Hook UI" - para configurar hooks
3. **Verifique se o servidor "agent-tools-toolkit" aparece** na lista de servidores MCP

### 3. Testar Ferramentas Disponíveis

As seguintes ferramentas estão configuradas para auto-aprovação:
- `echo_tool` - Ferramenta de teste
- `create_action_plan` - Planejamento de projetos
- `analyze_architecture` - Design de arquitetura
- `analyze_requirements` - Análise de requisitos
- `generate_spec` - Geração de especificações
- `analyze_impact` - Análise de impacto
- `decompose_task` - Decomposição de tarefas
- `analyze_quality` - Análise de qualidade
- `generate_documentation` - Geração de documentação

### 4. Usar no Chat do Kiro

Agora você pode usar as ferramentas diretamente no chat do Kiro IDE:

```
Analise a qualidade do código no diretório src/
```

```
Crie uma especificação para implementar autenticação de usuários
```

```
Decomponha a tarefa de criar um sistema de blog em subtarefas
```

## Solução de Problemas

### Servidor não conecta
- Verifique se o servidor está rodando na porta 8000
- Confirme se não há firewall bloqueando a conexão local

### Ferramentas não aparecem
- Reinicie o Kiro IDE após configurar o MCP
- Verifique os logs do servidor MCP para erros

### Erro de API Key
- Confirme se a GEMINI_API_KEY está configurada no arquivo .env
- Teste a API key executando uma ferramenta diretamente

## Comandos Úteis

```bash
# Testar se o servidor está funcionando
curl http://127.0.0.1:8000/

# Ver documentação da API
# Abra no navegador: http://127.0.0.1:8000/docs

# Testar uma ferramenta específica
curl -X POST http://127.0.0.1:8000/tools/create_action_plan \
  -H "Content-Type: application/json" \
  -d '{"task_description": "Sistema de blog simples", "project_path": "."}'

# Testar ferramenta de echo
curl -X POST http://127.0.0.1:8000/tools/echo_tool \
  -H "Content-Type: application/json" \
  -d '{"text": "Teste de conexão MCP"}'
```

## Próximos Passos

1. **Teste as ferramentas** no chat do Kiro IDE
2. **Configure hooks personalizados** para automatizar fluxos de trabalho
3. **Explore a documentação** em `docs/` para funcionalidades avançadas

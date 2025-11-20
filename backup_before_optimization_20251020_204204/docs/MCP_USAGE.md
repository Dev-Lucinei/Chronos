# 🚀 Guia de Uso do Servidor MCP

## 📋 Scripts Principais (Use Apenas Estes)

### 1. 🎯 **Servidor MCP Principal**
```bash
python mcp_server.py
```
- **Arquivo:** `mcp_server.py`
- **Uso:** Servidor MCP com todas as correções e 41 ferramentas
- **Quando usar:** Para integração com Kiro IDE, Gemini CLI, VS Code

### 2. 🧪 **Teste Rápido do Servidor**
```bash
python test_fixed_server.py
```
- **Arquivo:** `test_fixed_server.py`
- **Uso:** Teste básico do servidor MCP
- **Quando usar:** Para verificar se o servidor está funcionando

### 3. 📋 **Testes Completos**
```bash
python -m pytest tests/mcp_server/test_integration_end_to_end.py -v
```
- **Arquivo:** `tests/mcp_server/test_integration_end_to_end.py`
- **Uso:** Testes de integração com ferramentas reais (11 testes, 100% sucesso)
- **Quando usar:** Para validação completa do sistema

### 4. 🔧 **Script de Inicialização**
```bash
python start_mcp_server.py
```
- **Arquivo:** `start_mcp_server.py`
- **Uso:** Script alternativo de inicialização
- **Quando usar:** Se precisar de configurações específicas

## ❌ Arquivos Removidos (Eram Redundantes)
- `mcp_server_real.py`
- `mcp_server_expanded.py`
- `mcp_server_dynamic.py`
- `mcp_server_simple_working.py`
- `mcp_server_dynamic_fixed.py`
- `test_mcp_server.py`
- `tests/test_mcp_server.py`
- `temp_*.py` (arquivos temporários)
- `test_mcp_connectivity.py`
- `test_mcp_tools_discovery.py`
- `test_tool_discovery.py`

## 🎯 Qual Script Usar?

| Situação | Script Recomendado |
|----------|-------------------|
| **Usar com Kiro IDE** | `python mcp_server.py` |
| **Usar com Gemini CLI** | `python mcp_server.py` |
| **Testar se funciona** | `python test_fixed_server.py` |
| **Validar sistema completo** | `pytest tests/mcp_server/test_integration_end_to_end.py` |
| **Desenvolvimento** | `python mcp_server.py` |

## ✅ Resumo Final
- **1 servidor principal:** `mcp_server.py`
- **1 teste rápido:** `test_fixed_server.py`  
- **1 suite de testes:** `tests/mcp_server/test_integration_end_to_end.py`
- **Todos os redundantes foram removidos**
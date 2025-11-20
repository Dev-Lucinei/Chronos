# 🚀 Guia de Início Rápido - Agent Tools IDE

## Instalação em 3 Passos

### 1️⃣ Instalar Dependências

```bash
# Backend
pip install -r requirements.txt

# Frontend
cd src/agent_tools/gui/frontend
npm install
cd ../../..
```

### 2️⃣ Iniciar a IDE

```bash
# Terminal 1: Backend
uvicorn src.backend.main:app --reload --port 8000

# Terminal 2: Frontend (desenvolvimento)
cd src/agent_tools/gui/frontend
npm run dev
```

### 3️⃣ Acessar

Abra: **http://localhost:8000**

---

## 📖 Primeiros Passos

### Navegação Básica

1. **Abrir arquivo**: Clique no File Explorer (📁) → Clique no arquivo
2. **Buscar arquivo**: `Ctrl+P` → Digite o nome
3. **Abrir terminal**: Clique no ícone de terminal ou `Ctrl+J`
4. **Trocar tema**: Clique no ícone ☀️/🌙

### Atalhos Essenciais

| Atalho | Ação |
|--------|------|
| `Ctrl+P` | Buscar arquivo |
| `Ctrl+S` | Salvar |
| `Ctrl+F` | Buscar no arquivo |
| `Ctrl+J` | Toggle terminal |
| `Ctrl+B` | Toggle sidebar |

---

## ✨ Funcionalidades Principais

### ✅ Implementadas (Fases 1 e 2)

- ✅ **File Explorer**: Navegação completa de arquivos
- ✅ **Monaco Editor**: Editor profissional com syntax highlighting
- ✅ **Terminal Integrado**: Terminal completo via WebSocket
- ✅ **Sistema de Abas**: Múltiplos arquivos abertos
- ✅ **Busca Global**: `Ctrl+P` ou `Ctrl+Shift+F`
- ✅ **Temas**: Dark/Light com persistência
- ✅ **Auto-save**: Configurações salvas automaticamente

### 🚧 Em Desenvolvimento (Fase 3)

- 🚧 **Chat IA**: Interface de chat contextual
- 🚧 **Smart Actions**: Menu de contexto com IA
- 🚧 **Refatoração**: Ferramentas de análise de código

### 🔮 Planejadas (Fase 4)

- 🔮 **Git Integration**: Controle de versão visual
- 🔮 **Debugger**: Debug visual para Python
- 🔮 **Extensions**: Sistema de plugins

---

## 🔧 Solução Rápida de Problemas

### IDE não carrega?
```bash
# Verificar backend
curl http://localhost:8000/health

# Reiniciar
uvicorn src.backend.main:app --reload --port 8000
```

### Terminal não funciona?
- Verifique WebSocket no DevTools (F12)
- Reinicie o backend

### Arquivos não aparecem?
- Recarregue a página (F5)
- Verifique permissões do diretório

---

## 📚 Documentação Completa

Para mais detalhes, consulte:
- [Guia Completo do Usuário](GUIA_USUARIO_IDE.md)
- [Documentação Técnica](../tecnica/)
- [README Principal](../../README.md)

---

**Versão**: 1.0 | **Status**: Fases 1-2 Completas

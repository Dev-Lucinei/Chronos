# 📘 Guia do Usuário - Agent Tools IDE

**Versão**: 1.0  
**Última Atualização**: 19 de Novembro de 2025

## 🎯 Bem-vindo à Agent Tools IDE

A Agent Tools IDE é uma IDE (Integrated Development Environment) moderna e profissional, construída especificamente para desenvolvimento assistido por IA. Esta IDE combina as melhores práticas de editores modernos com ferramentas poderosas de inteligência artificial.

## 📑 Índice

1. [Início Rápido](#início-rápido)
2. [Interface Principal](#interface-principal)
3. [Funcionalidades](#funcionalidades)
4. [Atalhos de Teclado](#atalhos-de-teclado)
5. [Temas e Personalização](#temas-e-personalização)
6. [Solução de Problemas](#solução-de-problemas)

---

## 🚀 Início Rápido

### Instalação

1. **Pré-requisitos**:
   - Python 3.8 ou superior
   - Node.js 16 ou superior
   - Navegador moderno (Chrome, Firefox, Edge)

2. **Instalação de Dependências**:

```bash
# Backend (Python)
pip install -r requirements.txt

# Frontend (React)
cd src/agent_tools/gui/frontend
npm install
```

3. **Iniciar a IDE**:

```bash
# Terminal 1: Backend
uvicorn src.backend.main:app --reload --port 8000

# Terminal 2: Frontend (opcional, para desenvolvimento)
cd src/agent_tools/gui/frontend
npm run dev
```

4. **Acessar**:
   - Abra seu navegador em: `http://localhost:8000`

### Primeiro Uso

1. **Abrir um Projeto**:
   - A IDE carrega automaticamente o diretório do projeto
   - Use o **File Explorer** à esquerda para navegar

2. **Criar/Editar Arquivo**:
   - Clique em um arquivo no explorer
   - O arquivo abre em uma nova aba no editor

3. **Usar o Terminal**:
   - Clique no ícone de terminal na barra lateral
   - Execute comandos diretamente na IDE

---

## 🖥️ Interface Principal

### Layout Geral

```
┌─────────────────────────────────────────────────────────────┐
│  [≡] Agent Tools IDE                    [🔍] [⚙️] [👤]      │
├──────┬──────────────────────────────────────────────────────┤
│      │  ┌─────┐ ┌─────┐ ┌─────┐                             │
│  📁  │  │ Tab │ │ Tab │ │ Tab │                             │
│  🔍  │  └─────┴─┴─────┴─┴─────┘                             │
│  🔧  │  ┌─────────────────────────────────────────────┐     │
│  ⚙️  │  │                                             │     │
│  📊  │  │         MONACO EDITOR                       │     │
│      │  │         (Código aqui)                       │     │
│      │  │                                             │     │
│      │  └─────────────────────────────────────────────┘     │
├──────┴──────────────────────────────────────────────────────┤
│  > Terminal                                                 │
│  $ npm run dev                                              │
└─────────────────────────────────────────────────────────────┘
```

### Componentes Principais

#### 1. **Activity Bar** (Barra Lateral Esquerda)
- 📁 **Explorer**: Navegação de arquivos
- 🔍 **Search**: Busca global no projeto
- 🔧 **Git**: Controle de versão (Fase 4)
- ⚙️ **Settings**: Configurações
- 📊 **Extensions**: Extensões (futuro)

#### 2. **Side Panel** (Painel Lateral)
- **File Explorer**: Árvore de diretórios
- **Search Panel**: Resultados de busca
- **Git Panel**: Status e operações Git

#### 3. **Editor Area** (Área Central)
- **Tabs**: Múltiplos arquivos abertos
- **Monaco Editor**: Editor de código principal
- **Split View**: Divisão de tela (futuro)

#### 4. **Terminal Panel** (Painel Inferior)
- Terminal integrado com xterm.js
- Múltiplas sessões de terminal
- Histórico de comandos

---

## ⚡ Funcionalidades

### ✅ Fase 1: Fundação (Implementada)

#### 📁 File Explorer
- **Navegação**: Clique para expandir/recolher pastas
- **Abrir Arquivo**: Clique duplo para abrir
- **Criar Arquivo**: Botão "+" no explorer
- **Deletar**: Clique direito → Delete

#### 📝 Editor de Código
- **Syntax Highlighting**: Suporte para 50+ linguagens
- **Auto-completar**: IntelliSense integrado
- **Line Numbers**: Numeração de linhas
- **Minimap**: Visão geral do código à direita
- **Bracket Matching**: Destaque de parênteses correspondentes

#### 💻 Terminal Integrado
- **Múltiplas Sessões**: Abra vários terminais
- **Comandos**: Execute qualquer comando do sistema
- **Histórico**: Navegue com ↑/↓
- **Copy/Paste**: Ctrl+C / Ctrl+V

### ✅ Fase 2: Ferramentas Essenciais (Implementada)

#### 🔍 Busca Global
- **Atalho**: `Ctrl+P` (Quick Open) ou `Ctrl+Shift+F` (Search)
- **Busca por Nome**: Digite o nome do arquivo
- **Busca por Conteúdo**: Digite texto para buscar
- **Filtros**: Use extensões (*.js, *.py)

**Exemplo**:
```
Ctrl+P → "app.py" → Enter
Ctrl+Shift+F → "function" → Ver resultados
```

#### 🎨 Sistema de Temas
- **Tema Escuro** (padrão): Melhor para longas sessões
- **Tema Claro**: Melhor para ambientes iluminados
- **Alternância**: Botão no canto superior direito

**Persistência**: Suas preferências são salvas automaticamente

#### 📑 Sistema de Abas
- **Abrir**: Clique em arquivo no explorer
- **Fechar**: Clique no "×" na aba
- **Navegar**: Clique nas abas ou use `Ctrl+Tab`
- **Reordenar**: Arraste e solte abas

### 🚧 Fase 3: IA e Ferramentas (Em Desenvolvimento)

#### 💬 Chat Contextual
- Interface de chat lateral
- Acesso ao contexto do código aberto
- Comandos de IA integrados

#### ⚡ Smart Actions
- Menu de contexto no editor
- "Explicar Código"
- "Gerar Testes"
- "Refatorar"
- "Encontrar Bugs"

### 🔮 Fase 4: Polimento (Planejada)

#### 🔧 Integração Git
- Visualização de mudanças
- Commit, push, pull
- Histórico de branches

#### ⚡ Otimizações
- Lazy loading de arquivos
- Web Workers para operações pesadas
- Cache inteligente

---

## ⌨️ Atalhos de Teclado

### Navegação

| Atalho | Ação |
|--------|------|
| `Ctrl+P` | Quick Open (buscar arquivo) |
| `Ctrl+Shift+F` | Busca global |
| `Ctrl+B` | Toggle sidebar |
| `Ctrl+J` | Toggle terminal |
| `Ctrl+Tab` | Próxima aba |
| `Ctrl+Shift+Tab` | Aba anterior |

### Editor

| Atalho | Ação |
|--------|------|
| `Ctrl+S` | Salvar arquivo |
| `Ctrl+F` | Buscar no arquivo |
| `Ctrl+H` | Substituir |
| `Ctrl+/` | Comentar linha |
| `Ctrl+D` | Selecionar próxima ocorrência |
| `Alt+↑/↓` | Mover linha |
| `Ctrl+Shift+K` | Deletar linha |
| `Ctrl+Enter` | Inserir linha abaixo |

### Terminal

| Atalho | Ação |
|--------|------|
| `Ctrl+`` | Toggle terminal |
| `Ctrl+Shift+`` | Novo terminal |
| `Ctrl+C` | Copiar (ou interromper comando) |
| `Ctrl+V` | Colar |

### Geral

| Atalho | Ação |
|--------|------|
| `F1` | Command Palette (futuro) |
| `Ctrl+,` | Configurações |
| `Ctrl+K Ctrl+T` | Trocar tema |

---

## 🎨 Temas e Personalização

### Trocar Tema

1. **Via Interface**:
   - Clique no ícone de tema (☀️/🌙) no canto superior direito
   - Ou use `Ctrl+K Ctrl+T`

2. **Temas Disponíveis**:
   - **Dark Theme** (padrão): Fundo escuro, ideal para reduzir fadiga visual
   - **Light Theme**: Fundo claro, ideal para ambientes bem iluminados

### Configurações Persistentes

A IDE salva automaticamente:
- ✅ Tema selecionado
- ✅ Arquivos abertos
- ✅ Posição do cursor
- ✅ Estado do terminal
- ✅ Tamanho dos painéis

**Localização**: `localStorage` do navegador

### Personalização Futura

Em desenvolvimento:
- [ ] Temas customizados
- [ ] Atalhos personalizáveis
- [ ] Layouts salvos
- [ ] Snippets de código

---

## 🔧 Solução de Problemas

### Problemas Comuns

#### 1. **IDE não carrega**

**Sintomas**: Página em branco ou erro 404

**Soluções**:
```bash
# Verificar se backend está rodando
curl http://localhost:8000/health

# Reiniciar backend
uvicorn src.backend.main:app --reload --port 8000

# Verificar logs
# Procure por erros no terminal onde o backend está rodando
```

#### 2. **Arquivos não aparecem no Explorer**

**Sintomas**: Explorer vazio ou incompleto

**Soluções**:
- Verifique permissões do diretório
- Recarregue a página (F5)
- Verifique se o caminho do projeto está correto

#### 3. **Terminal não funciona**

**Sintomas**: Terminal não abre ou não executa comandos

**Soluções**:
```bash
# Verificar WebSocket
# Abra DevTools (F12) → Console
# Procure por erros de WebSocket

# Reiniciar backend
# O WebSocket é gerenciado pelo backend
```

#### 4. **Editor lento com arquivos grandes**

**Sintomas**: Lag ao editar arquivos > 1MB

**Soluções**:
- Use editor externo para arquivos muito grandes
- Aguarde implementação de Web Workers (Fase 4)
- Divida arquivos grandes em módulos menores

#### 5. **Tema não persiste**

**Sintomas**: Tema volta ao padrão após recarregar

**Soluções**:
```javascript
// Verificar localStorage
// DevTools (F12) → Application → Local Storage
// Deve ter chave 'theme' com valor 'dark' ou 'light'

// Limpar e reconfigurar
localStorage.clear();
// Recarregue e selecione tema novamente
```

### Logs e Debugging

#### Backend Logs
```bash
# Logs aparecem no terminal onde o backend foi iniciado
# Nível de log: INFO, WARNING, ERROR

# Aumentar verbosidade (se necessário)
uvicorn src.backend.main:app --reload --port 8000 --log-level debug
```

#### Frontend Logs
```javascript
// Abra DevTools (F12) → Console
// Procure por:
// - Erros em vermelho
// - Avisos em amarelo
// - Logs de rede (Network tab)
```

### Reportar Bugs

Se encontrar um problema:

1. **Coletar Informações**:
   - Versão da IDE
   - Sistema operacional
   - Navegador e versão
   - Passos para reproduzir
   - Logs relevantes

2. **Verificar Problemas Conhecidos**:
   - Consulte documentação
   - Verifique issues no repositório

3. **Criar Issue**:
   - Descreva o problema claramente
   - Inclua screenshots se relevante
   - Anexe logs

---

## 📚 Recursos Adicionais

### Documentação Técnica
- [README Principal](../../README.md)
- [Guia de Configuração MCP](../../GUIA_CONFIGURACAO_MCP.md)
- [Documentação da API](../tecnica/API.md)

### Tutoriais
- [Primeiro Projeto](tutoriais/primeiro_projeto.md)
- [Trabalhando com Git](tutoriais/git_workflow.md)
- [Usando Ferramentas de IA](tutoriais/ai_tools.md)

### Guias Específicos
- [Configuração VSCode MCP](guias/CONFIGURACAO_VSCODE_MCP.md)
- [Interface Gráfica](guias/GUIA_INTERFACE_GRAFICA.md)
- [Descoberta de Ferramentas MCP](guias/GUIA_DESCOBERTA_FERRAMENTAS_MCP.md)

---

## 🎓 Dicas e Melhores Práticas

### Produtividade

1. **Use Atalhos**: Memorize os atalhos mais comuns
2. **Organize Abas**: Feche abas não utilizadas
3. **Busca Rápida**: `Ctrl+P` é seu melhor amigo
4. **Terminal Integrado**: Evite alternar entre janelas

### Performance

1. **Feche Arquivos Grandes**: Quando não estiver usando
2. **Limite Abas Abertas**: Máximo 10-15 abas
3. **Use Busca Inteligente**: Filtre por extensão
4. **Recarregue Periodicamente**: Se notar lentidão

### Organização

1. **Estrutura de Pastas**: Mantenha projeto organizado
2. **Nomes Descritivos**: Use nomes claros para arquivos
3. **Commits Frequentes**: Use Git regularmente
4. **Documentação**: Comente código complexo

---

## 🆘 Suporte

### Canais de Suporte

- **Documentação**: Consulte esta documentação primeiro
- **Issues**: Reporte bugs no repositório
- **Comunidade**: Participe de discussões

### FAQ

**P: A IDE funciona offline?**  
R: Sim, mas funcionalidades de IA requerem internet.

**P: Posso usar em produção?**  
R: Atualmente recomendado para desenvolvimento local.

**P: Suporta extensões?**  
R: Sistema de extensões planejado para Fase 4.

**P: Como contribuir?**  
R: Consulte [CONTRIBUTING.md](../../CONTRIBUTING.md)

---

## 📝 Changelog

### v1.0.0 (19/11/2025)
- ✅ Fase 1 completa: Fundação e estrutura
- ✅ Fase 2 completa: Ferramentas essenciais
- ✅ File Explorer funcional
- ✅ Monaco Editor integrado
- ✅ Terminal com WebSocket
- ✅ Sistema de abas
- ✅ Busca global
- ✅ Temas (Dark/Light)
- ✅ Persistência de configurações

---

**Última Atualização**: 19 de Novembro de 2025  
**Versão da IDE**: 1.0.0  
**Status**: Fases 1 e 2 completas | Fase 3 em desenvolvimento

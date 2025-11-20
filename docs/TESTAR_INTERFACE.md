# 🧪 Como Testar a Interface Gráfica

## ✅ Pré-requisitos

```bash
# 1. Verificar Python
python --version  # Deve ser 3.8+

# 2. Instalar dependências
python -m pip install flask flask-cors

# 3. Verificar instalação
python -c "import flask; print('✅ Flask instalado')"
```

## 🚀 Teste Rápido (5 minutos)

### Passo 1: Iniciar Servidor

```bash
python start_gui.py
```

**Resultado Esperado:**
```
================================================================================
🚀 AGENT TOOLS TOOLKIT - INTERFACE GRÁFICA
================================================================================

📋 Inicializando servidor web...

✅ Servidor iniciado com sucesso!

🌐 Acesse a interface em: http://localhost:5000

📊 Estatísticas:
   • 14 ferramentas disponíveis
   • 6 ferramentas básicas
   • 8 ferramentas metodológicas

💡 Dica: Pressione Ctrl+C para encerrar o servidor
================================================================================
```

### Passo 2: Verificar Navegador

O navegador deve abrir automaticamente em `http://localhost:5000`

**Se não abrir:**
```bash
# Abrir manualmente
# Windows: start http://localhost:5000
# Mac: open http://localhost:5000
# Linux: xdg-open http://localhost:5000
```

### Passo 3: Testar Interface

#### Teste 1: Visualizar Dashboard
- ✅ Ver header "Agent Tools Toolkit"
- ✅ Ver estatísticas (14 ferramentas, 0 execuções)
- ✅ Ver 2 categorias de ferramentas
- ✅ Ver 14 cards coloridos

#### Teste 2: Abrir Modal
- ✅ Clicar em qualquer ferramenta
- ✅ Modal abre com formulário
- ✅ Ver campos de entrada
- ✅ Ver botão "Executar"

#### Teste 3: Executar Ferramenta Simples

**Requirements Tool (mais rápido):**
1. Clicar em "📝 Requirements Tool"
2. Digitar: "Criar sistema de login"
3. Clicar em "Executar"
4. Aguardar resultado (5-10s)
5. ✅ Ver especificação YAML gerada

#### Teste 4: Verificar Histórico
- ✅ Scroll até o final da página
- ✅ Ver "Histórico de Execuções"
- ✅ Ver 1 execução registrada
- ✅ Ver timestamp e nome da ferramenta

## 🧪 Testes Detalhados

### Teste A: Todas as Ferramentas Básicas

#### A1: Quality Tool
```
Ferramenta: 🔍 Quality Tool
Parâmetro: src/agent_tools/core/view.py
Tempo: ~10s
Resultado: Relatório de qualidade
```

#### A2: Planning Tool
```
Ferramenta: 📋 Planning Tool
Parâmetro: "Criar API REST com autenticação"
Tempo: ~15s
Resultado: Plano YAML com fases e tarefas
```

#### A3: Docs Tool
```
Ferramenta: 📚 Docs Tool
Parâmetro: src/agent_tools/core
Tempo: ~20s
Resultado: Documentação README gerada
```

#### A4: Requirements Tool
```
Ferramenta: 📝 Requirements Tool
Parâmetro: "Sistema de gerenciamento de tarefas"
Tempo: ~10s
Resultado: Especificação YAML
```

#### A5: Testing Tool
```
Ferramenta: 🧪 Testing Tool
Parâmetro: src/agent_tools/core/view.py
Tempo: ~10s
Resultado: Esqueleto de testes pytest
```

#### A6: Architecture Tool
```
Ferramenta: 🏗️ Architecture Tool
Parâmetro: "Sistema de e-commerce com carrinho"
Tempo: ~15s
Resultado: Proposta de arquitetura
```

### Teste B: Ferramentas Metodológicas

#### B1: Spec Tool
```
Ferramenta: 📋 Spec Tool
Parâmetro: "Sistema de notificações por email"
Tempo: ~15s
Resultado: Especificação estruturada completa
```

#### B2: Impact Analysis
```
Ferramenta: 🔍 Impact Analysis
Parâmetros:
  - Requisitos: "Adicionar autenticação OAuth"
  - Contexto: "Sistema web com login básico"
Tempo: ~15s
Resultado: Análise de impacto com arquivos afetados
```

#### B3: Design Tool
```
Ferramenta: 🎨 Design Tool
Parâmetros:
  - Requisitos: "Sistema de chat em tempo real"
  - Análise: "Impacto médio"
Tempo: ~15s
Resultado: Documento de design técnico
```

#### B4: Task Decomposition
```
Ferramenta: 📝 Task Decomposition
Parâmetro: "# Design\nCriar API REST com 3 endpoints"
Tempo: ~15s
Resultado: Plano de implementação detalhado
```

#### B5: Sandbox Executor
```
Ferramenta: 🔒 Sandbox Executor
Parâmetro: print('Hello from sandbox')
Tempo: ~5s
Resultado: Output da execução
```

#### B6: Validation Tool
```
Ferramenta: ✅ Validation Tool
Parâmetros:
  - Descrição: "Implementar função de soma"
  - Código: def soma(a, b): return a + b
Tempo: ~10s
Resultado: Relatório de validação
```

#### B7: Self Correction
```
Ferramenta: 🔧 Self Correction
Parâmetros:
  - Erro: "NameError: name 'x' is not defined"
  - Código: print(x)
Tempo: ~10s
Resultado: Plano de correção
```

#### B8: Methodology Conductor
```
Ferramenta: 🔄 Methodology Conductor
Parâmetro: "Criar calculadora simples"
Tempo: ~30s
Resultado: Ciclo completo de desenvolvimento
```

## 📊 Checklist de Testes

### Interface
- [ ] Dashboard carrega corretamente
- [ ] Estatísticas exibidas
- [ ] 14 ferramentas visíveis
- [ ] Cards com hover effect
- [ ] Cores e gradientes corretos

### Funcionalidade
- [ ] Modal abre ao clicar
- [ ] Formulários dinâmicos
- [ ] Validação de campos obrigatórios
- [ ] Botão executar funciona
- [ ] Loading spinner aparece
- [ ] Resultados exibidos
- [ ] Histórico atualiza

### Responsividade
- [ ] Desktop (1920x1080)
- [ ] Laptop (1366x768)
- [ ] Tablet (768x1024)
- [ ] Mobile (375x667)

### Performance
- [ ] Carregamento < 2s
- [ ] Execução sem travamentos
- [ ] Scroll suave
- [ ] Animações fluidas

## 🐛 Problemas Comuns

### Problema 1: Servidor não inicia
```bash
# Erro: Address already in use
# Solução:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Problema 2: Ferramenta não executa
```bash
# Verificar API Key
echo $GEMINI_API_KEY

# Verificar logs no console do servidor
# Erros aparecem em vermelho
```

### Problema 3: Interface não carrega
```bash
# Verificar Flask
python -c "import flask; print('OK')"

# Reinstalar se necessário
python -m pip install --force-reinstall flask flask-cors
```

### Problema 4: Resultado não aparece
```bash
# Verificar console do navegador (F12)
# Verificar console do servidor
# Verificar se ferramenta retorna string
```

## ✅ Critérios de Sucesso

### Mínimo (Teste Básico)
- ✅ Servidor inicia
- ✅ Interface carrega
- ✅ 1 ferramenta executa
- ✅ Resultado exibido

### Completo (Teste Detalhado)
- ✅ Todas as 14 ferramentas executam
- ✅ Histórico funciona
- ✅ Sem erros no console
- ✅ Performance adequada

### Excelente (Teste Avançado)
- ✅ Todas as ferramentas testadas
- ✅ Responsividade verificada
- ✅ Performance otimizada
- ✅ Documentação completa

## 📝 Relatório de Teste

### Template

```markdown
# Relatório de Teste - Interface Gráfica

**Data**: [data]
**Testador**: [nome]
**Versão**: 1.0.0

## Ambiente
- OS: [Windows/Mac/Linux]
- Python: [versão]
- Navegador: [Chrome/Firefox/Safari]

## Testes Executados
- [ ] Teste Rápido (5 min)
- [ ] Ferramentas Básicas (6)
- [ ] Ferramentas Metodológicas (8)
- [ ] Responsividade
- [ ] Performance

## Resultados
- Ferramentas testadas: X/14
- Sucessos: X
- Falhas: X
- Tempo total: X minutos

## Problemas Encontrados
1. [Descrição do problema]
2. [Descrição do problema]

## Conclusão
[Resumo geral dos testes]

## Recomendações
[Sugestões de melhorias]
```

## 🎉 Conclusão

Após completar os testes:

1. **Teste Rápido**: Interface funciona ✅
2. **Teste Completo**: Todas as ferramentas funcionam ✅
3. **Teste Avançado**: Performance e responsividade OK ✅

**Status**: ✅ Interface pronta para uso!

---

**Tempo estimado de teste:**
- Rápido: 5 minutos
- Completo: 30 minutos
- Avançado: 1 hora

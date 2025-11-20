# 🎨 Guia Rápido - Interface Gráfica

## 🚀 Início Rápido

### 1. Iniciar a Interface

```bash
python start_gui.py
```

A interface abrirá automaticamente no navegador em: **http://localhost:5000**

### 2. Primeira Execução

1. **Selecione uma ferramenta** clicando em um dos cards coloridos
2. **Preencha os parâmetros** no formulário que aparece
3. **Clique em "Executar"** e aguarde o resultado
4. **Visualize o resultado** na mesma tela

## 📸 Screenshots

### Tela Principal
```
┌─────────────────────────────────────────────────────────────┐
│  🔧 Agent Tools Toolkit                                     │
│  Interface Gráfica para Gerenciamento e Execução            │
│                                                              │
│  [14 Ferramentas]  [0 Execuções]                           │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  🔧 Ferramentas Básicas                        [6 ferramentas]│
│                                                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                 │
│  │ 🔍       │  │ 📋       │  │ 📚       │                 │
│  │ Quality  │  │ Planning │  │ Docs     │                 │
│  │ Tool     │  │ Tool     │  │ Tool     │                 │
│  └──────────┘  └──────────┘  └──────────┘                 │
└─────────────────────────────────────────────────────────────┘
```

### Modal de Execução
```
┌─────────────────────────────────────────────────────────────┐
│  🔍 Quality Tool                                      [X]    │
├─────────────────────────────────────────────────────────────┤
│  Analisa qualidade de código Python                         │
│                                                              │
│  Arquivo ou Diretório *                                     │
│  ┌────────────────────────────────────────────────────────┐ │
│  │ src/agent_tools/core/view.py                          │ │
│  └────────────────────────────────────────────────────────┘ │
│                                                              │
│  [Fechar]                                    [▶ Executar]   │
└─────────────────────────────────────────────────────────────┘
```

## 🎯 Exemplos de Uso

### Exemplo 1: Analisar Qualidade de Código

1. Clique em **🔍 Quality Tool**
2. Digite o caminho: `src/agent_tools/core/view.py`
3. Clique em **Executar**
4. Veja o relatório de qualidade

### Exemplo 2: Criar Plano de Ação

1. Clique em **📋 Planning Tool**
2. Digite a descrição: `Criar sistema de autenticação com OAuth`
3. (Opcional) Adicione contexto adicional
4. Clique em **Executar**
5. Veja o plano YAML gerado

### Exemplo 3: Gerar Documentação

1. Clique em **📚 Docs Tool**
2. Digite o diretório: `src/agent_tools/core`
3. Clique em **Executar**
4. Veja a documentação gerada

### Exemplo 4: Validar Implementação

1. Clique em **✅ Validation Tool**
2. Digite a descrição: `Implementar função de soma`
3. Cole o código:
   ```python
   def soma(a, b):
       return a + b
   ```
4. Clique em **Executar**
5. Veja o resultado da validação

## 📊 Recursos da Interface

### Dashboard
- **Total de Ferramentas**: Mostra 14 ferramentas disponíveis
- **Execuções**: Contador de execuções na sessão atual

### Categorias
- **🔧 Ferramentas Básicas**: 6 ferramentas essenciais
- **🎯 Ferramentas Metodológicas**: 8 ferramentas avançadas

### Histórico
- Últimas 10 execuções
- Timestamp de cada execução
- Nome da ferramenta executada
- Botão para limpar histórico

### Formulários Dinâmicos
- Campos adaptados para cada ferramenta
- Validação de campos obrigatórios (*)
- Tipos especiais: texto, código, arquivo, diretório

### Resultados
- Exibição formatada
- Código com syntax highlighting
- Scroll para resultados longos
- Ícones de sucesso/erro

## 🎨 Atalhos e Dicas

### Navegação
- **ESC**: Fecha modal aberto
- **Enter**: Executa ferramenta (quando modal está aberto)

### Dicas de Uso
1. **Caminhos de Arquivo**: Use caminhos relativos ou absolutos
2. **Código Python**: Cole diretamente no campo de código
3. **Textos Longos**: Use textarea para descrições extensas
4. **Histórico**: Mantido durante a sessão (limpa ao fechar navegador)

## 🔧 Configuração

### Porta Personalizada

Edite `start_gui.py`:
```python
port = 5001  # Alterar para porta desejada
```

### Desabilitar Abertura Automática do Navegador

Comente a linha em `start_gui.py`:
```python
# threading.Thread(target=open_browser, args=(port,), daemon=True).start()
```

## 🐛 Solução de Problemas

### Erro: Porta já em uso
```bash
# Solução 1: Matar processo na porta 5000
# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -ti:5000 | xargs kill -9

# Solução 2: Usar outra porta (ver Configuração acima)
```

### Erro: Ferramenta não executa
```bash
# Verificar API Key
echo $GEMINI_API_KEY

# Verificar logs no console do servidor
# Erros aparecem em vermelho
```

### Interface não carrega
```bash
# Verificar se servidor está rodando
curl http://localhost:5000

# Verificar dependências
pip install flask flask-cors
```

## 📱 Compatibilidade

### Navegadores Suportados
- ✅ Chrome/Edge (recomendado)
- ✅ Firefox
- ✅ Safari
- ⚠️ Internet Explorer (não suportado)

### Dispositivos
- ✅ Desktop (Windows, Mac, Linux)
- ✅ Tablet
- ⚠️ Mobile (funcional mas não otimizado)

## 🎯 Casos de Uso

### Desenvolvimento Individual
- Análise rápida de código
- Geração de documentação
- Criação de planos de ação

### Equipes
- Validação de implementações
- Análise de impacto de mudanças
- Decomposição de tarefas

### Educação
- Aprendizado de boas práticas
- Exemplos de código
- Geração de testes

## 📈 Métricas

### Performance
- **Tempo de Carregamento**: < 1s
- **Tempo de Resposta**: Depende da ferramenta (5-30s)
- **Uso de Memória**: ~100MB

### Limites
- **Execuções Simultâneas**: 1 por sessão
- **Histórico**: Últimas 10 execuções
- **Tamanho de Entrada**: Sem limite (depende da ferramenta)

## 🚀 Próximos Passos

Após dominar a interface básica:

1. **Explore todas as ferramentas**: Teste cada uma das 14 ferramentas
2. **Combine ferramentas**: Use output de uma como input de outra
3. **Crie workflows**: Documente sequências úteis de ferramentas
4. **Contribua**: Sugira melhorias ou novas funcionalidades

## 📞 Ajuda

### Documentação Completa
- `src/agent_tools/gui/README.md` - Documentação técnica
- `docs/README.md` - Documentação geral do projeto

### Comandos Úteis
```bash
# Iniciar interface
python start_gui.py

# Verificar status
curl http://localhost:5000/api/tools

# Ver histórico
curl http://localhost:5000/api/history
```

## 🎉 Conclusão

A interface gráfica torna o Agent Tools Toolkit mais acessível e fácil de usar. Experimente todas as ferramentas e descubra como elas podem acelerar seu desenvolvimento!

**Divirta-se! 🚀**

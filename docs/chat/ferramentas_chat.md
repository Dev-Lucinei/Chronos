# 💬 Ferramentas Metodológicas no Chat

## 🎯 Visão Geral

O sistema de chat do Agent Tools Toolkit agora inclui **14 ferramentas totalmente funcionais**, sendo **8 ferramentas metodológicas avançadas** que permitem desenvolvimento completo via linguagem natural.

## 🚀 Como Iniciar o Chat

```bash
python src/agent_tools/run_agent.py
```

O sistema irá:
1. Carregar todas as 14 ferramentas
2. Solicitar seleção do modelo Gemini
3. Iniciar o chat interativo

## 🛠️ Ferramentas Disponíveis

### 📋 **Ferramentas Básicas (6)**

| Ferramenta | Intent | Comando de Exemplo |
|------------|--------|-------------------|
| **Análise de Qualidade** | `analyze_quality` | "Analise a qualidade do arquivo main.py" |
| **Criar Plano** | `create_plan` | "Crie um plano para desenvolver uma API" |
| **Gerar Documentação** | `generate_docs` | "Gere documentação para este projeto" |
| **Criar Requisitos** | `create_requirements` | "Crie requisitos para sistema de login" |
| **Esqueleto de Teste** | `scaffold_test` | "Gere testes para o arquivo utils.py" |
| **Propor Arquitetura** | `propose_architecture` | "Proponha arquitetura para este sistema" |

### 🧠 **Ferramentas Metodológicas (8)**

| Ferramenta | Intent | Comando de Exemplo |
|------------|--------|-------------------|
| **Gerar Especificação** | `generate_spec` | "Gere especificação para sistema de tarefas" |
| **Análise de Impacto** | `analyze_impact` | "Analise o impacto desta mudança" |
| **Design Técnico** | `propose_design` | "Crie design técnico para API REST" |
| **Decomposição de Tarefas** | `decompose_tasks` | "Decompor este design em tarefas" |
| **Execução Segura** | `execute_safely` | "Execute este código: print('hello')" |
| **Validação** | `validate_implementation` | "Valide esta implementação de fibonacci" |
| **Auto-Correção** | `auto_correct` | "Corrija este erro de divisão por zero" |
| **Ciclo Completo** | `run_methodology` | "Desenvolva uma calculadora completa" |

## 💬 Comandos de Chat

### 🔒 **Execução Segura de Código**

**Comandos aceitos:**
```
Execute este código: print('Hello World')
Execute de forma segura: def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)
Rode este script: for i in range(5): print(i)
Teste este código: import math; print(math.pi)
```

**O que acontece:**
- Código é executado em ambiente isolado
- Controle de timeout e recursos
- Validação de segurança
- Retorno da saída e métricas

### ✅ **Validação de Implementações**

**Comandos aceitos:**
```
Valide esta implementação de fibonacci
Valide este código: [seu código aqui]
Verifique a qualidade desta função
Analise se este código está correto
```

**O que acontece:**
- Análise estrutural (sintaxe, documentação)
- Validação funcional (execução)
- Análise comportamental (tratamento de erros)
- Score de qualidade e recomendações

### 🔧 **Auto-Correção de Código**

**Comandos aceitos:**
```
Corrija este erro de divisão por zero
Corrija este bug: [código com erro]
Conserte este problema: NameError
Melhore este código com erro
```

**O que acontece:**
- Análise do tipo de erro
- Geração de correções específicas
- Sistema de confiança graduada
- Código corrigido automaticamente

### 🎨 **Design Técnico**

**Comandos aceitos:**
```
Crie um design técnico para sistema de login
Gere design para API REST
Proponha arquitetura para sistema de tarefas
Desenhe a estrutura de um e-commerce
```

**O que acontece:**
- Análise dos requisitos
- Geração de documento de design
- Arquitetura, componentes e interfaces
- Considerações técnicas detalhadas

### 📋 **Decomposição de Tarefas**

**Comandos aceitos:**
```
Decompor este design em tarefas
Quebrar este design em etapas executáveis
Criar plano de implementação
Gerar lista de tarefas para desenvolvimento
```

**O que acontece:**
- Análise do documento de design
- Decomposição em tarefas sequenciais
- Estimativas de tempo e dependências
- Plano de implementação estruturado

### 🔄 **Ciclo Completo de Desenvolvimento**

**Comandos aceitos:**
```
Execute ciclo completo para criar calculadora
Desenvolva completamente um sistema de tarefas
Crie do zero uma API de usuários
Implemente um sistema de autenticação completo
```

**O que acontece:**
- Geração de requisitos
- Análise de impacto
- Criação de design técnico
- Decomposição em tarefas
- Simulação de implementação
- Validação automática
- Correção de erros

## 🎯 Exemplos Práticos de Uso

### **Exemplo 1: Desenvolvimento de Função**

**Usuário:** "Execute ciclo completo para criar função de ordenação"

**Sistema:**
1. 📋 Gera requisitos para função de ordenação
2. 🔍 Analisa impacto no sistema
3. 🎨 Cria design técnico
4. 📝 Decompõe em tarefas
5. 💻 Simula implementação
6. ✅ Valida código gerado
7. 🔧 Aplica correções se necessário

### **Exemplo 2: Validação de Código**

**Usuário:** "Valide esta implementação de fibonacci"

**Sistema:**
1. 🔍 Analisa sintaxe e estrutura
2. ⚡ Executa código em sandbox
3. 🧪 Testa comportamento
4. 📊 Gera score de qualidade
5. 💡 Fornece recomendações

### **Exemplo 3: Correção de Bug**

**Usuário:** "Corrija este erro: ZeroDivisionError no código"

**Sistema:**
1. 🔍 Analisa tipo de erro
2. 🧠 Identifica causa raiz
3. 🔧 Gera correções específicas
4. ✅ Valida correção
5. 📝 Retorna código corrigido

## 🗣️ Linguagem Natural

O sistema entende comandos em **linguagem natural portuguesa**:

### **Formas Aceitas:**

#### **Execução:**
- "Execute este código"
- "Rode este script"
- "Teste esta função"
- "Processe este algoritmo"

#### **Validação:**
- "Valide esta implementação"
- "Verifique este código"
- "Analise a qualidade"
- "Teste se está correto"

#### **Correção:**
- "Corrija este erro"
- "Conserte este bug"
- "Melhore este código"
- "Resolva este problema"

#### **Design:**
- "Crie um design"
- "Proponha arquitetura"
- "Desenhe a estrutura"
- "Gere documento técnico"

#### **Desenvolvimento:**
- "Desenvolva um sistema"
- "Crie do zero"
- "Implemente completo"
- "Faça ciclo completo"

## 📊 Métricas e Feedback

### **Execução Segura:**
```
✅ Execução bem-sucedida: True
⏱️ Tempo de execução: 0.132s
📤 Saída: Hello World
```

### **Validação:**
```
✅ Validação passou: True/False
📊 Score geral: 0.85/1.00
📋 Critérios atendidos: 8/10
💡 Recomendações: [lista de melhorias]
```

### **Auto-Correção:**
```
🎯 Confiança da correção: 0.90
💡 Número de sugestões: 3
🔧 Tipo: syntax_fix, logic_fix
```

## 🔧 Configuração Avançada

### **Parâmetros Opcionais:**

#### **Execução Segura:**
```
Execute com timeout de 60s: [código]
Execute com contexto: data=[1,2,3] [código]
Execute com dependências: requests [código]
```

#### **Validação Customizada:**
```
Valide com foco em performance: [código]
Valide com critérios de segurança: [código]
Valide documentação: [código]
```

### **Configurações do Sistema:**

O sistema usa configurações otimizadas:
- **Timeout padrão**: 30 segundos
- **Memória máxima**: 512MB
- **Imports seguros**: json, math, datetime, etc.
- **Imports bloqueados**: os, subprocess, sys, etc.

## 🚨 Tratamento de Erros

### **Erros Comuns e Soluções:**

#### **Quota Excedida:**
```
ERROR: Todas as chaves de API disponíveis excederam a cota
```
**Solução:** Aguardar reset (24h) ou usar ferramentas offline

#### **Código Inseguro:**
```
ERROR: Código não é seguro: Import bloqueado detectado
```
**Solução:** Remover imports perigosos ou usar imports permitidos

#### **Timeout:**
```
ERROR: Execução excedeu timeout de 30s
```
**Solução:** Otimizar código ou solicitar timeout maior

## 📚 Fluxos de Trabalho

### **Fluxo 1: Desenvolvimento Rápido**
1. "Execute ciclo completo para [sua ideia]"
2. Revisar resultado
3. "Corrija [problema específico]" se necessário

### **Fluxo 2: Validação e Melhoria**
1. "Valide esta implementação: [código]"
2. Revisar score e recomendações
3. "Corrija [erro específico]"
4. Repetir até satisfatório

### **Fluxo 3: Design e Planejamento**
1. "Gere especificação para [sistema]"
2. "Crie design técnico baseado nos requisitos"
3. "Decompor design em tarefas"
4. Seguir plano de implementação

## 🎉 Casos de Sucesso

### **Desenvolvimento de Algoritmo:**
```
Usuário: "Execute ciclo completo para algoritmo de busca binária"
Sistema: ✅ Gerou requisitos, design, tarefas e implementação validada
Resultado: Código funcional com documentação e testes
```

### **Correção de Bug:**
```
Usuário: "Corrija este erro de recursão infinita"
Sistema: ✅ Identificou problema, aplicou correção, validou resultado
Resultado: Código corrigido com tratamento adequado
```

### **Validação de Qualidade:**
```
Usuário: "Valide esta implementação de API"
Sistema: ✅ Analisou 15 critérios, score 0.92, 2 recomendações
Resultado: Código de alta qualidade com sugestões de melhoria
```

## 🔍 Debug e Monitoramento

### **Logs Detalhados:**
```python
# Ativar logs detalhados
import logging
logging.getLogger('agent_tools').setLevel(logging.DEBUG)
```

### **Verificar Ferramentas:**
```
Usuário: "Liste todas as ferramentas disponíveis"
Sistema: [lista completa das 14 ferramentas]
```

### **Status do Sistema:**
```
Usuário: "Status do sistema"
Sistema: [informações sobre cache, recursos, API]
```

## 📖 Documentação Relacionada

- **[Guia de Uso Completo](../methodology/usage_guide.md)** - Uso programático
- **[Documentação Técnica](../methodology/advanced_tools.md)** - Detalhes técnicos
- **[Solução de Problemas](../../SOLUCAO_PROBLEMAS.md)** - Troubleshooting
- **[Como Usar](../../COMO_USAR_FERRAMENTAS.md)** - Guia rápido

## 🎯 Próximos Passos

1. **Inicie o chat**: `python src/agent_tools/run_agent.py`
2. **Teste comandos básicos**: "Execute este código: print('hello')"
3. **Experimente ciclo completo**: "Desenvolva uma calculadora"
4. **Explore linguagem natural**: Use suas próprias palavras!

---

**🎉 Sistema de Chat com 14 Ferramentas Funcionais - Pronto para Uso!**

*Documentação atualizada: Dezembro 2024*
# Roadmap de Implementação: Agente de Codificação Autônomo

Este documento detalha o plano de implementação faseado para a criação do agente de IA conversacional, conforme a arquitetura concebida. O objetivo é construir o sistema de forma incremental, garantindo que cada fase entregue um componente funcional e testável do agente final.

---

## Status Atual de Implementação

**Data**: Outubro de 2025
**Fase Atual**: Entre Fase 2 e Fase 3

### Resumo de Progresso

| Fase | Status | Completude | Observações |
|------|--------|------------|-------------|
| Fase 0 | ✅ Completa | 100% | Estrutura básica implementada e funcional. |
| Fase 1 | ✅ Completa | 100% | Interpretação de intenção funcional. |
| Fase 2 | 🚧 Em andamento | 85% | Diálogo de esclarecimento implementado. Falta orquestração. |
| Fase 3 | 📋 Planejada | 5% | Próximo foco de desenvolvimento. `context_tool.py` existe como base. |
| Fase 4 | 💡 Futura | 0% | Depende da conclusão da Fase 3. |
| Fase 5 | 💡 Futura | 0% | Polimento final após a Fase 4. |

### Próxima Ação
**Foco**: Completar Fase 2 e iniciar Fase 3.
**Tarefa imediata**: Implementar a orquestração de múltiplas ferramentas em sequência para uma única solicitação do usuário (Fase 2.3).

---

## Diagrama de Dependências

Fase 0 (Base) → Fase 1 (Interpretação) → Fase 2 (Conversação) → Fase 3 (Estado) → Fase 4 (Autonomia) → Fase 5 (Polimento)

**Dependências Críticas**:
- A **Fase 4** (Autonomia) requer que a **Fase 3** (Estado) esteja completa, pois planos multi-etapa necessitam de memória de longo prazo.

---

## ✅ Fase 0: Estrutura e Esqueleto do Projeto (Foundation) - COMPLETA

**Objetivo:** Criar a estrutura de arquivos e as definições básicas das classes e módulos que formarão o núcleo do agente. Esta fase estabelece a fundação arquitetural do projeto.

*   **Criar o script principal do agente:**
    *   `agent/core.py`: Arquivo que conterá a classe `AgentCore`, o loop principal e a lógica de orquestração.
*   **Definir os componentes de suporte:**
    *   `agent/tool_registry.py`: Implementar a classe `ToolRegistry` com um dicionário para mapear intenções a ferramentas. Inicialmente, registrar uma ou duas ferramentas existentes (ex: `quality_tool.py`).
    *   `agent/tool_executor.py`: Implementar a classe `ToolExecutor` com uma função `run(tool_name, args)` que, por enquanto, apenas executa um script Python como um subprocesso e captura sua saída.
    *   `agent/context_tool.py`: Criar a ferramenta base para gerenciamento de estado com métodos de placeholder para `save_checkpoint()` e `load_checkpoint()`.
*   **Criar o ponto de entrada:**
    *   `run_agent.py`: Um script na raiz do projeto que inicializa e executa o `AgentCore`.

**Resultado ao final da fase:** Uma estrutura de projeto funcional que pode ser executada, mas que ainda não possui inteligência ou capacidade de interação real.

### Critérios de Conclusão

#### Funcionalidades
- [x] `AgentCore` pode ser instanciado.
- [x] `ToolRegistry` registra e lista ferramentas.
- [x] `ToolExecutor` executa scripts de ferramentas como subprocessos.
- [x] `run_agent.py` inicia o loop do agente.

#### Testes
- [x] Testes manuais confirmam que o agente inicia sem erros.

#### Documentação
- [x] Estrutura de arquivos documentada no `README.md`.

#### Qualidade
- [x] Código segue a estrutura modular definida.

---

## ✅ Fase 1: O "Cérebro" do Agente - Interpretação de Intenção - COMPLETA

**Objetivo:** Implementar a capacidade mais crítica do agente: entender a linguagem natural do usuário e traduzi-la em uma ação concreta (a seleção de uma ferramenta).

*   **Implementar o loop principal no `AgentCore`:**
    *   Integrar com o `chat_tool.py` para receber a entrada do usuário.
*   **Desenvolver a lógica de "Interpretação de Intenção":**
    *   Dentro do `AgentCore`, criar uma função que recebe o texto do usuário.
    *   Esta função fará a primeira chamada à API Gemini, usando um prompt de sistema para que o LLM retorne uma intenção estruturada (ex: `{ "intent": "intent_analyze_quality", "params": { "file_path": "src/main.py" } }`).
*   **Integrar o `ToolRegistry` e o `ToolExecutor`:**
    *   O `AgentCore` usará a intenção retornada pelo LLM para consultar o `ToolRegistry`.
    *   Com base no resultado, ele usará o `ToolExecutor` para invocar o script da ferramenta correta com os parâmetros extraídos.
*   **Exibir o resultado bruto:**
    *   Por enquanto, o agente apenas imprimirá a saída bruta capturada pelo `ToolExecutor`.

**Resultado ao final da fase:** Um agente minimamente viável (MVA) que pode entender um comando simples (ex: "analise este arquivo"), executar a ferramenta correta e mostrar o resultado.

### Critérios de Conclusão

#### Funcionalidades
- [x] Loop principal em `AgentCore` aceita input do usuário.
- [x] Função `_interpret_user_intent` chama a API Gemini e extrai intenção e parâmetros.
- [x] `AgentCore` usa `ToolRegistry` para encontrar o script da ferramenta.
- [x] `AgentCore` usa `ToolExecutor` para executar a ferramenta com os parâmetros corretos.
- [x] Saída bruta da ferramenta é exibida no console.

#### Testes
- [x] Testes manuais confirmam que intenções como "analise o arquivo X" são executadas corretamente.

#### Documentação
- [x] `README.md` atualizado com instruções sobre como interagir com o agente.

#### Qualidade
- [x] Lógica de interpretação isolada em seu próprio método.

---

## 🚧 Fase 2: Respostas Conversacionais e Coleta de Contexto - EM ANDAMENTO

**Objetivo:** Tornar o agente menos robótico, permitindo que ele colete informações e formule respostas mais naturais e úteis.

### Fase 2.1: Respostas Conversacionais (✅ COMPLETA)
*   **Implementação:** Após a execução de uma ferramenta, o `AgentCore` faz uma segunda chamada à API Gemini com o prompt: "Apresente este resultado técnico de forma amigável...".
*   **Resultado:** O agente responde de forma conversacional em vez de apenas exibir a saída bruta da ferramenta.

### Fase 2.2: Diálogo de Esclarecimento e Conversa Livre (✅ COMPLETA)
*   **Problema Atual:** Se o usuário digita algo que não corresponde a uma ferramenta (ex: "olá", "não tenho certeza do que fazer"), o agente responde com uma mensagem estática e pouco útil.
*   **Implementação:** Modificar o `AgentCore` para que, quando a intenção for `unknown`, ele faça uma chamada à API Gemini para gerar uma resposta conversacional. O prompt deve instruir o modelo a conversar naturalmente, fazer perguntas de esclarecimento ou guiar o usuário.
*   **Resultado:** O agente pode manter uma conversa mesmo quando nenhuma ferramenta é acionada, tornando a interação mais fluida e interativa.

### Fase 2.3: Coleta de Contexto Básica (🚧 EM ANDAMENTO)
*   **Implementação:** O agente resolve caminhos de arquivo para caminhos absolutos, garantindo que as ferramentas operem no contexto correto do sistema de arquivos.
*   **Resultado:** O agente busca informações básicas do ambiente antes de agir, evitando erros de "arquivo não encontrado".

### Fase 2.4: Orquestração Multi-Ferramenta (📋 PLANEJADA)
*   **Implementação:** Desenvolver a lógica para que o agente execute uma sequência de ferramentas para atender a uma solicitação complexa.
*   **Exemplo:** "Analise e documente o projeto" → `execute quality_tool` → `execute docs_tool`.
*   **Resultado:** O agente pode realizar tarefas de múltiplas etapas com um único comando.

### Critérios de Conclusão (Fase 2 Completa)

#### Funcionalidades
- [x] `_formulate_conversational_response` implementada e integrada.
- [x] O agente responde de forma conversacional quando a intenção é `unknown`.
- [x] Caminhos de arquivo são convertidos para absolutos.
- [ ] O agente pode executar uma sequência de 2+ ferramentas para uma única solicitação.

#### Testes
- [ ] Testes de integração para o fluxo de orquestração multi-ferramenta.

#### Documentação
- [ ] `README.md` atualizado com exemplos de comandos complexos.

---

## 📋 Fase 3: Gerenciamento de Estado e Memória de Longo Prazo - PLANEJADA

**Objetivo:** Dar ao agente uma "memória" para permitir **conversas interativas e mais longas**. O agente poderá se lembrar de interações passadas na mesma sessão e retomar tarefas complexas.

### Fase 3.1: Histórico em Memória para Conversas Interativas
*   **Implementação:** O `AgentCore` manterá um histórico das mensagens (tanto do usuário quanto do agente) da sessão atual em memória.
*   **Resultado:** O histórico da conversa será enviado à API Gemini a cada nova interação. Isso permite que o agente entenda o contexto de perguntas subsequentes, tornando a conversa fluida e interativa, em vez de uma série de comandos isolados.

### Fase 3.2: Persistência de Checkpoints
*   **Implementação:** Integrar a `context_tool.py` para salvar e carregar o estado da sessão (incluindo o histórico da conversa e arquivos em foco) em disco.
*   **Resultado:** O usuário poderá usar comandos como `/save` e `/load` para persistir e restaurar o trabalho.

### Exemplo de Uso

**Antes (Fase 2):**
```bash
Você: analise o arquivo main.py
Agente: [analisa main.py]

Você: agora crie testes para ele
Agente: ❌ Não sabe a qual arquivo você se refere.
```

**Depois (Fase 3):**
```bash
Você: analise o arquivo main.py
Agente: [analisa main.py e LEMBRA do arquivo]

Você: agora crie testes para ele
Agente: ✅ Cria testes para main.py usando o contexto salvo.
```

### Critérios de Conclusão

#### Funcionalidades
- [ ] O agente mantém o histórico da conversa em memória.
- [ ] O contexto da conversa é usado em chamadas subsequentes à API.
- [ ] Comandos para salvar e carregar checkpoints de sessão estão funcionais.

#### Testes
- [ ] Testes unitários para o gerenciamento de estado.
- [ ] Testes de integração para salvar e carregar uma sessão.

#### Documentação
- [ ] `README.md` atualizado com os novos comandos de gerenciamento de sessão.

---

## 💡 Fase 4: Execução Autônoma de Planos - FUTURA

**Objetivo:** Alcançar um novo nível de autonomia, onde o agente pode seguir um plano de várias etapas sem intervenção constante do usuário.

*   **Criar um "Modo de Execução de Plano" no `AgentCore`:**
    *   Quando o usuário aprovar um plano gerado pela `planning_tool.py`, o agente entrará neste modo.
*   **Implementar o Loop de Execução de Plano:**
    *   O agente irá iterar sobre cada tarefa do plano.
    *   Para cada tarefa, ele irá auto-gerar um prompt para si mesmo para decidir qual ferramenta usar (ex: "A tarefa é 'Refatorar a função X'. Qual ferramenta devo usar?").
    *   Ele executará a ferramenta, verificará o resultado e passará para a próxima tarefa.
*   **Implementar Pontos de Confirmação:**
    *   O agente pedirá a confirmação do usuário em etapas críticas (ex: "Estou prestes a modificar 3 arquivos. Posso prosseguir?").

**Resultado ao final da fase:** Um agente que pode receber uma tarefa de alto nível, criar um plano e executá-lo de forma semiautônoma, solicitando feedback apenas quando necessário.

### Critérios de Conclusão

#### Funcionalidades
- [ ] O agente pode entrar em um "modo de execução de plano".
- [ ] O agente parseia um plano (idealmente em formato estruturado como JSON/YAML).
- [ ] O agente itera sobre as tarefas do plano, selecionando e executando ferramentas autonomamente.
- [ ] Pontos de confirmação do usuário são implementados em etapas críticas (ex: modificação de arquivos).

#### Testes
- [ ] Testes de ponta a ponta para um fluxo de execução de plano simples.

#### Qualidade
- [ ] Mecanismos de segurança para evitar loops infinitos (ex: limite de iterações).

---

## 💡 Fase 5: Lançamento e Melhoria Contínua - FUTURA

**Objetivo:** Finalizar a primeira versão completa do agente e prepará-lo para uso contínuo.

*   **Testes de Ponta a Ponta:** Realizar testes completos de todos os fluxos de trabalho.
*   **Refatoração e Limpeza:** Limpar o código, melhorar a documentação interna e otimizar os prompts do sistema.
*   **Auto-Correção:** (Funcionalidade avançada) Implementar uma lógica básica onde o agente analisa um erro retornado por uma ferramenta e tenta executar o comando novamente com parâmetros diferentes ou pede ajuda de forma mais específica.
*   **Documentação Final:** Atualizar o `README.md` principal do projeto com instruções completas sobre como usar o agente.

**Resultado ao final da fase:** Versão 1.0 do agente de codificação, um assistente conversacional robusto, modular e altamente funcional.

---

## Riscos e Mitigações

### Fase 3: Gerenciamento de Estado
*   **Risco 1:** O contexto da conversa se torna muito grande e excede o limite de tokens da API.
    *   **Mitigação:** Implementar uma estratégia de sumarização para o histórico antigo da conversa.
*   **Risco 2:** Um checkpoint salvo se corrompe e impede o carregamento da sessão.
    *   **Mitigação:** Adicionar validação de schema (ex: com JSON Schema) ao carregar um checkpoint e implementar versionamento.

### Fase 4: Execução Autônoma
*   **Risco 1:** O agente entra em um loop infinito ao tentar executar um plano.
    *   **Mitigação:** Implementar um limite máximo de iterações e exigir confirmação do usuário para continuar após um certo número de passos.
*   **Risco 2:** O plano gerado pela `planning_tool` é ambíguo ou não pode ser parseado.
    *   **Mitigação:** Refinar o prompt da `planning_tool` para gerar um plano em formato estruturado (JSON/YAML) em vez de Markdown livre. Adicionar um fallback para execução manual se o parsing falhar.

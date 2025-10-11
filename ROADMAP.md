# Roadmap de Implementação: Agente de Codificação Autônomo

Este documento detalha o plano de implementação faseado para a criação do agente de IA conversacional. O objetivo é construir o sistema de forma incremental, garantindo que cada fase entregue um componente funcional e testável do agente final.

---

## Status Atual de Implementação

**Data**: Outubro de 2025
**Fase Atual**: Início da Fase 3

### Resumo de Progresso

| Fase | Status | Completude | Observações |
|------|--------|------------|-------------|
| Fase 0 | ✅ Completa | 100% | Arquitetura MVP implementada. |
| Fase 1 | ✅ Completa | 100% | Interpretação de intenção funcional. |
| Fase 2 | ✅ Completa | 100% | Respostas conversacionais e execução de ferramentas via chamada de função. |
| Fase 3 | 🚧 Em andamento | 10% | Próximo foco. `state.py` e `context_tool.py` servem como base. |
| Fase 4 | 📋 Planejada | 0% | Depende da conclusão da Fase 3. |
| Fase 5 | 💡 Futura | 0% | Polimento final após a Fase 4. |

### Próxima Ação
**Foco**: Iniciar a implementação da Fase 3.
**Tarefa imediata**: Implementar a Fase 3.1 (Histórico em Memória) para dar ao agente a capacidade de lembrar o contexto entre as mensagens.

---

## Diagrama de Dependências

`Fase 0 (Base)` → `Fase 1 (Interpretação)` → `Fase 2 (Conversação)` → `Fase 3 (Estado)` → `Fase 4 (Autonomia)` → `Fase 5 (Polimento)`

**Dependências Críticas**:
- A **Fase 4** (Autonomia) requer que a **Fase 3** (Estado) esteja completa, pois planos multi-etapa necessitam de memória de longo prazo.

---

## ✅ Fase 0: Estrutura e Arquitetura MVP (Foundation) - COMPLETA

**Objetivo:** Estabelecer a fundação arquitetural do projeto seguindo o padrão **MVP (Model-View-Presenter)** para garantir uma clara separação de responsabilidades.

*   **Model (`state.py`):** Criação da classe `ApplicationState` para conter o estado da aplicação e da `ToolRegistry` para gerenciar as ferramentas.
*   **View (`view.py`):** Criação da classe `ConsoleView` para encapsular toda a interação com o console (entrada e saída de texto).
*   **Presenter (`core.py`):** Implementação da classe `AgentPresenter` para orquestrar a lógica da aplicação, mediando entre a View e o Model.
*   **Ponto de Entrada (`run_agent.py`):** Script que monta a arquitetura MVP e inicia o agente.

**Resultado ao final da fase:** Uma estrutura de projeto robusta e modular que pode ser executada, com responsabilidades bem definidas.

### Critérios de Conclusão

#### Funcionalidades
- [x] `AgentPresenter` pode ser instanciado com `ApplicationState` e `ConsoleView`.
- [x] `ToolRegistry` carrega a configuração de ferramentas a partir de `tools_config.json`.
- [x] `ToolExecutor` é inicializado.
- [x] `run_agent.py` inicia o loop do agente.

#### Testes
- [x] Testes manuais confirmam que o agente inicia sem erros.

#### Documentação
- [x] Nova arquitetura MVP documentada no `README.md`.

#### Qualidade
- [x] Código segue a estrutura modular definida.

---

## ✅ Fase 1: Interpretação de Intenção e Execução de Ferramentas - COMPLETA

**Objetivo:** Implementar a capacidade do agente de entender a linguagem natural do usuário, traduzi-la em uma ação e executar a ferramenta correspondente de forma eficiente.

*   **Externalização de Prompts:** Os prompts do LLM foram movidos para arquivos de texto dedicados, permitindo uma "engenharia de prompt" mais fácil sem alterar o código Python.
*   **Lógica de Interpretação de Intenção:** O `AgentPresenter` usa um prompt para que o LLM retorne uma intenção estruturada em JSON (ex: `{ "intent": "analyze_quality", "parameters": { "path_to_analyze": "main.py" } }`).
*   **Execução de Ferramentas por Chamada de Função:** O `ToolExecutor` foi refatorado para importar e chamar as funções das ferramentas diretamente, eliminando a necessidade de `subprocess` e `argparse`.

**Resultado ao final da fase:** Um agente que pode entender um comando, executar a ferramenta correta de forma eficiente e mostrar o resultado.

### Critérios de Conclusão

#### Funcionalidades
- [x] Loop principal no `AgentPresenter` aceita input do usuário via `ConsoleView`.
- [x] Método `_interpret_user_intent` chama a API Gemini e extrai intenção e parâmetros.
- [x] `AgentPresenter` usa `ToolRegistry` para encontrar as informações da ferramenta.
- [x] `ToolExecutor` executa a função da ferramenta diretamente com os parâmetros corretos.

#### Testes
- [x] Testes manuais confirmam que intenções como "analise o arquivo X" são executadas corretamente.

#### Documentação
- [x] `README.md` atualizado com instruções sobre como interagir com o agente.

---

## ✅ Fase 2: Respostas Conversacionais e Coleta de Contexto - COMPLETA

**Objetivo:** Tornar o agente menos robótico, permitindo que ele colete informações do ambiente e formule respostas mais naturais e úteis.

*   **Respostas Conversacionais:** Após a execução de uma ferramenta, o `AgentPresenter` faz uma segunda chamada à API Gemini com o prompt: "Apresente este resultado técnico de forma amigável...".
*   **Resultado:** O agente responde de forma conversacional em vez de apenas exibir a saída bruta da ferramenta.

*   **Diálogo de Esclarecimento:** Quando a intenção é `unknown`, o agente faz uma chamada à API Gemini para gerar uma resposta conversacional, fazendo perguntas de esclarecimento ou guiando o usuário.
*   **Resultado:** O agente pode manter uma conversa mesmo quando nenhuma ferramenta é acionada, tornando a interação mais fluida e interativa.

*   **Coleta de Contexto Básica:** O agente resolve caminhos de arquivo para caminhos absolutos, garantindo que as ferramentas operem no contexto correto do sistema de arquivos.
*   **Resultado:** O agente busca informações básicas do ambiente antes de agir, evitando erros de "arquivo não encontrado".

## 📋 Fase 3: Gerenciamento de Estado e Memória de Longo Prazo - PLANEJADA

**Objetivo:** Dar ao agente uma "memória" para permitir **conversas contextuais e mais longas**. O agente poderá se lembrar de interações passadas na mesma sessão e retomar tarefas complexas.

### Fase 3.1: Histórico em Memória para Conversas Interativas
*   **Implementação:** O `AgentPresenter` manterá um histórico das mensagens (usuário e agente) da sessão atual no `ApplicationState`.
*   **Resultado:** O histórico da conversa será enviado à API Gemini a cada nova interação. Isso permite que o agente entenda o contexto de perguntas subsequentes, tornando a conversa fluida e interativa, em vez de uma série de comandos isolados.

### Fase 3.2: Persistência de Checkpoints
*   **Implementação:** Integrar a `context_tool.py` para salvar e carregar o estado da sessão (incluindo o histórico da conversa e arquivos em foco) em disco.
*   **Resultado:** O usuário poderá usar comandos como `/save` e `/load` para persistir e restaurar o trabalho.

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

## 📋 Fase 4: Execução Autônoma de Planos - PLANEJADA

**Objetivo:** Alcançar um novo nível de autonomia, onde o agente pode seguir um plano de várias etapas sem intervenção constante do usuário.

*   **Desenvolver Ferramentas de Ação Direta:**
    *   Criar ferramentas essenciais para que o agente possa **modificar o ambiente**, como `escrever_arquivo` e `executar_comando_terminal`. Isso o move de um modo de "apenas leitura" para um modo de "leitura e escrita".
*   **Criar um "Modo de Execução de Plano" no `AgentPresenter`:**
    *   Quando o usuário aprovar um plano gerado pela `planning_tool.py`, o agente entrará neste modo.
*   **Implementar o Loop de Execução de Plano com Auto-Correção:**
    *   O agente irá iterar sobre cada tarefa do plano.
    *   Para cada tarefa, ele irá auto-gerar um prompt para si mesmo para decidir qual ferramenta usar (ex: "A tarefa é 'Refatorar a função X'. Qual ferramenta devo usar?").
    *   Após executar uma ferramenta, o agente **analisará o resultado (stdout/stderr)**. Se ocorrer um erro (ex: erro de compilação), ele iniciará um sub-ciclo de **auto-correção**, gerando um novo prompt para depurar e corrigir o problema antes de prosseguir.

**Resultado ao final da fase:** Um agente que pode receber uma tarefa de alto nível, criar um plano e executá-lo de forma semiautônoma, solicitando feedback apenas quando necessário.

---

## 💡 Fase 5: Polimento e Melhoria Contínua - FUTURA

**Objetivo:** Finalizar a primeira versão completa do agente e prepará-lo para uso contínuo.

*   **Testes de Ponta a Ponta:** Realizar testes completos de todos os fluxos de trabalho.
*   **Refatoração e Limpeza:** Limpar o código, melhorar a documentação interna e otimizar os prompts do sistema.
*   **Documentação Final:** Atualizar o `README.md` principal do projeto com instruções completas sobre como usar o agente.

**Resultado ao final da fase:** Versão 1.0 do agente de codificação, um assistente conversacional robusto, modular e altamente funcional.

---

## Riscos e Mitigações

### Fase 3: Gerenciamento de Estado
*   **Risco 1:** O contexto da conversa se torna muito grande e excede o limite de tokens da API.
    *   **Mitigação:** Implementar uma estratégia de sumarização para o histórico antigo da conversa.
*   **Risco 2:** Um checkpoint salvo se corrompe e impede o carregamento da sessão.
    *   **Mitigação:** Adicionar validação de schema (ex: com JSON Schema) ao carregar um checkpoint e implementar versionamento.
*
*### Fase 4: Execução Autônoma
*   **Risco 1:** O plano gerado pela `planning_tool` é ambíguo ou não pode ser parseado.
    *   **Mitigação (✅ Implementada):** O prompt da `planning_tool` foi refinado para gerar um plano em formato estruturado (YAML), o que facilita o parsing e a execução autônoma.
*   **Risco 2:** O agente entra em um loop infinito ao tentar executar um plano.
    *   **Mitigação:** Implementar um limite máximo de iterações e exigir confirmação do usuário para continuar após um certo número de passos.

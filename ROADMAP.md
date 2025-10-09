# Roadmap de Implementação: Agente de Codificação Autônomo

Este documento detalha o plano de implementação faseado para a criação do agente de IA conversacional, conforme a arquitetura concebida. O objetivo é construir o sistema de forma incremental, garantindo que cada fase entregue um componente funcional e testável do agente final.

---

## Fase 0: Estrutura e Esqueleto do Projeto (Foundation)

**Objetivo:** Criar a estrutura de arquivos e as definições básicas das classes e módulos que formarão o núcleo do agente. Esta fase estabelece a fundação arquitetural do projeto.

*   **Criar o script principal do agente:**
    *   `agent/core.py`: Arquivo que conterá a classe `AgentCore`, o loop principal e a lógica de orquestração.
*   **Definir os componentes de suporte:**
    *   `agent/tool_registry.py`: Implementar a classe `ToolRegistry` com um dicionário para mapear intenções a ferramentas. Inicialmente, registrar uma ou duas ferramentas existentes (ex: `quality_tool.py`).
    *   `agent/tool_executor.py`: Implementar a classe `ToolExecutor` com uma função `run(tool_name, args)` que, por enquanto, apenas executa um script Python como um subprocesso e captura sua saída.
    *   `agent/state_manager.py`: Criar a classe `StateManager` com métodos de placeholder para `save_state()` e `load_state()`.
*   **Criar o ponto de entrada:**
    *   `run_agent.py`: Um script na raiz do projeto que inicializa e executa o `AgentCore`.

**Resultado ao final da fase:** Uma estrutura de projeto funcional que pode ser executada, mas que ainda não possui inteligência ou capacidade de interação real.

---

## Fase 1: O "Cérebro" do Agente - Interpretação de Intenção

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

---

## Fase 2: Respostas Conversacionais e Coleta de Contexto

**Objetivo:** Tornar o agente menos robótico, permitindo que ele colete informações e formule respostas mais naturais e úteis.

*   **Implementar a "Formulação da Resposta":**
    *   Após o `ToolExecutor` retornar um resultado, o `AgentCore` fará uma segunda chamada à API Gemini.
    *   O prompt será: "Apresente este resultado técnico de forma amigável e útil para um desenvolvedor. Resultado: {...}".
    *   A resposta do LLM será então exibida ao usuário.
*   **Implementar a "Coleta de Contexto":**
    *   Antes de executar uma ferramenta, o agente determinará se precisa de mais contexto. Por exemplo, para planejar uma refatoração, ele primeiro usará uma ferramenta de leitura de arquivo (`read_file`) para obter o conteúdo do código.
*   **Expandir o `ToolRegistry`:**
    *   Registrar todas as outras ferramentas que criamos (`planning_tool`, `docs_tool`, etc.) e testar seu ciclo de execução completo.

**Resultado ao final da fase:** Um agente que dialoga de forma mais natural, entende que precisa de contexto para agir e consegue orquestrar múltiplas ferramentas em sequência para uma única solicitação.

---

## Fase 3: Gerenciamento de Estado e Memória de Longo Prazo

**Objetivo:** Dar ao agente uma "memória", permitindo que ele se lembre de interações passadas e retome tarefas complexas.

*   **Ativar o `StateManager`:**
    *   Implementar a lógica real de `save_state()` e `load_state()`, fazendo com que eles chamem nossa `context_tool.py` para criar e carregar checkpoints no disco.
*   **Implementar o Histórico da Conversa:**
    *   O `StateManager` manterá um histórico de todas as mensagens trocadas (usuário e agente).
    *   A cada nova interação, o `AgentCore` enviará o histórico relevante junto com o novo prompt do usuário para a API Gemini. Isso dará ao LLM o contexto completo da conversa.
*   **Retomada de Tarefas:**
    *   Implementar comandos para o agente (ex: `/save_work`, `/load_work`) que permitam ao usuário salvar e restaurar uma sessão de trabalho inteira.

**Resultado ao final da fase:** Um agente que mantém o contexto entre as interações, tornando a conversa mais coerente e o trabalho mais robusto contra interrupções.

---

## Fase 4: Execução Autônoma de Planos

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

---

## Fase 5: Lançamento e Melhoria Contínua

**Objetivo:** Finalizar a primeira versão completa do agente e prepará-lo para uso contínuo.

*   **Testes de Ponta a Ponta:** Realizar testes completos de todos os fluxos de trabalho.
*   **Refatoração e Limpeza:** Limpar o código, melhorar a documentação interna e otimizar os prompts do sistema.
*   **Auto-Correção:** (Funcionalidade avançada) Implementar uma lógica básica onde o agente analisa um erro retornado por uma ferramenta e tenta executar o comando novamente com parâmetros diferentes ou pede ajuda de forma mais específica.
*   **Documentação Final:** Atualizar o `README.md` principal do projeto com instruções completas sobre como usar o agente.

**Resultado ao final da fase:** Versão 1.0 do agente de codificação, um assistente conversacional robusto, modular e altamente funcional.

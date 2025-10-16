# Plano de Implementação

## Visão Geral

Este plano detalha a implementação de um servidor HTTP baseado em Python que adere ao Model Context Protocol (MCP). O objetivo é expor as ferramentas de desenvolvimento existentes no diretório `agent_tools` como extensões para o Gemini CLI. Isso permitirá que os desenvolvedores invoquem ferramentas complexas, como `planning`, `task_decomposition` e `conductor.run_development_cycle`, diretamente através de prompts de linguagem natural no Gemini CLI, integrando-as perfeitamente ao fluxo de trabalho do desenvolvedor.

## Estratégia de Implementação

A implementação será dividida em três fases lógicas para mitigar riscos e garantir a entrega incremental de valor:

1. **Fase 1 - Prova de Conceito (PoC):** O foco principal é validar a viabilidade técnica da integração. Construiremos um servidor mínimo com uma única ferramenta de teste para garantir que a comunicação entre o Gemini CLI e nosso servidor local via MCP funcione corretamente. Isso nos dará uma base sólida e confiança para prosseguir.
2. **Fase 2 - Integração do Core e Robustez:** Com a PoC validada, expandiremos o servidor para ser dinâmico e robusto. Implementaremos o carregamento automático de ferramentas, um sistema de roteamento para invocar as funções Python correspondentes e integraremos as ferramentas de maior prioridade. Testes de integração serão criados nesta fase para garantir a estabilidade do sistema.
3. **Fase 3 - Expansão, Refinamento e Documentação:** Nesta fase final, completaremos a integração das ferramentas restantes, otimizaremos o servidor para melhor performance e tratamento de erros, e criaremos uma documentação completa para garantir a manutenibilidade e facilidade de uso do sistema.

## Tarefas de Implementação

### Fase 1: Prova de Conceito (PoC) e Estrutura Base

*(Duração Estimada: 3 dias)*

- [x] **1.1 Configurar a estrutura do projeto para o servidor MCP**
  - Criar diretórios: `src/mcp_server`, `tests/mcp_server`.
  - Inicializar um ambiente virtual Python e adicionar dependências (`FastAPI`, `uvicorn`) ao `pyproject.toml` ou `requirements.txt`.
  - Configurar arquivos básicos de configuração (ex: `.env` para porta do servidor).
  - *Estimativa: 2 horas*
  - *Dependências: Nenhuma*

- [x] **1.2 Pesquisar e prototipar a especificação do MCP**
  - Estudar a documentação do Gemini CLI sobre os endpoints esperados (`/`, `/tools/{tool_name}`) e os schemas de request/response.
  - Criar modelos de dados Pydantic para validar as requisições e formatar as respostas conforme o protocolo.
  - *Estimativa: 4 horas*
  - *Dependências: Nenhuma*

- [x] **1.3 Implementar o servidor MCP mínimo com FastAPI**
  - Criar o arquivo principal do servidor (`src/mcp_server/main.py`).
  - Implementar o endpoint raiz (`/`) que retorna a lista de ferramentas (hardcoded com a `echo_tool` por enquanto).
  - Implementar o endpoint de execução da ferramenta (`/tools/echo_tool`) que recebe uma requisição e retorna uma resposta formatada.
  - *Estimativa: 6 horas*
  - *Dependências: 1.1, 1.2*

- [x] **1.4 Implementar a ferramenta de teste `echo_tool`**
  - Criar um módulo simples em `src/mcp_server/tools/echo.py` com uma função que recebe um texto e o retorna.
  - Conectar esta função ao endpoint criado na tarefa 1.3.
  - *Estimativa: 2 horas*
  - *Dependências: 1.3*

- [] **1.5 Configurar e testar a integração com o Gemini CLI**
  - Atualizar o arquivo `~/.gemini/settings.json` para apontar para o servidor MCP local (ex: `http://localhost:8000`).
  - Iniciar o servidor MCP localmente.
  - Executar um comando de teste no terminal: `gemini g 'use echo_tool to say hello world'`.
  - Validar que o servidor recebe a requisição, executa a ferramenta e o Gemini CLI exibe a resposta correta.
  - *Estimativa: 4 horas*
  - *Dependências: 1.4*

### Fase 2: Integração das Ferramentas Core e Robustez

*(Duração Estimada: 5 dias)*

- [ ] **2.1 Refatorar o servidor para carregamento dinâmico de ferramentas**
  - Implementar uma lógica que escaneia o diretório `agent_tools` para descobrir as ferramentas disponíveis.
  - Desenvolver um sistema para extrair os metadados de cada ferramenta (nome, descrição, parâmetros) e expô-los dinamicamente no endpoint raiz (`/`).
  - *Estimativa: 8 horas*
  - *Dependências: 1.5*

- [ ] **2.2 Implementar o roteador de execução de ferramentas**
  - Modificar o endpoint `/tools/{tool_name}` para ser genrico.
  - A lógica deverá usar o `tool_name` da URL para encontrar e invocar a função Python correspondente no módulo `agent_tools`.
  - Implementar tratamento de erro para casos em que a ferramenta solicitada não exista.
  - *Estimativa: 8 horas*
  - *Dependências: 2.1*

- [ ] **2.3 Adaptar e integrar as ferramentas atômicas de alta prioridade**
  - Para cada ferramenta (`planning`, `architecture`, `requirements`, `spec`, `impact_analysis`, `task_decomposition`):
    - Garantir que suas entradas e saídas sejam compatíveis com a troca de dados via JSON.
    - Refatorar, se necessário, para desacoplá-las de dependências complexas.
    - Registrá-las no mecanismo de carregamento dinâmico.
  - *Estimativa: 12 horas*
  - *Dependências: 2.2*

- [ ] **2.4 Integrar a meta-ferramenta `conductor.run_development_cycle`**
  - Analisar o fluxo de execução e as dependências desta meta-ferramenta.
  - Adaptar sua interface para ser invocável pelo servidor MCP.
  - Realizar testes específicos para garantir que o ciclo completo funciona quando disparado via Gemini CLI.
  - *Estimativa: 8 horas*
  - *Dependências: 2.3*

- [ ] **2.5 Desenvolver testes de integração para o servidor MCP**
  - Utilizar um cliente HTTP (ex: `pytest-httpx`) para simular chamadas do Gemini CLI aos endpoints do servidor.
  - Criar testes que:
    - Verificam se a lista de ferramentas é retornada corretamente.
    - Testam a execuo de cada ferramenta integrada (com dados de mock).
    - Validam os schemas de resposta e os códigos de status HTTP.
  - *Estimativa: 10 horas*
  - *Dependências: 2.4*

### Fase 3: Expansão, Refinamento e Documentação

*(Duração Estimada: 4 dias)*

- [ ] **3.1 Integrar as ferramentas restantes do `agent_tools`**
  - Aplicar o mesmo processo da tarefa 2.3 para todas as outras ferramentas disponveis no projeto.
  - Expandir os testes de integração para cobrir estas novas ferramentas.
  - *Estimativa: 8 horas*
  - *Dependências: 2.4*

- [ ] **3.2 Implementar logging e tratamento de erros robusto**
  - Integrar um sistema de logging estruturado (ex: `structlog`) para registrar requisições, execuções de ferramentas e erros.
  - Implementar um middleware ou decorador para capturar exceções não tratadas nas ferramentas e retornar uma resposta de erro HTTP 500 padronizada.
  - *Estimativa: 6 horas*
  - *Dependências: 2.5, 3.1*

- [ ] **3.3 Criar documentação técnica detalhada**
  - Criar o arquivo `docs/GEMINI_CLI_MCP_INTEGRATION.md`.
  - Documentar a arquitetura do servidor MCP, o processo de carregamento dinâmico e como adicionar uma nova ferramenta.
  - Incluir instruções passo a passo para configurar o ambiente de desenvolvimento e executar o servidor.
  - *Estimativa: 8 horas*
  - *Dependências: 3.2*

- [ ] **3.4 Atualizar o `README.md` do projeto**
  - Adicionar uma nova seção ao `README.md` principal explicando a funcionalidade de integração com o Gemini CLI.
  - Incluir um guia de início rápido para os usuários, com exemplos de comandos.
  - Linkar para a documentação técnica detalhada.
  - *Estimativa: 2 horas*
  - *Dependências: 3.3*

- [ ] **3.5 Realizar a revisão final e demonstração**
  - Realizar uma revisão de código completa de todo o módulo do servidor MCP.
  - Preparar e realizar uma demonstração do fluxo completo para a equipe do projeto.
  - *Estimativa: 2 horas*
  - *Dependências: 3.4*

## Critérios de Aceitação

O projeto será considerado concluído quando:

- Todas as ferramentas definidas em `agent_tools` puderem ser invocadas com sucesso através de prompts no Gemini CLI.
- O servidor MCP estiver estvel, com logging implementado e tratamento de erros que previne crashes.
- A suíte de testes de integração cobrir todas as ferramentas expostas e passar consistentemente.
- A documentação (`GEMINI_CLI_MCP_INTEGRATION.md` e `README.md`) for clara, completa e suficiente para que um novo desenvolvedor possa configurar e estender o sistema.
- O fluxo de uso da meta-ferramenta `conductor.run_development_cycle` for validado de ponta a ponta via Gemini CLI.

## Riscos e Mitigações

-- **Risco 1: Complexidade Inesperada no Protocolo MCP**

- **Descrição:** A documentação do MCP pode ser ambígua ou a implementação prática pode ter nuances não documentadas.
- **Mitigação:** A **Fase 1 (PoC)** foi projetada especificamente para identificar e resolver esse risco no início do projeto. Se encontrarmos bloqueios, teremos tempo para ajustar a abordagem com baixo custo.

-- **Risco 2: Dificuldade na Adaptação das Ferramentas Existentes**

- **Descrição:** Algumas ferramentas em `agent_tools` podem ter sido escritas com acoplamento forte ou com interfaces de entrada/saída que não se traduzem facilmente para o formato JSON do MCP.
- **Mitigação:** Priorizar as ferramentas mais simples primeiro. Alocar tempo nas tarefas de integração (2.3, 2.4, 3.1) para refatoração. Definir um padrão claro de "adaptador" para encapsular a lógica da ferramenta, se necessário.

-- **Risco 3: Gerenciamento de Ferramentas de Longa Duração**

- **Descrição:** Ferramentas como `conductor.run_development_cycle` podem levar vários minutos para serem concluídas, podendo causar timeouts no cliente HTTP.
- **Mitigação:** Utilizar o framework assíncrono (FastAPI) para lidar com I/O de forma não bloqueante. Se os timeouts persistirem, a arquitetura pode ser estendida para suportar um padrão de execução assíncrona (retornar um `202 Accepted` com um ID de trabalho e um endpoint para consultar o status), embora isso esteja fora do escopo inicial.

-- **Risco 4: Inconsistência no Ambiente de Desenvolvimento**

- **Descrição:** Diferentes versões do Gemini CLI, Python ou dependências podem causar problemas de configuração.
- **Mitigação:** Fixar as versões das dependências no `pyproject.toml`. A documentação (tarefa 3.3) deve especificar as versões exatas das ferramentas necessárias e fornecer um guia de configuração detalhado.

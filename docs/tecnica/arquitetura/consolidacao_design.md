Com certeza. Como um Arquiteto de Software Sênior, preparei um documento de design técnico detalhado com base nos requisitos fornecidos, focando na clareza, manutenibilidade e escalabilidade da solução.

---

# Design Técnico

## Visão Geral

Este documento descreve o design técnico para a funcionalidade "Guia Unificado de Finalização do Projeto". A solução proposta consiste em uma arquitetura Cliente-Servidor, com um frontend reativo (Single-Page Application) que consome uma API RESTful para buscar e atualizar o estado das tarefas do projeto.

O objetivo é fornecer uma interface de usuário rápida e intuitiva, com atualizações de estado em tempo real, garantindo ao mesmo tempo que os dados sejam centralizados e persistidos em um banco de dados. A autenticação será garantida em nível de API para assegurar que apenas membros autorizados da equipe possam interagir com o guia.

A arquitetura desacoplada permite o desenvolvimento e a implantação independentes do frontend e do backend, além de facilitar a criação de testes em todas as camadas da aplicação.

## Arquitetura

Adotaremos uma **Arquitetura em Três Camadas (Three-Tier Architecture)**, que é um padrão bem estabelecido para aplicações web modernas.

1.  **Camada de Apresentação (Cliente):** Um frontend construído em **Vue.js**. Será responsável por toda a renderização da interface do usuário, gerenciamento do estado local e comunicação com a camada de aplicação via chamadas HTTP.
2.  **Camada de Aplicação (Servidor):** Um backend desenvolvido em **Python** (provavelmente usando um framework como Flask ou FastAPI), que exporá uma API RESTful. Esta camada conterá a lógica de negócio, processará as requisições, validará os dados e se comunicará com a camada de dados. Um middleware de autenticação protegerá os endpoints.
3.  **Camada de Dados (Banco de Dados):** Um banco de dados relacional (ex: PostgreSQL) para persistir as tarefas do projeto. A interação com o banco será abstraída por um ORM (Object-Relational Mapper) na camada de aplicação.

```mermaid
graph TD
    subgraph Browser
        A[Frontend - Vue.js]
        A -- Requisição HTTP (API Call) --> B
    end

    subgraph Servidor
        B[API Gateway / Router]
        B --> C{Authentication Middleware}
        C -- Permitido --> D[ProjectGuideController]
        D -- Interage com --> E[ProjectTask Model]
        E -- ORM --> F[Banco de Dados (ex: PostgreSQL)]
        D -- Resposta JSON --> B
    end

    B -- Resposta JSON --> A

    style A fill:#4FC08D,stroke:#333,stroke-width:2px
    style F fill:#336791,stroke:#333,stroke-width:2px
```
*Diagrama simplificado da arquitetura*

## Componentes

### Backend

1.  **Model: `ProjectTask.py`**
    *   **Responsabilidade:** Representar uma tarefa do projeto no sistema, mapeando diretamente a tabela do banco de dados (via ORM).
    *   **Atributos:**
        *   `id` (Integer, Primary Key)
        *   `description` (String)
        *   `category` (String, ex: 'Otimização', 'Análise')
        *   `is_critical` (Boolean)
        *   `is_completed` (Boolean, default: `false`)
        *   `created_at` / `updated_at` (Timestamps)

2.  **Controller: `ProjectGuideController.py`**
    *   **Responsabilidade:** Orquestrar a lógica de negócio para o guia do projeto.
    *   **Métodos Principais:**
        *   `get_all_tasks()`: Busca todas as tarefas no banco de dados através do modelo `ProjectTask` e as serializa em um formato adequado para a API. Também calcula o progresso geral (total vs. concluídas).
        *   `update_task_status(task_id, new_status)`: Recebe um ID de tarefa e o novo status. Valida a entrada, encontra a tarefa correspondente e atualiza seu status no banco de dados.

3.  **Rotas: `api.py`**
    *   **Responsabilidade:** Definir os endpoints da API e mapeá-los para os métodos do controller.
    *   **Endpoints:**
        *   `GET /api/guide/tasks`: Mapeado para `ProjectGuideController.get_all_tasks()`.
        *   `PATCH /api/guide/tasks/{task_id}`: Mapeado para `ProjectGuideController.update_task_status()`.

4.  **Middleware: `AuthenticationMiddleware.py`**
    *   **Responsabilidade:** Interceptar todas as requisições aos endpoints do guia. Validará o token de autenticação (ex: JWT) do usuário para garantir que ele pertence à equipe do projeto. Se a autenticação falhar, retornará um erro `401 Unauthorized` ou `403 Forbidden`.

5.  **Seed: `config/project_tasks_seed.json`**
    *   **Responsabilidade:** Arquivo de configuração contendo a lista inicial de tarefas a serem populadas no banco de dados durante a migração ou um processo de seeding, garantindo um estado inicial consistente.

### Frontend

1.  **View: `CompletionGuideView.vue`**
    *   **Responsabilidade:** Componente principal da página, orquestrando a exibição do guia.
    *   **Lógica:**
        *   No hook `onMounted`, chama o serviço `guideService` para buscar a lista de tarefas.
        *   Armazena a lista de tarefas e o progresso em seu estado local (`data`).
        *   Renderiza o indicador de progresso geral.
        *   Agrupa as tarefas por categoria ("Otimização" e "Análise") e renderiza as seções correspondentes.
        *   Itera sobre as tarefas de cada grupo, renderizando um componente `TaskItem` para cada uma.
        *   Implementa um método para tratar o evento de atualização de status emitido pelo `TaskItem`.

2.  **Component: `TaskItem.vue`**
    *   **Responsabilidade:** Exibir uma única tarefa.
    *   **Props:** Recebe um objeto `task` como propriedade.
    *   **Lógica:**
        *   Renderiza a descrição da tarefa.
        *   Exibe um checkbox vinculado ao status `is_completed` da tarefa.
        *   Aplica estilos condicionais para destacar tarefas críticas (`is_critical`).
        *   Aplica estilos para tarefas concluídas (ex: texto riscado).
        *   Quando o checkbox é clicado, emite um evento `@update-status` para o componente pai (`CompletionGuideView`), passando o ID da tarefa e o novo status.

3.  **Service: `guideService.js`**
    *   **Responsabilidade:** Abstrair a comunicação com a API do backend.
    *   **Métodos:**
        *   `fetchTasks()`: Envia uma requisição `GET` para `/api/guide/tasks` e retorna a promessa com os dados.
        *   `updateTaskStatus(taskId, isCompleted)`: Envia uma requisição `PATCH` para `/api/guide/tasks/{taskId}` com o payload `{ "is_completed": isCompleted }` e retorna a promessa.

## Interfaces

### API Endpoints

#### 1. Buscar Todas as Tarefas

*   **Endpoint:** `GET /api/guide/tasks`
*   **Descrição:** Retorna a lista completa de tarefas do projeto e um resumo do progresso.
*   **Autenticação:** Requerida.
*   **Resposta (200 OK):**
    ```json
    {
      "progress": {
        "completed": 5,
        "total": 20
      },
      "tasks": [
        {
          "id": 1,
          "description": "3.1 Implementar lógica do orquestrador",
          "category": "Otimização",
          "is_critical": true,
          "is_completed": false
        },
        {
          "id": 2,
          "description": "3.3 Criar SummaryProcessor avançado",
          "category": "Otimização",
          "is_critical": false,
          "is_completed": true
        },
        {
          "id": 3,
          "description": "8.1 Atualizar documentação do projeto",
          "category": "Análise",
          "is_critical": true,
          "is_completed": false
        }
      ]
    }
    ```

#### 2. Atualizar Status de uma Tarefa

*   **Endpoint:** `PATCH /api/guide/tasks/{task_id}`
*   **Descrição:** Atualiza o status (concluído/pendente) de uma tarefa específica.
*   **Autenticação:** Requerida.
*   **Parâmetro de URL:**
    *   `task_id` (Integer): O ID da tarefa a ser atualizada.
*   **Corpo da Requisição (Request Body):**
    ```json
    {
      "is_completed": true
    }
    ```
*   **Resposta (200 OK):** Retorna o objeto da tarefa atualizada.
    ```json
    {
      "id": 1,
      "description": "3.1 Implementar lógica do orquestrador",
      "category": "Otimização",
      "is_critical": true,
      "is_completed": true
    }
    ```
*   **Respostas de Erro:**
    *   `401 Unauthorized`: Usuário não autenticado.
    *   `404 Not Found`: `task_id` não encontrado.

## Fluxo de Dados

### Cenário: Marcar uma Tarefa como "Concluída"

1.  **Usuário:** Clica no checkbox ao lado de uma tarefa "Pendente" na interface.
2.  **Frontend (`TaskItem.vue`):** O evento de clique dispara uma função que emite o evento `@update-status` para o componente pai (`CompletionGuideView`), passando o ID da tarefa e o novo status (`true`).
3.  **Frontend (`CompletionGuideView.vue`):**
    a.  **Atualização Otimista:** Para atender ao requisito de performance (<500ms), o componente atualiza imediatamente o seu estado local, marcando a tarefa como concluída. A interface é re-renderizada, mostrando a tarefa com texto riscado.
    b.  **Chamada de API:** Em paralelo, o método que trata o evento invoca `guideService.updateTaskStatus(taskId, true)`.
4.  **Frontend (`guideService.js`):** Envia uma requisição `PATCH` para `/api/guide/tasks/{taskId}` com o payload `{ "is_completed": true }`.
5.  **Backend (Middleware):** A `AuthenticationMiddleware` intercepta a requisição, valida o token de autenticação e, se for válido, passa a requisição para o controller.
6.  **Backend (`ProjectGuideController`):** O método `update_task_status` é acionado. Ele valida o `task_id`, busca a tarefa no banco de dados e atualiza o campo `is_completed` para `true`.
7.  **Backend (Banco de Dados):** O registro da tarefa é efetivamente atualizado.
8.  **Backend (`ProjectGuideController`):** O controller retorna uma resposta `200 OK` com os dados da tarefa atualizada.
9.  **Frontend (`CompletionGuideView.vue`):**
    a.  **Sucesso:** A promessa da API é resolvida. O progresso geral (`X de Y tarefas`) é recalculado com base no estado atualizado. Nenhuma outra ação visual é necessária devido à atualização otimista.
    b.  **Falha:** Se a promessa da API for rejeitada (ex: erro de servidor), o componente reverte a atualização otimista (voltando a tarefa para o estado "Pendente") e exibe uma notificação de erro ao usuário.

## Considerações Técnicas

*   **Gerenciamento de Estado (Frontend):** Para esta funcionalidade, o estado pode ser gerenciado localmente no componente `CompletionGuideView.vue`, pois o escopo é limitado a esta página. O uso de uma biblioteca de gerenciamento de estado global (como Pinia/Vuex) não é necessário, evitando complexidade adicional.
*   **Performance:**
    *   A **Atualização Otimista (Optimistic UI Update)** no frontend é crucial para cumprir o requisito de atualização de interface em <500ms, proporcionando feedback visual imediato ao usuário.
    *   A carga inicial da página (`GET /api/guide/tasks`) deve ser rápida. Como o número de tarefas de um projeto é finito e relativamente pequeno, uma única requisição é performática o suficiente. Se a lista crescesse para centenas de itens, uma estratégia de paginação seria considerada.
*   **Segurança:** O `AuthenticationMiddleware` é o ponto central de controle de acesso. Ele deve ser rigorosamente aplicado a todas as rotas da API do guia para garantir que apenas usuários autorizados possam visualizar ou modificar os dados.
*   **Tratamento de Erros:** O `guideService.js` no frontend deve implementar blocos `try/catch` em suas chamadas de API para lidar com erros de rede ou respostas de erro do servidor (ex: 4xx, 5xx). A UI deve informar o usuário de forma clara quando uma operação falhar.
*   **Idempotência:** A operação `PATCH` para atualizar o status é idempotente. Chamar a mesma atualização várias vezes resultará no mesmo estado final, o que é um comportamento desejável.
*   **Estratégia de Testes:** O design suporta a estratégia de teste definida. Os componentes de backend (controller, modelo) podem ser testados unitariamente. A API pode ser testada em integração. Os componentes Vue podem ser testados unitariamente (renderização, emissão de eventos). E o fluxo completo pode ser validado com testes E2E.

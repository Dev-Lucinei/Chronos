# Relatório de Análise Completa do Projeto: Agent Tools Toolkit

**Data da Análise:** 26 de novembro de 2025

## Sumário Executivo

Este documento detalha a arquitetura e o fluxo de trabalho do projeto `agent-tools-toolkit`. A análise revelou um sistema multifacetado composto por uma biblioteca de ferramentas Python no núcleo, exposta através de múltiplos servidores de API (FastAPI e Flask), uma coleção de CLIs independentes e uma sofisticada interface de usuário web (React) que funciona como um IDE no navegador. A arquitetura é modular, com uma clara separação entre a lógica das ferramentas, a camada de API e a interface do usuário.

---

## Fase 1: Descoberta e Mapeamento Estrutural

*   **Tipo de Projeto:** É um toolkit de ferramentas para desenvolvedores chamado **`agent-tools-toolkit`**, construído em Python (>=3.10). A descrição indica um forte foco em ferramentas CLI e automação com IA generativa.

*   **Componente de Backend/API:** O projeto utiliza dois frameworks web: **FastAPI** (com `uvicorn`) e **Flask**. Isso sugere a existência de um ou mais servidores de API para expor funcionalidades via HTTP.

*   **Componente de Frontend:** A análise inicial não revelou um frontend Javascript tradicional no nível raiz do projeto. A interface com o usuário parecia ser primariamente via API e CLI.

*   **Componente de CLI:** A descrição do projeto e a presença de bibliotecas como `click` e `rich` confirmam que o projeto oferece uma Interface de Linha de Comando (CLI).

*   **Módulos Principais:** O código-fonte está organizado no diretório `src/`, com os pacotes principais sendo `agent_tools` e `mcp_server`.

*   **Capacidades Adicionais Notáveis:**
    *   **IA Generativa:** Integração com `google-generativeai`.
    *   **Análise Semântica:** Uso de `nltk` e `scikit-learn` para processamento de linguagem natural.
    *   **Testes Automatizados:** O projeto utiliza `pytest` para testes, indicando uma boa prática de qualidade de código.

---

## Fase 2: Análise do Backend e Endpoints de API

O projeto possui **três servidores de API distintos**, cada um com um propósito diferente.

#### **Servidor 1: GUI Backend (Flask)**
*   **Arquivo:** `src/agent_tools/gui/app.py`
*   **Framework:** Flask
*   **Propósito:** Atua como um backend para uma interface gráfica (GUI) baseada na web, servindo arquivos estáticos e fornecendo uma API para interagir com as ferramentas do `agent-tools`.
*   **Principais Endpoints:**
    *   `GET /api/tools`: Lista todas as ferramentas disponíveis.
    *   `POST /api/execute/<tool_id>`: Executa uma ferramenta específica.
    *   `GET /api/history`: Retorna o histórico de execuções da sessão.

#### **Servidor 2: IDE Backend (FastAPI)**
*   **Arquivo Principal:** `src/backend/main.py`
*   **Framework:** FastAPI
*   **Propósito:** O servidor principal, projetado como backend de um ambiente de desenvolvimento integrado (IDE). Expõe funcionalidades complexas como manipulação de sistema de arquivos, busca e execução de ferramentas via um protocolo chamado MCP.
*   **Principais Endpoints (Agrupados por Módulo):**
    *   **FileSystem (`/api/fs`):** `GET /list`, `GET /content`, `POST /save`.
    *   **MCP (`/api/mcp`):** `GET /tools`, `POST /execute` (implementa o "Model Context Protocol").
    *   **Performance (`/api/performance`):** Endpoints para testes de stress e monitoramento de saúde.
    *   **Search (`/api/search`):** `GET /` (para buscar texto dentro dos arquivos do projeto).

#### **Servidor 3: MCP Server (FastAPI)**
*   **Arquivo:** `src/mcp_server/main.py`
*   **Framework:** FastAPI
*   **Propósito:** Um servidor leve e especializado cuja única função é descobrir e expor as ferramentas do projeto via API. Parece ser uma implementação mais antiga ou alternativa do que já é fornecido pelo "IDE Backend".

---

## Fase 3: Análise da Interface de Linha de Comando (CLI)

*   **Tecnologia:** A CLI do projeto é construída utilizando a biblioteca padrão do Python, `argparse`.

*   **Arquitetura:** O projeto **não possui uma CLI unificada**. Em vez disso, ele oferece uma **coleção de scripts independentes**, cada um servindo como uma ferramenta específica com seu próprio conjunto de argumentos.

*   **Exemplos de Scripts:**
    1.  **`scripts/find_duplicates.py`**: Ferramenta para encontrar e analisar arquivos duplicados.
        *   **Uso:** `python scripts/find_duplicates.py --root <caminho>`
    2.  **`src/agent_tools/smart_commit_tool/__main__.py`**: Ferramenta avançada que analisa as mudanças no Git, agrupa-as, gera mensagens de commit e executa os commits.
        *   **Uso:** `python -m src.agent_tools.smart_commit_tool [--repo <caminho>] [--dry-run]`

*   **Fluxo Geral:** Cada script define seus próprios argumentos com `argparse` e é executado diretamente da linha de comando, protegido por um bloco `if __name__ == "__main__":`.

---

## Fase 4: Análise do Frontend e Interface do Usuário

*   **Tecnologia:** O frontend é uma **Single-Page Application (SPA)** construída com **React** e o sistema de build **Vite**, localizada em `src/agent_tools/gui/frontend`.

*   **Arquitetura e Funcionalidades:** A interface é uma aplicação web que emula um ambiente de desenvolvimento (IDE) no navegador.
    *   **Edição de Código:** Utiliza o **Monaco Editor** (o motor do VS Code).
    *   **Terminal Integrado:** Utiliza **Xterm.js** para oferecer um terminal no navegador.
    *   **Painéis Interativos:** A estrutura de componentes (`ChatPanel`, `Editor`, `SidePanel`) sugere uma interface com múltiplos painéis, similar a um IDE moderno.

*   **Comunicação com o Backend:** O frontend interage primariamente com o **Servidor 2: IDE Backend (FastAPI)**, utilizando endpoints como `/api/tools` e `/api/mcp/execute` para listar e executar as ferramentas de IA.

---

## Fase 5: Análise de Fluxo de Módulos e Dependências Internas

A análise das mais de 1000 declarações de `import` revela uma arquitetura modular com centros de lógica bem definidos.

#### **Módulos Centrais (Hubs)**

1.  **`agent_tools.api.gemini_api`**: Ponto central para toda a comunicação com a API do Google Gemini. É o coração da capacidade de IA do projeto.
2.  **`backend.mcp.schema` e `agent_tools.conversation.models`**: Definem as estruturas de dados (Pydantic, Dataclasses) usadas em todo o sistema para garantir consistência.
3.  **`backend.mcp.adapters`**: Atua como uma "ponte" entre a camada de API do `backend` e a lógica das ferramentas definidas em `agent_tools`.
4.  **`agent_tools.utils.*`**: Módulos utilitários para tarefas comuns como manipulação de arquivos, UI e cache.

#### **Diagrama de Dependências (Simplificado)**

```mermaid
graph TD
    subgraph Frontend
        A[React UI]
    end

    subgraph Backend_IDE [Servidor Principal (FastAPI)]
        B[API Routers <br> /src/backend/api]
        C[MCP Adapters <br> /src/backend/mcp/adapters]
        D[Serviços <br> /src/backend/services]
    end

    subgraph Core_Logic [Lógica Principal]
        E[Ferramentas <br> /src/agent_tools/tools]
        F[Metodologias <br> /src/agent_tools/methodology]
        G[Smart Commit <br> /src/agent_tools/smart_commit_tool]
        H[Análise de Código <br> /src/agent_tools/documentation]
    end

    subgraph Shared_Services [Serviços Compartilhados]
        I[Gemini API <br> /src/agent_tools/api/gemini_api]
        J[Modelos de Dados <br> /src/backend/mcp/schema]
        K[Utilitários <br> /src/agent_tools/utils]
    end

    A -- HTTP Request --> B
    B --> C
    B --> D
    C --> E
    C --> F
    E -- Usa --> I
    F -- Usa --> I
    G -- Usa --> I
    E -- Usa --> K
    F -- Usa --> K
    H -- Usa --> K
    B -- Usa --> J
    C -- Usa --> J
```

# 🚀 Guia de Implementação: Integração MCP com Gemini-CLI

## 🎯 Visão Geral
Este guia detalha o processo de implementação da integração das ferramentas do projeto `agent_tools` com o Gemini-CLI, utilizando Servidores Model Context Protocol (MCP). Ele aborda a criação do servidor MCP, a exposição das ferramentas e a configuração do Gemini-CLI para garantir uma integração funcional e robusta.

## 🏗️ Arquitetura da Solução MCP

### Servidor MCP (`src/agent_tools/mcp_server.py`)
Será um servidor HTTP em Python (utilizando um framework como Flask ou FastAPI) responsável por:
*   **Descoberta de Ferramentas:** Responder a requisições do Gemini-CLI para listar as ferramentas disponíveis, seus metadados (nome, descrição, parâmetros).
*   **Execução de Ferramentas:** Receber requisições do Gemini-CLI para executar ferramentas específicas, roteando a chamada para a função Python correspondente no `agent_tools`.
*   **Tratamento de Erros:** Capturar e reportar erros de execução das ferramentas de volta ao Gemini-CLI.

### Definição de Ferramentas
As ferramentas do `agent_tools` serão registradas no servidor MCP. Seus metadados serão extraídos (docstrings para descrição, assinaturas para parâmetros) e formatados conforme o schema esperado pelo MCP.

### Configuração do Gemini CLI
O arquivo `~/.gemini/settings.json` será atualizado para incluir a URL do servidor MCP, permitindo que o Gemini CLI o descubra automaticamente.

## 📦 Componentes Principais Envolvidos na Implementação

### 1. Criação do Servidor MCP
*   **Framework:** Seleção de um framework web Python (ex: Flask, FastAPI) para construir o servidor.
*   **Estrutura:** Definição da estrutura de diretórios para o servidor MCP dentro de `src/agent_tools/`.
*   **Endpoints:** Implementação dos endpoints `/tools` (para descoberta) e `/execute` (para execução de ferramentas).

### 2. Registro e Adaptação das Ferramentas
*   **Introspecção:** Lógica para inspecionar as funções Python do `agent_tools` e extrair seus metadados.
*   **Serialização:** Conversão dos metadados das ferramentas para o formato JSON esperado pelo MCP.
*   **Roteamento:** Mapeamento entre os nomes das ferramentas recebidos pelo MCP e as funções Python reais.

### 3. Configuração e Teste
*   **`settings.json`:** Atualização programática ou manual do arquivo de configuração do Gemini CLI.
*   **Testes de Integração:** Desenvolvimento de testes que validem a comunicação entre o Gemini CLI, o servidor MCP e as ferramentas do `agent_tools`.

## 🚀 Passos de Implementação

1.  **Configurar Ambiente:** Instalar dependências do framework web (ex: `pip install flask`).
2.  **Desenvolver Servidor MCP Básico:** Criar `src/agent_tools/mcp_server.py` com endpoints `/tools` e `/execute` mínimos.
3.  **Expor Ferramenta de Teste:** Integrar uma ferramenta simples (ex: uma função `echo`) ao servidor MCP e testar via Gemini CLI.
4.  **Refatorar Registro de Ferramentas:** Implementar lógica para carregar e registrar dinamicamente todas as ferramentas do `agent_tools` no servidor MCP.
5.  **Implementar Roteamento:** Conectar as chamadas do MCP às funções Python reais das ferramentas.
6.  **Tratamento de Erros:** Adicionar tratamento robusto de erros no servidor MCP.
7.  **Testes Abrangentes:** Desenvolver e executar testes de integração para todas as ferramentas via MCP.
8.  **Documentação:** Finalizar a documentação técnica e atualizar o `README.md`.

## 📈 Viabilidade e Desafios

*   **Viabilidade:** A abordagem MCP é a única oficialmente suportada e, portanto, a mais viável a longo prazo. Requer um esforço inicial maior, mas oferece uma integração mais estável e escalável.
*   **Desafios:**
    *   Curva de aprendizado do protocolo MCP e do framework web.
    *   Gerenciamento do ciclo de vida do servidor MCP (iniciar, parar, monitorar).
    *   Serialização e desserialização de parâmetros complexos entre o Gemini CLI, o servidor MCP e as funções Python.
    *   Tratamento de segurança e autenticação para o servidor MCP.

## ⚠️ Riscos e Mitigações

*   **Risco:** Dificuldade em depurar a comunicação entre o Gemini CLI e o servidor MCP.
    *   **Mitigação:** Implementar logging detalhado no servidor MCP e usar ferramentas de depuração de rede.
*   **Risco:** Problemas de performance devido à camada adicional do servidor MCP.
    *   **Mitigação:** Otimizar o servidor MCP, usar frameworks web eficientes e considerar caching.


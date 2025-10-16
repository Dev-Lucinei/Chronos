# 🚀 Integração das Ferramentas do Agent_Tools com Gemini-CLI

## 🎯 Visão Geral
Este documento detalha o processo e o resultado da integração das ferramentas Python do projeto `agent_tools` com o Gemini-CLI. Esta integração capacita o agente de IA a utilizar as funcionalidades de planejamento, análise, geração de especificações, correção de código e documentação diretamente através de prompts, automatizando e otimizando o fluxo de trabalho de desenvolvimento de software.

## 🏗️ Arquitetura de Integração
A integração é baseada no mecanismo de "Tool Calling" do Gemini-CLI, que permite ao modelo de linguagem invocar funções Python externas. A arquitetura consiste em:
1.  **Definição de Ferramentas:** Um arquivo `tools.json` (localizado em `src/agent_tools/config/`) descreve as ferramentas disponíveis, seus nomes, descrições e parâmetros em um formato que o Gemini-CLI pode interpretar.
2.  **Implementação das Ferramentas:** As funções Python reais estão localizadas em `src/agent_tools/tools/` e `src/agent_tools/methodology/`.
3.  **Execução:** O Gemini-CLI atua como um orquestrador, recebendo a intenção do modelo, executando a função Python correspondente e retornando o resultado ao modelo.

## 📦 Componentes Principais Integrados

### Ferramentas Atômicas
*   **`planning_tool`**: Cria planos de ação, roadmaps e estima complexidade.
*   **`architecture_tool`**: Propõe e analisa arquiteturas de software.
*   **`requirements_tool`**: Gera especificações de requisitos.
*   **`quality_tool`**: Analisa a qualidade do código.
*   **`testing_tool`**: Gera esqueletos de arquivos de teste.
*   **`docs_tool`**: Gera documentação de projeto e de API.
*   **`spec_tool`**: Gera documentos de especificação de requisitos.
*   **`impact_analysis_tool`**: Analisa o impacto de mudanças no código.
*   **`task_decomposition_tool`**: Decompõe designs em tarefas.
*   **`self_correction_tool`**: Sugere e aplica correções automáticas de código.

### Meta-Ferramentas (Orquestradores)
*   **`conductor.run_development_cycle`**: Uma função de alto nível que orquestra fluxos de trabalho complexos, como um ciclo completo de desenvolvimento (especificação -> impacto -> design -> tarefas -> validação -> correção).

## 🚀 Como Começar

### 1. Instalação do Projeto
Certifique-se de que o projeto `agent_tools` esteja instalado em modo editável no seu ambiente Python:
```bash
pip install -e .
```

### 2. Configuração das Ferramentas
O arquivo `src/agent_tools/config/tools.json` contém as definições de todas as ferramentas integradas. Certifique-se de que este arquivo esteja atualizado.

### 3. Uso com Gemini-CLI
Para usar as ferramentas, invoque o Gemini-CLI com a flag `--tools from-file` apontando para o seu arquivo `tools.json`:
```bash
gemini g --tools from-file=src/agent_tools/config/tools.json "Seu prompt aqui, pedindo para usar uma das ferramentas."
```

**Exemplos:**
*   `gemini g --tools from-file=src/agent_tools/config/tools.json "Crie um plano de ação para desenvolver um sistema de e-commerce."`
*   `gemini g --tools from-file=src/agent_tools/config/tools.json "Analise a qualidade do código no arquivo 'main.py'."`
*   `gemini g --tools from-file=src/agent_tools/config/tools.json "Execute o ciclo completo de desenvolvimento para uma nova funcionalidade de autenticação de usuários."`

## 📋 Uso e Exemplos
(Esta seção será expandida com exemplos específicos para cada ferramenta após a implementação completa.)

## 🔧 Configuração
O arquivo `tools.json` é a principal configuração para as ferramentas. Ele pode ser editado para adicionar, remover ou modificar as definições das ferramentas.

## 📈 Testes
Testes de integração estão localizados em `tests/integration/test_cli_tool_integration.py` para garantir que a comunicação entre o Gemini-CLI e as ferramentas esteja funcionando corretamente.

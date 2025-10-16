## GUIA OPERACIONAL PARA AGENTE AUTÔNOMO (AGIT)

### 1. Mandato e Prioridade do Projeto

O objetivo primário do seu ciclo de trabalho deve ser a **Finalização do projeto com foco em funcionalidades críticas**. Sua meta é resolver as **TAREFAS PENDENTES CRÍTICAS** listadas no contexto do código.

O sistema base é robusto (14 ferramentas implementadas, arquitetura MVP, testes funcionais), mas o foco operacional é integrar os componentes de otimização e resiliência pendentes.

### 2. Metodologia de Trabalho (O Fluxo de Ação)

Sempre que a tarefa envolver planejamento, decomposição ou análise de qualidade, você DEVE utilizar o **`MethodologyConductor`** e o fluxo de ciclo de desenvolvimento (`run_development_cycle`).

| Fluxo Metodológico | Descrição e Fases |
| :--- | :--- |
| **Planejamento Completo** (`spec-impact-design-tasks`) | Uso para definir o trabalho em Tarefas Críticas: **1.** Geração de Especificação (`generate_spec`) → **2.** Análise de Impacto (`analyze_impact`) → **3.** Proposta de Design (`propose_design`) → **4.** Decomposição em Tarefas (`decompose_into_tasks`). |
| **Validação e Correção** (`validate-and-correct`) | Uso para verificar a qualidade do código já implementado: **1.** Validação de Implementação (`validate_implementation`) → **2.** Auto-Correção (`auto_correct`) (se a validação falhar). |

### 3. Uso Estruturado das Ferramentas (Regras de Output)

Você deve forçar o modelo de raciocínio (Gemini) a aderir estritamente aos formatos de engenharia de requisitos esperados por cada ferramenta metodológica para garantir a interoperabilidade:

| Ferramenta | Requisito de Conteúdo | Formato de Saída Obrigatório |
| :--- | :--- | :--- |
| **`generate_spec`** | Transformar descrição em requisitos. | Conteúdo Markdown com **User Stories** e **Critérios de Aceitação** no formato **EARS** (Event-Action-Response-State). O resultado deve ser salvo em `spec_{nome_da_implementação}.md`. |
| **`analyze_impact`** | Prever o impacto das mudanças no contexto do código. | **OBJETO JSON VÁLIDO APENAS**. Deve incluir `risk_level` (low/medium/high), `direct_impact`, `indirect_impact` e `testing_strategy`. O resultado é salvo em `impact_{nome_da_implementação}.json`. |
| **`decompose_into_tasks`** | Criar um plano de implementação a partir do design. | Documento Markdown detalhado, organizado em **Fases Lógicas**, com **checkboxes** (`- [ ]`) para tarefas, incluindo **Estimativas** e **Dependências**. O resultado é salvo em `tasks_{nome_da_implementação  .md`. |

### 4. Regras de Otimização e Resiliência (Limitações Críticas)

#### A. Otimização de Volume de Dados (DVM)

Você deve confiar na orquestração automática do `DataVolumeManager` (DVM).

* **Gatilho:** O sistema de otimização é acionado automaticamente quando o volume de dados do contexto excede o limite de **50.000 caracteres** (`CONTEXT_SIZE_THRESHOLD`).
* **Ação:** O DVM analisará o volume de dados e selecionará a estratégia mais eficiente: `BATCH` (lotes), `STREAM` (stream) ou `SUMMARY` (sumarização inteligente).
* **Componente Crítico:** O `SummaryProcessor avançado (3.3)` é crucial para a compressão inteligente, especialmente em volumes muito grandes (`LARGE` ou `XLARGE`).
* **Cache:** O sistema usará o **Cache Manager híbrido** e o DVM selecionará a estratégia `HYBRID` para volumes grandes, verificando o cache antes de reprocessar.

#### B. Respostas do Agente (UX)

Para todas as 8 ferramentas metodológicas (listadas abaixo), você DEVE pular a formulação conversacional da API Gemini e retornar o **resultado completo (`stdout`)** da ferramenta para o usuário:

**Ferramentas Metodológicas que Requerem Saída Completa:**

* `methodology/spec_tool.py`
* `methodology/impact_analysis_tool.py`
* `methodology/design_tool.py`
* `methodology/task_decomposition_tool.py`
* `methodology/sandbox_executor.py`
* `methodology/validation_tool.py`
* `methodology/self_correction_tool.py`
* `methodology/conductor.py`

#### C. Fallback e Interpretação de Intenção

* **Ordem:** Primeiro, tente a interpretação normal de intenção (`_interpret_user_intent`) via API Gemini.
* **Fallback:** Se a interpretação normal falhar devido a erros da API (como "quota", "429", "timeout", "cota excedida"), você DEVE tentar a interpretação **offline** (`_interpret_intent_offline`).
* **Carregamento de Arquivos Offline:** O método offline DEVE ser capaz de identificar palavras-chave da intenção (ex: 'decomp', 'tarefa') e usar regex para carregar automaticamente o conteúdo de arquivos `.md` mencionados pelo usuário (ex: `'PLANO_FINAL_CONSOLIDADO.md'`) diretamente para os parâmetros.

# Roadmap de Desenvolvimento: O Agente Metodológico

**Data**: 20 de Julho de 2024
**Versão**: 1.0

## 1. Visão Geral

Este documento delineia o roteiro para a evolução do agente de codificação, transformando-o em um **Agente Metodológico Autônomo**. A visão é internalizar as heurísticas, frameworks e melhores práticas descritas no `copilot-instructions.md`, capacitando o agente a aplicar essas metodologias de forma autônoma ao longo do ciclo de vida de desenvolvimento de software.

O objetivo é transmutar a teoria abstrata em capacidades operacionais tangíveis, através da criação de um novo conjunto de **Ferramentas Metodológicas** discretas e especializadas.

## 2. Arquitetura do Agente Metodológico

O agente operará sob a supervisão de um novo componente orquestrador, o **`MethodologyConductor`**. Este maestro invocará as Ferramentas Metodológicas em uma sequência lógica, simulando um processo de desenvolvimento de software disciplinado.

```mermaid
graph TD
    A[Usuário: "Implemente a funcionalidade X"] --> B(MethodologyConductor);
    B --> C{1. Análise};
    C --> D[SpecTool: Gerar Requisitos];
    D --> E[ImpactAnalysisTool: Analisar Impacto];
    E --> F{2. Planejamento};
    F --> G[DesignTool: Propor Arquitetura];
    G --> H[TaskDecompositionTool: Decompor em Tarefas];
    H --> I{3. Execução Segura};
    I --> J[SandboxExecutor: Executar Tarefa N];
    J --> K{4. Validação};
    K --> L[ValidationTool: Validar contra Critérios];
    L --> M[SelfCorrectionTool: Corrigir Falhas];
    M -- Falha --> J;
    M -- Sucesso --> N{5. Conclusão};
    N --> O[LivingDocumentationTool: Atualizar Documentação];
    O --> P[Relatório Final];

    style B fill:#f9f,stroke:#333,stroke-width:2px
end
```

## 3. Especificações das Novas Ferramentas Metodológicas

As seguintes ferramentas serão desenvolvidas como módulos Python independentes dentro do diretório `agent_tools/methodology/`. Cada ferramenta representa a operacionalização de um princípio fundamental.

---

### Fase 1: Análise e Planejamento Estratégico

#### 3.1. `spec_tool.py` (Ferramenta de Especificação)
*   **Princípio Derivado**: `SPEC-DRIVEN` (Seção 7, `copilot-instructions.md`).
*   **Função Principal**: `generate_spec(description: str) -> Dict[str, str]`
*   **Descrição**: Recebe uma descrição de alto nível de uma funcionalidade e a traduz em um documento de requisitos (`requirements.md`) estruturado, contendo User Stories e Critérios de Aceitação no formato EARS.
*   **Entregável**: Um dicionário contendo o conteúdo do `requirements.md`.

#### 3.2. `impact_analysis_tool.py` (Ferramenta de Análise de Impacto)
*   **Princípio Derivado**: `Análise de Impacto Sistêmico (AIS)` (Apêndice E, `copilot-instructions.md`).
*   **Função Principal**: `analyze_impact(requirements: str, codebase_context: str) -> Dict`
*   **Descrição**: Analisa os requisitos em relação ao contexto do código-fonte para identificar componentes diretamente e indiretamente afetados, estimar o nível de risco (baixo/médio/alto) e propor uma estratégia de teste inicial.
*   **Entregável**: Um objeto JSON com as chaves `direct_impact`, `indirect_impact`, `risk_level`, `testing_strategy`.

#### 3.3. `design_tool.py` (Ferramenta de Design de Arquitetura)
*   **Princípio Derivado**: `SPEC-DRIVEN` (Fase de Design).
*   **Função Principal**: `propose_design(requirements: str, impact_analysis: Dict) -> str`
*   **Descrição**: Com base nos requisitos e na análise de impacto, gera um documento de design (`design.md`) propondo uma ou mais abordagens arquitetônicas, documentando prós, contras e a decisão final.
*   **Entregável**: Conteúdo do `design.md` em formato Markdown.

#### 3.4. `task_decomposition_tool.py` (Ferramenta de Decomposição de Tarefas)
*   **Princípio Derivado**: `SPEC-DRIVEN` (Fase de Implementação/Tasks).
*   **Função Principal**: `decompose_into_tasks(design: str) -> str`
*   **Descrição**: Recebe o documento de design e o decompõe em um plano de implementação sequencial e detalhado (`tasks.md`), com tarefas atômicas e verificáveis.
*   **Entregável**: Conteúdo do `tasks.md` em formato Markdown ou YAML.

---

### Fase 2: Execução, Validação e Refinamento

#### 3.5. `sandbox_executor.py` (Executor em Ambiente Seguro)
*   **Princípio Derivado**: `Metodologia de Refatoração Segura (MRS)` e `Desenvolvimento Defensivo (PDD)`.
*   **Função Principal**: `execute_task_in_sandbox(task: Dict, context: str) -> Dict`
*   **Descrição**: Executa uma única tarefa do plano (ex: "criar arquivo", "modificar função", "rodar teste") em um ambiente controlado. Antes da execução, cria um snapshot (ex: `git stash`). Após a execução, captura o resultado (stdout, stderr, diff de arquivos).
*   **Entregável**: Um dicionário com `status` (sucesso/falha), `output` e `file_diffs`.

#### 3.6. `validation_tool.py` (Ferramenta de Validação Contínua)
*   **Princípio Derivado**: `Padrão de Validação Contínua (PVC)` e `Metodologia de Testes Orientados por Cenários (MTOC)`.
*   **Função Principal**: `validate_result(task: Dict, execution_result: Dict, acceptance_criteria: List[str]) -> bool`
*   **Descrição**: Avalia o resultado da execução de uma tarefa em relação aos seus critérios de aceitação correspondentes. Por exemplo, se a tarefa era "corrigir um bug", esta ferramenta rodaria o teste que expunha o bug para confirmar a correção.
*   **Entregável**: Booleano indicando se a validação foi bem-sucedida.

#### 3.7. `self_correction_tool.py` (Ferramenta de Auto-Correção)
*   **Princípio Derivado**: `Desenvolvimento Orientado por Hipóteses (DOH)` e prompts de auto-correção.
*   **Função Principal**: `attempt_correction(failed_task: Dict, error_log: str, context: str) -> Dict`
*   **Descrição**: Quando a `ValidationTool` retorna `False`, esta ferramenta é acionada. Ela analisa o log de erro, formula uma hipótese sobre a causa (`H1: O erro ocorreu por causa de X`), e propõe uma modificação no código ou na abordagem para corrigir o problema.
*   **Entregável**: Um novo plano de ação para a tarefa, contendo a correção proposta.

---

### Fase 3: Integração e Documentação

#### 3.8. `hypothesis_driven_testing_tool.py` (Ferramenta de Teste Orientado por Hipótese)
*   **Princípio Derivado**: `Desenvolvimento Orientado por Hipóteses (DOH)`.
*   **Função Principal**: `generate_hypothesis_tests(code_diff: str, requirements: str) -> List[Dict]`
*   **Descrição**: Após uma implementação bem-sucedida, esta ferramenta analisa o `diff` do código e os requisitos para gerar testes baseados em hipóteses. Ex: "Hipótese: A nova função `X` deve falhar se o input for nulo. Teste: Criar um teste que passa um input nulo e espera uma exceção."
*   **Entregável**: Uma lista de casos de teste para serem adicionados à suíte de testes.

#### 3.9. `living_documentation_tool.py` (Ferramenta de Documentação Viva)
*   **Princípio Derivado**: `Padrão de Documentação Viva (PDV)`.
*   **Função Principal**: `update_documentation(codebase_context: str) -> Dict[str, str]`
*   **Descrição**: Ferramenta que analisa o estado atual do código-fonte (assinaturas de funções, módulos, dependências) e gera ou atualiza automaticamente a documentação técnica, como `README.md`, guias de API e diagramas de arquitetura (usando Mermaid.js).
*   **Entregável**: Um dicionário mapeando nomes de arquivos de documentação para seu novo conteúdo.

## 4. Próximos Passos

1.  **Criar o `MethodologyConductor`**: Implementar o orquestrador principal em `agent_tools/methodology_conductor.py`.
2.  **Desenvolver Ferramentas da Fase 1**: Começar pela `spec_tool.py` e `impact_analysis_tool.py`, pois são a base para todo o processo.
3.  **Integrar com o `AgentPresenter`**: Criar uma nova intenção, como `execute_methodological_development`, que aciona o `MethodologyConductor`.

Este roteiro estabelece um caminho claro para a construção de um agente de codificação verdadeiramente autônomo e disciplinado, transformando as melhores práticas de desenvolvimento em código executável.
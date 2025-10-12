# Design Técnico: MethodologyConductor e Contrato de API Interno

**Data**: 20 de Julho de 2024
**Versão**: 1.0
**Tarefas do Plano de Ação**: T2.1, T2.2

## 1. Visão Geral

Este documento descreve a arquitetura de alto nível do `MethodologyConductor` e especifica o contrato de API interno para as Ferramentas Metodológicas. Ele serve como o guia técnico para a implementação do Agente Metodológico, conforme delineado no `METHODOLOGICAL_AGENT_ROADMAP.md`.

---

## 2. Arquitetura do `MethodologyConductor` (T2.1)

O `MethodologyConductor` é o componente orquestrador central. Ele atua como uma máquina de estados finitos, guiando o processo de desenvolvimento através de fases lógicas e invocando as ferramentas apropriadas em cada etapa.

### 2.1. Responsabilidades

- **Orquestração do Fluxo**: Invocar as Ferramentas Metodológicas na sequência correta, conforme definido no `METHODOLOGICAL_AGENT_ROADMAP.md`.
- **Gestão de Estado**: Manter o estado atual do ciclo de desenvolvimento, incluindo a fase atual, a tarefa em execução e os artefatos gerados (requisitos, design, etc.).
- **Tratamento de Resultados**: Processar os resultados (sucesso ou falha) de cada ferramenta.
- **Lógica de Decisão**: Com base no resultado de uma ferramenta, decidir qual será a próxima a ser chamada (ex: em caso de falha na validação, chamar a `SelfCorrectionTool`).
- **Interface**: Servir como a ponte entre o `AgentPresenter` (que lida com a interação do usuário) e o conjunto de ferramentas metodológicas.

### 2.2. Máquina de Estados

O `MethodologyConductor` opera com base na seguinte máquina de estados. Cada estado corresponde a uma etapa do processo de desenvolvimento.

```mermaid
stateDiagram-v2
    direction LR

    [*] --> IDLE
    IDLE --> ANALYZING: start_development(request)

    state ANALYZING_PHASE {
        direction LR
        ANALYZING: Gerando Requisitos (SpecTool)
        ANALYZING --> IMPACT_ANALYSIS: on_spec_success
        IMPACT_ANALYSIS: Analisando Impacto (ImpactAnalysisTool)
    }
    IMPACT_ANALYSIS --> PLANNING_PHASE: on_impact_analysis_success

    state PLANNING_PHASE {
        direction LR
        PLANNING: Propondo Design (DesignTool)
        PLANNING --> TASK_DECOMPOSITION: on_design_success
        TASK_DECOMPOSITION: Decompondo Tarefas (TaskDecompositionTool)
    }
    TASK_DECOMPOSITION --> EXECUTING: on_plan_success

    state EXECUTION_CYCLE {
        EXECUTING: Executando Tarefa (SandboxExecutor)
        EXECUTING --> VALIDATING: on_execution_success
        EXECUTING --> FAILED: on_execution_error

        VALIDATING: Validando Resultado (ValidationTool)
        VALIDATING --> EXECUTING: on_validation_success (próxima tarefa)
        VALIDATING --> CORRECTING: on_validation_failure

        CORRECTING: Tentando Correção (SelfCorrectionTool)
        CORRECTING --> EXECUTING: on_correction_proposed
        CORRECTING --> FAILED: on_correction_failed
    }

    EXECUTING --> DOCUMENTING: on_all_tasks_completed
    DOCUMENTING: Atualizando Documentação (LivingDocumentationTool)
    DOCUMENTING --> FINISHED

    FAILED --> [*]
    FINISHED --> [*]
```

### 2.3. Tratamento de Falhas

- **Falha de Ferramenta**: Se uma ferramenta (ex: `SpecTool`) falhar em sua execução (ex: erro de API), o `MethodologyConductor` entrará no estado `FAILED` e reportará o erro detalhado ao `AgentPresenter`.
- **Falha de Validação**: Se a `ValidationTool` indicar que uma tarefa não atendeu aos critérios, o estado muda para `CORRECTING`.
- **Ciclo de Correção**: A `SelfCorrectionTool` é invocada. Se ela propuser uma nova abordagem, o estado volta para `EXECUTING` para tentar a nova abordagem.
- **Limite de Tentativas**: Haverá um limite configurável (ex: 3 tentativas) para o ciclo de correção de uma mesma tarefa. Se o limite for excedido, o estado muda para `FAILED`.

---

## 3. Contrato de API Interno das Ferramentas (T2.2)

A seguir estão as assinaturas de função e os schemas de dados esperados para cada Ferramenta Metodológica. Todas as ferramentas serão implementadas como funções Python com type hints, recebendo e retornando dicionários ou tipos primitivos para fácil serialização (JSON).

### 3.1. `spec_tool.py`
```python
def generate_spec(description: str) -> Dict[str, str]:
    """
    Input:
        description: Descrição em linguagem natural da funcionalidade.
    Output:
        Um dicionário com uma única chave "requirements_content" contendo
        o conteúdo do `requirements.md` gerado.
        Ex: {"requirements_content": "# Requisitos\n..."}
    """
```

### 3.2. `impact_analysis_tool.py`
```python
def analyze_impact(requirements_content: str, codebase_context: str) -> Dict[str, Any]:
    """
    Input:
        requirements_content: Conteúdo do `requirements.md`.
        codebase_context: String contendo a estrutura e/ou código relevante do projeto.
    Output:
        Um dicionário estruturado.
        Ex: {
            "direct_impact": ["file1.py", "moduleA/classB.py"],
            "indirect_impact": ["tests/test_file1.py"],
            "risk_level": "medium",
            "testing_strategy": "Criar testes de integração para o fluxo X e Y."
        }
    """
```

### 3.3. `design_tool.py`
```python
def propose_design(requirements_content: str, impact_analysis: Dict[str, Any]) -> Dict[str, str]:
    """
    Input:
        requirements_content: Conteúdo do `requirements.md`.
        impact_analysis: O dicionário retornado pela `impact_analysis_tool`.
    Output:
        Um dicionário com a chave "design_content" contendo o `design.md`.
        Ex: {"design_content": "# Design\n..."}
    """
```

### 3.4. `task_decomposition_tool.py`
```python
def decompose_into_tasks(design_content: str) -> Dict[str, str]:
    """
    Input:
        design_content: Conteúdo do `design.md`.
    Output:
        Um dicionário com a chave "tasks_content" contendo o `tasks.md` em formato YAML.
        Ex: {"tasks_content": "tasks:\n  - id: T1\n    description: ..."}
    """
```

### 3.5. `sandbox_executor.py`
```python
def execute_task_in_sandbox(task: Dict[str, Any], context_files: List[str]) -> Dict[str, Any]:
    """
    Input:
        task: Um dicionário representando a tarefa (ex: {"id": "T1", "command": "create_file", "path": "a.py"}).
        context_files: Lista de caminhos de arquivos relevantes para a tarefa.
    Output:
        Um dicionário com o resultado da execução.
        Ex: {
            "status": "success" | "failure",
            "stdout": "...",
            "stderr": "...",
            "exit_code": 0,
            "file_diffs": [{"file": "a.py", "diff": "+ content"}]
        }
    """
```

*(As demais assinaturas seguirão este mesmo padrão de clareza e tipagem estrita, conforme forem sendo implementadas nas fases subsequentes do plano de ação.)*
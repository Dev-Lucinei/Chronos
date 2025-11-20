# Sistema Metodológico - Agent Tools Toolkit

**Versão**: 1.0.0  
**Status**: Parcialmente Implementado (49% de aderência às especificações)  
**Data**: 10 de Novembro de 2025

## 🎯 Visão Geral

O Sistema Metodológico é um conjunto de ferramentas especializadas que implementa metodologias avançadas de desenvolvimento de software de forma autônoma. O sistema é orquestrado pelo `MethodologyConductor`, que atua como uma máquina de estados para guiar o processo de desenvolvimento através de fases lógicas.

## 🏗️ Arquitetura

```
agent_tools/methodology/
├── __init__.py                    # Módulo principal com exportações
├── methodology_conductor.py       # Orquestrador central (máquina de estados)
├── spec_tool.py                  # Geração de especificações de requisitos
├── impact_analysis_tool.py       # Análise de impacto sistêmico
└── README.md                     # Esta documentação
```

### Fluxo de Execução Atual

```mermaid
graph TD
    A[Usuário: "Execute metodologia para X"] --> B(MethodologyConductor)
    B --> C[IDLE]
    C --> D[ANALYZING_REQUIREMENTS]
    D --> E[spec_tool.generate_spec]
    E --> F[ANALYZING_IMPACT]
    F --> G[impact_analysis_tool.analyze_impact]
    G --> H[PLANNING_DESIGN]
    H --> I[Placeholder - design_tool]
    I --> J[FINISHED]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#90EE90,stroke:#333,stroke-width:2px
    style G fill:#90EE90,stroke:#333,stroke-width:2px
    style I fill:#FFB6C1,stroke:#333,stroke-width:2px
```

## ✅ Ferramentas Implementadas

### 1. MethodologyConductor

**Arquivo**: `methodology_conductor.py`  
**Status**: ✅ Funcional (Estados básicos implementados)

#### Responsabilidades
- Orquestração do fluxo de desenvolvimento metodológico
- Gestão de estados da máquina de estados finitos
- Armazenamento de artefatos gerados (requisitos, análises, etc.)
- Tratamento de erros e falhas

#### Estados Implementados
- ✅ `IDLE` - Estado inicial
- ✅ `ANALYZING_REQUIREMENTS` - Análise de requisitos (usa spec_tool)
- ✅ `ANALYZING_IMPACT` - Análise de impacto (usa impact_analysis_tool)
- ⚠️ `PLANNING_DESIGN` - Planejamento de design (placeholder)
- ✅ `FINISHED` - Estado final de sucesso
- ✅ `FAILED` - Estado final de falha

#### API Principal
```python
def run_development_cycle(initial_request: str) -> str:
    """
    Executa o ciclo completo de desenvolvimento metodológico.
    
    Args:
        initial_request: Solicitação inicial do usuário
    
    Returns:
        str: Relatório detalhado do ciclo executado
    """
```

#### Exemplo de Uso
```python
from agent_tools.methodology import MethodologyConductor

conductor = MethodologyConductor()
report = conductor.run_development_cycle("Implementar sistema de autenticação")
print(report)
```

### 2. SpecTool - Geração de Especificações

**Arquivo**: `spec_tool.py`  
**Status**: ✅ Completamente Funcional

#### Funcionalidade
Transforma descrições em linguagem natural em documentos de requisitos estruturados seguindo o formato EARS (Event-Action-Response-State).

#### API
```python
def generate_spec(description: str) -> Dict[str, str]:
    """
    Gera especificação de requisitos estruturada.
    
    Args:
        description: Descrição em linguagem natural da funcionalidade
    
    Returns:
        Dict contendo:
        - requirements_content: Documento Markdown estruturado
    """
```

#### Estrutura do Documento Gerado
1. **Introdução** - Propósito e valor da funcionalidade
2. **User Stories** - Formato "Como [usuário], eu quero [funcionalidade], para que [benefício]"
3. **Critérios de Aceitação** - Formato EARS
4. **Requisitos Não-Funcionais** - Performance, segurança, usabilidade

#### Exemplo de Uso
```python
from agent_tools.methodology import generate_spec

result = generate_spec("Sistema de login com OAuth")
print(result['requirements_content'])
```

### 3. ImpactAnalysisTool - Análise de Impacto Sistêmico

**Arquivo**: `impact_analysis_tool.py`  
**Status**: ✅ Completamente Funcional

#### Funcionalidade
Analisa requisitos em relação ao contexto do código-fonte para identificar componentes afetados e estimar riscos.

#### API
```python
def analyze_impact(requirements_content: str, codebase_context: str) -> Dict[str, Any]:
    """
    Analisa impacto de mudanças no sistema.
    
    Args:
        requirements_content: Conteúdo dos requisitos em Markdown
        codebase_context: Contexto do código-fonte atual
    
    Returns:
        Dict contendo:
        - direct_impact: Lista de componentes diretamente afetados
        - indirect_impact: Lista de componentes indiretamente afetados
        - risk_level: "low" | "medium" | "high"
        - testing_strategy: Estratégia de testes recomendada
    """
```

#### Exemplo de Uso
```python
from agent_tools.methodology import analyze_impact

requirements = "# Requisitos para sistema de login..."
codebase = "Estrutura atual: auth/, users/, tests/"

result = analyze_impact(requirements, codebase)
print(f"Risco: {result['risk_level']}")
print(f"Componentes afetados: {result['direct_impact']}")
```

## 🔧 Integração com Agent Tools

### Comandos de Usuário

#### Comandos Diretos
- `/spec` - Ajuda sobre geração de especificações
- `/impact` - Ajuda sobre análise de impacto
- `/methodology` - Ajuda sobre ciclo metodológico completo
- `/methodology-help` - Ajuda completa sobre comandos

#### Comandos de Linguagem Natural
- "Gere uma especificação para [funcionalidade]"
- "Analise o impacto de [mudança]"
- "Execute metodologia para [projeto]"

### Intenções Registradas
```json
{
  "intent": "generate_spec",
  "script": "methodology/spec_tool.py",
  "function": "generate_spec"
},
{
  "intent": "analyze_impact", 
  "script": "methodology/impact_analysis_tool.py",
  "function": "analyze_impact"
},
{
  "intent": "run_methodology",
  "script": "methodology/methodology_conductor.py", 
  "function": "run_development_cycle"
}
```

## 🧪 Testes

### Cobertura de Testes
- ✅ `test_spec_tool.py` - Testes unitários completos
- ✅ `test_impact_analysis_tool.py` - Testes unitários completos
- ⚠️ `test_methodology_conductor.py` - Testes básicos (em desenvolvimento)

### Executar Testes
```bash
# Testes específicos do sistema metodológico
pytest tests/test_spec_tool.py
pytest tests/test_impact_analysis_tool.py

# Todos os testes
pytest
```

## 📊 Status de Implementação

### Implementado (49% do Roadmap)
- ✅ **Arquitetura Core** (100%)
- ✅ **Fase 1 - Ferramentas Básicas** (50% - 2/4 ferramentas)
- ✅ **Integração com Sistema Principal** (100%)
- ✅ **Testes Unitários** (67% - 2/3 módulos)

### Pendente (51% do Roadmap)
- ❌ **design_tool.py** - Proposta de arquitetura
- ❌ **task_decomposition_tool.py** - Decomposição em tarefas
- ❌ **Fase 2** - Execução e validação (3 ferramentas)
- ❌ **Fase 3** - Integração e documentação (2 ferramentas)

## 🚀 Próximos Passos

### Prioridade Alta
1. Implementar `design_tool.py`
2. Implementar `task_decomposition_tool.py`
3. Completar estados do MethodologyConductor

### Prioridade Média
4. Implementar ferramentas da Fase 2 (execução/validação)
5. Adicionar tratamento avançado de falhas
6. Implementar limite de tentativas

### Prioridade Baixa
7. Implementar ferramentas da Fase 3 (documentação/testes)
8. Otimizações de performance
9. Métricas avançadas

## 📚 Referências

- [METHODOLOGICAL_AGENT_ROADMAP.md](../../METHODOLOGICAL_AGENT_ROADMAP.md) - Roadmap completo
- [METHODOLOGY_CONDUCTOR_DESIGN.md](../../METHODOLOGY_CONDUCTOR_DESIGN.md) - Design técnico
- [copilot-instructions.md](../../copilot-instructions.md) - Metodologias base

## 🤝 Contribuindo

Para contribuir com o sistema metodológico:

1. Siga as especificações em `METHODOLOGY_CONDUCTOR_DESIGN.md`
2. Implemente type hints e documentação completa
3. Adicione testes unitários com cobertura > 90%
4. Use o padrão de retorno Dict para APIs
5. Integre com o sistema de otimização existente

---

**Mantido por**: Agent Tools Team  
**Última atualização**: 10 de Novembro de 2025
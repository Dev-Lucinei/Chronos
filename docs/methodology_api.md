# API do Sistema Metodológico

**Versão**: 1.0.0  
**Data**: 10 de Novembro de 2025

## Visão Geral

Esta documentação descreve as APIs públicas do Sistema Metodológico do Agent Tools Toolkit. O sistema fornece ferramentas especializadas para desenvolvimento orientado por especificações.

## Módulos Principais

### agent_tools.methodology

Módulo principal que exporta todas as funcionalidades metodológicas.

```python
from agent_tools.methodology import (
    generate_spec,
    analyze_impact,
    MethodologyConductor
)
```

## APIs Implementadas

### 1. generate_spec()

Gera especificações de requisitos estruturadas a partir de descrições em linguagem natural.

#### Assinatura
```python
def generate_spec(description: str) -> Dict[str, str]
```

#### Parâmetros
- **description** (`str`): Descrição em linguagem natural da funcionalidade desejada

#### Retorno
- **Dict[str, str]**: Dicionário contendo:
  - `requirements_content`: Documento Markdown estruturado com requisitos

#### Exceções
- **ValueError**: Quando description está vazio ou é None
- **RuntimeError**: Quando há erro na chamada da API Gemini

#### Exemplo
```python
from agent_tools.methodology import generate_spec

# Gerar especificação
result = generate_spec("Sistema de autenticação com OAuth")

# Acessar conteúdo
requirements = result['requirements_content']
print(requirements)
```

#### Estrutura do Documento Gerado
```markdown
# Requisitos: [Nome da Funcionalidade]

## Introdução
[Parágrafo explicando propósito e valor]

## User Stories
### Requisito 1
**User Story:** Como [usuário], eu quero [funcionalidade], para que [benefício]

#### Critérios de Aceitação
1. QUANDO [evento] ENTÃO [sistema] DEVE [resposta]
2. SE [condição] ENTÃO [sistema] DEVE [resposta]

## Requisitos Não-Funcionais
[Performance, Segurança, Usabilidade, etc.]
```

---

### 2. analyze_impact()

Analisa o impacto de mudanças no sistema identificando componentes afetados.

#### Assinatura
```python
def analyze_impact(requirements_content: str, codebase_context: str) -> Dict[str, Any]
```

#### Parâmetros
- **requirements_content** (`str`): Conteúdo dos requisitos em formato Markdown
- **codebase_context** (`str`): Contexto do código-fonte atual (estrutura, arquivos relevantes)

#### Retorno
- **Dict[str, Any]**: Dicionário contendo:
  - `direct_impact`: Lista de componentes diretamente afetados
  - `indirect_impact`: Lista de componentes indiretamente afetados  
  - `risk_level`: Nível de risco ("low", "medium", "high")
  - `testing_strategy`: Estratégia de testes recomendada

#### Exceções
- **ValueError**: Quando requirements_content está vazio
- **RuntimeError**: Quando há erro na chamada da API ou JSON inválido

#### Exemplo
```python
from agent_tools.methodology import analyze_impact

# Preparar dados
requirements = """
# Requisitos: Sistema de Login
## User Story
Como usuário, eu quero fazer login...
"""

codebase = """
Estrutura atual:
- auth/
  - login.py
  - oauth.py
- users/
  - models.py
- tests/
  - test_auth.py
"""

# Analisar impacto
result = analyze_impact(requirements, codebase)

# Acessar resultados
print(f"Risco: {result['risk_level']}")
print(f"Componentes diretos: {result['direct_impact']}")
print(f"Componentes indiretos: {result['indirect_impact']}")
print(f"Estratégia de teste: {result['testing_strategy']}")
```

#### Exemplo de Retorno
```python
{
    "direct_impact": [
        "auth/login.py",
        "auth/oauth.py", 
        "users/models.py"
    ],
    "indirect_impact": [
        "tests/test_auth.py",
        "frontend/login_component.js"
    ],
    "risk_level": "medium",
    "testing_strategy": "Criar testes de integração para fluxo OAuth e testes unitários para validação de credenciais"
}
```

---

### 3. MethodologyConductor

Orquestrador central que executa o ciclo completo de desenvolvimento metodológico.

#### Construtor
```python
class MethodologyConductor:
    def __init__(self) -> None
```

#### Métodos Principais

##### run_development_cycle()
```python
def run_development_cycle(self, initial_request: str) -> str
```

**Parâmetros:**
- **initial_request** (`str`): Solicitação inicial do usuário

**Retorno:**
- **str**: Relatório detalhado do ciclo executado

**Exemplo:**
```python
from agent_tools.methodology import MethodologyConductor

# Criar instância
conductor = MethodologyConductor()

# Executar ciclo
report = conductor.run_development_cycle(
    "Implementar sistema de notificações push"
)

print(report)
```

#### Estados da Máquina

O MethodologyConductor opera através dos seguintes estados:

- **IDLE**: Estado inicial
- **ANALYZING_REQUIREMENTS**: Executando spec_tool
- **ANALYZING_IMPACT**: Executando impact_analysis_tool  
- **PLANNING_DESIGN**: Planejamento de design (placeholder)
- **FINISHED**: Ciclo concluído com sucesso
- **FAILED**: Ciclo falhou com erro

#### Atributos Públicos

```python
conductor.state          # Estado atual (DevelopmentState)
conductor.artifacts      # Artefatos gerados (Dict[str, Any])
conductor.error_log      # Log de erros (str)
```

## Função Wrapper para Integração

### run_development_cycle() (função standalone)

Função wrapper para facilitar a integração com o sistema de ferramentas.

```python
def run_development_cycle(initial_request: str) -> str
```

Esta função cria uma instância do MethodologyConductor e executa o ciclo completo.

**Exemplo:**
```python
# Importação direta da função
from agent_tools.methodology.methodology_conductor import run_development_cycle

# Execução
report = run_development_cycle("Criar API REST para produtos")
```

## Integração com Agent Tools

### Comandos de Usuário

O sistema metodológico está integrado ao agent_tools através de:

#### Comandos Especiais
- `/spec` - Ajuda sobre geração de especificações
- `/impact` - Ajuda sobre análise de impacto
- `/methodology` - Ajuda sobre ciclo metodológico
- `/methodology-help` - Ajuda completa

#### Intenções de Linguagem Natural
- `generate_spec` - "Gere uma especificação para..."
- `analyze_impact` - "Analise o impacto de..."
- `run_methodology` - "Execute metodologia para..."

### Configuração em tools_config.json

```json
{
  "tools": [
    {
      "intent": "generate_spec",
      "script": "methodology/spec_tool.py",
      "function": "generate_spec",
      "path_parameters": {
        "description": false
      }
    },
    {
      "intent": "analyze_impact",
      "script": "methodology/impact_analysis_tool.py", 
      "function": "analyze_impact",
      "path_parameters": {
        "requirements_content": false,
        "codebase_context": false
      }
    },
    {
      "intent": "run_methodology",
      "script": "methodology/methodology_conductor.py",
      "function": "run_development_cycle",
      "path_parameters": {
        "initial_request": false
      }
    }
  ]
}
```

## Tratamento de Erros

### Padrões de Erro

Todas as APIs seguem padrões consistentes de tratamento de erro:

1. **Validação de Entrada**: ValueError para parâmetros inválidos
2. **Erros de API**: RuntimeError para falhas na API Gemini
3. **Erros de Parsing**: RuntimeError para JSON inválido
4. **Logging**: Todos os erros são logados com detalhes

### Exemplo de Tratamento
```python
from agent_tools.methodology import generate_spec

try:
    result = generate_spec("minha funcionalidade")
    print(result['requirements_content'])
except ValueError as e:
    print(f"Erro de validação: {e}")
except RuntimeError as e:
    print(f"Erro de execução: {e}")
```

## Dependências

### Internas
- `agent_tools.gemini_api` - Comunicação com API Gemini
- `typing` - Type hints
- `logging` - Sistema de logs
- `enum` - Estados da máquina
- `json` - Parsing de respostas

### Externas
- `google-generativeai` - API Gemini
- `python-dotenv` - Configuração de ambiente

## Versionamento

O sistema metodológico segue versionamento semântico:

- **Major**: Mudanças incompatíveis na API
- **Minor**: Novas funcionalidades compatíveis
- **Patch**: Correções de bugs

**Versão Atual**: 1.0.0

## Roadmap

### Próximas Implementações
- `design_tool.py` - Proposta de arquitetura
- `task_decomposition_tool.py` - Decomposição em tarefas
- Estados avançados do MethodologyConductor
- Ferramentas de execução e validação

### Melhorias Planejadas
- Cache de resultados
- Métricas de performance
- Configuração avançada
- Integração com sistema de otimização

---

**Mantido por**: Agent Tools Team  
**Última atualização**: 10 de Novembro de 2025
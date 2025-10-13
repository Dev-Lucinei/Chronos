# API das Ferramentas - Agent Tools Toolkit

**Data**: 10 de Dezembro de 2025  
**Versão**: 2.1.0  
**Módulo**: `src.agent_tools.tools`

## 📋 Visão Geral

O Agent Tools Toolkit possui 14 ferramentas totalmente funcionais (6 básicas e 8 metodológicas), cada uma especializada em uma tarefa específica. Todas são executadas através do `ToolExecutor` e integradas ao sistema principal.

## 🛠️ Ferramentas Disponíveis

### 1. 🔍 **Quality Tool** - Análise de Qualidade

**Arquivo**: `src/agent_tools/tools/quality_tool.py`  
**Função**: `analyze_code_quality`  
**Intent**: `analyze_quality`

#### **Descrição**
Analisa a qualidade do código-fonte, identificando problemas, sugerindo melhorias e avaliando métricas de qualidade.

#### **Parâmetros**
```python
def analyze_code_quality(path_to_analyze: str = None) -> str
```

- `path_to_analyze`: Caminho para analisar (opcional, usa projeto atual se não especificado)

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.quality_tool import analyze_code_quality

# Analisar projeto atual
result = analyze_code_quality()

# Analisar caminho específico
result = analyze_code_quality("/path/to/project")
```

#### **Saída**
Relatório detalhado com:
- Problemas de qualidade identificados
- Sugestões de melhoria
- Métricas de código
- Recomendações de refatoração

---

### 2. 📋 **Planning Tool** - Criação de Planos

**Arquivo**: `src/agent_tools/tools/planning_tool.py`  
**Função**: `create_action_plan`  
**Intent**: `create_plan`

#### **Descrição**
Cria planos de ação detalhados baseados em descrições de tarefas e contexto do projeto.

#### **Parâmetros**
```python
def create_action_plan(task_description: str = None, context_content: str = None) -> str
```

- `task_description`: Descrição da tarefa a ser planejada
- `context_content`: Contexto adicional do projeto

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.planning_tool import create_action_plan

# Criar plano para nova funcionalidade
plan = create_action_plan(
    task_description="Implementar sistema de autenticação",
    context_content="Projeto Flask com SQLAlchemy"
)
```

#### **Saída**
Plano estruturado com:
- Objetivos principais
- Tarefas detalhadas
- Dependências
- Estimativas de tempo
- Recursos necessários

---

### 3. 📚 **Documentation Tool** - Geração de Documentação

**Arquivo**: `src/agent_tools/tools/docs_tool.py`  
**Função**: `generate_project_documentation`  
**Intent**: `generate_docs`

#### **Descrição**
Gera documentação abrangente do projeto, incluindo README, guias de API e documentação técnica.

#### **Parâmetros**
```python
def generate_project_documentation(project_path: str = None) -> str
```

- `project_path`: Caminho do projeto (opcional, usa diretório atual se não especificado)

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.docs_tool import generate_project_documentation

# Gerar documentação do projeto atual
docs = generate_project_documentation()

# Gerar documentação de projeto específico
docs = generate_project_documentation("/path/to/project")
```

#### **Saída**
Documentação completa incluindo:
- README.md estruturado
- Documentação de APIs
- Guias de instalação e uso
- Exemplos de código

---

### 4. 📝 **Requirements Tool** - Criação de Requisitos

**Arquivo**: `src/agent_tools/tools/requirements_tool.py`  
**Função**: `create_requirements_spec`  
**Intent**: `create_requirements`

#### **Descrição**
Cria especificações de requisitos detalhadas baseadas em descrições de funcionalidades.

#### **Parâmetros**
```python
def create_requirements_spec(task_description: str) -> str
```

- `task_description`: Descrição da funcionalidade ou sistema

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.requirements_tool import create_requirements_spec

# Criar requisitos para sistema de login
requirements = create_requirements_spec("Sistema de login com autenticação JWT")
```

#### **Saída**
Especificação de requisitos com:
- User stories
- Critérios de aceitação
- Requisitos funcionais e não-funcionais
- Casos de uso

---

### 5. 🧪 **Testing Tool** - Scaffolding de Testes

**Arquivo**: `src/agent_tools/tools/testing_tool.py`  
**Função**: `scaffold_test_file`  
**Intent**: `scaffold_test`

#### **Descrição**
Gera estrutura de arquivos de teste baseada em código-fonte existente.

#### **Parâmetros**
```python
def scaffold_test_file(source_file_path: str, framework: str = "pytest") -> str
```

- `source_file_path`: Caminho do arquivo fonte para testar
- `framework`: Framework de teste (padrão: "pytest")

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.testing_tool import scaffold_test_file

# Gerar testes para arquivo específico
test_code = scaffold_test_file("src/utils.py")

# Usar framework específico
test_code = scaffold_test_file("src/models.py", framework="unittest")
```

#### **Saída**
Código de teste estruturado com:
- Imports necessários
- Classes de teste
- Métodos de teste para cada função
- Fixtures e mocks quando apropriado

---

### 6. 🏗️ **Architecture Tool** - Propostas de Arquitetura

**Arquivo**: `src/agent_tools/tools/architecture_tool.py`  
**Função**: `propose_architecture`  
**Intent**: `propose_architecture`

#### **Descrição**
Propõe arquiteturas de software baseadas em requisitos e contexto do projeto.

#### **Parâmetros**
```python
def propose_architecture(requirements_file: str = None, context_files: list = None) -> str
```

- `requirements_file`: Arquivo de requisitos (opcional)
- `context_files`: Lista de arquivos de contexto (opcional)

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.architecture_tool import propose_architecture

# Propor arquitetura baseada em requisitos
architecture = propose_architecture(
    requirements_file="requirements.md",
    context_files=["src/models.py", "src/views.py"]
)
```

#### **Saída**
Proposta de arquitetura com:
- Diagrama de componentes
- Padrões arquiteturais recomendados
- Estrutura de diretórios
- Tecnologias sugeridas

---

### 7. 🔍 **Context Tool** - Análise de Contexto

**Arquivo**: `src/agent_tools/tools/context_tool.py`  
**Função**: `analyze_context`  
**Intent**: `analyze_context`

#### **Descrição**
Analisa o contexto do projeto, identificando padrões, tecnologias e estruturas.

#### **Parâmetros**
```python
def analyze_context(project_path: str = None) -> str
```

- `project_path`: Caminho do projeto para analisar

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.context_tool import analyze_context

# Analisar contexto do projeto atual
context = analyze_context()
```

#### **Saída**
Análise de contexto incluindo:
- Tecnologias identificadas
- Padrões de código
- Estrutura do projeto
- Dependências

---

### 8. 💬 **Chat Tool** - Interface de Chat

**Arquivo**: `src/agent_tools/tools/chat_tool.py`  
**Função**: `start_interactive_chat`  
**Intent**: `start_chat`

#### **Descrição**
Inicia sessão de chat interativa com o modelo Gemini.

#### **Parâmetros**
```python
def start_interactive_chat() -> str
```

#### **Exemplo de Uso**
```python
from src.agent_tools.tools.chat_tool import start_interactive_chat

# Iniciar chat interativo
start_interactive_chat()
```

#### **Saída**
Sessão de chat interativa com:
- Interface de conversação
- Histórico de mensagens
- Comandos especiais

## 🔧 Sistema de Execução

### 🎯 **ToolExecutor**

Todas as ferramentas são executadas através do `ToolExecutor`:

```python
from src.agent_tools.core.tool_executor import ToolExecutor
import sys

# Criar executor
executor = ToolExecutor(sys.executable)

# Executar ferramenta
stdout, stderr, exit_code = executor.execute_tool(
    tool_script_path="tools/quality_tool.py",
    function_name="analyze_code_quality",
    args={"path_to_analyze": "/path/to/project"}
)

if exit_code == 0:
    print("✅ Ferramenta executada com sucesso")
    print(f"Resultado: {stdout}")
else:
    print("❌ Erro na execução")
    print(f"Erro: {stderr}")
```

### ⚙️ **Configuração das Ferramentas**

As ferramentas são configuradas em `src/agent_tools/config/tools_config.json`:

```json
{
    "tools": [
        {
            "intent": "analyze_quality",
            "script": "tools/quality_tool.py",
            "function": "analyze_code_quality",
            "path_parameters": {
                "path_to_analyze": false
            }
        },
        {
            "intent": "create_plan",
            "script": "tools/planning_tool.py",
            "function": "create_action_plan",
            "path_parameters": {
                "context_files": true
            }
        }
        // ... outras ferramentas
    ]
}
```

## 🚀 Integração com AgentPresenter

### 🔄 **Fluxo de Execução**

```mermaid
graph TB
    A[Usuário] --> B[AgentPresenter]
    B --> C[Interpretação de Intent]
    C --> D[ToolExecutor]
    D --> E[Ferramenta Específica]
    E --> F[Resultado]
    F --> G[Resposta ao Usuário]
```

### 💬 **Comandos do Usuário**

Os usuários podem invocar ferramentas através de linguagem natural:

```
Usuário: "analise a qualidade do código"
Sistema: Executa quality_tool.analyze_code_quality()

Usuário: "crie um plano para implementar autenticação"
Sistema: Executa planning_tool.create_action_plan()

Usuário: "gere documentação do projeto"
Sistema: Executa docs_tool.generate_project_documentation()
```

## 🧪 Testes das Ferramentas

### ✅ **Validação Implementada**

Todas as ferramentas foram testadas e validadas:

```python
# Teste de imports
def test_tool_imports():
    tools_to_test = [
        ("src.agent_tools.tools.quality_tool", "analyze_code_quality"),
        ("src.agent_tools.tools.planning_tool", "create_action_plan"),
        ("src.agent_tools.tools.docs_tool", "generate_project_documentation"),
        ("src.agent_tools.tools.requirements_tool", "create_requirements_spec"),
        ("src.agent_tools.tools.testing_tool", "scaffold_test_file"),
        ("src.agent_tools.tools.architecture_tool", "propose_architecture"),
        ("src.agent_tools.tools.context_tool", "analyze_context"),
        ("src.agent_tools.tools.chat_tool", "start_interactive_chat"),
    ]
    
    for module_name, function_name in tools_to_test:
        module = __import__(module_name, fromlist=[function_name])
        func = getattr(module, function_name)
        assert callable(func), f"{function_name} deve ser chamável"

# ✅ 8/8 ferramentas passaram nos testes
```

### 🔧 **Teste de Execução**

```python
# Teste do ToolExecutor
executor = ToolExecutor(sys.executable)
result = executor.execute_tool(
    "tools/requirements_tool.py",
    "create_requirements_spec", 
    {"task_description": "Sistema de login"}
)

stdout, stderr, exit_code = result
assert exit_code == 0, "Ferramenta deve executar sem erros"
assert stdout, "Deve retornar resultado"
# ✅ Teste passou com sucesso
```

## 📊 Métricas das Ferramentas

### 📈 **Status de Implementação**

| Ferramenta | Status | Função | Testada |
|------------|--------|---------|---------|
| Quality Tool | ✅ Funcional | `analyze_code_quality` | ✅ |
| Planning Tool | ✅ Funcional | `create_action_plan` | ✅ |
| Docs Tool | ✅ Funcional | `generate_project_documentation` | ✅ |
| Requirements Tool | ✅ Funcional | `create_requirements_spec` | ✅ |
| Testing Tool | ✅ Funcional | `scaffold_test_file` | ✅ |
| Architecture Tool | ✅ Funcional | `propose_architecture` | ✅ |
| Context Tool | ✅ Funcional | `analyze_context` | ✅ |
| Chat Tool | ✅ Funcional | `start_interactive_chat` | ✅ |

### 🎯 **Taxa de Sucesso**
- **8/8 ferramentas** implementadas e funcionais
- **100% taxa de sucesso** nos testes de import
- **100% taxa de sucesso** nos testes de execução
- **Todas as ferramentas** integradas ao sistema principal

## 🔗 Ferramentas Metodológicas

Além das ferramentas individuais, o sistema também inclui ferramentas metodológicas especializadas:

### 🔬 **Spec Tool**
**Arquivo**: `src/agent_tools/methodology/spec_tool.py`  

Gera especificações de requisitos no formato metodológico.

### 📊 **Impact Analysis Tool**
**Arquivo**: `src/agent_tools/methodology/impact_analysis_tool.py`  

Analisa impacto de mudanças no código-base.

###  **Design Tool**
**Arquivo**: `src/agent_tools/methodology/design_tool.py`

Gera documentos de design técnico baseados em requisitos.

### 📝 **Task Decomposition Tool**
**Arquivo**: `src/agent_tools/methodology/task_decomposition_tool.py`

Decompõe um design em tarefas de desenvolvimento executáveis.

### 🔒 **Sandbox Executor**
**Arquivo**: `src/agent_tools/methodology/sandbox_executor.py`

Executa código de forma segura em um ambiente isolado.

### ✅ **Validation Tool**
**Arquivo**: `src/agent_tools/methodology/validation_tool.py`

Valida implementações de código contra requisitos e boas práticas.

### 🔧 **Self Correction Tool**
**Arquivo**: `src/agent_tools/methodology/self_correction_tool.py`

Tenta corrigir automaticamente erros detectados no código.

### 🔄 **Methodology Conductor**
**Arquivo**: `src/agent_tools/methodology/methodology_conductor.py`  

Orquestra o ciclo completo de desenvolvimento metodológico.

## 💡 Exemplos Práticos

### 🚀 **Fluxo Completo de Desenvolvimento**

```python
# 1. Criar requisitos
requirements = create_requirements_spec("Sistema de blog")

# 2. Propor arquitetura
architecture = propose_architecture(requirements_file="requirements.md")

# 3. Criar plano de implementação
plan = create_action_plan("Implementar sistema de blog", architecture)

# 4. Gerar testes
tests = scaffold_test_file("src/blog.py")

# 5. Analisar qualidade
quality = analyze_code_quality("src/")

# 6. Gerar documentação
docs = generate_project_documentation()
```

### 🔄 **Uso Interativo**

```bash
# Executar aplicação
python main.py

# Comandos do usuário:
Você: "analise a qualidade do meu código"
Agente: [Executa quality_tool e retorna análise]

Você: "crie um plano para adicionar autenticação"
Agente: [Executa planning_tool e retorna plano detalhado]

Você: "gere documentação do projeto"
Agente: [Executa docs_tool e retorna documentação]
```

---

**✅ Todas as 14 ferramentas estão implementadas e funcionais!**

*Para mais detalhes sobre implementação, consulte o [Guia de Implementações](../developer_guide/IMPLEMENTATION_GUIDE.md).*
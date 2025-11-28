# Guia de Desenvolvimento: Agent-Tools-Toolkit

> **Guia prático e acionável** para desenvolvimento do projeto agent-tools-toolkit.
> Para a visão geral da metodologia, consulte o [README do Sistema Metodológico](../../../src/agent_tools/methodology/README.md)

## Índice

1. [Introdução](#introdução)
2. [Princípios Fundamentais](#princípios-fundamentais)
3. [Workflow de Desenvolvimento](#workflow-de-desenvolvimento)
4. [Metodologias de Fluxo de Trabalho](#metodologias-de-fluxo-de-trabalho)
5. [Padrões de Código](#padrões-de-código)
6. [Gestão de Contexto para LLMs](#gestão-de-contexto-para-llms)
7. [Testes e Qualidade](#testes-e-qualidade)
8. [Diretrizes Operacionais](#diretrizes-operacionais)
9. [Troubleshooting](#troubleshooting)
10. [Apêndices](#apêndices)

---

## Introdução

### Objetivo deste Guia

Este guia fornece **orientações práticas e acionáveis** para desenvolver e manter o agent-tools-toolkit. Foca em:

- ✅ Exemplos de código reais
- ✅ Checklists prontas para uso
- ✅ Soluções para problemas comuns
- ✅ Padrões aplicáveis ao projeto atual

### Como Usar este Documento

- **Desenvolvendo nova ferramenta?** → Vá para [Padrões de Código](#padrões-de-código)
- **Trabalhando com prompts?** → Vá para [Gestão de Contexto](#gestão-de-contexto-para-llms)
- **Antes de fazer commit?** → Use [Checklist de Commit](#checklist-antes-de-commit)
- **Encontrou um erro?** → Consulte [Troubleshooting](#troubleshooting)

### Status de Implementação

Este projeto está atualmente na **Fase 1-2** conforme [ROADMAP.md](ROADMAP.md):

- ✅ **Fase 0**: Estrutura básica implementada
- ✅ **Fase 1**: Interpretação de intenção funcional
- 🚧 **Fase 2**: Respostas conversacionais (em andamento)
- 📋 **Fase 3**: Gestão de estado (planejado)
- 💡 **Fase 4-5**: Execução autônoma (futuro)

---

## Princípios Fundamentais

O desenvolvimento do `agent-tools-toolkit` é guiado por princípios de engenharia de software que garantem um código limpo, manutenível e escalável. Os mais importantes são **DRY** e **SOLID**.

### 1. DRY (Don't Repeat Yourself)

**"Não se Repita"**. A duplicação de código é a raiz de muitos males na manutenção de software. Se você se encontrar escrevendo a mesma lógica em mais de um lugar, pare e extraia-a para uma função ou classe reutilizável.

**✅ Bom Exemplo: Centralizar a criação de prompts**

```python
# agent_tools/utils/prompt_utils.py
def create_default_prompt(task_description: str, context: str) -> str:
    """Cria um prompt padronizado para a API Gemini."""
    return f"""
    Você é um assistente especialista.
    Sua tarefa é: {task_description}

    Contexto fornecido:
    {context}
    """

# Em outra ferramenta:
from agent_tools.utils.prompt_utils import create_default_prompt

prompt = create_default_prompt("Analisar qualidade", codigo_fonte)
```

**❌ Evite: Duplicar a estrutura do prompt em cada ferramenta**

```python
# Em quality_tool.py
prompt = f"""
    Você é um assistente especialista.
    Sua tarefa é: Analisar qualidade

    Contexto fornecido:
    {codigo_fonte}
    """

# Em docs_tool.py
prompt = f"""
    Você é um assistente especialista.
    Sua tarefa é: Gerar documentação

    Contexto fornecido:
    {codigo_fonte}
    """
```

### 2. SOLID

SOLID é um acrônimo para cinco princípios de design que ajudam a criar software mais compreensível, flexível e manutenível.

#### S - Single Responsibility Principle (Princípio da Responsabilidade Única)

> Uma classe ou módulo deve ter apenas **um motivo para mudar**.

**✅ Bom Exemplo: `gemini_api.py`**

O módulo `gemini_api.py` tem uma única responsabilidade: comunicar-se com a API do Google Gemini. Ele não sabe sobre as ferramentas, não formata prompts complexos nem processa os resultados. Sua única razão para mudar é se a API do Gemini mudar.

**❌ Evite: Classes "faz-tudo"**

```python
class GodTool:
    def process_request(self, file_path: str):
        # 1. Lê o arquivo do disco
        content = Path(file_path).read_text()
        # 2. Constrói um prompt
        prompt = f"Analise: {content}"
        # 3. Chama a API
        api_response = call_gemini(prompt)
        # 4. Formata o resultado
        return f"## Relatório\n{api_response}"
```
Esta classe tem 4 motivos para mudar, violando o SRP.

#### O - Open/Closed Principle (Princípio Aberto/Fechado)

> O software deve ser **aberto para extensão, mas fechado para modificação**.

**✅ Bom Exemplo: O `ToolRegistry`**

Para adicionar uma nova ferramenta, você não precisa modificar o `AgentPresenter` ou o `ToolRegistry`. Você simplesmente cria a nova ferramenta e a registra. O sistema se estende para acomodá-la sem que o código central seja alterado.

**❌ Evite: Longas estruturas `if/elif/else` para executar ferramentas**

```python
# Dentro do AgentPresenter (NÃO FAÇA ISSO)
def execute(tool_name: str, params: dict):
    if tool_name == "quality_tool":
        return quality_tool.run(params)
    elif tool_name == "docs_tool":
        return docs_tool.run(params)
    # Para adicionar uma nova ferramenta, você teria que MODIFICAR este arquivo.
```

#### L - Liskov Substitution Principle (Princípio da Substituição de Liskov)

> Objetos de uma superclasse devem ser substituíveis por objetos de suas subclasses sem quebrar a aplicação.

**✅ Bom Exemplo: Ferramentas com uma interface comum**

Se tivéssemos uma classe base `BaseTool`, todas as ferramentas específicas (`QualityTool`, `DocsTool`) deveriam herdar dela e implementar o mesmo método `execute()`. O `AgentPresenter` poderia então usar qualquer ferramenta sem saber seus detalhes específicos.

```python
class BaseTool(ABC):
    @abstractmethod
    def execute(self, params: dict) -> str:
        pass

class QualityTool(BaseTool):
    def execute(self, params: dict) -> str:
        # Implementação específica
        return "Relatório de qualidade..."

# O código que usa a ferramenta não quebra
def run_any_tool(tool: BaseTool, params: dict):
    print(tool.execute(params))
```

#### I - Interface Segregation Principle (Princípio da Segregação de Interfaces)

> Clientes não devem ser forçados a depender de interfaces que não utilizam.

**✅ Bom Exemplo: Interfaces de processamento específicas**

Em nosso sistema de otimização, em vez de uma única interface `Processor` com métodos `process_batch()`, `process_stream()` e `process_summary()`, teríamos interfaces segregadas (`IBatchProcessor`, `IStreamProcessor`). Uma classe que só processa em batch não precisa saber sobre streaming.

```python
class IBatchProcessor(ABC):
    def process_batch(self, files: list) -> str:
        pass

class BatchProcessor(IBatchProcessor):
    def process_batch(self, files: list) -> str:
        # Implementação...
        return "Resultado do lote"
```

#### D - Dependency Inversion Principle (Princípio da Inversão de Dependência)

> Módulos de alto nível não devem depender de módulos de baixo nível. Ambos devem depender de abstrações.

**✅ Bom Exemplo: `AgentPresenter` dependendo de uma abstração de ferramenta**

O `AgentPresenter` (alto nível) não deve importar diretamente `QualityTool` ou `DocsTool` (baixo nível). Ele deve depender de uma abstração (como a `BaseTool` do exemplo de Liskov) e receber a instância concreta da ferramenta via injeção de dependência.

```python
class AgentPresenter:
    def __init__(self, tool_registry: ToolRegistry):
        # Depende de uma abstração (o registro), não das ferramentas concretas
        self.tool_registry = tool_registry

    def run_tool(self, tool_name: str, params: dict):
        tool = self.tool_registry.get_tool(tool_name) # Obtém a ferramenta
        return tool.execute(params)
```

---

## Princípios Fundamentais

### 1. Modularidade e Responsabilidade Única

Cada ferramenta deve fazer **uma coisa bem feita**.

**✅ Bom Exemplo:**

```python
# quality_tool.py - apenas analisa qualidade
def analyze_code_quality(path: str) -> str:
    """Analisa qualidade de código."""
    # Faz só isso, nada mais
```

**❌ Evite:**

```python
# tool.py - faz muitas coisas
def do_everything(path: str) -> str:
    """Analisa, refatora, testa e documenta."""
    # Muito complexo, difícil de manter
```

### 2. Simplicidade > Complexidade

Prefira soluções simples e claras.

**✅ Bom:**

```python
if not os.path.exists(path):
    return f"Erro: Arquivo '{path}' não encontrado."
```

**❌ Evite:**

```python
# Over-engineering desnecessário
try:
    validate_path_existence_with_comprehensive_error_handling(path)
except PathValidationException as e:
    raise CustomFileSystemException(e) from e
```

### 3. Tratamento de Erros Robusto

Sempre trate erros de forma explícita e informativa.

**Template Padrão:**

```python
def tool_function(input_data: str) -> str:
    try:
        # Validação de entrada
        if not input_data:
            return "Erro: Entrada não pode ser vazia."

        # Processamento principal
        result = call_gemini(prompt)
        return result

    except FileNotFoundError:
        return f"Erro: Arquivo não encontrado."
    except UnicodeDecodeError as e:
        return f"Erro de encoding: {e}. Use UTF-8."
    except Exception as e:
        print(f"Erro inesperado: {e}", file=sys.stderr)
        return "Erro ao processar solicitação. Verifique os logs."
```

### 4. Documentação Clara

Use docstrings e comentários onde necessário.

**✅ Bom:**

```python
def create_requirements_spec(task_description: str) -> str:
    """
    Transforma descrição em linguagem natural em especificação YAML.

    Args:
        task_description: Descrição da tarefa em linguagem natural

    Returns:
        String contendo especificação YAML estruturada

    Example:
        >>> spec = create_requirements_spec("Criar API REST para livros")
        >>> print(spec)
        primary_goals:
          - Criar endpoints CRUD para livros
    """
```

---

## Workflow de Desenvolvimento

### Fluxo Típico: Ideia → Implementação → Commit

```mermaid
graph LR
    A[Ideia] --> B[Especificar]
    B --> C[Implementar]
    C --> D[Testar]
    D --> E{Testes OK?}
    E -->|Não| C
    E -->|Sim| F[Documentar]
    F --> G[Commit]
```

### Checklist por Tipo de Tarefa

#### 🆕 Criando Nova Ferramenta

- [ ] Criar arquivo `<nome>_tool.py` em `agent_tools/`
- [ ] Implementar função principal que usa `call_gemini()`
- [ ] Adicionar argparse para CLI
- [ ] Criar testes básicos
- [ ] Documentar no README.md
- [ ] Registrar em `core.py` → `_register_tools()`
- [ ] Atualizar PROJECT_STATUS.md

#### 🐛 Corrigindo Bug

- [ ] Reproduzir o bug localmente
- [ ] Escrever teste que falha (expõe o bug)
- [ ] Corrigir o código
- [ ] Verificar que teste agora passa
- [ ] Verificar que não quebrou nada (testes de regressão)
- [ ] Documentar a correção no commit

#### 🔧 Refatorando Código

- [ ] Identificar código duplicado ou complexo
- [ ] Escrever testes ANTES de refatorar
- [ ] Refatorar mantendo mesma funcionalidade
- [ ] Rodar todos os testes
- [ ] Verificar que comportamento não mudou
- [ ] Documentar motivação da refatoração

#### 📝 Melhorando Prompt de LLM

- [ ] Identificar problema no output atual
- [ ] Testar novo prompt manualmente (via chat_tool.py)
- [ ] Comparar outputs antigo vs novo
- [ ] Implementar novo prompt
- [ ] Testar com múltiplos inputs
- [ ] Documentar mudanças no prompt

---

## Metodologias de Fluxo de Trabalho

Para garantir assertividade e eficiência, o projeto adota dois fluxos de trabalho principais, dependendo da natureza da tarefa.

### 1. Fluxo de Desenvolvimento Orientado por Especificações (DOE)

**Quando Usar:**
*   ✨ Novas funcionalidades complexas (> 1 dia de trabalho).
*   💥 Mudanças que afetam múltiplos componentes.
*   ❓ Funcionalidades com requisitos ambíguos.

Este fluxo garante que o "o quê" e o "porquê" sejam definidos e aprovados antes da implementação, minimizando o retrabalho. Ele se baseia na criação de artefatos de especificação (`requirements.md`, `design.md`, `tasks.md`).

#### Fluxo de Trabalho Visual

```mermaid
graph TD
    subgraph Fase 1: Definição Clara
        A[💡 Ideia ou Problema Complexo] --> B(📝 Criar `requirements.md`);
        B --> C{🔍 Revisão de Requisitos};
        C -- ✅ Aprovado --> D;
        C -- ❌ Reprovar --> B;
    end

    subgraph Fase 2: Planejamento Técnico
        D(📐 Criar `design.md`);
        D --> E{🛠️ Revisão de Design};
        E -- ✅ Aprovado --> F;
        E -- ❌ Reprovar --> D;
    end

    subgraph Fase 3: Execução Estruturada
        F(📋 Criar `tasks.md`);
        F --> G{✅ Revisão do Plano};
        G -- Aprovado --> H;
        G -- Reprovar --> F;
        H(💻 Implementar Tarefas);
    end

    subgraph Fase 4: Validação e Entrega
        H --> I(🧪 Validar contra `requirements.md`);
        I --> J(📦 Documentar e Fazer Commit);
        J --> K(🎉 Concluído);
    end
```

#### Estrutura de uma Spec Completa

Uma especificação completa deve ser criada no diretório `.kiro/specs/nome-da-funcionalidade/` com a seguinte estrutura:

```
.kiro/specs/nome-da-funcionalidade/
├── requirements.md    # User stories e critérios de aceitação
├── design.md         # Arquitetura técnica e componentes
└── tasks.md          # Plano de implementação detalhado
```

Templates detalhados para cada um desses arquivos podem ser encontrados no **Apêndice C: Metodologia de Especificações (Specs)**.

### 2. Fluxo de Análise e Correção de Bugs (AOH)

**Quando Usar:**
*   🐞 Bugs complexos ou com causa raiz desconhecida.
*   🌪️ Comportamentos inesperados do sistema.
*   ⚡ Problemas de performance.

Este fluxo, baseado no Desenvolvimento Orientado por Hipóteses (DOH), evita correções baseadas em "achismo", focando o esforço de debugging em validar uma hipótese de cada vez até encontrar a causa raiz.

#### Fluxo de Trabalho Visual

```mermaid
graph TD
    A[🐞 Bug ou Problema Reportado] --> B{Formular Hipótese};
    B --> C[Definir Predição <br><i>"Se a hipótese for verdadeira, então..."</i>];
    C --> D[Criar Teste Mínimo <br><i>(Experimento para validar/refutar)</i>];
    D --> E{Executar Teste};
    E -- 🔴 Hipótese Refutada --> B;
    E -- 🟢 Hipótese Confirmada --> F[Implementar Correção];
    F --> G[Validar com Teste];
    G --> H(🎉 Problema Resolvido);
```

#### Framework de Análise (Template)

Use este template para guiar sua análise ao abrir um Pull Request de correção.

```markdown
## Análise Orientada por Hipóteses (AOH)

### Hipótese

**H1**: [Descreva aqui a causa provável do problema. Ex: "O cache não está sendo invalidado corretamente após uma atualização."]

### Predição

**Se H1 for verdadeira, então**: [Descreva o comportamento esperado do seu teste. Ex: "Ao atualizar um item e depois lê-lo, o valor retornado deve ser o novo valor, não o valor antigo do cache."]

### Teste (Experimento)

**Experimento**: [Descreva como você testou a hipótese. Ex: "Criei um teste de integração que: 1. Cria um item. 2. Lê o item (populando o cache). 3. Atualiza o item. 4. Lê o item novamente e verifica se o valor é o atualizado."]
**Resultado**: [O que aconteceu? O teste falhou como esperado?]
**Conclusão**: [A hipótese foi confirmada ou refutada?]

### Próxima Ação

- Se confirmada: Implementar a correção e garantir que o teste agora passa.
- Se refutada: Formular uma nova hipótese (H2) e repetir o ciclo.
```

---

## Padrões de Código

### Estrutura Básica de uma Ferramenta

```python
import argparse
import sys
import os
from pathlib import Path
from textwrap import dedent

# Garantir que agent_tools está no path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def main_function(input_param: str) -> str:
    """
    Função principal da ferramenta.

    Args:
        input_param: Descrição do parâmetro

    Returns:
        Resultado do processamento
    """
    # 1. Validação de entrada
    if not input_param:
        return "Erro: Parâmetro não pode ser vazio."

    # 2. Preparação do prompt
    prompt = f"""
    Você é um especialista em X. Sua tarefa é Y.

    [Instruções claras e específicas]

    **Input:**
    {input_param}
    """

    # 3. Chamada à API
    try:
        result = call_gemini(dedent(prompt))
        return result
    except Exception as e:
        return f"Erro ao processar: {e}"

if __name__ == "__main__":
    # 4. Interface CLI
    parser = argparse.ArgumentParser(
        description="Descrição clara da ferramenta."
    )
    parser.add_argument(
        "input_param",
        type=str,
        help="Descrição do parâmetro."
    )
    args = parser.parse_args()

    # 5. Execução e output
    print(f"--- Resultado da Ferramenta ---")
    result = main_function(args.input_param)
    print(result)
    print("--- Fim ---")
```

### Como Chamar a API Gemini

#### Chamada Simples

```python
from gemini_api import call_gemini

prompt = "Explique o que é recursão em Python."
response = call_gemini(prompt)
print(response)
```

#### Chamada com Modelo Específico

```python
from gemini_api import call_gemini

prompt = "Analise este código..."
response = call_gemini(prompt, model_name="models/gemini-1.5-pro-latest")
print(response)
```

#### Extraindo JSON da Resposta

````python
import json
from gemini_api import call_gemini

prompt = """
Responda em JSON no seguinte formato:
```json
{
  "intent": "nome_da_intencao",
  "parameters": {...}
}
```

Pergunta do usuário: "Analise meu arquivo main.py"
"""

response = call_gemini(prompt)

# Extrair JSON da resposta

if "`json" in response:
    json_str = response.split("`json")[1].split("```")[0].strip()
data = json.loads(json_str)
print(data)

````

### Tratamento de Erros - Padrão do Projeto

```python
def process_file(file_path: str) -> str:
    """Processa arquivo com tratamento robusto de erros."""

    # 1. Validação básica
    if not file_path:
        return "Erro: Caminho do arquivo é obrigatório."

    # 2. Verificação de existência
    if not os.path.exists(file_path):
        return f"Erro: Arquivo '{file_path}' não encontrado."

    # 3. Leitura com tratamento de encoding
    try:
        content = Path(file_path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        try:
            content = Path(file_path).read_text(encoding="latin-1")
        except Exception as e:
            return f"Erro ao ler arquivo: {e}"

    # 4. Processamento com chamada à API
    try:
        result = call_gemini(f"Analise: {content}")
        return result
    except Exception as e:
        print(f"DEBUG: Erro na API Gemini: {e}", file=sys.stderr)
        return "Erro ao processar com API Gemini. Verifique sua conexão."
```

### Logging e Debugging

```python
import sys

# Para mensagens de debug (não aparece no output normal)
print(f"DEBUG: Variável x = {x}", file=sys.stderr)

# Para progresso do usuário
print("Processando arquivo 1 de 10...")

# Para resultados principais
print("--- Resultado ---")
print(result)
```

---

## Gestão de Contexto para LLMs

### Como LLMs Usam Contexto

LLMs não têm memória entre chamadas. **Você deve incluir todo contexto necessário no prompt.**

**❌ Problema:**

```python
# Primeira chamada
call_gemini("Crie um plano para o projeto X")

# Segunda chamada - LLM não sabe do projeto X!
call_gemini("Agora detalhe a fase 1 do plano")
```

**✅ Solução:**

```python
# Primeira chamada
plan = call_gemini("Crie um plano para o projeto X")

# Segunda chamada - incluindo contexto
detailed_phase = call_gemini(f"""
Contexto: Você criou este plano anteriormente:
{plan}

Agora detalhe a fase 1 do plano.
""")
```

### Estratégias de Prompting Eficazes

#### 1. Seja Específico e Direto

**❌ Vago:**

```python
prompt = "Analise este código."
```

**✅ Específico:**

```python
prompt = """
Você é um revisor de código Python sênior.
Analise o código abaixo e identifique:
1. Problemas de legibilidade
2. Complexidade excessiva (funções com CC > 10)
3. Violações de PEP 8
4. Oportunidades de refatoração

Formato da resposta: Markdown com seções numeradas.

**Código:**
{source_code}
"""
```

#### 2. Use Exemplos (Few-Shot Learning)

```python
prompt = """
Extraia intenções do usuário no formato JSON.

Exemplos:
- Input: "Analise o arquivo main.py"
  Output: {"intent": "analyze_quality", "parameters": {"file_path": "main.py"}}

- Input: "Crie um plano para adicionar autenticação"
  Output: {"intent": "create_plan", "parameters": {"task_description": "adicionar autenticação"}}

Agora processe:
Input: "{user_input}"
Output:
"""
```

#### 3. Limite o Escopo da Resposta

````python
prompt = """
Sua resposta deve conter APENAS o código Python.
Não inclua explicações, comentários ou markdown.
Não use ```python``` - apenas o código puro.

Tarefa: {task}
"""
````

#### 4. Peça Verificação e Auto-Correção

```python
prompt = """
Crie um plano de testes para este código.

Após criar o plano:
1. Revise se todos os casos edge estão cobertos
2. Verifique se os testes são independentes
3. Confirme que há pelo menos um teste negativo

Se encontrar problemas, corrija-os antes de retornar o resultado final.

**Código:**
{source_code}
"""
```

### Preservação de Estado entre Chamadas

#### Opção 1: Contexto Explícito (Atual)

```python
class SimpleAgent:
    def __init__(self):
        self.history = []

    def process(self, user_input: str) -> str:
        # Incluir histórico no prompt
        context = "\n".join([
            f"User: {h['user']}\nAgent: {h['agent']}"
            for h in self.history
        ])

        prompt = f"""
        Histórico da conversa:
        {context}

        Nova mensagem do usuário: {user_input}
        """

        response = call_gemini(prompt)

        # Salvar no histórico
        self.history.append({
            'user': user_input,
            'agent': response
        })

        return response
```

#### Opção 2: Checkpoints (Futuro - Fase 3)

```python
from context_tool import save_checkpoint, load_checkpoint

# Salvar estado
save_checkpoint(
    name="after_planning",
    files_modified=["plan.md"],
    plan_status={"phase1": "complete"},
    history=conversation_history
)

# Restaurar estado
state = load_checkpoint("after_planning")
conversation_history = state.get("command_history", [])
```

---

## Testes e Qualidade

### Testes Unitários Essenciais

#### Template de Teste Básico

```python
# tests/test_quality_tool.py
import pytest
from agent_tools.quality_tool import analyze_code_quality

def test_analyze_quality_file_not_found():
    """Deve retornar erro para arquivo inexistente."""
    result = analyze_code_quality("arquivo_inexistente.py")
    assert "Erro" in result
    assert "não foi encontrado" in result

def test_analyze_quality_valid_file(tmp_path):
    """Deve analisar arquivo válido sem erros."""
    # Criar arquivo temporário
    test_file = tmp_path / "test.py"
    test_file.write_text("def hello():\n    print('Hello')\n")

    result = analyze_code_quality(str(test_file))
    assert result != ""
    assert "Erro" not in result

def test_analyze_quality_empty_input():
    """Deve tratar entrada vazia."""
    result = analyze_code_quality("")
    assert "Erro" in result
```

#### Executando Testes

```bash
# Instalar pytest
pip install pytest

# Rodar todos os testes
pytest

# Rodar com verbose
pytest -v

# Rodar teste específico
pytest tests/test_quality_tool.py::test_analyze_quality_valid_file
```

### Como Testar Interações com LLM

**Problema**: Testes não devem chamar API real (caro, lento, instável).

**Solução**: Mock da função `call_gemini`.

```python
# tests/test_planning_tool.py
from unittest.mock import patch
from agent_tools.planning_tool import create_action_plan

@patch('agent_tools.planning_tool.call_gemini')
def test_create_action_plan(mock_gemini):
    """Testa criação de plano sem chamar API real."""
    # Definir resposta fake
    mock_gemini.return_value = """
    # Plano de Ação
    ## Fase 1: Setup
    - Tarefa 1.1: Configurar ambiente
    """

    # Executar função
    requirements = "project_goals: [criar API]"
    result = create_action_plan(requirements)

    # Verificar
    assert "Plano de Ação" in result
    assert "Fase 1" in result
    mock_gemini.assert_called_once()
```

### Métricas de Qualidade Realistas

| Métrica                 | Meta                        | Como Medir                 |
| ----------------------- | --------------------------- | -------------------------- |
| **Cobertura de Testes** | >70%                        | `pytest --cov=agent_tools` |
| **Código PEP 8**        | 100%                        | `flake8 agent_tools/`      |
| **Docstrings**          | Todas as funções públicas   | Revisão manual             |
| **Tratamento de Erros** | Todas as chamadas de API/IO | Revisão de código          |
| **Tempo de Resposta**   | <30s para operações normais | Monitoramento manual       |

**Nota**: Não controlamos latência da API Gemini, apenas nosso processamento local.

---

## Diretrizes Operacionais

### Gestão de PROJECT_STATUS.md

#### Quando Atualizar

Atualize `PROJECT_STATUS.md` ao:

- ✅ Completar uma funcionalidade nova
- ✅ Corrigir um bug significativo
- ✅ Concluir uma fase do ROADMAP
- ✅ Identificar problemas/riscos importantes

#### Template de Atualização

```markdown
## [Data] - [Tipo de Mudança]

### O que foi feito

- Item 1
- Item 2

### Arquivos modificados

- `arquivo1.py`
- `arquivo2.py`

### Próximos passos

- [ ] Tarefa pendente 1
- [ ] Tarefa pendente 2

### Riscos identificados

- Risco X: mitigação Y
```

### Checklist Antes de Commit

Use este checklist **antes de cada commit**:

```markdown
## ✅ Checklist de Commit

### Código

- [ ] Código segue PEP 8 (rodei `flake8`)
- [ ] Sem código comentado ou debugging (prints desnecessários)
- [ ] Funções têm docstrings
- [ ] Tratamento de erros implementado

### Testes

- [ ] Testes existentes ainda passam (`pytest`)
- [ ] Novos testes criados (se aplicável)
- [ ] Testei manualmente a funcionalidade

### Documentação

- [ ] README.md atualizado (se nova ferramenta)
- [ ] PROJECT_STATUS.md atualizado
- [ ] Comentários de código adicionados onde necessário

### Git

- [ ] Mensagem de commit descritiva
- [ ] Formato: `[TIPO] Descrição concisa`
  - FEAT: nova funcionalidade
  - FIX: correção de bug
  - REFACTOR: refatoração
  - DOCS: documentação
  - TEST: testes
```

### Políticas de Commit

#### Formato de Mensagem

```bash
[TIPO] Descrição concisa em português (max 50 chars)

Descrição detalhada (se necessário):
- Contexto da mudança
- Motivação
- Impacto

Refs: #issue (se aplicável)
```

#### Exemplos

```bash
✅ Bom:
[FEAT] Adiciona ferramenta de análise de arquitetura

✅ Bom:
[FIX] Corrige erro de encoding em quality_tool

✅ Bom:
[REFACTOR] Simplifica lógica de interpretação de intenção

❌ Evite:
fix bug
update
WIP
mudanças
```

#### Quando NÃO Fazer Commit

- ❌ Código não compila/executa
- ❌ Testes estão falhando
- ❌ Código de debugging presente (prints excessivos)
- ❌ Mudanças não relacionadas misturadas
- ❌ Trabalho incompleto sem flag WIP

---

## Troubleshooting

### Problemas Comuns e Soluções

#### 1. Erro: "GEMINI_API_KEY não encontrada"

**Sintoma:**

```
Erro: A variável de ambiente GEMINI_API_KEY não foi encontrada.
```

**Causa**: Arquivo `.env` não existe ou está mal configurado.

**Solução:**

```bash
# 1. Criar arquivo .env na raiz do projeto
echo "GEMINI_API_KEY='sua_chave_aqui'" > .env

# 2. Verificar se está no lugar certo
ls -la .env  # Deve estar no mesmo nível que README.md

# 3. Testar
python agent_tools/gemini_api.py
```

#### 2. Rate Limit / Quota Exceeded

**Sintoma:**

```
Error 429: Resource has been exhausted
```

**Causa**: Excedeu limite de requisições da API Gemini.

**Solução:**

```python
# Adicionar delay entre chamadas
import time

for file in files:
    result = call_gemini(prompt)
    time.sleep(1)  # Esperar 1 segundo entre chamadas
```

**Limites típicos** (verificar documentação atualizada):

- Gemini Free: 60 requisições/minuto
- Gemini Pro: Maior limite baseado em plano

#### 3. Erro de Encoding/UnicodeDecodeError

**Sintoma:**

```
UnicodeDecodeError: 'utf-8' codec can't decode byte...
```

**Causa**: Arquivo não está em UTF-8.

**Solução:**

```python
# Tentar múltiplos encodings
def read_file_safe(file_path: str) -> str:
    encodings = ['utf-8', 'latin-1', 'cp1252']

    for encoding in encodings:
        try:
            return Path(file_path).read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError(f"Não foi possível ler {file_path} com encodings suportados")
```

#### 4. Prompt Retorna JSON Mal-Formado

**Sintoma:**

```
json.JSONDecodeError: Expecting value: line 1 column 1
```

**Causa**: LLM retornou texto ao invés de JSON válido.

**Solução:**

````python
def extract_json_safe(response: str) -> dict:
    """Extrai JSON da resposta com fallback."""
    try:
        # Tentar parsear direto
        return json.loads(response)
    except json.JSONDecodeError:
        # Tentar extrair de markdown
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0].strip()
            return json.loads(json_str)

        # Último recurso: retornar estrutura padrão
        print(f"WARN: Não foi possível extrair JSON: {response[:100]}",
              file=sys.stderr)
        return {"intent": "unknown", "parameters": {}}
````

#### 5. Interpretação de Intenção Incorreta

**Sintoma**: Agente executa ferramenta errada.

**Causa**: Prompt de interpretação não é específico o suficiente.

**Solução**: Melhorar prompt com exemplos explícitos:

```python
prompt = f"""
Você interpreta comandos de usuário e identifica a intenção.

IMPORTANTE: Seja muito específico. Analise as palavras-chave:
- "analise", "qualidade", "revise" → analyze_quality
- "plano", "planeje", "organize" → create_plan
- "documentação", "documente", "README" → generate_docs
- "requisitos", "especificação" → create_requirements
- "teste", "scaffold", "test" → scaffold_test
- "arquitetura", "design" → propose_architecture

Exemplos corretos:
- "Analise meu código" → analyze_quality
- "Faça um plano" → create_plan
- "Crie os requisitos" → create_requirements

Comando do usuário: "{user_input}"

Responda APENAS com JSON:
{{"intent": "nome_intencao", "parameters": {{...}}}}
"""
```

#### 6. Ferramenta Não Encontrada pelo core.py

**Sintoma**:

```
Agente: A intenção 'X' foi reconhecida, mas não há ferramenta registrada.
```

**Causa**: Ferramenta não foi registrada no `ToolRegistry`.

**Solução**:

```python
# Em core.py, método _register_tools()
def _register_tools(self):
    self.tool_registry.register_tool("analyze_quality", "quality_tool.py")
    self.tool_registry.register_tool("create_plan", "planning_tool.py")
    # ... adicionar nova ferramenta aqui:
    self.tool_registry.register_tool("nome_intencao", "sua_tool.py")
```

---

## Apêndices

### Apêndice A: Templates e Checklists

#### Template: Nova Ferramenta Simples

```python
"""
nome_tool.py - Breve descrição da ferramenta
"""
import argparse
import sys
import os
from textwrap import dedent

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from gemini_api import call_gemini

def funcao_principal(parametro: str) -> str:
    """
    Descrição da função.

    Args:
        parametro: Descrição do parâmetro

    Returns:
        Resultado do processamento
    """
    if not parametro:
        return "Erro: Parâmetro obrigatório."

    prompt = f"""
    Você é um especialista em X.
    Tarefa: Y

    Input: {parametro}
    """

    try:
        return call_gemini(dedent(prompt))
    except Exception as e:
        return f"Erro: {e}"

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Descrição da ferramenta")
    parser.add_argument("parametro", type=str, help="Descrição do parâmetro")
    args = parser.parse_args()

    print("--- Resultado ---")
    print(funcao_principal(args.parametro))
    print("--- Fim ---")
```

#### Checklist: Code Review

```markdown
## Checklist de Code Review

### Funcionalidade

- [ ] Código faz o que deveria fazer
- [ ] Casos edge tratados
- [ ] Entrada inválida é rejeitada graciosamente

### Qualidade

- [ ] Código é legível e auto-explicativo
- [ ] Nomes de variáveis são descritivos
- [ ] Funções têm responsabilidade única
- [ ] Sem duplicação de código

### Erros

- [ ] Tratamento de exceções adequado
- [ ] Mensagens de erro são informativas
- [ ] Logs de debug onde apropriado

### Testes

- [ ] Testes cobrem casos principais
- [ ] Testes cobrem casos edge
- [ ] Testes são independentes

### Documentação

- [ ] Docstrings presentes
- [ ] Comentários onde código é complexo
- [ ] README atualizado se necessário
```

### Apêndice B: Referências Rápidas

#### Comandos Git Úteis

```bash
# Status do repositório
git status

# Adicionar arquivos
git add arquivo.py
git add .  # Adiciona tudo

# Commit
git commit -m "[TIPO] Mensagem"

# Ver histórico
git log --oneline

# Desfazer mudanças locais
git checkout -- arquivo.py

# Ver diferenças
git diff
```

#### Comandos Python Úteis

```bash
# Ativar ambiente virtual
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\activate   # Windows

# Instalar dependências
pip install -r requirements.txt

# Rodar ferramenta
python agent_tools/nome_tool.py argumentos

# Rodar testes
pytest
pytest -v  # Verbose
pytest --cov=agent_tools  # Com cobertura

# Verificar estilo
flake8 agent_tools/
```

### Apêndice C: Recursos Adicionais

#### Documentação

- [API Gemini](https://ai.google.dev/docs)
- [Python argparse](https://docs.python.org/3/library/argparse.html)
- [pytest](https://docs.pytest.org/)
- [PEP 8](https://pep8.org/)

#### Arquivos do Projeto

- ROADMAP.md - Fases de implementação
- PROJECT_STATUS.md - Status atual do projeto
- .kiro/specs/ - Especificações detalhadas para funcionalidades complexas (ver metodologia DOE)

---

## Apêndice C: Metodologia de Especificações (Specs)

Esta seção contém os templates detalhados para o **Fluxo de Desenvolvimento Orientado por Especificações (DOE)**.

### Estrutura de uma Spec Completa

```
.kiro/specs/nome-da-funcionalidade/
├── requirements.md    # User stories e critérios de aceitação
├── design.md         # Arquitetura técnica e componentes
└── tasks.md          # Plano de implementação detalhado
```

#### Template: requirements.md

```markdown
# Requirements: [Nome da Funcionalidade]

## Introdução

Breve descrição do que será implementado e por quê.

## User Stories

### Story 1: [Título]

**Como** [tipo de usuário]
**Eu quero** [funcionalidade]
**Para que** [benefício/valor]

#### Critérios de Aceitação

1. QUANDO [situação] ENTÃO sistema DEVE [comportamento]
2. SE [condição] ENTÃO sistema DEVE [resposta]
3. DADO [contexto] QUANDO [ação] ENTÃO [resultado esperado]

### Story 2: [Título]

[Repetir estrutura...]

## Requisitos Não-Funcionais

- Performance: [métricas específicas]
- Usabilidade: [critérios de UX]
- Compatibilidade: [restrições técnicas]
- Segurança: [considerações de segurança]
```

#### Template: design.md

````markdown
# Design: [Nome da Funcionalidade]

## Visão Geral

Descrição de alto nível da solução proposta.

## Arquitetura

### Componentes Principais

1. **ComponenteA**: Responsabilidade X
2. **ComponenteB**: Responsabilidade Y
3. **ComponenteC**: Responsabilidade Z

### Fluxo de Dados

```mermaid
graph LR
    A[Input] --> B[Processamento]
    B --> C[Output]
```
````

### Interfaces

```python
class NovaFuncionalidade:
    def metodo_principal(self, input: str) -> str:
        """Descrição do método."""
        pass
```

## Decisões de Design

- **Decisão 1**: Escolhemos X porque Y
- **Decisão 2**: Optamos por A ao invés de B devido a Z

## Considerações de Implementação

- Dependências necessárias
- Pontos de integração
- Possíveis desafios técnicos

````

#### Template: tasks.md
```markdown
# Plano de Implementação: [Nome da Funcionalidade]

## Tarefas Principais

- [ ] 1. Configurar estrutura base
  - Criar arquivos principais
  - Definir interfaces básicas
  - _Requisitos: Story 1_

- [ ] 2. Implementar funcionalidade core
  - [ ] 2.1 Implementar ComponenteA
    - Lógica principal do componente
    - Tratamento de erros
    - _Requisitos: Story 1, critério 1_

  - [ ] 2.2 Implementar ComponenteB
    - Integração com ComponenteA
    - Validação de dados
    - _Requisitos: Story 1, critério 2_

- [ ]* 3. Criar testes unitários
  - [ ]* 3.1 Testes para ComponenteA
  - [ ]* 3.2 Testes para ComponenteB
  - _Requisitos: Todos_

- [ ] 4. Integração e documentação
  - Integrar com sistema existente
  - Atualizar documentação
  - _Requisitos: Story 2_

## Critérios de Conclusão
- [ ] Todos os critérios de aceitação atendidos
- [ ] Testes passando (se implementados)
- [ ] Documentação atualizada
- [ ] Code review aprovado
````

### Workflow de Desenvolvimento com Specs

O fluxo de trabalho visual e um exemplo real podem ser encontrados na seção principal Metodologias de Fluxo de Trabalho.

### Benefícios da Metodologia de Specs

#### Para Problemas Complexos

- ✅ **Clareza**: Força definição clara antes da implementação
- ✅ **Qualidade**: Design cuidadoso reduz retrabalho
- ✅ **Testabilidade**: Critérios específicos facilitam testes
- ✅ **Documentação**: Processo gera documentação automaticamente

#### Para Colaboração

- ✅ **Comunicação**: Specs servem como contrato claro
- ✅ **Review**: Fácil revisar design antes de implementar
- ✅ **Onboarding**: Novos desenvolvedores entendem rapidamente
- ✅ **Manutenção**: Decisões técnicas documentadas

### Quando NÃO Usar Specs

- ❌ Protótipos rápidos ou experimentos
- ❌ Correções urgentes de bugs críticos
- ❌ Mudanças triviais (< 2 horas de trabalho)
- ❌ Quando requisitos são extremamente claros e simples

---

## Apêndice D: Metodologias Avançadas de Desenvolvimento

### Análise Incremental de Contexto (AIC)

**Quando usar**: Ao trabalhar com codebases grandes ou problemas com muitas variáveis.

#### Princípio

Construir entendimento gradualmente, validando cada camada antes de avançar.

```python
def analyze_incrementally():
    """Template para análise incremental."""

    # Camada 1: Estrutura básica
    print("=== CAMADA 1: ESTRUTURA ===")
    structure = analyze_project_structure()
    validate_understanding("Estrutura está clara?", structure)

    # Camada 2: Fluxo de dados
    print("=== CAMADA 2: FLUXO DE DADOS ===")
    data_flow = trace_data_flow(structure)
    validate_understanding("Fluxo está mapeado?", data_flow)

    # Camada 3: Pontos de integração
    print("=== CAMADA 3: INTEGRAÇÕES ===")
    integrations = identify_integration_points(data_flow)
    validate_understanding("Integrações identificadas?", integrations)

    return build_complete_picture(structure, data_flow, integrations)

def validate_understanding(question: str, context: dict):
    """Força validação antes de prosseguir."""
    print(f"CHECKPOINT: {question}")
    print(f"Contexto atual: {context}")
    # Pausa para reflexão/validação
```

#### Exemplo Prático: Analisando Sistema de Cache

```markdown
## Análise Incremental: Sistema de Cache

### Camada 1: Componentes

- CacheManager: Coordena operações
- CacheEntry: Estrutura de dados
- Configuração: optimization_config.json

### Camada 2: Fluxo

1. Request → CacheManager.get()
2. Se hit: retorna dados
3. Se miss: processa + armazena
4. Limpeza automática por TTL

### Camada 3: Integrações

- DataVolumeManager usa cache
- ResourceMonitor monitora uso
- Configuração controla comportamento

### Síntese

Cache híbrido (memória+disco) com invalidação inteligente
```

### Desenvolvimento Orientado por Hipóteses (DOH)

**Quando usar**: Ao enfrentar bugs complexos ou comportamentos inesperados.

#### Framework

```markdown
## Template DOH

### Hipótese

**H1**: [Causa provável do problema]

### Predição

**Se H1 for verdadeira, então**: [comportamento esperado]

### Teste

**Experimento**: [como testar a hipótese]
**Resultado**: [o que aconteceu]
**Conclusão**: [hipótese confirmada/refutada]

### Próxima Ação

- Se confirmada: implementar solução
- Se refutada: formular H2
```

#### Exemplo Real

````markdown
### Problema: Cache não está funcionando

#### Hipótese H1

**H1**: TTL está muito baixo, causando expiração prematura

**Predição**: Se aumentar TTL, cache hit rate deve melhorar

**Teste**:

```python
# Antes: TTL = 1 hora
config.cache_ttl_hours = 24  # Teste: 24 horas
# Medir hit rate por 1 dia
```
````

**Resultado**: Hit rate subiu de 30% para 75%
**Conclusão**: H1 confirmada ✅

#### Ação: Ajustar TTL padrão para 24h

````

### Padrão de Validação Contínua (PVC)

**Princípio**: Validar suposições em cada etapa do desenvolvimento.

```python
class ContinuousValidator:
    def __init__(self):
        self.assumptions = []
        self.validations = []

    def assume(self, description: str, condition: callable):
        """Registra uma suposição que deve ser validada."""
        self.assumptions.append({
            'description': description,
            'condition': condition,
            'validated': False
        })

    def validate_all(self):
        """Valida todas as suposições registradas."""
        for assumption in self.assumptions:
            try:
                result = assumption['condition']()
                assumption['validated'] = result
                status = "✅" if result else "❌"
                print(f"{status} {assumption['description']}")
            except Exception as e:
                print(f"❌ {assumption['description']} - Erro: {e}")

    def get_unvalidated(self):
        """Retorna suposições não validadas."""
        return [a for a in self.assumptions if not a['validated']]

# Uso prático
validator = ContinuousValidator()

# Registrar suposições
validator.assume(
    "API Gemini responde em < 30s",
    lambda: test_api_response_time() < 30
)

validator.assume(
    "Cache funciona corretamente",
    lambda: test_cache_hit_rate() > 0.5
)

# Validar antes de prosseguir
validator.validate_all()
````

### Metodologia de Refatoração Segura (MRS)

**Quando usar**: Ao modificar código crítico ou complexo.

#### Processo em 6 Etapas

```markdown
## MRS - Metodologia de Refatoração Segura

### 1. FOTOGRAFAR (Snapshot)

- [ ] Commit atual: estado funcional
- [ ] Testes passando: 100%
- [ ] Documentar comportamento atual

### 2. CERCAR (Surround)

- [ ] Criar testes que cobrem área a ser refatorada
- [ ] Testes de integração para comportamento externo
- [ ] Testes de unidade para lógica interna

### 3. ISOLAR (Isolate)

- [ ] Identificar interfaces/contratos
- [ ] Minimizar dependências
- [ ] Criar abstrações se necessário

### 4. TRANSFORMAR (Transform)

- [ ] Refatorar em pequenos passos
- [ ] Executar testes após cada mudança
- [ ] Manter funcionalidade externa inalterada

### 5. VALIDAR (Validate)

- [ ] Todos os testes passam
- [ ] Performance não degradou
- [ ] Comportamento externo idêntico

### 6. LIMPAR (Clean)

- [ ] Remover código morto
- [ ] Atualizar documentação
- [ ] Commit final com mensagem descritiva
```

### Análise de Impacto Sistêmico (AIS)

**Quando usar**: Antes de mudanças que podem afetar múltiplos componentes.

```python
def analyze_system_impact(change_description: str):
    """Analisa impacto de uma mudança no sistema."""

    impact_analysis = {
        'direct_impact': [],      # Componentes diretamente afetados
        'indirect_impact': [],    # Componentes indiretamente afetados
        'risk_level': 'low',      # low/medium/high
        'rollback_plan': '',      # Como reverter se necessário
        'testing_strategy': [],   # Como testar a mudança
        'monitoring_points': []   # O que monitorar após mudança
    }

    # Exemplo de análise
    if 'cache' in change_description.lower():
        impact_analysis.update({
            'direct_impact': ['CacheManager', 'DataVolumeManager'],
            'indirect_impact': ['AgentPresenter', 'todas as ferramentas'],
            'risk_level': 'medium',
            'rollback_plan': 'Reverter para processamento direto',
            'testing_strategy': [
                'Testar hit/miss rates',
                'Testar performance com/sem cache',
                'Testar limpeza automática'
            ],
            'monitoring_points': [
                'Taxa de acerto do cache',
                'Uso de memória',
                'Tempo de resposta'
            ]
        })

    return impact_analysis
```

### Padrão de Desenvolvimento Defensivo (PDD)

**Princípio**: Assumir que tudo pode dar errado e se preparar para isso.

```python
def defensive_function(input_data):
    """Template para programação defensiva."""

    # 1. Validação de entrada rigorosa
    if input_data is None:
        raise ValueError("Input não pode ser None")

    if not isinstance(input_data, str):
        raise TypeError(f"Esperado str, recebido {type(input_data)}")

    if len(input_data.strip()) == 0:
        raise ValueError("Input não pode ser vazio")

    # 2. Validação de estado do sistema
    if not system_is_ready():
        raise RuntimeError("Sistema não está pronto")

    # 3. Processamento com múltiplos pontos de verificação
    try:
        step1_result = process_step1(input_data)
        assert step1_result is not None, "Step 1 retornou None"

        step2_result = process_step2(step1_result)
        assert len(step2_result) > 0, "Step 2 retornou resultado vazio"

        final_result = finalize(step2_result)

        # 4. Validação de saída
        validate_output(final_result)

        return final_result

    except Exception as e:
        # 5. Logging detalhado para debugging
        logger.error(f"Erro em defensive_function: {e}")
        logger.error(f"Input: {input_data}")
        logger.error(f"Estado do sistema: {get_system_state()}")

        # 6. Fallback gracioso
        return get_safe_fallback_result()

def validate_output(result):
    """Valida resultado antes de retornar."""
    if result is None:
        raise ValueError("Resultado não pode ser None")

    if hasattr(result, '__len__') and len(result) == 0:
        raise ValueError("Resultado não pode ser vazio")

    # Validações específicas do domínio
    if isinstance(result, str) and 'error' in result.lower():
        raise ValueError(f"Resultado contém erro: {result}")
```

### Metodologia de Testes Orientados por Cenários (MTOC)

**Quando usar**: Para garantir que funcionalidades complexas funcionam em cenários reais.

```python
class ScenarioTest:
    """Framework para testes baseados em cenários."""

    def __init__(self, scenario_name: str):
        self.scenario_name = scenario_name
        self.steps = []
        self.context = {}

    def given(self, description: str, setup_func: callable):
        """Define pré-condições."""
        self.steps.append(('GIVEN', description, setup_func))
        return self

    def when(self, description: str, action_func: callable):
        """Define ação principal."""
        self.steps.append(('WHEN', description, action_func))
        return self

    def then(self, description: str, assertion_func: callable):
        """Define resultado esperado."""
        self.steps.append(('THEN', description, assertion_func))
        return self

    def execute(self):
        """Executa o cenário completo."""
        print(f"\n=== CENÁRIO: {self.scenario_name} ===")

        for step_type, description, func in self.steps:
            print(f"{step_type}: {description}")
            try:
                result = func(self.context)
                if result is not None:
                    self.context.update(result)
                print("  ✅ Sucesso")
            except Exception as e:
                print(f"  ❌ Falhou: {e}")
                raise

# Exemplo de uso
def test_cache_optimization_scenario():
    """Testa cenário completo de otimização com cache."""

    scenario = ScenarioTest("Otimização com Cache para Projeto Grande")

    scenario.given(
        "Um projeto com mais de 50k caracteres",
        lambda ctx: {'project_size': 75000, 'files': ['large_file.py']}
    ).when(
        "O usuário solicita análise de qualidade",
        lambda ctx: {'result': analyze_code_quality(ctx['files'][0])}
    ).then(
        "O sistema deve usar cache e otimizações",
        lambda ctx: assert_optimization_applied(ctx['result'])
    ).then(
        "O resultado deve ser retornado em menos de 30s",
        lambda ctx: assert_response_time_under(30)
    )

    scenario.execute()
```

### Padrão de Documentação Viva (PDV)

**Princípio**: Documentação que se atualiza automaticamente e reflete o estado real do código.

```python
def generate_living_documentation():
    """Gera documentação baseada no código atual."""

    doc = {
        'tools': discover_tools(),
        'apis': discover_api_endpoints(),
        'configs': discover_configurations(),
        'tests': discover_test_coverage(),
        'performance': get_performance_metrics()
    }

    # Gerar markdown automaticamente
    markdown = f"""
# Documentação Viva - {datetime.now().strftime('%Y-%m-%d')}

## Ferramentas Disponíveis ({len(doc['tools'])})
{format_tools_list(doc['tools'])}

## Configurações Ativas
{format_configs(doc['configs'])}

## Cobertura de Testes: {doc['tests']['coverage']}%
{format_test_summary(doc['tests'])}

## Métricas de Performance
{format_performance_metrics(doc['performance'])}

---
*Documentação gerada automaticamente em {datetime.now()}*
"""

    return markdown

# Integração com CI/CD
def update_living_docs():
    """Atualiza documentação viva após mudanças."""
    docs = generate_living_documentation()

    with open('LIVING_DOCS.md', 'w') as f:
        f.write(docs)

    print("📚 Documentação viva atualizada")
```

---

**Lembre-se**: Essas metodologias são ferramentas complementares. Use-as conforme a necessidade:

- **AIC**: Para entender sistemas complexos
- **DOH**: Para debugging sistemático
- **PVC**: Para validação contínua
- **MRS**: Para refatoração segura
- **AIS**: Para análise de impacto
- **PDD**: Para código robusto
- **MTOC**: Para testes realistas
- **PDV**: Para documentação sempre atualizada

A metodologia de specs continua sendo a base para funcionalidades complexas, mas essas abordagens complementam e enriquecem o processo de desenvolvimento.

---

## Apêndice E: Padrões de Comunicação e Colaboração

### Metodologia de Comunicação Estruturada (MCS)

**Quando usar**: Ao reportar problemas, propor soluções ou documentar decisões.

#### Template SBAR (Situation-Background-Assessment-Recommendation)

```markdown
## [TÍTULO DO PROBLEMA/PROPOSTA]

### Situação (O QUE)

- Descrição objetiva do que está acontecendo
- Fatos observáveis, sem interpretação

### Background (CONTEXTO)

- Informações relevantes de contexto
- Histórico que levou à situação atual
- Tentativas anteriores de resolução

### Assessment (ANÁLISE)

- Sua análise da situação
- Possíveis causas identificadas
- Impacto atual e potencial

### Recommendation (AÇÃO)

- Ações específicas recomendadas
- Próximos passos claros
- Critérios de sucesso
```

#### Exemplo Prático

```markdown
## Rate Limiting Causando Falhas Frequentes

### Situação

- 15% das requisições para API Gemini retornam erro 429
- Problema ocorre principalmente durante análise de projetos grandes
- Usuários reportam frustração com falhas intermitentes

### Background

- Limite atual: 60 req/min (API Gemini free tier)
- Sistema faz múltiplas chamadas sequenciais sem controle
- Problema identificado há 3 dias, sem solução implementada

### Assessment

- Causa raiz: ausência de rate limiting no código
- Impacto: experiência do usuário degradada
- Risco: usuários podem abandonar ferramenta

### Recommendation

- Implementar RateLimiter com delay adaptativo
- Adicionar retry com backoff exponencial
- Monitorar taxa de sucesso pós-implementação
- Prazo: 2 dias úteis
```

### Padrão de Decisões Arquiteturais (PDA)

**Quando usar**: Ao tomar decisões técnicas importantes que afetam o projeto.

#### Template ADR (Architecture Decision Record)

```markdown
# ADR-[NÚMERO]: [Título da Decisão]

**Status**: [Proposta/Aceita/Rejeitada/Substituída]
**Data**: [YYYY-MM-DD]
**Decisores**: [Quem participou da decisão]

## Contexto

Descrição da situação que motivou a decisão.

## Opções Consideradas

1. **Opção A**: [Descrição]

   - Prós: [vantagens]
   - Contras: [desvantagens]

2. **Opção B**: [Descrição]
   - Prós: [vantagens]
   - Contras: [desvantagens]

## Decisão

Opção escolhida e justificativa.

## Consequências

- Positivas: [benefícios esperados]
- Negativas: [trade-offs aceitos]
- Neutras: [outros impactos]

## Notas de Implementação

Detalhes técnicos relevantes para implementação.
```

### Metodologia de Code Review Estruturado (MCRS)

#### Checklist de Review por Camadas

```markdown
## Code Review - Checklist Estruturado

### Camada 1: Funcionalidade

- [ ] Código faz o que deveria fazer?
- [ ] Casos edge estão cobertos?
- [ ] Tratamento de erros adequado?
- [ ] Performance aceitável?

### Camada 2: Qualidade

- [ ] Código é legível e auto-explicativo?
- [ ] Nomes são descritivos?
- [ ] Funções têm responsabilidade única?
- [ ] Sem duplicação desnecessária?

### Camada 3: Arquitetura

- [ ] Segue padrões do projeto?
- [ ] Integração com componentes existentes?
- [ ] Não introduz dependências desnecessárias?
- [ ] Mantém separação de responsabilidades?

### Camada 4: Manutenibilidade

- [ ] Documentação adequada?
- [ ] Testes cobrem funcionalidade?
- [ ] Fácil de modificar no futuro?
- [ ] Configurações externalizadas?

### Feedback Estruturado

**Positivos**: [O que está bem feito]
**Melhorias**: [Sugestões específicas]
**Bloqueadores**: [Problemas que impedem merge]
```

### Padrão de Comunicação de Progresso (PCP)

#### Template de Status Update

```markdown
## Status Update - [Data]

### ✅ Concluído

- [Item 1] - [Breve descrição do resultado]
- [Item 2] - [Impacto/benefício alcançado]

### 🚧 Em Progresso

- [Item 3] - [% completo] - [Previsão de conclusão]
- [Item 4] - [Próximo milestone]

### 🔴 Bloqueadores

- [Bloqueador 1] - [Impacto] - [Ação necessária]
- [Bloqueador 2] - [Quem pode ajudar]

### 📋 Próximos Passos

- [ ] [Ação 1] - [Responsável] - [Prazo]
- [ ] [Ação 2] - [Dependências]

### 📊 Métricas

- Testes passando: [X/Y]
- Cobertura: [%]
- Performance: [métrica relevante]
```

### Metodologia de Onboarding Técnico (MOT)

#### Framework para Transferência de Conhecimento

```markdown
## Onboarding Técnico - [Componente/Feature]

### Visão Geral (5 min)

- **O que faz**: [Propósito em 1 frase]
- **Por que existe**: [Problema que resolve]
- **Como se encaixa**: [Relação com sistema maior]

### Arquitetura (15 min)

- **Componentes principais**: [Lista com responsabilidades]
- **Fluxo de dados**: [Diagrama ou descrição]
- **Pontos de integração**: [Onde conecta com outros sistemas]

### Código Importante (20 min)

- **Arquivo principal**: [Caminho e função principal]
- **Configurações**: [Onde e como configurar]
- **Testes**: [Como executar e interpretar]

### Cenários Comuns (15 min)

- **Uso típico**: [Exemplo passo-a-passo]
- **Debugging**: [Como investigar problemas]
- **Modificações**: [Como fazer mudanças seguras]

### Recursos (5 min)

- **Documentação**: [Links relevantes]
- **Contatos**: [Quem procurar para dúvidas]
- **Próximos passos**: [O que fazer depois]
```

### Padrão de Retrospectiva Técnica (PRT)

#### Template para Análise de Projetos/Sprints

```markdown
## Retrospectiva Técnica - [Período/Projeto]

### 🎯 Objetivos vs Resultados

| Objetivo | Status   | Comentário   |
| -------- | -------- | ------------ |
| [Meta 1] | ✅/❌/🔄 | [Observação] |
| [Meta 2] | ✅/❌/🔄 | [Observação] |

### 🚀 O que funcionou bem

- [Prática/Decisão 1] - [Por que foi efetiva]
- [Prática/Decisão 2] - [Resultado positivo]

### 🔧 O que pode melhorar

- [Área 1] - [Problema identificado] - [Sugestão de melhoria]
- [Área 2] - [Impacto negativo] - [Ação proposta]

### 📚 Lições Aprendidas

- **Técnica**: [Aprendizado técnico específico]
- **Processo**: [Melhoria de processo identificada]
- **Comunicação**: [Insight sobre colaboração]

### 🎯 Ações para Próximo Período

- [ ] [Ação 1] - [Responsável] - [Prazo]
- [ ] [Ação 2] - [Como medir sucesso]

### 📊 Métricas de Qualidade

- **Bugs encontrados**: [Número] - [Tendência]
- **Tempo de desenvolvimento**: [Estimado vs Real]
- **Satisfação da equipe**: [1-5] - [Comentários]
```

### Metodologia de Documentação Incremental (MDI)

#### Princípio: Documentar conforme desenvolve

```python
class IncrementalDocumentation:
    """Documenta decisões e conhecimento durante desenvolvimento."""

    def __init__(self, project_name: str):
        self.project_name = project_name
        self.decisions = []
        self.learnings = []
        self.todos = []

    def record_decision(self, decision: str, rationale: str):
        """Registra decisão técnica com justificativa."""
        self.decisions.append({
            'timestamp': datetime.now(),
            'decision': decision,
            'rationale': rationale
        })

    def record_learning(self, topic: str, insight: str):
        """Registra aprendizado durante desenvolvimento."""
        self.learnings.append({
            'timestamp': datetime.now(),
            'topic': topic,
            'insight': insight
        })

    def add_todo(self, task: str, priority: str = 'medium'):
        """Adiciona item para fazer depois."""
        self.todos.append({
            'task': task,
            'priority': priority,
            'added': datetime.now()
        })

    def generate_summary(self) -> str:
        """Gera resumo da documentação incremental."""
        return f"""
# Documentação Incremental - {self.project_name}

## Decisões Tomadas ({len(self.decisions)})
{self._format_decisions()}

## Aprendizados ({len(self.learnings)})
{self._format_learnings()}

## TODOs Pendentes ({len(self.todos)})
{self._format_todos()}

---
Gerado em {datetime.now()}
"""

# Uso durante desenvolvimento
doc = IncrementalDocumentation("Sistema de Cache")

# Registrar decisões conforme tomadas
doc.record_decision(
    "Usar cache híbrido (memória + disco)",
    "Memória para acesso rápido, disco para persistência"
)

# Registrar aprendizados
doc.record_learning(
    "TTL de cache",
    "24h é ideal para nosso caso de uso, balanceia freshness vs performance"
)

# Adicionar TODOs
doc.add_todo("Implementar compressão de dados no cache", "low")
```

---

**Resumo das Metodologias Complementares**:

1. **AIC** - Análise Incremental de Contexto
2. **DOH** - Desenvolvimento Orientado por Hipóteses
3. **PVC** - Padrão de Validação Contínua
4. **MRS** - Metodologia de Refatoração Segura
5. **AIS** - Análise de Impacto Sistêmico
6. **PDD** - Padrão de Desenvolvimento Defensivo
7. **MTOC** - Metodologia de Testes Orientados por Cenários
8. **PDV** - Padrão de Documentação Viva
9. **MCS** - Metodologia de Comunicação Estruturada
10. **PDA** - Padrão de Decisões Arquiteturais
11. **MCRS** - Metodologia de Code Review Estruturado
12. **PCP** - Padrão de Comunicação de Progresso
13. **MOT** - Metodologia de Onboarding Técnico
14. **PRT** - Padrão de Retrospectiva Técnica
15. **MDI** - Metodologia de Documentação Incremental

Essas metodologias cobrem todo o ciclo de desenvolvimento, desde análise inicial até comunicação e documentação, complementando perfeitamente a metodologia de specs já estabelecida.

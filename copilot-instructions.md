# Guia de Desenvolvimento: Agent-Tools-Toolkit

> **Guia prático e acionável** para desenvolvimento do projeto agent-tools-toolkit.  
> Para metodologia detalhada, consulte [METHODOLOGY_REFERENCE.md](METHODOLOGY_REFERENCE.md)

## Índice

1. [Introdução](#introdução)
2. [Princípios Fundamentais](#princípios-fundamentais)
3. [Workflow de Desenvolvimento](#workflow-de-desenvolvimento)
4. [Padrões de Código](#padrões-de-código)
5. [Gestão de Contexto para LLMs](#gestão-de-contexto-para-llms)
6. [Testes e Qualidade](#testes-e-qualidade)
7. [Diretrizes Operacionais](#diretrizes-operacionais)
8. [Troubleshooting](#troubleshooting)
9. [Apêndices](#apêndices)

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

```python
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
if "```json" in response:
    json_str = response.split("```json")[1].split("```")[0].strip()
    data = json.loads(json_str)
    print(data)
```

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

```python
prompt = """
Sua resposta deve conter APENAS o código Python.
Não inclua explicações, comentários ou markdown.
Não use ```python``` - apenas o código puro.

Tarefa: {task}
"""
```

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

| Métrica | Meta | Como Medir |
|---------|------|------------|
| **Cobertura de Testes** | >70% | `pytest --cov=agent_tools` |
| **Código PEP 8** | 100% | `flake8 agent_tools/` |
| **Docstrings** | Todas as funções públicas | Revisão manual |
| **Tratamento de Erros** | Todas as chamadas de API/IO | Revisão de código |
| **Tempo de Resposta** | <30s para operações normais | Monitoramento manual |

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
```python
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
```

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

- [ROADMAP.md](ROADMAP.md) - Fases de implementação
- [PROJECT_STATUS.md](PROJECT_STATUS.md) -
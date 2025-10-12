# Guia de Uso - Sistema Metodológico

**Versão**: 1.0.0  
**Data**: 10 de Novembro de 2025

## 🎯 Introdução

O Sistema Metodológico do Agent Tools Toolkit implementa desenvolvimento orientado por especificações de forma automatizada. Este guia mostra como usar as funcionalidades metodológicas para melhorar seu processo de desenvolvimento.

## 🚀 Início Rápido

### 1. Verificar Instalação

```bash
# Verificar se o sistema metodológico está disponível
python -c "from agent_tools.methodology import generate_spec; print('✅ Sistema metodológico disponível')"
```

### 2. Executar o Agent Tools

```bash
# Iniciar o agente
python agent_tools/run_agent.py

# Ou via módulo
python -m agent_tools.run_agent
```

### 3. Comandos Básicos

```bash
# Dentro do agente, use:
/methodology-help    # Ver todos os comandos disponíveis
/spec               # Ajuda sobre especificações
/impact             # Ajuda sobre análise de impacto
```

## 📋 Funcionalidades Disponíveis

### 1. Geração de Especificações

#### Comando Direto
```
/spec
```

#### Linguagem Natural
```
"Gere uma especificação para sistema de login"
"Crie requisitos para API de pagamentos"
"Especifique um dashboard de vendas"
```

#### Exemplo Completo
```
Usuário: Gere uma especificação para sistema de notificações push

Agente: Intenção 'generate_spec' reconhecida. Executando a ferramenta 'methodology/spec_tool.py'...

[Sistema gera especificação estruturada com:]
- Introdução e propósito
- User Stories no formato padrão
- Critérios de aceitação EARS
- Requisitos não-funcionais
```

### 2. Análise de Impacto

#### Comando Direto
```
/impact
```

#### Linguagem Natural
```
"Analise o impacto de adicionar OAuth"
"Qual o impacto de mudar o banco de dados?"
"Avalie o impacto desta nova funcionalidade"
```

#### Exemplo Completo
```
Usuário: Analise o impacto de adicionar autenticação OAuth ao sistema

Agente: Intenção 'analyze_impact' reconhecida. Executando a ferramenta 'methodology/impact_analysis_tool.py'...

[Sistema analisa e retorna:]
- Componentes diretamente afetados
- Componentes indiretamente afetados
- Nível de risco (low/medium/high)
- Estratégia de testes recomendada
```

### 3. Ciclo Metodológico Completo

#### Comando Direto
```
/methodology
```

#### Linguagem Natural
```
"Execute metodologia para sistema de e-commerce"
"Inicie desenvolvimento metodológico para API REST"
"Aplique metodologia completa para dashboard"
```

#### Exemplo Completo
```
Usuário: Execute metodologia para sistema de carrinho de compras

Agente: Intenção 'run_methodology' reconhecida. Executando a ferramenta 'methodology/methodology_conductor.py'...

[Sistema executa ciclo completo:]
1. ✅ ANALYZING_REQUIREMENTS - Gera especificação
2. ✅ ANALYZING_IMPACT - Analisa impacto
3. ⚠️ PLANNING_DESIGN - Design (placeholder)
4. ✅ FINISHED - Relatório final
```

## 🔧 Uso Programático

### Importação Direta

```python
from agent_tools.methodology import (
    generate_spec,
    analyze_impact,
    MethodologyConductor
)
```

### Exemplo 1: Geração de Especificações

```python
# Gerar especificação
result = generate_spec("Sistema de autenticação com 2FA")

# Acessar conteúdo
requirements = result['requirements_content']

# Salvar em arquivo
with open('requirements.md', 'w', encoding='utf-8') as f:
    f.write(requirements)

print("✅ Especificação gerada e salva em requirements.md")
```

### Exemplo 2: Análise de Impacto

```python
# Preparar dados
requirements_content = """
# Requisitos: Sistema de 2FA

## User Story
Como usuário, eu quero usar autenticação de dois fatores...
"""

codebase_context = """
Estrutura atual:
- auth/
  - login.py
  - session.py
- users/
  - models.py
- frontend/
  - login_form.js
"""

# Analisar impacto
impact = analyze_impact(requirements_content, codebase_context)

# Processar resultados
print(f"Nível de risco: {impact['risk_level']}")
print(f"Arquivos afetados: {len(impact['direct_impact'])}")

for file in impact['direct_impact']:
    print(f"  - {file}")
```

### Exemplo 3: Ciclo Metodológico

```python
# Criar conductor
conductor = MethodologyConductor()

# Executar ciclo
report = conductor.run_development_cycle(
    "Implementar sistema de reviews de produtos"
)

# Processar relatório
print("=== RELATÓRIO DO CICLO METODOLÓGICO ===")
print(report)

# Acessar artefatos gerados
print("\n=== ARTEFATOS GERADOS ===")
for key, value in conductor.artifacts.items():
    print(f"{key}: {type(value).__name__}")
```

## 📊 Interpretando Resultados

### Especificações Geradas

As especificações seguem estrutura padrão:

```markdown
# Requisitos: [Nome da Funcionalidade]

## Introdução
[Propósito e valor da funcionalidade]

## User Stories
### Requisito 1
**User Story:** Como [usuário], eu quero [funcionalidade], para que [benefício]

#### Critérios de Aceitação
1. QUANDO [evento] ENTÃO [sistema] DEVE [resposta]
2. SE [condição] ENTÃO [sistema] DEVE [resposta]

## Requisitos Não-Funcionais
[Performance, Segurança, Usabilidade]
```

### Análise de Impacto

```json
{
  "direct_impact": [
    "auth/login.py",
    "users/models.py"
  ],
  "indirect_impact": [
    "tests/test_auth.py",
    "frontend/login_form.js"
  ],
  "risk_level": "medium",
  "testing_strategy": "Criar testes de integração para fluxo de autenticação e testes unitários para validação de tokens"
}
```

#### Níveis de Risco
- **low**: Mudanças simples, poucos componentes afetados
- **medium**: Mudanças moderadas, alguns componentes críticos
- **high**: Mudanças complexas, muitos componentes ou arquitetura

### Relatório do Ciclo Metodológico

```
=== Relatório do Ciclo de Desenvolvimento Metodológico ===

Solicitação Inicial: Implementar sistema de reviews

Artefatos Gerados:

1. Especificação de Requisitos:
# Requisitos: Sistema de Reviews
[Conteúdo completo da especificação]

2. Análise de Impacto:
- Componentes Diretos: ['reviews/models.py', 'products/views.py']
- Componentes Indiretos: ['tests/test_reviews.py']
- Nível de Risco: medium
- Estratégia de Teste: [Estratégia detalhada]

3. Design: Em desenvolvimento

Status Final: ✅ Concluído com sucesso
Estados Executados: ANALYZING_REQUIREMENTS → ANALYZING_IMPACT → PLANNING_DESIGN
```

## 🛠️ Configuração Avançada

### Variáveis de Ambiente

```bash
# Configurar API Gemini
export GOOGLE_API_KEY="sua_chave_aqui"

# Configurar nível de log (opcional)
export LOG_LEVEL="INFO"
```

### Personalização de Prompts

Os prompts podem ser personalizados editando os arquivos:
- `agent_tools/methodology/spec_tool.py` - Prompt de geração de specs
- `agent_tools/methodology/impact_analysis_tool.py` - Prompt de análise de impacto

## 🧪 Testes e Validação

### Executar Testes

```bash
# Testes específicos do sistema metodológico
pytest tests/test_spec_tool.py -v
pytest tests/test_impact_analysis_tool.py -v

# Todos os testes
pytest
```

### Validar Funcionalidades

```python
# Script de validação
from agent_tools.methodology import generate_spec, analyze_impact

# Teste básico
try:
    spec = generate_spec("teste simples")
    print("✅ spec_tool funcionando")
except Exception as e:
    print(f"❌ spec_tool falhou: {e}")

try:
    impact = analyze_impact("requisitos teste", "contexto teste")
    print("✅ impact_analysis_tool funcionando")
except Exception as e:
    print(f"❌ impact_analysis_tool falhou: {e}")
```

## 🚨 Solução de Problemas

### Problemas Comuns

#### 1. Erro de API Key
```
RuntimeError: Erro ao chamar a API Gemini
```
**Solução**: Verificar se GOOGLE_API_KEY está configurada corretamente.

#### 2. Erro de Importação
```
ModuleNotFoundError: No module named 'agent_tools.methodology'
```
**Solução**: Instalar o projeto em modo desenvolvimento:
```bash
pip install -e .
```

#### 3. Erro de JSON Inválido
```
RuntimeError: A resposta da API não foi um JSON válido
```
**Solução**: Problema temporário da API. Tentar novamente ou verificar conectividade.

### Debug Avançado

```python
import logging

# Ativar logs detalhados
logging.basicConfig(level=logging.DEBUG)

# Executar com logs
from agent_tools.methodology import generate_spec
result = generate_spec("teste debug")
```

## 📈 Métricas e Monitoramento

### Status do Sistema

```python
from agent_tools.methodology import MethodologyConductor

# Verificar estados disponíveis
conductor = MethodologyConductor()
print("Estados disponíveis:")
for state in conductor.state.__class__:
    print(f"  - {state.name}")
```

### Estatísticas de Uso

O sistema metodológico integra-se com o sistema de otimização:

```
/opt-stats          # Ver estatísticas gerais
/cache-stats        # Ver performance do cache
```

## 🔮 Funcionalidades Futuras

### Em Desenvolvimento
- **design_tool**: Proposta automática de arquitetura
- **task_decomposition_tool**: Decomposição em tarefas implementáveis
- **Estados avançados**: PLANNING_TASKS, EXECUTING, VALIDATING

### Planejadas
- **sandbox_executor**: Execução segura de código
- **validation_tool**: Validação automática de resultados
- **self_correction_tool**: Auto-correção de falhas
- **living_documentation_tool**: Documentação sempre atualizada

## 📚 Recursos Adicionais

### Documentação
- [API Reference](methodology_api.md) - Documentação completa das APIs
- [METHODOLOGICAL_AGENT_ROADMAP.md](../METHODOLOGICAL_AGENT_ROADMAP.md) - Roadmap completo
- [METHODOLOGY_CONDUCTOR_DESIGN.md](../METHODOLOGY_CONDUCTOR_DESIGN.md) - Design técnico

### Exemplos
- [Exemplos de Uso](../examples/methodology/) - Scripts de exemplo
- [Casos de Teste](../tests/) - Casos de uso reais

### Comunidade
- [Issues](https://github.com/your-repo/agent-tools-toolkit/issues) - Reportar problemas
- [Discussions](https://github.com/your-repo/agent-tools-toolkit/discussions) - Discussões

---

**Mantido por**: Agent Tools Team  
**Última atualização**: 10 de Novembro de 2025
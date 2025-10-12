# Plano de Reorganização da Estrutura do Projeto

**Data**: 10 de Novembro de 2025  
**Objetivo**: Organizar a estrutura de pastas seguindo padrões profissionais

## 🎯 Estrutura Atual vs Proposta

### ❌ Problemas Identificados
1. **Arquivos duplicados** na raiz e em agent_tools/
2. **Arquivos de desenvolvimento** misturados com código fonte
3. **Documentação espalhada** em múltiplos locais
4. **Testes** não organizados por módulo
5. **Arquivos temporários** não ignorados
6. **Estrutura inconsistente** com padrões Python

### ✅ Estrutura Profissional Proposta

```
agent-tools-toolkit/
├── 📁 src/                          # Código fonte principal
│   └── agent_tools/                 # Pacote principal
│       ├── __init__.py
│       ├── core/                    # Componentes centrais
│       │   ├── __init__.py
│       │   ├── agent_presenter.py   # core.py renomeado
│       │   ├── state.py
│       │   ├── view.py
│       │   └── tool_executor.py
│       ├── tools/                   # Ferramentas individuais
│       │   ├── __init__.py
│       │   ├── architecture_tool.py
│       │   ├── chat_tool.py
│       │   ├── context_tool.py
│       │   ├── docs_tool.py
│       │   ├── planning_tool.py
│       │   ├── quality_tool.py
│       │   ├── requirements_tool.py
│       │   └── testing_tool.py
│       ├── methodology/             # Sistema metodológico
│       │   ├── __init__.py
│       │   ├── conductor.py         # methodology_conductor.py
│       │   ├── spec_tool.py
│       │   ├── impact_analysis_tool.py
│       │   └── README.md
│       ├── optimization/            # Sistema de otimização
│       │   ├── __init__.py
│       │   ├── cache_manager.py
│       │   ├── data_volume_manager.py
│       │   ├── models.py            # optimization_models.py
│       │   ├── config.py            # optimization_config.py
│       │   ├── processing_strategies.py
│       │   └── resource_monitor.py
│       ├── api/                     # Interface com APIs externas
│       │   ├── __init__.py
│       │   └── gemini_api.py
│       ├── config/                  # Configurações
│       │   ├── __init__.py
│       │   ├── tools_config.json
│       │   ├── optimization_config.json
│       │   └── prompts/
│       │       ├── interpret_intent.prompt
│       │       ├── formulate_response.prompt
│       │       └── formulate_clarification.prompt
│       └── utils/                   # Utilitários
│           ├── __init__.py
│           ├── utils.py
│           └── tool_registry.py
├── 📁 tests/                        # Testes organizados
│   ├── __init__.py
│   ├── conftest.py
│   ├── unit/                        # Testes unitários
│   │   ├── __init__.py
│   │   ├── core/
│   │   ├── tools/
│   │   ├── methodology/
│   │   ├── optimization/
│   │   └── api/
│   ├── integration/                 # Testes de integração
│   │   ├── __init__.py
│   │   └── test_full_workflow.py
│   └── fixtures/                    # Dados de teste
│       ├── __init__.py
│       └── sample_data/
├── 📁 docs/                         # Documentação organizada
│   ├── README.md                    # Índice da documentação
│   ├── user_guide/                 # Guias do usuário
│   │   ├── getting_started.md
│   │   ├── methodology_guide.md
│   │   └── optimization_guide.md
│   ├── api_reference/              # Referência das APIs
│   │   ├── methodology_api.md
│   │   └── tools_api.md
│   ├── developer_guide/            # Guia para desenvolvedores
│   │   ├── contributing.md
│   │   ├── architecture.md
│   │   └── testing.md
│   └── specifications/             # Especificações técnicas
│       ├── METHODOLOGICAL_AGENT_ROADMAP.md
│       ├── METHODOLOGY_CONDUCTOR_DESIGN.md
│       └── architecture_decisions/
├── 📁 scripts/                      # Scripts de desenvolvimento
│   ├── setup.py                    # Script de setup
│   ├── run_tests.py                # Script para executar testes
│   ├── build.py                    # Script de build
│   └── dev_tools/
├── 📁 examples/                     # Exemplos de uso
│   ├── README.md
│   ├── basic_usage/
│   ├── methodology_examples/
│   └── advanced_workflows/
├── 📁 config/                       # Configurações do projeto
│   ├── pytest.ini
│   ├── .flake8
│   ├── .black
│   └── development.env.example
├── 📄 pyproject.toml               # Configuração do projeto
├── 📄 README.md                    # Documentação principal
├── 📄 CHANGELOG.md                 # Histórico de mudanças
├── 📄 LICENSE                      # Licença
├── 📄 .gitignore                   # Arquivos ignorados
└── 📄 requirements.txt             # Dependências (se necessário)
```

## 🔄 Plano de Migração

### Fase 1: Preparação
1. ✅ Criar nova estrutura de diretórios
2. ✅ Mover arquivos para locais apropriados
3. ✅ Atualizar imports nos arquivos Python
4. ✅ Atualizar configurações (pyproject.toml, etc.)

### Fase 2: Limpeza
1. ✅ Remover arquivos duplicados
2. ✅ Limpar arquivos temporários
3. ✅ Organizar documentação
4. ✅ Atualizar .gitignore

### Fase 3: Validação
1. ✅ Executar testes para verificar funcionamento
2. ✅ Validar imports e dependências
3. ✅ Testar instalação do pacote
4. ✅ Atualizar documentação

## 📋 Benefícios da Nova Estrutura

### 🏗️ Organização
- **Separação clara** entre código fonte, testes e documentação
- **Agrupamento lógico** de funcionalidades relacionadas
- **Estrutura padrão** Python seguindo PEP 518

### 🔧 Manutenibilidade
- **Imports mais limpos** e organizados
- **Localização fácil** de arquivos e funcionalidades
- **Escalabilidade** para futuras expansões

### 👥 Colaboração
- **Estrutura familiar** para desenvolvedores Python
- **Documentação centralizada** e organizada
- **Testes bem estruturados** por módulo

### 📦 Distribuição
- **Pacote profissional** pronto para PyPI
- **Configuração padronizada** com pyproject.toml
- **Estrutura compatível** com ferramentas de build
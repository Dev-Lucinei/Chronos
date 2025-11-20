# Smart Commit Tool - Sistema de Commit Inteligente

## Visão Geral

O Smart Commit Tool é uma ferramenta CLI que automatiza o processo de criação de commits Git profissionais e bem estruturados. O sistema analisa mudanças no repositório, categoriza-as por tipo, gera mensagens de commit seguindo padrões estabelecidos e executa commits de forma organizada e segura.

## Estrutura do Projeto

```
smart_commit_tool/
├── __init__.py              # Inicialização do módulo e exports principais
├── __main__.py              # Entry point CLI
├── exceptions.py            # Exceções customizadas
├── models/                  # Modelos de dados
│   └── __init__.py
├── core/                    # Componentes principais
│   ├── __init__.py
│   ├── git_analyzer.py      # Análise de repositório Git
│   ├── categorizer.py       # Categorização de mudanças
│   ├── pattern_analyzer.py  # Análise de padrões históricos
│   ├── message_generator.py # Geração de mensagens com IA
│   └── executor.py          # Execução de commits
├── config/                  # Gerenciamento de configuração
│   └── __init__.py
└── cli/                     # Interface CLI
    └── __init__.py
```

## Uso

```bash
# Executar a ferramenta
python -m agent_tools.smart_commit_tool

# Modo automático (sem interação)
python -m agent_tools.smart_commit_tool --auto

# Dry run (simular sem executar)
python -m agent_tools.smart_commit_tool --dry-run
```

## Dependências

- **gitpython>=3.1.40**: Operações Git
- **hypothesis>=6.92.0**: Property-based testing

## Status de Implementação

- [x] Estrutura do projeto configurada
- [ ] Modelos de dados implementados
- [ ] GitAnalyzer implementado
- [ ] CommitCategorizer implementado
- [ ] PatternAnalyzer implementado
- [ ] MessageGenerator implementado
- [ ] CommitExecutor implementado
- [ ] Interface CLI completa
- [ ] Testes implementados

## Componentes Principais

### GitAnalyzer
Responsável por interagir com o repositório Git para identificar mudanças desde o último commit.

### CommitCategorizer
Categoriza mudanças por tipo de commit (feat, docs, fix, cleanup, refactor, test, chore).

### PatternAnalyzer
Analisa o histórico de commits para identificar padrões de nomenclatura, estilo e idioma.

### MessageGenerator
Gera mensagens de commit profissionais usando a API Google Gemini.

### CommitExecutor
Executa commits de forma segura e ordenada no repositório Git.

## Integração com Agent Tools Toolkit

Esta ferramenta está integrada ao Agent Tools Toolkit e utiliza:
- GeminiAPI existente para geração de mensagens
- Sistema de configuração do toolkit
- Padrões de logging e error handling do toolkit

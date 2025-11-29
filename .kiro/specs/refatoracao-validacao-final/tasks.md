# Plano de Implementação - Refatoração e Validação Final

## Dia 8: View e ConversationManager (6h)

- [x] 1. Refatorar ConsoleView aplicando princípios SOLID e DRY





  - Extrair método `_safe_print()` para centralizar lógica de encoding/decoding
  - Refatorar todos os métodos de exibição para usar `_safe_print()`
  - Adicionar tratamento de erros robusto no helper
  - Garantir que complexidade ciclomática seja < 5 por método
  - _Requisitos: 1.1, 1.2, 1.3_

- [x] 1.1 Implementar método helper `_safe_print()`


  - Criar método privado que centraliza lógica de encoding/decoding
  - Adicionar suporte para stdout e stderr
  - Implementar fallback para erros de encoding
  - Adicionar docstring completa
  - _Requisitos: 1.1_

- [x] 1.2 Refatorar métodos de exibição do View


  - Modificar `display_message()` para usar `_safe_print()`
  - Modificar `display_error()` para usar `_safe_print()`
  - Modificar `display_progress()` para usar `_safe_print()`
  - Modificar `display_optimization_info()` para usar `_safe_print()`
  - Modificar `display_performance_metrics()` para usar `_safe_print()`
  - Eliminar código duplicado de encoding
  - _Requisitos: 1.1, 1.2_

- [x] 1.3 Criar testes unitários para ConsoleView


  - Escrever teste para `_safe_print()` com stdout
  - Escrever teste para `_safe_print()` com stderr
  - Escrever teste verificando que `display_message()` usa `_safe_print()`
  - Escrever teste verificando que `display_error()` usa `_safe_print()`
  - Usar mocking de sys.stdout e sys.stderr
  - _Requisitos: 1.5_

- [x] 2. Refatorar ConversationManager aplicando princípios SOLID e DRY





  - Extrair método `_process_and_add_entry()` para centralizar processamento
  - Refatorar métodos que duplicam lógica de entidades
  - Corrigir lazy formatting em logs
  - Remover trailing whitespace
  - Garantir que métodos tenham máximo 50 linhas
  - _Requisitos: 2.1, 2.2, 2.3, 2.4_

- [x] 2.1 Implementar método helper `_process_and_add_entry()`

  - Criar método privado que centraliza processamento de entradas
  - Incluir extração de entidades
  - Incluir tracking de entidades
  - Incluir criação de HistoryEntry
  - Incluir adição ao histórico
  - Adicionar tratamento de erros com fallback
  - _Requisitos: 2.1_

- [x] 2.2 Refatorar métodos do ConversationManager

  - Modificar `process_user_input()` para usar helper
  - Modificar `add_agent_response()` para usar helper
  - Modificar `add_tool_execution()` para usar helper
  - Eliminar código duplicado (~80 linhas)
  - _Requisitos: 2.1_

- [x] 2.3 Corrigir issues de qualidade de código


  - Corrigir lazy formatting em todas as chamadas de log
  - Remover trailing whitespace de todos os arquivos
  - Corrigir estruturas else desnecessárias após return
  - Reduzir número de argumentos em métodos (máximo 5)
  - _Requisitos: 2.2, 2.3_



- [x] 2.4 Criar testes unitários para ConversationManager





  - Escrever teste para `_process_and_add_entry()`
  - Escrever teste verificando que `process_user_input()` usa helper
  - Escrever teste verificando que `add_agent_response()` usa helper
  - Escrever teste verificando que `add_tool_execution()` usa helper
  - Usar mocking de dependências
  - _Requisitos: 2.5_




- [x] 3. Adicionar métodos de serialização aos Models





  - Implementar `to_dict()` em Entity
  - Implementar `to_dict()` em HistoryEntry
  - Implementar `to_dict()` em ConversationContext
  - Refatorar `export_conversation()` para usar novos métodos

  - _Requisitos: 3.1, 3.2, 3.3, 3.4_

- [x] 3.1 Implementar serialização em Entity

  - Adicionar método `to_dict()` em Entity
  - Incluir todos os campos (name, entity_type, value, relevance_score)
  - Adicionar tratamento de erros

  - Adicionar docstring
  - _Requisitos: 3.1_

- [x] 3.2 Implementar serialização em HistoryEntry

  - Adicionar método `to_dict()` em HistoryEntry
  - Incluir todos os campos (content, role, session_id, timestamp, entities, etc)

  - Serializar lista de entities usando seus `to_dict()`
  - Adicionar tratamento de erros
  - _Requisitos: 3.2_

- [x] 3.3 Implementar serialização em ConversationContext

  - Adicionar método `to_dict()` em ConversationContext

  - Incluir todos os campos relevantes
  - Serializar recent_history e current_entities
  - Adicionar tratamento de erros
  - _Requisitos: 3.3_



- [x] 3.4 Refatorar export_conversation

  - Modificar `export_conversation()` para usar `context.to_dict()`
  - Remover lógica de serialização manual
  - Simplificar código
  - _Requisitos: 2.4, 3.4_

- [x] 3.5 Criar testes para serialização


  - Escrever teste unitário para `Entity.to_dict()`
  - Escrever teste unitário para `HistoryEntry.to_dict()`
  - Escrever teste unitário para `ConversationContext.to_dict()`
  - Escrever teste de propriedade para round-trip de serialização
  - _Requisitos: 3.5_

## Sprint 4: Validação Contínua (10h)

### Dia 9: Setup CI/CD (6h)

- [x] 4. Configurar Pre-commit Hooks




  - Criar arquivo `.pre-commit-config.yaml`
  - Configurar hooks básicos (trailing-whitespace, end-of-file-fixer)
  - Configurar black para formatação automática
  - Configurar flake8 para verificação de estilo
  - Testar instalação e execução dos hooks
  - _Requisitos: 4.1, 4.2, 4.3, 4.4, 4.5_


- [x] 4.1 Criar configuração de pre-commit

  - Criar arquivo `.pre-commit-config.yaml` na raiz do projeto
  - Adicionar repo pre-commit-hooks com trailing-whitespace, end-of-file-fixer
  - Adicionar repo black para formatação
  - Adicionar repo flake8 para linting
  - Configurar versões e argumentos
  - _Requisitos: 4.1, 4.3, 4.4_


- [x] 4.2 Testar e validar pre-commit hooks

  - Instalar pre-commit: `pip install pre-commit`
  - Executar: `pre-commit install`
  - Testar com commit de teste
  - Verificar que hooks bloqueiam commits com problemas
  - Documentar processo de instalação
  - _Requisitos: 4.2, 4.5_

- [x] 5. Integrar Linters no Projeto





  - Criar arquivo de configuração `.flake8`
  - Criar arquivo de configuração `.pylintrc`
  - Criar arquivo de configuração `mypy.ini`
  - Configurar limites e regras personalizadas
  - Executar linters e corrigir issues existentes
  - _Requisitos: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 5.1 Configurar flake8


  - Criar arquivo `.flake8` na raiz
  - Configurar max-line-length=100
  - Configurar max-complexity=10
  - Adicionar exclusões (venv, build, etc)
  - Configurar ignores necessários (E203, W503)
  - _Requisitos: 5.1_

- [x] 5.2 Configurar pylint


  - Criar arquivo `.pylintrc` na raiz
  - Configurar max-line-length=100
  - Configurar limites de design (max-args=6, max-locals=15)
  - Configurar score mínimo=8.0
  - Desabilitar checks desnecessários
  - _Requisitos: 5.2_

- [x] 5.3 Configurar mypy


  - Criar arquivo `mypy.ini` na raiz
  - Configurar python_version=3.8
  - Habilitar warn_return_any e warn_unused_configs
  - Configurar ignore_missing_imports=True
  - Testar verificação de tipos
  - _Requisitos: 5.3_



- [x] 5.4 Executar linters e corrigir issues





  - Executar flake8 em src/ e corrigir problemas
  - Executar pylint em src/ e corrigir problemas
  - Executar mypy em src/ e corrigir problemas
  - Gerar relatórios de linting
  - Documentar issues resolvidos
  - _Requisitos: 5.4, 5.5_

- [x] 6. Configurar Limites de Complexidade




  - Instalar radon para análise de complexidade
  - Configurar limites de complexidade ciclomática
  - Configurar limites de complexidade cognitiva
  - Criar script para verificação automática
  - Integrar no CI/CD pipeline
  - _Requisitos: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 6.1 Instalar e configurar radon


  - Adicionar radon ao requirements.txt
  - Instalar: `pip install radon`
  - Testar execução: `radon cc src/ -a`
  - Configurar formato de saída
  - _Requisitos: 6.5_



- [x] 6.2 Criar script de verificação de complexidade





  - Criar script `scripts/check_complexity.py`
  - Implementar verificação de complexidade ciclomática (limite=10)
  - Implementar verificação de complexidade cognitiva (limite=15)
  - Gerar relatório de métricas por módulo
  - Retornar código de erro se limites excedidos


  - _Requisitos: 6.1, 6.2, 6.3_

- [x] 6.3 Configurar CI/CD pipeline
  - Criar arquivo `.github/workflows/ci.yml`
  - Adicionar job para quality-checks
  - Configurar execução de flake8, pylint, mypy
  - Configurar execução de verificação de complexidade
  - Configurar falha do pipeline se limites excedidos
  - _Requisitos: 6.4_

### Dia 10: Testes e Docs (4h)

- [x] 7. Expandir Suite de Testes





  - Criar testes unitários para módulos sem cobertura
  - Criar testes de integração para fluxos principais
  - Configurar pytest com coverage
  - Gerar relatório HTML de cobertura
  - Atingir mínimo de 70% de cobertura geral
  - _Requisitos: 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 7.1 Criar testes unitários adicionais


  - Identificar módulos com cobertura < 70%
  - Escrever testes para view.py (meta: 85%)
  - Escrever testes para conversation_manager.py (meta: 82%)
  - Escrever testes para models.py (meta: 90%)
  - Seguir padrão Arrange-Act-Assert
  - _Requisitos: 7.1_


- [x] 7.2 Criar testes de integração

  - Escrever teste de fluxo completo de conversa
  - Escrever teste de integração View + ConversationManager
  - Escrever teste de serialização end-to-end
  - Validar que refatorações não quebraram funcionalidade
  - _Requisitos: 7.3_


- [x] 7.3 Configurar pytest com coverage

  - Atualizar pytest.ini com configurações de coverage
  - Configurar geração de relatório HTML
  - Configurar geração de relatório terminal
  - Adicionar comando ao CI/CD: `pytest --cov=src --cov-report=html`
  - Configurar upload para codecov (opcional)
  - _Requisitos: 7.2, 7.4, 7.5_

- [ ] 8. Criar Relatório Pós-Refatoração
  - Coletar métricas antes da refatoração
  - Coletar métricas depois da refatoração
  - Calcular reduções percentuais
  - Gerar relatório em Markdown
  - Documentar benefícios alcançados
  - _Requisitos: 8.1, 8.2, 8.3, 8.4, 8.5_

- [ ] 8.1 Coletar métricas de código
  - Executar radon para complexidade ciclomática
  - Executar ferramentas para detectar código duplicado
  - Executar pytest com coverage
  - Executar linters e contar issues
  - Salvar métricas em formato estruturado
  - _Requisitos: 8.1, 8.2, 8.3_

- [ ] 8.2 Gerar relatório comparativo
  - Criar documento `docs/REFACTORING_REPORT.md`
  - Adicionar tabelas de métricas antes/depois
  - Calcular reduções percentuais
  - Listar mudanças implementadas
  - Documentar benefícios alcançados
  - Adicionar seção de próximos passos
  - _Requisitos: 8.4, 8.5_

- [ ] 9. Criar Guia de Contribuição
  - Criar arquivo `CONTRIBUTING.md` na raiz
  - Documentar configuração do ambiente
  - Documentar padrões de código (SOLID, DRY)
  - Documentar processo de contribuição
  - Documentar padrões de testes
  - Adicionar exemplos práticos
  - _Requisitos: 9.1, 9.2, 9.3, 9.4, 9.5_

- [ ] 9.1 Documentar configuração do ambiente
  - Adicionar instruções de clone e setup
  - Documentar criação de ambiente virtual
  - Documentar instalação de dependências
  - Documentar instalação de pre-commit hooks
  - Adicionar troubleshooting comum
  - _Requisitos: 9.4_

- [ ] 9.2 Documentar padrões de código
  - Explicar princípios SOLID aplicados
  - Explicar princípio DRY aplicado
  - Documentar convenções de nomenclatura
  - Documentar padrões de formatação (Black)
  - Documentar limites de complexidade
  - Adicionar exemplos de boas práticas
  - _Requisitos: 9.2_

- [ ] 9.3 Documentar processo de contribuição
  - Explicar fluxo de branches (feature/*, bugfix/*)
  - Documentar processo de pull request
  - Documentar processo de code review
  - Explicar quando executar testes
  - Explicar quando executar linters
  - _Requisitos: 9.3_

- [ ] 9.4 Documentar padrões de testes
  - Explicar estrutura de testes (Arrange-Act-Assert)
  - Fornecer exemplos de testes unitários
  - Fornecer exemplos de testes de integração
  - Fornecer exemplos de testes de propriedades
  - Documentar uso de mocks e fixtures
  - _Requisitos: 9.5_

- [ ] 10. Checkpoint Final - Validação Completa
  - Executar toda suite de testes
  - Executar todos os linters
  - Verificar cobertura de testes
  - Verificar complexidade de código
  - Validar que todos os critérios foram atendidos
  - Gerar relatório final

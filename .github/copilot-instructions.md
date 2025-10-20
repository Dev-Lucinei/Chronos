# Instruções para Agentes de IA - K@-75

Este guia fornece as informações essenciais para trabalhar efetivamente nesta base de código.

## Arquitetura e Componentes Principais

O projeto é um sistema de gerenciamento de documentação e análise baseado em Python, composto por:

- `src/agent_tools/`: Ferramentas e utilitários principais
  - `documentation/`: Sistema de análise e validação de documentos
  - `methodology/`: Ferramentas para decomposição de tarefas e design
  - `core/`: Componentes centrais do sistema

### Fluxos de Dados Principais

1. **Fluxo de Documentação**:
   ```
   Documento Fonte -> Análise Semântica -> Validação -> Recomendações
   ```

2. **Fluxo de Decomposição de Tarefas**:
   ```
   Design -> Análise de Impacto -> Decomposição -> Tarefas Executáveis
   ```

## Convenções do Projeto

### Estrutura de Documentos
- Usar Markdown para documentação
- Seguir padrões EARS em documentos de requisitos
- Incluir seções obrigatórias em designs técnicos (arquitetura, componentes, interfaces)

### Padrões de Código
- Documentação em português brasileiro (pt-br)
- Nomes de funções e variáveis em inglês
- Docstrings obrigatórias para classes e funções

## Fluxos de Desenvolvimento

### Ciclo de Desenvolvimento Principal
1. Usar `MethodologyConductor` para orquestrar fluxos:
   ```python
   conductor = MethodologyConductor()
   result = conductor.execute_flow('spec-impact-design-tasks', user_request)
   ```

### Execução de Testes
- Testes unitários em `tests/unit/`
- Testes de integração em `tests/mcp_server/`

## Pontos de Integração

1. **MCP Server**:
   - Endpoint principal em `mcp_server.py`
   - Protocolo de comunicação definido em `start_mcp_server.py`

2. **Gemini API**:
   - Integração via `api/gemini_api.py`
   - Configuração em `mcp_config.py`

## Ferramentas e Automações

1. **Análise de Código**:
   ```python
   from agent_tools.documentation.functional_analyzer import FunctionalAnalyzer
   analyzer = FunctionalAnalyzer()
   report = analyzer.analyze_project('path/to/code')
   ```

2. **Validação de Documentação**:
   ```python
   from agent_tools.documentation.validation import DocumentValidator
   validator = DocumentValidator()
   issues = validator.validate_document('path/to/doc.md')
   ```

## Dicas de Debugging

1. Logs detalhados disponíveis em `logs/`
2. Usar `debug_chat_real.py` para testar interações
3. Consultar relatórios de análise em:
   - `duplication_analysis.json`
   - `obsolescence_analysis_report.json`

## Referências Importantes

- `docs/analise_projeto_design.md`: Design detalhado do sistema
- `docs/GUIA_DESCOBERTA_FERRAMENTAS_MCP.md`: Documentação das ferramentas
- `docs/cross-references-system.md`: Sistema de referências cruzadas
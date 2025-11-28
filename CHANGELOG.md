# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não Lançado]

### Adicionado
- **Sistema de Detecção de Duplicação Literal Completo**
  - Algoritmos hash-based (MD5 + SHA256) para identificação de duplicatas exatas
  - Fuzzy matching com distância de Levenshtein para análise de similaridade
  - Sistema de categorização por severidade (exata, quase-exata, parcial)
  - Análise linha por linha com correspondências detalhadas
  - Matriz de similaridade entre documentos relacionados
- **Sistema de Consolidação Automática**
  - Motor de consolidação inteligente preservando conteúdo único
  - Sistema de backup automático antes de qualquer operação
  - Validação pós-consolidação com verificação de integridade
  - Funcionalidade de rollback para operações falhadas
  - Algoritmos de merge que combinam seções complementares
- **Interfaces CLI Avançadas**
  - `duplication_cli.py`: Detecção e relatórios de duplicação
  - `consolidation_cli.py`: Consolidação automática com dry-run
  - Suporte a thresholds configuráveis de similaridade
  - Relatórios detalhados em JSON e Markdown
- **Sistema de Relatórios Abrangente**
  - Recomendações automáticas de consolidação (threshold ≥85%)
  - Resumos executivos com insights acionáveis
  - Estimativas de economia de espaço
  - Avaliação de risco para operações de consolidação
- **Suíte de Testes Robusta**
  - 29 testes aprovados cobrindo toda funcionalidade
  - Testes unitários e de integração
  - Cobertura de casos extremos e tratamento de erros
- **Documentação Técnica Completa**
  - Guia de arquitetura do sistema
  - Exemplos de uso programático e CLI
  - Métricas de performance e limitações

### Melhorado
- ContentOrganizer com métodos aprimorados de detecção de duplicatas
- Modelos de dados com suporte completo à serialização JSON
- Sistema de qualidade de documentos com métricas otimizadas para português
- Algoritmos de correspondência de linha com threshold ajustável
- Validação de integridade com status detalhado

### Corrigido
- Tratamento robusto de arquivos vazios e ausentes
- Codificação UTF-8 com fallback para ignore em caso de erro
- Gestão de memória para projetos de grande escala
- Validação de consolidação para arquivos que foram removidos em operações subsequentes
- Correspondência de linha com threshold otimizado (reduzido de 10 para 5 caracteres)

## [2.1.0] - 2024-10-18

### Adicionado
- Sistema de organização profissional da documentação
- Portal web para navegação centralizada
- Templates padronizados para diferentes tipos de documentação
- Sistema de validação de qualidade de documentos
- Estrutura hierárquica de documentação (técnica, usuário, specs, executivo, contribuição)

### Melhorado
- Arquitetura MVP com separação clara de responsabilidades
- Sistema de otimização para grandes volumes de dados
- Cache híbrido com compressão e remoção LRU

### Corrigido
- Performance em projetos com mais de 100k caracteres
- Estabilidade do servidor MCP
- Compatibilidade com Python 3.8+

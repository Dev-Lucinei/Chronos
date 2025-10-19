# Changelog

Todas as mudanças notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não Lançado]

### Adicionado
- Sistema avançado de detecção de duplicação literal
- Algoritmos hash-based (MD5 + SHA256) para duplicatas exatas
- Fuzzy matching com distância de Levenshtein para similaridade
- Sistema de relatórios detalhados em JSON e Markdown
- Interface CLI para análise de duplicação (`duplication_cli.py`)
- Categorização por severidade (exata, quase-exata, parcial)
- Recomendações automáticas de consolidação (threshold ≥85%)
- Análise linha por linha com correspondências detalhadas
- Matriz de similaridade entre documentos relacionados
- Suíte completa de testes para validação do sistema
- Documentação técnica do sistema de detecção

### Melhorado
- ContentOrganizer com métodos aprimorados de detecção de duplicatas
- Modelos de dados com suporte completo à serialização
- Sistema de qualidade de documentos com métricas em português

### Corrigido
- Tratamento robusto de arquivos vazios e ausentes
- Codificação UTF-8 para suporte completo ao português
- Gestão de memória para projetos de grande escala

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
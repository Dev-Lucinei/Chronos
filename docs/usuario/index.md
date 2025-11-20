# 📚 Índice de Documentação - Agent Tools IDE

**Versão**: 1.0  
**Última Atualização**: 19 de Novembro de 2025

---

## 🎯 Para Usuários

### Começando

- **[Guia de Início Rápido](INICIO_RAPIDO.md)** - Instalação e primeiros passos em 5 minutos
- **[Guia Completo do Usuário](GUIA_USUARIO_IDE.md)** - Documentação completa de todas as funcionalidades

### Tutoriais

- [Primeiro Projeto](tutoriais/primeiro_projeto.md) - Criando seu primeiro projeto na IDE
- [Trabalhando com Git](tutoriais/git_workflow.md) - Usando controle de versão (Fase 4)
- [Ferramentas de IA](tutoriais/ai_tools.md) - Usando chat e smart actions (Fase 3)

### Guias Específicos

- [Configuração VSCode MCP](guias/CONFIGURACAO_VSCODE_MCP.md) - Integração com VS Code
- [Interface Gráfica](guias/GUIA_INTERFACE_GRAFICA.md) - Detalhes da interface
- [Descoberta de Ferramentas MCP](guias/GUIA_DESCOBERTA_FERRAMENTAS_MCP.md) - Sistema MCP

### Solução de Problemas

- [Troubleshooting Comum](solucao-problemas/comum.md) - Problemas frequentes
- [Performance](solucao-problemas/performance.md) - Otimização e performance
- [Terminal](solucao-problemas/terminal.md) - Problemas com terminal

---

## 🔧 Para Desenvolvedores

### Especificações Técnicas

- **[Requirements](../../.kiro/specs/transformacao-ide/requirements.md)** - Requisitos funcionais e não-funcionais
- **[Design](../../.kiro/specs/transformacao-ide/design.md)** - Arquitetura e decisões de design
- **[Tasks](../../.kiro/specs/transformacao-ide/tasks.md)** - Plano de implementação por fases
- **[Status](../../.kiro/specs/transformacao-ide/STATUS.md)** - Status atual do projeto

### Documentação Técnica

- [API Reference](../tecnica/API.md) - Documentação da API REST
- [Arquitetura](../tecnica/ARQUITETURA.md) - Visão geral da arquitetura
- [Componentes](../tecnica/COMPONENTES.md) - Detalhes dos componentes
- [Fluxos de Dados](../tecnica/FLUXOS.md) - Diagramas de fluxo

### Contribuindo

- [Contributing Guide](../../CONTRIBUTING.md) - Como contribuir
- [Code Style](../tecnica/CODE_STYLE.md) - Guia de estilo de código
- [Testing Guide](../tecnica/TESTING.md) - Como escrever testes

---

## 📖 Documentação Geral

### README e Visão Geral

- **[README Principal](../../README.md)** - Visão geral do projeto completo
- [CHANGELOG](../../CHANGELOG.md) - Histórico de mudanças
- [Roadmap](../../.kiro/specs/ROADMAP_SPECS_OVERVIEW.md) - Planejamento futuro

### Guias de Configuração

- [Configuração MCP](../../GUIA_CONFIGURACAO_MCP.md) - Setup do MCP server
- [Configuração Gemini CLI](../../docs/GEMINI_CLI_MCP_INTEGRATION.md) - Integração com Gemini

### Exemplos e Tutoriais

- [Exemplo Decompose Tasks](tutoriais/EXEMPLO_DECOMPOSE_TASKS_CHAT.md)
- [Sistema de Blog](tutoriais/resultado_sistema_de_blog.md)
- [App Mobile](tutoriais/resultado_app_mobile.md)

---

## 🗂️ Estrutura de Documentação

```
docs/
├── usuario/                    # Documentação do usuário
│   ├── index.md               # Este arquivo
│   ├── INICIO_RAPIDO.md       # Guia de início rápido
│   ├── GUIA_USUARIO_IDE.md    # Guia completo
│   ├── guias/                 # Guias específicos
│   ├── tutoriais/             # Tutoriais passo a passo
│   └── solucao-problemas/     # Troubleshooting
│
├── tecnica/                   # Documentação técnica
│   ├── API.md
│   ├── ARQUITETURA.md
│   ├── COMPONENTES.md
│   └── FLUXOS.md
│
└── executivo/                 # Documentação executiva
    ├── VISAO_GERAL.md
    └── METRICAS.md

.kiro/specs/                   # Especificações
├── transformacao-ide/
│   ├── requirements.md        # Requisitos
│   ├── design.md              # Design técnico
│   ├── tasks.md               # Plano de tarefas
│   └── STATUS.md              # Status atual
│
└── ROADMAP_SPECS_OVERVIEW.md  # Visão geral do roadmap
```

---

## 🔍 Busca Rápida

### Por Tópico

- **Instalação**: [Início Rápido](INICIO_RAPIDO.md#instalação-em-3-passos)
- **Atalhos**: [Guia do Usuário](GUIA_USUARIO_IDE.md#atalhos-de-teclado)
- **Temas**: [Guia do Usuário](GUIA_USUARIO_IDE.md#temas-e-personalização)
- **Terminal**: [Guia do Usuário](GUIA_USUARIO_IDE.md#-terminal-integrado)
- **Busca**: [Guia do Usuário](GUIA_USUARIO_IDE.md#-busca-global)
- **Arquitetura**: [Design](../../.kiro/specs/transformacao-ide/design.md#-arquitetura)
- **API**: [API Reference](../tecnica/API.md)
- **Status**: [Status do Projeto](../../.kiro/specs/transformacao-ide/STATUS.md)

### Por Fase

- **Fase 1 (Fundação)**: [Tasks](../../.kiro/specs/transformacao-ide/tasks.md#fase-1-fundação-e-estrutura)
- **Fase 2 (Ferramentas)**: [Tasks](../../.kiro/specs/transformacao-ide/tasks.md#fase-2-ferramentas-essenciais-da-ide)
- **Fase 3 (IA)**: [Tasks](../../.kiro/specs/transformacao-ide/tasks.md#fase-3-integração-de-ia-e-ferramentas-agent-tools)
- **Fase 4 (Polimento)**: [Tasks](../../.kiro/specs/transformacao-ide/tasks.md#fase-4-polimento-e-extensibilidade)

### Por Componente

- **Layout**: [Design](../../.kiro/specs/transformacao-ide/design.md#1-layoutjsx)
- **Editor**: [Design](../../.kiro/specs/transformacao-ide/design.md#2-editorjsx)
- **FileExplorer**: [Design](../../.kiro/specs/transformacao-ide/design.md#3-fileexplorerjsx)
- **Terminal**: [Design](../../.kiro/specs/transformacao-ide/design.md#4-terminaljsx)
- **ChatPanel**: [Design](../../.kiro/specs/transformacao-ide/design.md#6-chatpaneljsx-fase-3)

---

## 📊 Status da Documentação

| Documento | Status | Última Atualização |
|-----------|--------|-------------------|
| Guia de Início Rápido | ✅ Completo | 19/11/2025 |
| Guia do Usuário | ✅ Completo | 19/11/2025 |
| Requirements | ✅ Atualizado | 19/11/2025 |
| Design | ✅ Completo | 19/11/2025 |
| Tasks | ✅ Atualizado | 19/11/2025 |
| Status | ✅ Completo | 19/11/2025 |
| API Reference | 🚧 Em desenvolvimento | - |
| Tutoriais | 🔮 Planejados | - |
| Contributing | 🔮 Planejado | - |

---

## 🆘 Precisa de Ajuda?

1. **Começando**: Leia o [Guia de Início Rápido](INICIO_RAPIDO.md)
2. **Problemas**: Consulte [Solução de Problemas](GUIA_USUARIO_IDE.md#solução-de-problemas)
3. **Funcionalidades**: Veja o [Guia Completo](GUIA_USUARIO_IDE.md)
4. **Desenvolvimento**: Leia as [Especificações](../../.kiro/specs/transformacao-ide/)

---

## 📝 Contribuindo com a Documentação

Encontrou um erro ou quer melhorar a documentação?

1. Edite o arquivo relevante
2. Siga o [Guia de Estilo](../tecnica/CODE_STYLE.md#documentação)
3. Submeta um Pull Request

---

**Mantido por**: Equipe Agent Tools  
**Licença**: Mesma do projeto principal

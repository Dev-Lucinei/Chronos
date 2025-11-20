# 🎨 Interface Gráfica - Agent Tools Toolkit

Interface web moderna e intuitiva para gerenciar e executar todas as 14 ferramentas do Agent Tools Toolkit.

## 🌟 Características

### Interface Moderna
- ✨ Design responsivo e moderno
- 🎨 Gradientes e animações suaves
- 📱 Compatível com desktop e mobile
- 🌈 Ícones e emojis para melhor visualização

### Funcionalidades
- 🔧 **14 Ferramentas Disponíveis**: Acesso a todas as ferramentas em uma interface unificada
- 📊 **Dashboard**: Estatísticas de uso e execuções
- 📝 **Formulários Dinâmicos**: Campos adaptados para cada ferramenta
- 📋 **Histórico**: Registro de todas as execuções
- ⚡ **Execução Assíncrona**: Interface não trava durante execução
- 💾 **Sessões**: Histórico mantido durante a sessão

### Categorias de Ferramentas

#### 🔧 Ferramentas Básicas (6)
1. **Quality Tool** - Análise de qualidade de código
2. **Planning Tool** - Criação de planos de ação
3. **Docs Tool** - Geração de documentação
4. **Requirements Tool** - Especificação de requisitos
5. **Testing Tool** - Geração de testes
6. **Architecture Tool** - Proposta de arquitetura

#### 🎯 Ferramentas Metodológicas (8)
7. **Spec Tool** - Especificações estruturadas
8. **Impact Analysis** - Análise de impacto
9. **Design Tool** - Documentos de design
10. **Task Decomposition** - Decomposição de tarefas
11. **Sandbox Executor** - Execução segura
12. **Validation Tool** - Validação de implementação
13. **Self Correction** - Auto-correção
14. **Methodology Conductor** - Ciclo completo

## 🚀 Como Usar

### Instalação de Dependências

```bash
pip install flask flask-cors
```

### Iniciar a Interface

```bash
# Método 1: Script dedicado
python start_gui.py

# Método 2: Módulo direto
python -m agent_tools.gui.app
```

### Acessar a Interface

Após iniciar, a interface estará disponível em:
- **URL**: http://localhost:5000
- **Navegador**: Abre automaticamente

## 📖 Guia de Uso

### 1. Selecionar Ferramenta
- Navegue pelas categorias (Básicas ou Metodológicas)
- Clique no card da ferramenta desejada

### 2. Preencher Parâmetros
- Modal abre com formulário específico
- Campos obrigatórios marcados com *
- Tipos de entrada adaptados (texto, código, arquivo)

### 3. Executar
- Clique no botão "Executar"
- Aguarde o processamento (spinner animado)
- Resultado exibido na mesma tela

### 4. Visualizar Histórico
- Painel inferior mostra últimas 10 execuções
- Timestamp e nome da ferramenta
- Botão para limpar histórico

## 🎨 Estrutura da Interface

```
┌─────────────────────────────────────────────────────────────┐
│                         HEADER                              │
│  Agent Tools Toolkit | Estatísticas (14 tools, X execuções)│
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              🔧 FERRAMENTAS BÁSICAS (6)                     │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐│
│  │ Tool │  │ Tool │  │ Tool │  │ Tool │  │ Tool │  │ Tool ││
│  │  1   │  │  2   │  │  3   │  │  4   │  │  5   │  │  6   ││
│  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘  └──────┘│
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│            🎯 FERRAMENTAS METODOLÓGICAS (8)                 │
│  ┌──────┐  ┌──────┐  ┌──────┐  ┌──────┐                   │
│  │ Tool │  │ Tool │  │ Tool │  │ Tool │  ...               │
│  │  7   │  │  8   │  │  9   │  │  10  │                   │
│  └──────┘  └──────┘  └──────┘  └──────┘                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│              📋 HISTÓRICO DE EXECUÇÕES                      │
│  ✅ Quality Tool - 17/11/2025 20:30                         │
│  ✅ Planning Tool - 17/11/2025 20:25                        │
│  ✅ Docs Tool - 17/11/2025 20:20                            │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Arquitetura Técnica

### Backend (Flask)
```
src/agent_tools/gui/
├── __init__.py          # Módulo principal
├── app.py               # Aplicação Flask
├── templates/           # Templates HTML
│   ├── base.html       # Template base
│   └── index.html      # Página principal
└── README.md           # Esta documentação
```

### Endpoints API

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/` | GET | Página principal |
| `/api/tools` | GET | Lista todas as ferramentas |
| `/api/tool/<id>` | GET | Detalhes de uma ferramenta |
| `/api/execute/<id>` | POST | Executa ferramenta |
| `/api/history` | GET | Histórico de execuções |
| `/api/history/clear` | POST | Limpa histórico |

### Frontend (Bootstrap 5 + jQuery)
- **Bootstrap 5**: Framework CSS responsivo
- **Bootstrap Icons**: Ícones modernos
- **jQuery**: Manipulação DOM e AJAX
- **CSS Custom**: Gradientes e animações

## 🎨 Personalização

### Cores (CSS Variables)
```css
:root {
    --primary-color: #4f46e5;      /* Azul principal */
    --secondary-color: #7c3aed;    /* Roxo secundário */
    --success-color: #10b981;      /* Verde sucesso */
    --danger-color: #ef4444;       /* Vermelho erro */
    --warning-color: #f59e0b;      /* Amarelo aviso */
}
```

### Adicionar Nova Ferramenta

1. **Registrar em `app.py`**:
```python
TOOL_METADATA['nova_tool'] = {
    'name': 'Nova Tool',
    'description': 'Descrição',
    'icon': '🆕',
    'params': [...]
}
```

2. **Adicionar executor**:
```python
def _execute_tool_function(tool_id, params):
    if tool_id == 'nova_tool':
        from agent_tools.tools.nova_tool import funcao
        return funcao(params.get('param'))
```

## 📊 Métricas e Monitoramento

### Estatísticas Exibidas
- Total de ferramentas disponíveis
- Número de execuções na sessão
- Histórico das últimas 10 execuções

### Logs
- Logs de execução no console do servidor
- Erros capturados e exibidos na interface
- Timestamps de todas as operações

## 🔒 Segurança

### Considerações
- ⚠️ Interface para uso local (localhost)
- ⚠️ Não expor publicamente sem autenticação
- ✅ Validação de parâmetros no backend
- ✅ Tratamento de erros robusto
- ✅ Sessões isoladas por usuário

### Recomendações para Produção
1. Adicionar autenticação (Flask-Login)
2. Implementar HTTPS
3. Rate limiting para APIs
4. Validação mais rigorosa de inputs
5. Logs estruturados

## 🐛 Troubleshooting

### Porta já em uso
```bash
# Erro: Address already in use
# Solução: Mudar porta em start_gui.py
port = 5001  # Alterar para porta disponível
```

### Ferramentas não executam
```bash
# Verificar se GEMINI_API_KEY está configurada
echo $GEMINI_API_KEY

# Verificar logs do servidor
# Erros aparecem no console onde o servidor foi iniciado
```

### Interface não carrega
```bash
# Verificar se Flask está instalado
pip install flask flask-cors

# Verificar se servidor está rodando
curl http://localhost:5000
```

## 📝 Changelog

### v1.0.0 (17/11/2025)
- ✨ Interface inicial com 14 ferramentas
- 🎨 Design moderno com gradientes
- 📊 Dashboard com estatísticas
- 📋 Histórico de execuções
- ⚡ Execução assíncrona
- 📱 Design responsivo

## 🚀 Próximas Melhorias

### Curto Prazo
- [ ] Exportar resultados (PDF, Markdown)
- [ ] Favoritar ferramentas
- [ ] Temas (claro/escuro)
- [ ] Atalhos de teclado

### Médio Prazo
- [ ] Autenticação de usuários
- [ ] Múltiplas sessões
- [ ] Compartilhamento de resultados
- [ ] Templates de parâmetros

### Longo Prazo
- [ ] API REST completa
- [ ] Integração com IDEs
- [ ] Modo colaborativo
- [ ] Analytics avançado

## 📞 Suporte

Para problemas ou sugestões:
1. Verificar logs do servidor
2. Consultar documentação das ferramentas
3. Verificar configuração da API Gemini

## 📄 Licença

Mesma licença do Agent Tools Toolkit principal.

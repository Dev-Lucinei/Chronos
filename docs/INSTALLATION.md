# Guia de Instalação - Agent Tools Toolkit v2.0.0

## Pré-requisitos

- **Python 3.8 ou superior**
- **Conta Google** com acesso à [API Gemini](https://aistudio.google.com/app/apikey)
- **Conexão com internet** (necessária para todas as chamadas à API)

## Instalação Rápida

### 1. Clone o Repositório
```bash
git clone <url_do_repositorio>
cd agent-tools-toolkit
```

### 2. Crie um Ambiente Virtual (Recomendado)
```bash
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
.\venv\Scripts\activate
```

### 3. Instale as Dependências
```bash
pip install -r requirements.txt
```

### 4. Configure a API Gemini
1. Obtenha sua chave de API em [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Crie um arquivo `.env` na raiz do projeto:
```bash
GEMINI_API_KEY='sua_chave_aqui'
```

### 5. Teste a Instalação
```bash
python run_agent.py
```

Se tudo estiver correto, você verá:
```
Por favor, escolha um modelo para o raciocínio do agente:
  [1] models/gemini-2.0-flash
  [2] models/gemini-2.0-flash-001
  ...
```

## Verificação da Instalação

### Teste Básico
```bash
python run_agent.py
# Escolha um modelo (recomendado: 1)
# Digite: "liste as ferramentas disponíveis"
```

### Teste do Sistema de Otimização
```bash
python run_agent.py
# Digite: "analise meu projeto 'agent_tools'"
# Deve mostrar: "Volume de dados grande detectado. Aplicando otimizações..."
```

### Teste dos Comandos de Monitoramento
```bash
# No agente, digite:
/opt-stats      # Ver estatísticas de otimização
/cache-stats    # Ver estatísticas do cache
/opt-help       # Ver ajuda sobre comandos
```

## Estrutura Após Instalação

```
agent-tools-toolkit/
├── agent_tools/                    # 📦 Pacote principal
│   ├── core.py                    # Agente orquestrador
│   ├── optimization_*.py          # 🆕 Sistema de otimização
│   ├── *_tool.py                  # Ferramentas individuais
│   └── optimization_config.json   # 🆕 Configurações
├── .optimization_cache/           # 🆕 Cache (criado automaticamente)
├── .env                          # Sua chave de API
├── run_agent.py                  # 🆕 Script de entrada
└── requirements.txt              # Dependências
```

## Configuração Avançada

### Personalizar Otimizações
Edite `agent_tools/optimization_config.json`:
```json
{
  "volume_thresholds": {
    "small": 10000,     # Ajuste conforme necessário
    "medium": 50000,
    "large": 200000
  },
  "cache": {
    "enabled": true,    # Desabilite se não quiser cache
    "ttl_hours": 24,    # Tempo de vida do cache
    "max_size_mb": 100  # Tamanho máximo do cache
  }
}
```

### Múltiplas Chaves de API
No arquivo `.env`, adicione múltiplas chaves para fallback automático:
```bash
GEMINI_API_KEY='primeira_chave'
GEMINI_API_KEY_2='segunda_chave'
GEMINI_API_KEY_3='terceira_chave'
```

## Solução de Problemas

### Erro: "No module named 'google'"
```bash
pip install google-generativeai
```

### Erro: "No module named 'psutil'"
```bash
pip install psutil
```

### Erro: "GEMINI_API_KEY não encontrada"
1. Verifique se o arquivo `.env` está na raiz do projeto
2. Confirme que a variável está no formato: `GEMINI_API_KEY='sua_chave'`
3. Não deve haver espaços extras

### Erro de Rate Limit
- O sistema agora tem fallback automático entre chaves
- Use múltiplas chaves de API conforme mostrado acima
- O sistema aplicará rate limiting inteligente

### Cache não funciona
1. Verifique se `psutil` está instalado
2. Confirme que `cache.enabled: true` em `optimization_config.json`
3. Verifique permissões de escrita no diretório

## Atualização de Versões Anteriores

### De v1.x para v2.0.0
```bash
git pull
pip install -r requirements.txt
# Nenhuma configuração adicional necessária
```

### Migração Automática
- ✅ Funcionalidade existente mantida
- ✅ Sem breaking changes
- ✅ Configurações opcionais
- ✅ Cache criado automaticamente

## Desinstalação

```bash
# Desativar ambiente virtual
deactivate

# Remover diretório
rm -rf agent-tools-toolkit

# Ou manter apenas os dados
rm -rf .optimization_cache
rm -rf __pycache__
rm -rf agent_tools/__pycache__
```

## Suporte

- **Documentação**: `README.md`, `OPTIMIZATION_SYSTEM.md`
- **Changelog**: `CHANGELOG.md`
- **Issues**: Abra uma issue no repositório
- **Comandos de Ajuda**: `/opt-help` no agente

---

**Versão**: 2.0.0  
**Última Atualização**: 25 de Janeiro de 2025
# Auto Commit Organizer

Script Python profissional para organizar automaticamente commits Git seguindo convenções de commit (Conventional Commits).

## 🎯 Funcionalidades

- ✅ Analisa automaticamente arquivos não rastreados
- ✅ Categoriza arquivos por tipo de mudança
- ✅ Cria commits organizados seguindo Conventional Commits
- ✅ Gera mensagens de commit profissionais e descritivas
- ✅ Suporta modo dry-run para simulação
- ✅ Modo verbose para debugging
- ✅ Confirmação antes de executar commits

## 📋 Convenções de Commit Suportadas

| Tipo | Descrição | Exemplos |
|------|-----------|----------|
| `feat` | Nova funcionalidade | Novos módulos, APIs, features |
| `fix` | Correção de bug | Patches, hotfixes |
| `docs` | Documentação | README, guias, tutoriais |
| `test` | Testes | Testes unitários, integração |
| `chore` | Manutenção | Configurações, dependências |
| `refactor` | Refatoração | Otimizações, reestruturação |
| `perf` | Performance | Otimizações de velocidade |
| `build` | Build | Dockerfile, scripts de build |
| `style` | Estilo | CSS, formatação |

## 🚀 Como Usar

### Uso Básico

```bash
# Executar normalmente (irá pedir confirmação)
python auto_commit_organizer.py
```

### Modo Dry-Run (Simulação)

```bash
# Simular sem executar commits
python auto_commit_organizer.py --dry-run
```

### Modo Verbose

```bash
# Ver informações detalhadas
python auto_commit_organizer.py --verbose

# Combinar dry-run com verbose
python auto_commit_organizer.py --dry-run -v
```

## 📊 Exemplo de Saída

```
🔍 Analisando arquivos não rastreados...
📊 Encontrados 224 arquivos não rastreados

📋 Resumo da organização:
  chore: 45 arquivos em 3 categorias
  docs: 98 arquivos em 5 categorias
  feat: 28 arquivos em 4 categorias
  test: 27 arquivos em 2 categorias

⚠️  Serão criados 14 commits
Deseja continuar? (s/N): s

======================================================================
📝 Commit: chore - config
📁 Arquivos: 13

💬 Mensagem:
chore: adicionar config

- Adicionar 13 arquivos .json

Arquivos de configuração e manutenção
======================================================================
✅ Commit criado com sucesso!

✨ Processo concluído! 14 commits criados.
```

## 🎨 Categorização Automática

O script categoriza arquivos automaticamente baseado em:

### Por Diretório
- `docs/` → `docs`
- `tests/` → `test`
- `src/agent_tools/tools/` → `feat`
- `config/` → `chore`
- `examples/` → `feat`
- `scripts/` → `chore`

### Por Extensão
- `.md`, `README`, `GUIDE` → `docs`
- `.json`, `.yaml`, `.yml` → `chore`
- `test_*.py`, `*_test.py` → `test`
- `.css`, `.scss` → `style`

### Por Padrão de Nome
- `fix_*`, `patch_*` → `fix`
- `refactor_*` → `refactor`
- `performance_*` → `perf`

## 📝 Formato das Mensagens de Commit

### Estrutura

```
tipo: título curto e descritivo

- Lista de mudanças principais
- Agrupadas por tipo de arquivo
- Máximo de informação útil

Contexto adicional sobre as mudanças
```

### Exemplo Real

```
feat: adicionar src/agent_tools/gui

- Adicionar 15 arquivos .py
- Adicionar 3 arquivos .json

Novas funcionalidades do sistema
```

## 🔧 Personalização

Para personalizar o comportamento, edite as constantes no script:

```python
# Adicionar novos tipos de commit
COMMIT_TYPES = {
    'feat': {
        'patterns': ['src/agent_tools/tools/', ...],
        'description': 'Nova funcionalidade'
    },
    # ... adicionar mais tipos
}

# Adicionar categorias especiais
SPECIAL_CATEGORIES = {
    'examples': ('feat', 'adicionar exemplos de uso'),
    # ... adicionar mais categorias
}
```

## ⚙️ Requisitos

- Python 3.6+
- Git instalado e configurado
- Repositório Git inicializado

## 🛡️ Segurança

- ✅ Sempre pede confirmação antes de executar commits
- ✅ Suporta modo dry-run para testar sem modificar
- ✅ Valida comandos Git antes de executar
- ✅ Tratamento de erros robusto

## 💡 Dicas

1. **Sempre use dry-run primeiro**: Veja o que será feito antes de executar
   ```bash
   python auto_commit_organizer.py --dry-run -v
   ```

2. **Revise os commits**: Após criar, use `git log` para revisar
   ```bash
   git log --oneline -10
   ```

3. **Desfazer se necessário**: Use reset para desfazer commits
   ```bash
   git reset --soft HEAD~5  # Desfaz últimos 5 commits mantendo mudanças
   ```

4. **Combine com .gitignore**: Adicione padrões ao .gitignore para evitar arquivos indesejados
   ```bash
   echo "*.pyc" >> .gitignore
   echo "__pycache__/" >> .gitignore
   ```

## 🐛 Troubleshooting

### Erro: "Nenhum arquivo não rastreado encontrado"
- Verifique se há arquivos com `git status`
- Certifique-se de estar no diretório correto

### Erro ao criar commit
- Verifique se o Git está configurado (user.name e user.email)
- Certifique-se de que não há conflitos pendentes

### Muitos commits sendo criados
- Use `--dry-run` para ver o plano primeiro
- Ajuste as categorias no script se necessário

## 📚 Referências

- [Conventional Commits](https://www.conventionalcommits.org/)
- [Git Best Practices](https://git-scm.com/book/en/v2)
- [Semantic Versioning](https://semver.org/)

## 🤝 Contribuindo

Para melhorar o script:

1. Adicione novos padrões de categorização
2. Melhore as mensagens de commit
3. Adicione suporte para mais tipos de arquivo
4. Implemente filtros customizados

## 📄 Licença

Este script faz parte do Agent Tools Toolkit e segue a mesma licença do projeto.

# Scripts de Reorganização do Projeto

Este diretório contém scripts para reorganizar a estrutura do Agent Tools Toolkit seguindo padrões profissionais de desenvolvimento Python.

## 📋 Scripts Disponíveis

### 🚀 `reorganize_all.ps1` - Script Principal
**Executa toda a reorganização em sequência**

```powershell
# Execução completa (recomendado)
.\scripts\reorganize_all.ps1

# Simulação (dry run)
.\scripts\reorganize_all.ps1 -DryRun

# Com logs detalhados
.\scripts\reorganize_all.ps1 -Verbose

# Pular validação final
.\scripts\reorganize_all.ps1 -SkipValidation
```

**O que faz:**
1. 🏗️ Reorganiza estrutura de arquivos
2. 🔄 Atualiza imports nos arquivos Python
3. 🔍 Valida nova estrutura
4. 📊 Gera relatório final

---

### 🏗️ `reorganize_project.ps1` - Reorganização de Arquivos
**Move arquivos para nova estrutura de diretórios**

```powershell
# Execução normal
.\scripts\reorganize_project.ps1

# Simulação
.\scripts\reorganize_project.ps1 -DryRun -Verbose
```

**Estrutura criada:**
```
src/agent_tools/
├── core/           # Componentes centrais
├── tools/          # Ferramentas individuais  
├── methodology/    # Sistema metodológico
├── optimization/   # Sistema de otimização
├── api/           # Interface com APIs
├── config/        # Configurações
└── utils/         # Utilitários

tests/
├── unit/          # Testes unitários organizados
├── integration/   # Testes de integração
└── fixtures/      # Dados de teste

docs/
├── user_guide/    # Guias do usuário
├── api_reference/ # Referência das APIs
└── specifications/ # Especificações técnicas
```

---

### 🔄 `update_imports.ps1` - Atualização de Imports
**Atualiza imports nos arquivos Python para nova estrutura**

```powershell
# Execução normal
.\scripts\update_imports.ps1

# Simulação
.\scripts\update_imports.ps1 -DryRun -Verbose
```

**Atualizações realizadas:**
- ✅ Imports relativos para nova estrutura
- ✅ Caminhos de configuração atualizados
- ✅ Arquivo `__init__.py` principal
- ✅ Configuração `pyproject.toml`

---

### 🔍 `validate_structure.ps1` - Validação
**Valida se a reorganização foi bem-sucedida**

```powershell
# Validação completa
.\scripts\validate_structure.ps1

# Com logs detalhados
.\scripts\validate_structure.ps1 -Verbose
```

**Verificações realizadas:**
- ✅ Estrutura de diretórios
- ✅ Arquivos principais movidos
- ✅ Imports funcionando
- ✅ Configurações atualizadas

## 🎯 Como Usar

### Reorganização Completa (Recomendado)

```powershell
# 1. Primeiro, faça um dry run para ver o que será feito
.\scripts\reorganize_all.ps1 -DryRun -Verbose

# 2. Se estiver satisfeito, execute a reorganização real
.\scripts\reorganize_all.ps1

# 3. Teste o resultado
python -c "import src.agent_tools"
pytest
```

### Reorganização Passo a Passo

```powershell
# 1. Reorganizar arquivos
.\scripts\reorganize_project.ps1

# 2. Atualizar imports
.\scripts\update_imports.ps1

# 3. Validar resultado
.\scripts\validate_structure.ps1
```

## ⚠️ Importante

### Antes de Executar
- ✅ Faça backup do projeto ou commit atual
- ✅ Execute primeiro com `-DryRun` para ver mudanças
- ✅ Certifique-se de estar no diretório raiz do projeto

### Após Execução
- ✅ Execute testes: `pytest`
- ✅ Teste imports: `python -c "import src.agent_tools"`
- ✅ Teste instalação: `pip install -e .`
- ✅ Teste aplicação: `python -m src.agent_tools.run_agent`

## 🔧 Parâmetros dos Scripts

### Parâmetros Comuns
- `-DryRun`: Simula execução sem fazer mudanças reais
- `-Verbose`: Mostra logs detalhados de todas as operações

### Parâmetros Específicos
- `-SkipValidation`: (reorganize_all.ps1) Pula validação final

## 📊 Estrutura Antes vs Depois

### ❌ Antes (Desorganizada)
```
agent-tools-toolkit/
├── agent_tools/           # Tudo misturado
│   ├── core.py
│   ├── state.py
│   ├── *_tool.py         # Ferramentas espalhadas
│   ├── cache_manager.py  # Otimização misturada
│   └── ...
├── tests/                # Testes não organizados
├── docs/                 # Documentação espalhada
└── arquivos_na_raiz.py   # Arquivos soltos
```

### ✅ Depois (Profissional)
```
agent-tools-toolkit/
├── src/agent_tools/      # Código fonte organizado
│   ├── core/            # Componentes centrais
│   ├── tools/           # Ferramentas agrupadas
│   ├── methodology/     # Sistema metodológico
│   ├── optimization/    # Sistema de otimização
│   ├── api/            # APIs separadas
│   ├── config/         # Configurações centralizadas
│   └── utils/          # Utilitários agrupados
├── tests/              # Testes organizados por módulo
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/               # Documentação estruturada
│   ├── user_guide/
│   ├── api_reference/
│   └── specifications/
├── scripts/            # Scripts de desenvolvimento
├── config/             # Configurações do projeto
└── examples/           # Exemplos organizados
```

## 🎉 Benefícios da Nova Estrutura

### 🏗️ Organização
- **Separação clara** entre código, testes e documentação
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

## 🆘 Solução de Problemas

### Erro: "Execute este script no diretório raiz"
```powershell
# Certifique-se de estar no diretório correto
cd caminho/para/agent-tools-toolkit
ls pyproject.toml  # Deve existir
```

### Erro: "Arquivo não encontrado"
```powershell
# Verifique se os scripts têm permissão de execução
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Imports não funcionando após reorganização
```powershell
# Execute novamente a atualização de imports
.\scripts\update_imports.ps1

# Ou manualmente atualize os imports problemáticos
```

### Testes falhando
```powershell
# Valide a estrutura primeiro
.\scripts\validate_structure.ps1

# Verifique se todos os arquivos foram movidos
# Execute novamente a reorganização se necessário
```

---

**Criado por**: Agent Tools Team  
**Data**: 10 de Novembro de 2025  
**Versão**: 1.0.0
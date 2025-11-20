# 📦 Guia de Artefatos - Agent Tools Toolkit

## 🎯 Visão Geral

A interface gráfica agora possui um **sistema completo de gerenciamento de artefatos**, permitindo salvar, copiar, baixar e visualizar todos os resultados gerados pelas ferramentas durante a sessão.

## ✨ Funcionalidades Implementadas

### 1. **Artefatos Gerados**

Cada execução de ferramenta gera um artefato que contém:
- ✅ Conteúdo completo do resultado
- ✅ Nome da ferramenta
- ✅ Timestamp de criação
- ✅ Tamanho do arquivo
- ✅ Parâmetros utilizados

### 2. **Ações Disponíveis**

#### No Resultado (Modal)
- 📋 **Copiar**: Copia resultado para área de transferência
- 💾 **Baixar**: Baixa resultado como arquivo

#### Na Lista de Artefatos
- 👁️ **Visualizar**: Abre artefato no modal
- 📋 **Copiar**: Copia artefato para área de transferência
- 💾 **Baixar**: Baixa artefato como arquivo

### 3. **Histórico Dual**

Dois painéis separados:
- **Artefatos**: Lista todos os resultados gerados
- **Histórico**: Lista todas as execuções

## 🖥️ Interface

### Layout

```
┌─────────────────────────────────────────────────────────────┐
│  📦 Artefatos Gerados                    [🗑️ Limpar Tudo]  │
├─────────────────────────────────────────────────────────────┤
│  [📄 Artefatos (3)] [🕐 Histórico (3)]                     │
├─────────────────────────────────────────────────────────────┤
│  ┌───────────────────────────────────────────────────────┐  │
│  │ 📄 Quality Tool                    [👁️] [📋] [💾]    │  │
│  │ ⏰ 17/11/2025 20:30  📊 15.3 KB                       │  │
│  └───────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │ 📄 Planning Tool                   [👁️] [📋] [💾]    │  │
│  │ ⏰ 17/11/2025 20:25  📊 8.7 KB                        │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Resultado com Ações

```
┌─────────────────────────────────────────────────────────────┐
│  ✅ Resultado da Execução          [📋 Copiar] [💾 Baixar] │
├─────────────────────────────────────────────────────────────┤
│  [Conteúdo do resultado aqui...]                            │
│                                                              │
│  ```yaml                                                     │
│  project_plan:                                               │
│    metadata:                                                 │
│      created_date: 2025-11-17                               │
│  ```                                                         │
└─────────────────────────────────────────────────────────────┘
```

## 🔧 Funcionalidades Técnicas

### Backend (Flask)

#### Novos Endpoints

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/api/artifacts` | GET | Lista todos os artefatos |
| `/api/artifact/<id>` | GET | Obtém artefato específico |
| `/api/artifact/<id>/download` | GET | Baixa artefato como arquivo |

#### Estrutura do Artefato

```python
{
    'id': 0,
    'tool_id': 'create_plan',
    'tool_name': 'Planning Tool',
    'timestamp': '2025-11-17T20:30:00',
    'content': '...',  # Resultado completo
    'size': 15360,     # Tamanho em bytes
    'params': {...}    # Parâmetros usados
}
```

#### Extensões de Arquivo

Mapeamento automático por ferramenta:

| Ferramenta | Extensão |
|------------|----------|
| Planning Tool | `.yaml` |
| Docs Tool | `.md` |
| Requirements Tool | `.yaml` |
| Testing Tool | `.py` |
| Architecture Tool | `.md` |
| Spec Tool | `.md` |
| Design Tool | `.md` |
| Task Decomposition | `.md` |
| Validation Tool | `.txt` |
| Self Correction | `.py` |
| Outros | `.txt` |

### Frontend (JavaScript)

#### Funções Principais

```javascript
// Atualizar lista de artefatos
updateArtifacts()

// Visualizar artefato
viewArtifact(artifactId)

// Copiar artefato
copyArtifact(artifactId)

// Baixar artefato
downloadArtifact(artifactId)

// Copiar resultado atual
copyResult()

// Baixar resultado atual
downloadResult()
```

## 📋 Fluxo de Uso

### Cenário 1: Executar e Salvar

1. **Usuário executa ferramenta**
   - Preenche parâmetros
   - Clica em "Executar"

2. **Sistema processa**
   - Executa ferramenta
   - Gera resultado

3. **Resultado aparece**
   - Modal mostra resultado
   - Botões "Copiar" e "Baixar" disponíveis

4. **Artefato é salvo automaticamente**
   - Adicionado à lista de artefatos
   - Contador atualizado

### Cenário 2: Copiar Resultado

1. **Usuário vê resultado**
   - Resultado exibido no modal

2. **Clica em "Copiar"**
   - Conteúdo copiado para clipboard

3. **Confirmação**
   - Alert: "✅ Resultado copiado!"

4. **Usar em outro lugar**
   - Ctrl+V para colar

### Cenário 3: Baixar Artefato

1. **Usuário navega para Artefatos**
   - Clica na aba "Artefatos"

2. **Seleciona artefato**
   - Clica no botão "💾 Baixar"

3. **Download inicia**
   - Arquivo baixado automaticamente
   - Nome: `Planning_Tool_2025-11-17T20-30-00.yaml`

### Cenário 4: Visualizar Artefato Antigo

1. **Usuário quer revisar**
   - Vai para aba "Artefatos"

2. **Clica em "👁️ Visualizar"**
   - Artefato abre no modal
   - Scroll automático para resultado

3. **Pode copiar ou baixar**
   - Botões disponíveis no modal

## 🎨 Exemplos de Uso

### Exemplo 1: Workflow Completo

```
1. Executar Quality Tool
   → Resultado gerado
   → Copiar para análise

2. Executar Planning Tool
   → Plano gerado
   → Baixar como YAML

3. Executar Docs Tool
   → Documentação gerada
   → Baixar como MD

4. Revisar artefatos
   → Visualizar todos os 3
   → Baixar conjunto completo
```

### Exemplo 2: Iteração

```
1. Executar Design Tool v1
   → Resultado não ideal
   
2. Ajustar parâmetros
   → Executar Design Tool v2
   → Melhor resultado

3. Comparar versões
   → Visualizar artefato 1
   → Visualizar artefato 2
   → Escolher melhor

4. Baixar versão final
```

## 📊 Estatísticas

### Contadores

- **Artefatos (X)**: Total de artefatos gerados
- **Histórico (X)**: Total de execuções
- **Execuções**: Contador geral no header

### Informações por Artefato

- **Timestamp**: Data e hora de criação
- **Tamanho**: Em KB (calculado automaticamente)
- **Ferramenta**: Nome da ferramenta usada

## 🔒 Persistência

### Durante a Sessão

- ✅ Artefatos mantidos em memória
- ✅ Disponíveis enquanto navegador aberto
- ✅ Sobrevivem a refresh da página (session storage)

### Ao Fechar

- ⚠️ Artefatos são perdidos ao fechar navegador
- 💡 Recomendação: Baixar artefatos importantes

### Futuro (Opcional)

- [ ] Salvar em localStorage
- [ ] Exportar sessão completa
- [ ] Importar sessão anterior
- [ ] Banco de dados persistente

## 🎯 Casos de Uso

### Desenvolvimento

```
Cenário: Criar nova feature

1. Requirements Tool
   → Gerar requisitos
   → Baixar requirements.yaml

2. Architecture Tool
   → Propor arquitetura
   → Baixar architecture.md

3. Planning Tool
   → Criar plano
   → Baixar plan.yaml

4. Docs Tool
   → Gerar documentação
   → Baixar docs.md

Resultado: 4 artefatos prontos para o projeto
```

### Análise de Código

```
Cenário: Revisar qualidade

1. Quality Tool (arquivo 1)
   → Análise gerada
   → Copiar para relatório

2. Quality Tool (arquivo 2)
   → Análise gerada
   → Copiar para relatório

3. Quality Tool (arquivo 3)
   → Análise gerada
   → Copiar para relatório

4. Consolidar
   → Todos os artefatos salvos
   → Baixar conjunto completo
```

### Documentação

```
Cenário: Documentar projeto

1. Docs Tool (módulo 1)
   → Documentação gerada
   → Baixar docs_module1.md

2. Docs Tool (módulo 2)
   → Documentação gerada
   → Baixar docs_module2.md

3. Requirements Tool
   → Requisitos documentados
   → Baixar requirements.yaml

Resultado: Documentação completa do projeto
```

## 🛠️ Personalização

### Mudar Extensões de Arquivo

Edite `src/agent_tools/gui/app.py`:

```python
ext_map = {
    'create_plan': '.yaml',
    'generate_docs': '.md',
    # Adicionar mais mapeamentos...
}
```

### Mudar Formato do Nome do Arquivo

```python
filename = f"{artifact.get('tool_name', 'artifact').replace(' ', '_')}_{artifact.get('timestamp', '').replace(':', '-')}{ext}"

# Para: 
filename = f"artifact_{artifact_id}_{tool_id}{ext}"
```

### Adicionar Metadados

```python
session['artifacts'].append({
    'id': artifact_id,
    # ... campos existentes ...
    'user': 'username',        # Novo
    'project': 'project_name', # Novo
    'tags': ['tag1', 'tag2']   # Novo
})
```

## 🐛 Troubleshooting

### Problema: Artefato não aparece

**Solução:**
```javascript
// Verificar console do navegador (F12)
// Verificar se updateArtifacts() foi chamado
updateArtifacts();
```

### Problema: Download não funciona

**Solução:**
```python
# Verificar se artifact_id é válido
# Verificar logs do servidor Flask
```

### Problema: Copiar não funciona

**Solução:**
```javascript
// Verificar permissões do navegador
// Clipboard API requer HTTPS ou localhost
```

### Problema: Artefatos perdidos

**Causa:** Sessão expirou ou navegador fechado

**Solução:** Baixar artefatos importantes antes de fechar

## 📈 Melhorias Futuras

### Curto Prazo
- [ ] Busca/filtro de artefatos
- [ ] Ordenação por data/tamanho/ferramenta
- [ ] Preview de artefatos
- [ ] Tags/categorias

### Médio Prazo
- [ ] Exportar todos os artefatos (ZIP)
- [ ] Compartilhar artefatos (link)
- [ ] Comparar artefatos
- [ ] Histórico de versões

### Longo Prazo
- [ ] Persistência em banco de dados
- [ ] Sincronização na nuvem
- [ ] Colaboração em tempo real
- [ ] API REST para artefatos

## 🎉 Conclusão

O sistema de artefatos transforma a interface gráfica em uma ferramenta completa de produtividade, permitindo que os usuários:

- ✅ Salvem automaticamente todos os resultados
- ✅ Copiem facilmente para outros aplicativos
- ✅ Baixem arquivos com extensões apropriadas
- ✅ Revisem trabalhos anteriores
- ✅ Gerenciem múltiplos artefatos

---

**Implementado**: 17 de Novembro de 2025  
**Versão**: 2.1.0  
**Status**: ✅ Funcional  
**Cobertura**: 100% das ferramentas

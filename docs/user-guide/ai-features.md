# Guia do Usuário: Recursos de IA

## Visão Geral

O K@-75 IDE agora inclui recursos avançados de IA para auxiliar no desenvolvimento de código. Estes recursos utilizam o Google Gemini para fornecer assistência inteligente e contextual.

## Configuração Inicial

### 1. Obter API Key do Google Gemini

1. Acesse [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Faça login com sua conta Google
3. Clique em "Create API Key"
4. Copie a chave gerada

### 2. Configurar a API Key

**Opção 1: Variável de Ambiente (Recomendado)**

```bash
# Windows (PowerShell)
$env:GEMINI_API_KEY="sua_chave_aqui"

# Windows (CMD)
set GEMINI_API_KEY=sua_chave_aqui

# Linux/Mac
export GEMINI_API_KEY="sua_chave_aqui"
```

**Opção 2: Arquivo .env**

Crie um arquivo `.env` na raiz do projeto:

```
GEMINI_API_KEY=sua_chave_aqui
```

### 3. Reiniciar o Servidor

Após configurar a API key, reinicie o servidor backend:

```bash
uvicorn src.backend.main:app --reload --port 8000
```

---

## Recursos Disponíveis

### 🤖 Chat Contextual

O Chat de IA tem consciência do código que você está editando.

**Como Usar:**

1. Clique no ícone do robô (🤖) no ActivityBar (barra lateral esquerda)
2. O painel de chat deslizará da direita
3. Digite sua pergunta ou solicitação
4. Pressione Enter ou clique no botão Enviar (📤)

**Exemplos de Perguntas:**

- "Como implementar autenticação JWT em FastAPI?"
- "Explique o código que estou vendo"
- "Qual a melhor forma de estruturar este projeto?"
- "Como posso otimizar esta função?"

**Dica:** O chat tem acesso ao arquivo atual e ao código selecionado, então você pode fazer perguntas específicas sobre o que está editando.

---

### ✨ Smart Actions (Ações Inteligentes)

Ações rápidas de IA acessíveis via menu de contexto no editor.

#### 🤖 Explicar Código

**Como Usar:**
1. Selecione o código que deseja entender
2. Clique com botão direito
3. Selecione "🤖 AI: Explain Code"
4. Aguarde a análise

**O que faz:**
- Explica o que o código faz
- Descreve o funcionamento passo a passo
- Sugere possíveis melhorias

#### 🧪 Gerar Testes

**Como Usar:**
1. Selecione a função/classe para testar
2. Clique com botão direito
3. Selecione "🧪 AI: Generate Tests"
4. Testes unitários serão gerados

**O que faz:**
- Gera testes pytest completos
- Inclui casos normais e edge cases
- Adiciona testes de erro
- Cria fixtures quando necessário

#### ♻️ Refatorar Código

**Como Usar:**
1. Selecione o código a refatorar
2. Clique com botão direito
3. Selecione "♻️ AI: Refactor Code"
4. Receba sugestões de melhoria

**O que faz:**
- Sugere melhorias de legibilidade
- Otimizações de performance
- Aderência a boas práticas
- Código refatorado com explicações

#### 🐛 Encontrar Bugs

**Como Usar:**
1. Selecione o código suspeito
2. Clique com botão direito
3. Selecione "🐛 AI: Find Bugs"
4. Receba análise de problemas

**O que faz:**
- Identifica bugs óbvios
- Detecta problemas de lógica
- Aponta vulnerabilidades de segurança
- Sugere correções

---

## Painel de Resultados AI

Quando você usa Smart Actions, os resultados aparecem no **Painel de Resultados AI** na parte inferior da tela.

**Recursos do Painel:**

- 📋 **Copiar**: Copia o resultado para a área de transferência
- ✏️ **Aplicar**: Aplica o código gerado diretamente no editor (para testes e refatorações)
- ⏱️ **Métricas**: Mostra tempo de processamento
- ❌ **Fechar**: Fecha o painel

---

## Monitoramento de Performance

O IDE monitora automaticamente a performance das operações de IA:

- **FPS**: Frames por segundo da UI
- **Latência**: Tempo de resposta das operações
- **Jank Detection**: Detecta travamentos

Você pode visualizar estas métricas no console do navegador (F12).

---

## Limitações e Boas Práticas

### Limitações

- **Rate Limiting**: A API do Gemini tem limites de requisições por minuto
- **Tamanho de Código**: Código muito grande pode ser truncado
- **Contexto**: O modelo tem limite de tokens de contexto

### Boas Práticas

1. **Seja Específico**: Perguntas claras geram respostas melhores
2. **Selecione Código Relevante**: Selecione apenas o código necessário
3. **Revise Sempre**: IA é uma ferramenta de assistência, sempre revise o código gerado
4. **Use com Moderação**: Evite fazer muitas requisições simultâneas

---

## Solução de Problemas

### "GEMINI_API_KEY não configurada"

**Problema**: A API key não foi definida.

**Solução**:
1. Configure a variável de ambiente `GEMINI_API_KEY`
2. Reinicie o servidor backend

### "Rate limit exceeded"

**Problema**: Muitas requisições em pouco tempo.

**Solução**:
1. Aguarde alguns minutos
2. Reduza a frequência de uso
3. Considere upgrade do plano da API

### Respostas Lentas

**Problema**: IA demora muito para responder.

**Solução**:
1. Verifique sua conexão com a internet
2. Reduza o tamanho do código selecionado
3. Tente novamente em horário de menor uso

### Erro "Failed to fetch"

**Problema**: Não consegue conectar ao backend.

**Solução**:
1. Verifique se o servidor está rodando
2. Confirme que está acessando `http://localhost:8000`
3. Verifique o console para erros de CORS

---

## FAQ

**P: A IA tem acesso aos meus arquivos?**
R: A IA só tem acesso ao código que você explicitamente seleciona ou ao arquivo atual quando usa o chat. Nada é enviado sem sua ação.

**P: Os dados são armazenados?**
R: As requisições são enviadas diretamente para a API do Google Gemini. Consulte a [política de privacidade do Google](https://policies.google.com/privacy) para detalhes.

**P: Posso usar offline?**
R: Não, os recursos de IA requerem conexão com a internet para acessar a API do Gemini.

**P: Quanto custa?**
R: O Google Gemini oferece um tier gratuito generoso. Consulte [preços do Gemini](https://ai.google.dev/pricing) para detalhes.

**P: Posso usar outro modelo de IA?**
R: Atualmente apenas Google Gemini é suportado, mas o sistema é extensível para outros modelos no futuro.

---

## Atalhos de Teclado

| Ação | Atalho |
|------|--------|
| Abrir Chat | `Ctrl+Shift+A` (planejado) |
| Explicar Código | Menu de contexto |
| Gerar Testes | Menu de contexto |
| Refatorar | Menu de contexto |
| Encontrar Bugs | Menu de contexto |

---

## Suporte

Se encontrar problemas ou tiver sugestões:

1. Verifique os logs do servidor (`uvicorn` output)
2. Verifique o console do navegador (F12)
3. Consulte a documentação técnica em `docs/`
4. Abra uma issue no repositório do projeto

---

**Última atualização**: 2025-11-19

# Guia de Testes de Performance da UI

## Visão Geral

Este documento descreve como executar e interpretar os testes de performance da UI durante operações de IA na IDE Agent Tools.

## Objetivo

Garantir que a interface permaneça responsiva durante operações pesadas de IA, atendendo ao requisito **RNF02 - Responsividade**: "A interface não deve bloquear durante operações pesadas".

## Métricas de Performance

### Alvos Definidos

| Métrica | Alvo | Crítico | Descrição |
|---------|------|---------|-----------|
| **FPS durante IA** | > 24 FPS | < 15 FPS | Frames por segundo durante operação de IA |
| **Latência de UI** | < 200ms | > 500ms | Tempo de resposta para interações do usuário |
| **Tempo de recuperação** | < 1s | > 3s | Tempo para UI voltar ao normal após operação |
| **Uso de memória** | < +50MB | > +200MB | Aumento de memória durante operação |

## Dashboard de Performance

### Ativação

O dashboard pode ser ativado de duas formas:

1. **Atalho de teclado**: `Ctrl+Shift+P`
2. **Botão flutuante**: Clique no ícone 📊 no canto inferior direito

### Métricas Exibidas

- **FPS**: Frames por segundo em tempo real com gráfico
- **Latência**: Latência média de eventos de UI
- **Memória**: Uso de memória JavaScript (quando disponível)
- **Operações**: Log das últimas 20 operações de IA com duração

### Interpretação de Cores

- 🟢 **Verde** (FPS > 50): Excelente
- 🟡 **Amarelo** (FPS 24-50): Aceitável
- 🔴 **Vermelho** (FPS < 24): Crítico

## Testes Automatizados

### Pré-requisitos

```bash
# Instalar dependências Python
pip install pytest pytest-asyncio playwright requests

# Instalar browser Chromium para Playwright
python -m playwright install chromium
```

### Executar Testes

#### Todos os testes

```bash
cd c:\Users\lucin\Downloads\6. Scripts\K@-75
pytest tests/performance/ -v -s
```

#### Teste específico

```bash
# Teste de FPS durante chat
pytest tests/performance/test_ui_performance.py::test_fps_during_ai_chat -v -s

# Teste de latência
pytest tests/performance/test_ui_performance.py::test_ui_latency_during_ai_operation -v -s

# Teste de stress
pytest tests/performance/test_ui_performance.py::test_stress_test_10_operations -v -s
```

#### Gerar relatório HTML

```bash
pytest tests/performance/ --html=performance_report.html --self-contained-html
```

### Descrição dos Testes

#### 1. `test_fps_during_ai_chat`

**Objetivo**: Medir FPS durante operação de chat com IA

**Procedimento**:
1. Abre dashboard de performance
2. Coleta FPS baseline (sem operação)
3. Envia mensagem para IA
4. Coleta FPS durante processamento

**Critérios de Aceitação**:
- FPS mínimo ≥ 24
- FPS médio ≥ 30

#### 2. `test_ui_latency_during_ai_operation`

**Objetivo**: Medir latência de cliques durante geração de código

**Procedimento**:
1. Inicia operação de IA simulada
2. Realiza 5 cliques em diferentes posições
3. Mede tempo de resposta de cada clique

**Critérios de Aceitação**:
- Latência média < 200ms
- Latência máxima < 500ms

#### 3. `test_multiple_simultaneous_operations`

**Objetivo**: Testar responsividade com múltiplas operações simultâneas

**Procedimento**:
1. Inicia 5 operações de IA simultaneamente
2. Coleta métricas de FPS durante execução

**Critérios de Aceitação**:
- FPS mínimo ≥ 15
- FPS médio ≥ 24

#### 4. `test_recovery_after_heavy_operation`

**Objetivo**: Medir tempo de recuperação após operação pesada

**Procedimento**:
1. Coleta FPS baseline
2. Executa operação pesada (3s, 10KB payload)
3. Mede tempo até FPS retornar a 90% do baseline

**Critérios de Aceitação**:
- Recuperação bem-sucedida
- Tempo de recuperação < 1s

#### 5. `test_stress_test_10_operations`

**Objetivo**: Teste de stress com 10+ operações simultâneas

**Procedimento**:
1. Executa 10 operações via endpoint de stress test
2. Coleta métricas durante execução

**Critérios de Aceitação**:
- Frame drops < 10
- FPS mínimo ≥ 15

## Endpoints de Simulação

### POST `/api/performance/simulate-ai-operation`

Simula operação de IA com parâmetros configuráveis.

**Request**:
```json
{
  "operation_type": "chat",
  "delay_ms": 1000,
  "payload_size": 1000,
  "should_fail": false
}
```

**Response**:
```json
{
  "success": true,
  "operation_type": "chat",
  "duration_ms": 1002.45,
  "payload_size": 1000,
  "result": "Simulated chat operation completed"
}
```

### GET `/api/performance/metrics`

Retorna métricas do servidor.

**Response**:
```json
{
  "cpu_percent": 15.2,
  "memory_percent": 45.8,
  "memory_used_mb": 256.5,
  "memory_available_mb": 8192.0,
  "active_connections": 2,
  "uptime_seconds": 3600.0
}
```

### POST `/api/performance/stress-test`

Executa teste de stress.

**Request**:
```json
{
  "num_operations": 10,
  "delay_per_operation_ms": 500,
  "concurrent": true
}
```

## Testes Manuais

### Teste Visual de FPS

1. Abrir aplicação em `http://localhost:8000`
2. Pressionar `Ctrl+Shift+P` para abrir dashboard
3. Abrir painel de chat (ícone de chat na barra lateral)
4. Enviar mensagem para IA
5. Observar FPS no dashboard durante processamento

**Resultado Esperado**: FPS permanece > 24, sem travamentos visíveis

### Teste de Latência

1. Com dashboard aberto, iniciar operação de IA
2. Durante processamento, clicar em diferentes áreas da UI
3. Tentar abrir/fechar painéis, mudar abas, scroll

**Resultado Esperado**: UI responde em < 200ms, sem bloqueios

### Teste de Stress Manual

1. Abrir múltiplas abas de arquivos
2. Iniciar várias operações de IA simultaneamente
3. Interagir com a UI durante processamento

**Resultado Esperado**: UI permanece responsiva, FPS > 15

## Troubleshooting

### Problema: FPS muito baixo (< 15)

**Possíveis causas**:
- Operações de IA bloqueando thread principal
- Renderizações excessivas de componentes
- Falta de Web Workers para processamento pesado

**Soluções**:
1. Mover processamento para Web Workers
2. Implementar debounce/throttle em atualizações
3. Usar `React.memo` para evitar re-renders

### Problema: Latência alta (> 500ms)

**Possíveis causas**:
- Event handlers síncronos bloqueando
- Operações de I/O na thread principal
- Muitos listeners de eventos

**Soluções**:
1. Tornar handlers async
2. Usar `requestIdleCallback` para tarefas não-críticas
3. Remover listeners desnecessários

### Problema: Memória crescendo continuamente

**Possíveis causas**:
- Memory leaks em listeners
- Referências não limpas
- Cache sem limite

**Soluções**:
1. Cleanup em `useEffect`
2. Implementar LRU cache
3. Usar Chrome DevTools Memory Profiler

## Melhores Práticas

### Para Desenvolvedores

1. **Sempre testar com dashboard ativo** durante desenvolvimento de features de IA
2. **Medir antes de otimizar** - use métricas reais, não suposições
3. **Estabelecer baseline** antes de mudanças significativas
4. **Automatizar testes** de performance no CI/CD

### Para Operações de IA

1. **Usar async/await** para todas as chamadas de API
2. **Implementar loading states** para feedback visual
3. **Chunking de respostas** para operações longas
4. **Timeout apropriado** para evitar travamentos

### Para UI

1. **Virtualization** para listas longas
2. **Lazy loading** de componentes pesados
3. **Debounce** em inputs de busca
4. **Memoization** de cálculos caros

## Integração com CI/CD

### GitHub Actions (Exemplo)

```yaml
name: Performance Tests

on: [push, pull_request]

jobs:
  performance:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          python -m playwright install chromium
      - name: Start server
        run: uvicorn src.backend.main:app &
      - name: Run performance tests
        run: pytest tests/performance/ -v
      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: performance-report
          path: performance_report.html
```

## Referências

- [Web Performance API](https://developer.mozilla.org/en-US/docs/Web/API/Performance)
- [Playwright Testing](https://playwright.dev/python/)
- [React Performance Optimization](https://react.dev/learn/render-and-commit)

## Contato

Para dúvidas ou sugestões sobre testes de performance, consulte a equipe de desenvolvimento.

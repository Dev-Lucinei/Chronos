# Testes de Performance da UI

Este diretório contém testes automatizados de performance para a IDE Agent Tools.

## Estrutura

- `test_ui_performance.py` - Suite principal de testes de UI
- `conftest.py` - Configuração de fixtures pytest

## Executar Testes

```bash
# Instalar dependências
pip install pytest pytest-asyncio playwright requests
python -m playwright install chromium

# Executar todos os testes
pytest tests/performance/ -v -s

# Executar teste específico
pytest tests/performance/test_ui_performance.py::test_fps_during_ai_chat -v -s

# Gerar relatório HTML
pytest tests/performance/ --html=performance_report.html --self-contained-html
```

## Métricas Alvo

| Métrica | Alvo | Crítico |
|---------|------|---------|
| FPS durante IA | > 24 | < 15 |
| Latência de UI | < 200ms | > 500ms |
| Tempo de recuperação | < 1s | > 3s |

## Testes Disponíveis

1. **test_fps_during_ai_chat** - FPS durante chat com IA
2. **test_ui_latency_during_ai_operation** - Latência de cliques
3. **test_multiple_simultaneous_operations** - Múltiplas operações
4. **test_recovery_after_heavy_operation** - Recuperação pós-operação
5. **test_stress_test_10_operations** - Teste de stress

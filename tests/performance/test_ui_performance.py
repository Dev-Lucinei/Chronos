"""
Testes de Performance da UI Durante Operações de IA

Suite de testes automatizados usando Playwright para medir:
- FPS durante operações de IA
- Latência de resposta da UI
- Responsividade durante múltiplas operações
- Recuperação após operações pesadas
"""

import pytest
import asyncio
import time
from playwright.async_api import async_playwright, Page, Browser
from typing import Dict, List


# Configurações
BASE_URL = "http://localhost:8000"
PERFORMANCE_API = f"{BASE_URL}/api/performance"


class PerformanceMetrics:
    """Classe para armazenar métricas de performance"""
    
    def __init__(self):
        self.fps_samples: List[float] = []
        self.latency_samples: List[float] = []
        self.frame_drops: int = 0
        self.operation_durations: List[float] = []
    
    @property
    def avg_fps(self) -> float:
        return sum(self.fps_samples) / len(self.fps_samples) if self.fps_samples else 0
    
    @property
    def avg_latency(self) -> float:
        return sum(self.latency_samples) / len(self.latency_samples) if self.latency_samples else 0
    
    @property
    def min_fps(self) -> float:
        return min(self.fps_samples) if self.fps_samples else 0
    
    def to_dict(self) -> Dict:
        return {
            "avg_fps": round(self.avg_fps, 2),
            "min_fps": round(self.min_fps, 2),
            "avg_latency": round(self.avg_latency, 2),
            "frame_drops": self.frame_drops,
            "operation_durations": [round(d, 2) for d in self.operation_durations]
        }


@pytest.fixture(scope="session")
async def browser():
    """Fixture para criar browser Playwright"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # headless=True para CI
        yield browser
        await browser.close()


@pytest.fixture
async def page(browser: Browser):
    """Fixture para criar nova página"""
    context = await browser.new_context()
    page = await context.new_page()
    
    # Navegar para a aplicação
    await page.goto(BASE_URL)
    await page.wait_for_load_state("networkidle")
    
    yield page
    
    await context.close()


async def collect_performance_metrics(page: Page, duration_seconds: int = 5) -> PerformanceMetrics:
    """
    Coleta métricas de performance da página por um período de tempo.
    
    Args:
        page: Página do Playwright
        duration_seconds: Duração da coleta em segundos
    
    Returns:
        PerformanceMetrics com dados coletados
    """
    metrics = PerformanceMetrics()
    
    # Injetar script para coletar FPS
    await page.evaluate("""
        window.__perfMetrics = {
            fps: [],
            latency: [],
            frameDrops: 0
        };
        
        let lastTime = performance.now();
        let frameCount = 0;
        
        function measureFPS() {
            const now = performance.now();
            const delta = now - lastTime;
            
            frameCount++;
            
            if (delta >= 1000) {
                window.__perfMetrics.fps.push(frameCount);
                frameCount = 0;
                lastTime = now;
            }
            
            // Detectar frame drop (> 50ms)
            if (delta > 50) {
                window.__perfMetrics.frameDrops++;
            }
            
            requestAnimationFrame(measureFPS);
        }
        
        measureFPS();
    """)
    
    # Aguardar coleta
    await asyncio.sleep(duration_seconds)
    
    # Obter métricas coletadas
    collected = await page.evaluate("window.__perfMetrics")
    
    metrics.fps_samples = collected.get("fps", [])
    metrics.frame_drops = collected.get("frameDrops", 0)
    
    return metrics


@pytest.mark.asyncio
async def test_fps_during_ai_chat(page: Page):
    """
    Teste 1: FPS durante operação de chat com IA
    
    Critério: FPS deve permanecer > 24 durante operação de IA
    """
    # Abrir dashboard de performance (Ctrl+Shift+P)
    await page.keyboard.press("Control+Shift+P")
    await page.wait_for_timeout(500)
    
    # Verificar que dashboard está visível
    dashboard = page.locator(".perf-dashboard")
    await dashboard.wait_for(state="visible", timeout=2000)
    
    # Coletar FPS baseline (sem operação)
    baseline_metrics = await collect_performance_metrics(page, duration_seconds=3)
    
    # Abrir chat panel
    chat_button = page.locator('button[title*="Chat"]').first
    if await chat_button.count() > 0:
        await chat_button.click()
    
    # Enviar mensagem para IA
    chat_input = page.locator(".chat-input")
    await chat_input.fill("Explain what is React hooks")
    await page.keyboard.press("Enter")
    
    # Coletar FPS durante operação de IA
    operation_metrics = await collect_performance_metrics(page, duration_seconds=5)
    
    # Validações
    print(f"\n📊 Baseline FPS: {baseline_metrics.avg_fps:.1f}")
    print(f"📊 During AI Operation FPS: {operation_metrics.avg_fps:.1f}")
    print(f"📊 Min FPS: {operation_metrics.min_fps:.1f}")
    print(f"📊 Frame Drops: {operation_metrics.frame_drops}")
    
    # Critérios de aceitação
    assert operation_metrics.min_fps >= 24, f"FPS mínimo ({operation_metrics.min_fps}) abaixo do alvo (24)"
    assert operation_metrics.avg_fps >= 30, f"FPS médio ({operation_metrics.avg_fps}) abaixo do esperado (30)"


@pytest.mark.asyncio
async def test_ui_latency_during_ai_operation(page: Page):
    """
    Teste 2: Latência de UI durante geração de código
    
    Critério: Latência de cliques deve ser < 200ms
    """
    # Abrir chat
    chat_button = page.locator('button[title*="Chat"]').first
    if await chat_button.count() > 0:
        await chat_button.click()
    
    # Iniciar operação de IA (simulada)
    import requests
    requests.post(f"{PERFORMANCE_API}/simulate-ai-operation", json={
        "operation_type": "code_generation",
        "delay_ms": 2000,
        "payload_size": 5000
    })
    
    # Medir latência de cliques durante operação
    latencies = []
    
    for _ in range(5):
        start = time.time()
        
        # Clicar em um botão qualquer
        await page.mouse.move(100, 100)
        await page.mouse.click(100, 100)
        
        latency = (time.time() - start) * 1000
        latencies.append(latency)
        
        await asyncio.sleep(0.5)
    
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    
    print(f"\n⏱️  Latência média: {avg_latency:.1f}ms")
    print(f"⏱️  Latência máxima: {max_latency:.1f}ms")
    
    # Critérios
    assert avg_latency < 200, f"Latência média ({avg_latency:.1f}ms) acima do alvo (200ms)"
    assert max_latency < 500, f"Latência máxima ({max_latency:.1f}ms) acima do crítico (500ms)"


@pytest.mark.asyncio
async def test_multiple_simultaneous_operations(page: Page):
    """
    Teste 3: Responsividade durante múltiplas operações simultâneas
    
    Critério: UI deve permanecer responsiva com 5+ operações simultâneas
    """
    # Abrir dashboard
    await page.keyboard.press("Control+Shift+P")
    await page.wait_for_timeout(500)
    
    # Iniciar múltiplas operações simultaneamente
    import requests
    
    num_operations = 5
    operations = []
    
    for i in range(num_operations):
        response = requests.post(f"{PERFORMANCE_API}/simulate-ai-operation", json={
            "operation_type": "analysis",
            "delay_ms": 1500,
            "payload_size": 2000
        })
        operations.append(response)
    
    # Coletar métricas durante operações
    metrics = await collect_performance_metrics(page, duration_seconds=3)
    
    print(f"\n🔄 Operações simultâneas: {num_operations}")
    print(f"📊 FPS médio: {metrics.avg_fps:.1f}")
    print(f"📊 FPS mínimo: {metrics.min_fps:.1f}")
    
    # Critérios
    assert metrics.min_fps >= 15, f"FPS mínimo ({metrics.min_fps}) muito baixo durante múltiplas operações"
    assert metrics.avg_fps >= 24, f"FPS médio ({metrics.avg_fps}) abaixo do aceitável"


@pytest.mark.asyncio
async def test_recovery_after_heavy_operation(page: Page):
    """
    Teste 4: Recuperação após operação pesada
    
    Critério: FPS deve retornar ao normal em < 1s após operação
    """
    # FPS baseline
    baseline = await collect_performance_metrics(page, duration_seconds=2)
    
    # Executar operação pesada
    import requests
    requests.post(f"{PERFORMANCE_API}/simulate-ai-operation", json={
        "operation_type": "heavy_analysis",
        "delay_ms": 3000,
        "payload_size": 10000
    })
    
    # Aguardar conclusão
    await asyncio.sleep(3.5)
    
    # Medir recuperação
    recovery_start = time.time()
    recovered = False
    
    while time.time() - recovery_start < 3:
        current = await collect_performance_metrics(page, duration_seconds=1)
        
        if current.avg_fps >= baseline.avg_fps * 0.9:  # 90% do baseline
            recovered = True
            recovery_time = time.time() - recovery_start
            break
        
        await asyncio.sleep(0.5)
    
    print(f"\n🔄 FPS Baseline: {baseline.avg_fps:.1f}")
    print(f"✅ Recuperado: {recovered}")
    if recovered:
        print(f"⏱️  Tempo de recuperação: {recovery_time:.2f}s")
    
    assert recovered, "UI não recuperou performance após operação pesada"
    if recovered:
        assert recovery_time < 1.0, f"Tempo de recuperação ({recovery_time:.2f}s) acima do alvo (1s)"


@pytest.mark.asyncio
async def test_stress_test_10_operations(page: Page):
    """
    Teste 5: Teste de stress com 10+ operações simultâneas
    
    Critério: Nenhum travamento > 500ms
    """
    # Executar stress test via API
    import requests
    
    response = requests.post(f"{PERFORMANCE_API}/stress-test", json={
        "num_operations": 10,
        "delay_per_operation_ms": 500,
        "concurrent": True
    })
    
    stress_result = response.json()
    
    # Coletar métricas durante stress
    metrics = await collect_performance_metrics(page, duration_seconds=3)
    
    print(f"\n💪 Stress Test: {stress_result['num_operations']} operações")
    print(f"⏱️  Duração total: {stress_result['total_duration_ms']:.0f}ms")
    print(f"📊 FPS durante stress: {metrics.avg_fps:.1f}")
    print(f"🚫 Frame drops: {metrics.frame_drops}")
    
    # Critérios
    assert metrics.frame_drops < 10, f"Muitos frame drops ({metrics.frame_drops}) durante stress test"
    assert metrics.min_fps >= 15, f"FPS crítico ({metrics.min_fps}) durante stress test"


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])

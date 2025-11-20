"""
Performance Testing Routes

Endpoints para testes de performance e simulação de operações de IA.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import time
import psutil
import os

router = APIRouter(prefix="/api/performance", tags=["performance"])


class SimulateAIRequest(BaseModel):
    """Request para simular operação de IA"""
    operation_type: str = "chat"  # chat, code_generation, analysis
    delay_ms: int = 1000  # Delay simulado em millisegundos
    payload_size: int = 1000  # Tamanho do payload de resposta
    should_fail: bool = False  # Simular falha


class PerformanceMetrics(BaseModel):
    """Métricas de performance do servidor"""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_available_mb: float
    active_connections: int
    uptime_seconds: float


# Variáveis globais para tracking
_server_start_time = time.time()
_active_operations = 0


@router.post("/simulate-ai-operation")
async def simulate_ai_operation(request: SimulateAIRequest) -> Dict[str, Any]:
    """
    Simula uma operação de IA com delay configurável.
    
    Útil para testar responsividade da UI durante operações pesadas.
    """
    global _active_operations
    
    _active_operations += 1
    start_time = time.time()
    
    try:
        # Simular processamento
        await asyncio.sleep(request.delay_ms / 1000)
        
        # Simular falha se solicitado
        if request.should_fail:
            raise HTTPException(status_code=500, detail="Simulated AI operation failure")
        
        # Gerar payload de resposta
        response_payload = "x" * request.payload_size
        
        duration_ms = (time.time() - start_time) * 1000
        
        return {
            "success": True,
            "operation_type": request.operation_type,
            "duration_ms": round(duration_ms, 2),
            "payload_size": len(response_payload),
            "result": f"Simulated {request.operation_type} operation completed",
            "data": response_payload[:100] + "..." if len(response_payload) > 100 else response_payload
        }
    
    finally:
        _active_operations -= 1


@router.get("/metrics", response_model=PerformanceMetrics)
async def get_performance_metrics() -> PerformanceMetrics:
    """
    Retorna métricas de performance do servidor.
    """
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    virtual_memory = psutil.virtual_memory()
    
    return PerformanceMetrics(
        cpu_percent=process.cpu_percent(interval=0.1),
        memory_percent=process.memory_percent(),
        memory_used_mb=round(memory_info.rss / 1024 / 1024, 2),
        memory_available_mb=round(virtual_memory.available / 1024 / 1024, 2),
        active_connections=_active_operations,
        uptime_seconds=round(time.time() - _server_start_time, 2)
    )


@router.post("/stress-test")
async def stress_test(
    num_operations: int = 10,
    delay_per_operation_ms: int = 500,
    concurrent: bool = True
) -> Dict[str, Any]:
    """
    Executa teste de stress com múltiplas operações simultâneas.
    
    Args:
        num_operations: Número de operações a executar
        delay_per_operation_ms: Delay de cada operação
        concurrent: Se True, executa em paralelo; se False, sequencial
    """
    if num_operations > 50:
        raise HTTPException(
            status_code=400, 
            detail="Maximum 50 operations allowed for stress test"
        )
    
    start_time = time.time()
    
    async def single_operation(op_id: int):
        op_start = time.time()
        await asyncio.sleep(delay_per_operation_ms / 1000)
        return {
            "operation_id": op_id,
            "duration_ms": round((time.time() - op_start) * 1000, 2)
        }
    
    if concurrent:
        # Executar todas em paralelo
        tasks = [single_operation(i) for i in range(num_operations)]
        results = await asyncio.gather(*tasks)
    else:
        # Executar sequencialmente
        results = []
        for i in range(num_operations):
            result = await single_operation(i)
            results.append(result)
    
    total_duration = (time.time() - start_time) * 1000
    
    # Calcular estatísticas
    durations = [r["duration_ms"] for r in results]
    avg_duration = sum(durations) / len(durations)
    min_duration = min(durations)
    max_duration = max(durations)
    
    return {
        "success": True,
        "num_operations": num_operations,
        "concurrent": concurrent,
        "total_duration_ms": round(total_duration, 2),
        "avg_operation_duration_ms": round(avg_duration, 2),
        "min_operation_duration_ms": round(min_duration, 2),
        "max_operation_duration_ms": round(max_duration, 2),
        "operations": results
    }


@router.post("/reset-metrics")
async def reset_metrics() -> Dict[str, str]:
    """
    Reseta métricas de performance (útil para testes).
    """
    global _server_start_time, _active_operations
    
    _server_start_time = time.time()
    _active_operations = 0
    
    return {"message": "Performance metrics reset successfully"}


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint com informações básicas de performance.
    """
    metrics = await get_performance_metrics()
    
    # Determinar status de saúde
    health_status = "healthy"
    if metrics.cpu_percent > 80 or metrics.memory_percent > 90:
        health_status = "degraded"
    if metrics.cpu_percent > 95 or metrics.memory_percent > 95:
        health_status = "critical"
    
    return {
        "status": health_status,
        "uptime_seconds": metrics.uptime_seconds,
        "cpu_percent": metrics.cpu_percent,
        "memory_percent": metrics.memory_percent,
        "active_operations": metrics.active_connections
    }

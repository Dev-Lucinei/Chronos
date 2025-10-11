"""
Monitor de recursos para tracking de uso de API, memória e performance.
"""

import time
import psutil
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import deque
import logging

from .optimization_models import (
    OptimizationConfig, ResourceUsage, PerformanceMetrics
)


class APIUsageStats:
    """Estatísticas de uso da API."""
    
    def __init__(self):
        self.calls_this_minute = 0
        self.calls_this_hour = 0
        self.total_calls = 0
        self.last_call_time = None
        self.minute_reset_time = datetime.now()
        self.hour_reset_time = datetime.now()
        self._lock = threading.Lock()
    
    def record_api_call(self) -> None:
        """Registra uma chamada de API."""
        with self._lock:
            now = datetime.now()
            
            # Reset contadores se necessário
            if now - self.minute_reset_time >= timedelta(minutes=1):
                self.calls_this_minute = 0
                self.minute_reset_time = now
            
            if now - self.hour_reset_time >= timedelta(hours=1):
                self.calls_this_hour = 0
                self.hour_reset_time = now
            
            self.calls_this_minute += 1
            self.calls_this_hour += 1
            self.total_calls += 1
            self.last_call_time = now
    
    def get_remaining_calls(self, config: OptimizationConfig) -> Tuple[int, int]:
        """
        Retorna chamadas restantes (por minuto, por hora).
        
        Args:
            config: Configurações de otimização.
            
        Returns:
            tuple: (calls_remaining_this_minute, calls_remaining_this_hour)
        """
        with self._lock:
            remaining_minute = max(0, config.api_calls_per_minute - self.calls_this_minute)
            remaining_hour = max(0, config.api_calls_per_hour - self.calls_this_hour)
            return remaining_minute, remaining_hour
    
    def should_throttle(self, config: OptimizationConfig) -> bool:
        """
        Verifica se deve aplicar throttling.
        
        Args:
            config: Configurações de otimização.
            
        Returns:
            bool: True se deve aplicar throttling.
        """
        remaining_minute, remaining_hour = self.get_remaining_calls(config)
        return remaining_minute <= 0 or remaining_hour <= 0
    
    def get_recommended_delay(self, config: OptimizationConfig) -> float:
        """
        Calcula delay recomendado antes da próxima chamada.
        
        Args:
            config: Configurações de otimização.
            
        Returns:
            float: Delay em segundos.
        """
        if not self.should_throttle(config):
            return config.delay_between_calls
        
        # Se atingiu limite por minuto, esperar até o próximo minuto
        if self.calls_this_minute >= config.api_calls_per_minute:
            seconds_until_reset = 60 - (datetime.now() - self.minute_reset_time).seconds
            return max(seconds_until_reset, config.delay_between_calls)
        
        # Se atingiu limite por hora, esperar mais tempo
        if self.calls_this_hour >= config.api_calls_per_hour:
            return 300  # 5 minutos
        
        return config.delay_between_calls


class MemoryStats:
    """Estatísticas de uso de memória."""
    
    def __init__(self):
        self.current_usage_mb = 0.0
        self.peak_usage_mb = 0.0
        self.available_mb = 0.0
        self.usage_history = deque(maxlen=100)  # Últimas 100 medições
        self._lock = threading.Lock()
    
    def update(self) -> None:
        """Atualiza estatísticas de memória."""
        try:
            memory = psutil.virtual_memory()
            process = psutil.Process()
            process_memory = process.memory_info()
            
            with self._lock:
                self.current_usage_mb = process_memory.rss / (1024 * 1024)
                self.available_mb = memory.available / (1024 * 1024)
                
                if self.current_usage_mb > self.peak_usage_mb:
                    self.peak_usage_mb = self.current_usage_mb
                
                self.usage_history.append({
                    'timestamp': datetime.now(),
                    'usage_mb': self.current_usage_mb,
                    'available_mb': self.available_mb
                })
        
        except Exception as e:
            logging.warning(f"Erro ao atualizar estatísticas de memória: {e}")
    
    def get_average_usage(self, minutes: int = 5) -> float:
        """
        Calcula uso médio de memória nos últimos N minutos.
        
        Args:
            minutes: Número de minutos para calcular a média.
            
        Returns:
            float: Uso médio em MB.
        """
        with self._lock:
            if not self.usage_history:
                return self.current_usage_mb
            
            cutoff_time = datetime.now() - timedelta(minutes=minutes)
            recent_usage = [
                entry['usage_mb'] for entry in self.usage_history
                if entry['timestamp'] > cutoff_time
            ]
            
            if not recent_usage:
                return self.current_usage_mb
            
            return sum(recent_usage) / len(recent_usage)
    
    def is_memory_constrained(self, threshold_mb: float = 500) -> bool:
        """
        Verifica se o sistema está com pouca memória.
        
        Args:
            threshold_mb: Limite em MB para considerar constrangido.
            
        Returns:
            bool: True se memória está limitada.
        """
        return self.available_mb < threshold_mb or self.current_usage_mb > 1000


class ResourceMonitor:
    """Monitor de recursos do sistema."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.api_stats = APIUsageStats()
        self.memory_stats = MemoryStats()
        self.performance_metrics = PerformanceMetrics()
        
        self._monitoring = False
        self._monitor_thread = None
        self._lock = threading.Lock()
        
        # Histórico de operações ativas
        self.active_operations = {}
        self.operation_counter = 0
    
    def start_monitoring(self) -> None:
        """Inicia monitoramento em background."""
        with self._lock:
            if self._monitoring:
                return
            
            self._monitoring = True
            self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self._monitor_thread.start()
            logging.info("ResourceMonitor iniciado")
    
    def stop_monitoring(self) -> None:
        """Para monitoramento em background."""
        with self._lock:
            self._monitoring = False
            if self._monitor_thread:
                self._monitor_thread.join(timeout=5)
            logging.info("ResourceMonitor parado")
    
    def _monitor_loop(self) -> None:
        """Loop principal de monitoramento."""
        while self._monitoring:
            try:
                self.memory_stats.update()
                time.sleep(10)  # Atualizar a cada 10 segundos
            except Exception as e:
                logging.error(f"Erro no loop de monitoramento: {e}")
                time.sleep(30)  # Esperar mais tempo em caso de erro
    
    def track_api_usage(self) -> APIUsageStats:
        """
        Registra uso da API e retorna estatísticas.
        
        Returns:
            APIUsageStats: Estatísticas atuais de uso da API.
        """
        self.api_stats.record_api_call()
        self.performance_metrics.api_calls_made += 1
        return self.api_stats
    
    def track_memory_usage(self) -> MemoryStats:
        """
        Atualiza e retorna estatísticas de memória.
        
        Returns:
            MemoryStats: Estatísticas atuais de memória.
        """
        self.memory_stats.update()
        return self.memory_stats
    
    def should_throttle_requests(self) -> bool:
        """
        Verifica se deve aplicar throttling nas requisições.
        
        Returns:
            bool: True se deve aplicar throttling.
        """
        # Verificar limites de API
        if self.api_stats.should_throttle(self.config):
            return True
        
        # Verificar uso de memória
        if self.memory_stats.is_memory_constrained():
            return True
        
        # Verificar número de operações ativas
        if len(self.active_operations) >= self.config.max_concurrent_operations:
            return True
        
        return False
    
    def get_optimal_batch_size(self) -> int:
        """
        Calcula tamanho de lote ótimo baseado nos recursos disponíveis.
        
        Returns:
            int: Tamanho de lote recomendado.
        """
        base_size = self.config.default_batch_size
        
        # Ajustar baseado na memória disponível
        if self.memory_stats.available_mb < 200:  # Menos de 200MB disponível
            return max(self.config.min_batch_size, base_size // 2)
        elif self.memory_stats.available_mb > 1000:  # Mais de 1GB disponível
            return min(self.config.max_batch_size, base_size * 2)
        
        # Ajustar baseado no uso da API
        remaining_minute, remaining_hour = self.api_stats.get_remaining_calls(self.config)
        if remaining_minute < 10:  # Poucas chamadas restantes
            return max(self.config.min_batch_size, base_size // 2)
        
        return base_size
    
    def start_operation(self, operation_name: str, estimated_duration: int = 60) -> str:
        """
        Registra início de uma operação.
        
        Args:
            operation_name: Nome da operação.
            estimated_duration: Duração estimada em segundos.
            
        Returns:
            str: ID da operação para tracking.
        """
        with self._lock:
            self.operation_counter += 1
            operation_id = f"op_{self.operation_counter}"
            
            self.active_operations[operation_id] = {
                'name': operation_name,
                'start_time': datetime.now(),
                'estimated_duration': estimated_duration
            }
            
            logging.debug(f"Operação iniciada: {operation_id} ({operation_name})")
            return operation_id
    
    def finish_operation(self, operation_id: str, success: bool = True, 
                        data_processed: int = 0) -> None:
        """
        Registra fim de uma operação.
        
        Args:
            operation_id: ID da operação.
            success: Se a operação foi bem-sucedida.
            data_processed: Quantidade de dados processados em bytes.
        """
        with self._lock:
            if operation_id not in self.active_operations:
                return
            
            operation = self.active_operations.pop(operation_id)
            duration = (datetime.now() - operation['start_time']).total_seconds()
            
            # Atualizar métricas de performance
            self.performance_metrics.total_operations += 1
            self.performance_metrics.total_processing_time += duration
            self.performance_metrics.total_data_processed += data_processed
            
            if not success:
                self.performance_metrics.errors_encountered += 1
            
            logging.debug(f"Operação finalizada: {operation_id} ({operation['name']}) "
                         f"em {duration:.2f}s")
    
    def get_resource_usage(self) -> ResourceUsage:
        """
        Retorna uso atual de recursos.
        
        Returns:
            ResourceUsage: Uso atual de recursos.
        """
        self.memory_stats.update()
        
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
        except:
            cpu_percent = 0.0
        
        remaining_minute, remaining_hour = self.api_stats.get_remaining_calls(self.config)
        
        return ResourceUsage(
            memory_usage_mb=self.memory_stats.current_usage_mb,
            cpu_usage_percent=cpu_percent,
            active_operations=len(self.active_operations),
            api_calls_remaining=min(remaining_minute, remaining_hour),
            cache_size_mb=0.0  # Será atualizado pelo CacheManager
        )
    
    def get_performance_metrics(self) -> PerformanceMetrics:
        """
        Retorna métricas de performance atuais.
        
        Returns:
            PerformanceMetrics: Métricas de performance.
        """
        # Calcular média de compressão se houver operações
        if self.performance_metrics.total_operations > 0:
            # Esta será atualizada pelos processadores quando disponível
            pass
        
        return self.performance_metrics
    
    def reset_metrics(self) -> None:
        """Reseta todas as métricas de performance."""
        with self._lock:
            self.performance_metrics = PerformanceMetrics()
            self.memory_stats.peak_usage_mb = self.memory_stats.current_usage_mb
            logging.info("Métricas de performance resetadas")
    
    def get_recommended_delay(self) -> float:
        """
        Calcula delay recomendado antes da próxima operação.
        
        Returns:
            float: Delay em segundos.
        """
        base_delay = self.api_stats.get_recommended_delay(self.config)
        
        # Aumentar delay se sistema estiver sobrecarregado
        if self.memory_stats.is_memory_constrained():
            base_delay *= 2
        
        if len(self.active_operations) >= self.config.max_concurrent_operations:
            base_delay *= 1.5
        
        return base_delay
    
    def log_resource_status(self) -> None:
        """Registra status atual dos recursos no log."""
        if not self.config.enable_performance_logging:
            return
        
        usage = self.get_resource_usage()
        metrics = self.get_performance_metrics()
        
        logging.info(
            f"Recursos: Memória={usage.memory_usage_mb:.1f}MB, "
            f"CPU={usage.cpu_usage_percent:.1f}%, "
            f"Operações Ativas={usage.active_operations}, "
            f"API Calls Restantes={usage.api_calls_remaining}, "
            f"Cache Hit Rate={metrics.cache_hit_rate:.1f}%"
        )
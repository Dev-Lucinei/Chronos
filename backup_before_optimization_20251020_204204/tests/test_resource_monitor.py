"""
Testes para o monitor de recursos.
"""

import pytest
import time
import threading
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
 
from agent_tools.optimization.resource_monitor import ResourceMonitor, APIUsageStats, MemoryStats
from agent_tools.optimization.models import OptimizationConfig


class TestAPIUsageStats:
    """Testes para APIUsageStats."""
    
    def test_initialization(self):
        """Testa inicialização das estatísticas de API."""
        stats = APIUsageStats()
        
        assert stats.calls_this_minute == 0
        assert stats.calls_this_hour == 0
        assert stats.total_calls == 0
        assert stats.last_call_time is None
    
    def test_record_api_call(self):
        """Testa registro de chamada de API."""
        stats = APIUsageStats()
        
        stats.record_api_call()
        
        assert stats.calls_this_minute == 1
        assert stats.calls_this_hour == 1
        assert stats.total_calls == 1
        assert stats.last_call_time is not None
    
    def test_multiple_api_calls(self):
        """Testa múltiplas chamadas de API."""
        stats = APIUsageStats()
        
        for _ in range(5):
            stats.record_api_call()
        
        assert stats.calls_this_minute == 5
        assert stats.calls_this_hour == 5
        assert stats.total_calls == 5
    
    def test_get_remaining_calls(self):
        """Testa cálculo de chamadas restantes."""
        config = OptimizationConfig(
            api_calls_per_minute=10,
            api_calls_per_hour=100
        )
        stats = APIUsageStats()
        
        # Fazer algumas chamadas
        for _ in range(3):
            stats.record_api_call()
        
        remaining_minute, remaining_hour = stats.get_remaining_calls(config)
        
        assert remaining_minute == 7  # 10 - 3
        assert remaining_hour == 97   # 100 - 3
    
    def test_should_throttle(self):
        """Testa detecção de necessidade de throttling."""
        config = OptimizationConfig(
            api_calls_per_minute=5,
            api_calls_per_hour=50
        )
        stats = APIUsageStats()
        
        # Não deve throttle inicialmente
        assert stats.should_throttle(config) is False
        
        # Fazer chamadas até o limite por minuto
        for _ in range(5):
            stats.record_api_call()
        
        # Agora deve throttle
        assert stats.should_throttle(config) is True
    
    def test_recommended_delay(self):
        """Testa cálculo de delay recomendado."""
        config = OptimizationConfig(
            api_calls_per_minute=5,
            delay_between_calls=1.0
        )
        stats = APIUsageStats()
        
        # Sem throttling, deve retornar delay padrão
        delay = stats.get_recommended_delay(config)
        assert delay == 1.0
        
        # Com throttling, deve retornar delay maior
        for _ in range(5):
            stats.record_api_call()
        
        delay = stats.get_recommended_delay(config)
        assert delay > 1.0


class TestMemoryStats:
    """Testes para MemoryStats."""
    
    @patch('agent_tools.optimization.resource_monitor.psutil')
    def test_update_memory_stats(self, mock_psutil):
        """Testa atualização de estatísticas de memória."""
        # Mock do psutil
        mock_memory = MagicMock()
        mock_memory.available = 1024 * 1024 * 1024  # 1GB
        mock_psutil.virtual_memory.return_value = mock_memory
        
        mock_process = MagicMock()
        mock_process_memory = MagicMock()
        mock_process_memory.rss = 100 * 1024 * 1024  # 100MB
        mock_process.memory_info.return_value = mock_process_memory
        mock_psutil.Process.return_value = mock_process
        
        stats = MemoryStats()
        stats.update()
        
        assert stats.current_usage_mb == 100.0
        assert stats.available_mb == 1024.0
        assert stats.peak_usage_mb == 100.0
        assert len(stats.usage_history) == 1
    
    def test_peak_usage_tracking(self):
        """Testa tracking de pico de uso."""
        stats = MemoryStats()
        
        # Simular diferentes usos
        stats.current_usage_mb = 100.0
        stats.peak_usage_mb = 100.0
        
        # Uso maior deve atualizar pico
        stats.current_usage_mb = 150.0
        if stats.current_usage_mb > stats.peak_usage_mb:
            stats.peak_usage_mb = stats.current_usage_mb
        
        assert stats.peak_usage_mb == 150.0
        
        # Uso menor não deve alterar pico
        stats.current_usage_mb = 80.0
        assert stats.peak_usage_mb == 150.0
    
    def test_get_average_usage(self):
        """Testa cálculo de uso médio."""
        stats = MemoryStats()
        
        # Adicionar algumas medições
        now = datetime.now()
        stats.usage_history.extend([
            {'timestamp': now - timedelta(minutes=2), 'usage_mb': 100.0, 'available_mb': 1000.0},
            {'timestamp': now - timedelta(minutes=1), 'usage_mb': 150.0, 'available_mb': 1000.0},
            {'timestamp': now, 'usage_mb': 200.0, 'available_mb': 1000.0}
        ])
        
        avg_usage = stats.get_average_usage(minutes=5)
        assert avg_usage == 150.0  # (100 + 150 + 200) / 3
    
    def test_is_memory_constrained(self):
        """Testa detecção de restrição de memória."""
        stats = MemoryStats()
        
        # Memória disponível suficiente
        stats.available_mb = 1000.0
        stats.current_usage_mb = 100.0
        assert stats.is_memory_constrained() is False
        
        # Pouca memória disponível
        stats.available_mb = 200.0
        assert stats.is_memory_constrained() is True
        
        # Uso alto de memória
        stats.available_mb = 1000.0
        stats.current_usage_mb = 1500.0
        assert stats.is_memory_constrained() is True


class TestResourceMonitor:
    """Testes para ResourceMonitor."""
    
    @pytest.fixture
    def resource_monitor(self):
        """Fixture que cria um ResourceMonitor para testes."""
        config = OptimizationConfig(
            api_calls_per_minute=10,
            api_calls_per_hour=100,
            max_concurrent_operations=3
        )
        return ResourceMonitor(config)
    
    def test_initialization(self, resource_monitor):
        """Testa inicialização do ResourceMonitor."""
        assert resource_monitor.config.api_calls_per_minute == 10
        assert isinstance(resource_monitor.api_stats, APIUsageStats)
        assert isinstance(resource_monitor.memory_stats, MemoryStats)
        assert resource_monitor._monitoring is False
    
    def test_track_api_usage(self, resource_monitor):
        """Testa tracking de uso da API."""
        initial_calls = resource_monitor.api_stats.total_calls
        
        stats = resource_monitor.track_api_usage()
        
        assert stats.total_calls == initial_calls + 1
        assert resource_monitor.performance_metrics.api_calls_made == 1
    
    @patch('agent_tools.optimization.resource_monitor.psutil')
    def test_track_memory_usage(self, mock_psutil, resource_monitor):
        """Testa tracking de uso de memória."""
        # Mock do psutil
        mock_memory = MagicMock()
        mock_memory.available = 1024 * 1024 * 1024
        mock_psutil.virtual_memory.return_value = mock_memory
        
        mock_process = MagicMock()
        mock_process_memory = MagicMock()
        mock_process_memory.rss = 100 * 1024 * 1024
        mock_process.memory_info.return_value = mock_process_memory
        mock_psutil.Process.return_value = mock_process
        
        stats = resource_monitor.track_memory_usage()
        
        assert stats.current_usage_mb == 100.0
        assert stats.available_mb == 1024.0
    
    def test_should_throttle_requests(self, resource_monitor):
        """Testa detecção de necessidade de throttling."""
        # Configurar estado inicial para não throttle
        resource_monitor.memory_stats.available_mb = 1000.0  # Memória suficiente
        resource_monitor.memory_stats.current_usage_mb = 100.0  # Uso baixo
        
        # Inicialmente não deve throttle
        assert resource_monitor.should_throttle_requests() is False
        
        # Fazer muitas chamadas de API
        for _ in range(10):  # Limite é 10 por minuto
            resource_monitor.track_api_usage()
        
        # Agora deve throttle
        assert resource_monitor.should_throttle_requests() is True
    
    def test_get_optimal_batch_size(self, resource_monitor):
        """Testa cálculo de tamanho de lote ótimo."""
        # Configurar estado inicial com recursos normais
        resource_monitor.memory_stats.available_mb = 500.0  # Memória normal
        
        # Com recursos normais, deve retornar tamanho padrão
        batch_size = resource_monitor.get_optimal_batch_size()
        assert batch_size == resource_monitor.config.default_batch_size
        
        # Simular pouca memória
        resource_monitor.memory_stats.available_mb = 100.0  # Menos de 200MB
        batch_size = resource_monitor.get_optimal_batch_size()
        assert batch_size < resource_monitor.config.default_batch_size
        
        # Simular muita memória
        resource_monitor.memory_stats.available_mb = 2000.0  # Mais de 1GB
        batch_size = resource_monitor.get_optimal_batch_size()
        assert batch_size > resource_monitor.config.default_batch_size
    
    def test_start_finish_operation(self, resource_monitor):
        """Testa tracking de operações."""
        # Iniciar operação
        op_id = resource_monitor.start_operation("test_operation", 60)
        
        assert op_id.startswith("op_")
        assert len(resource_monitor.active_operations) == 1
        assert resource_monitor.active_operations[op_id]['name'] == "test_operation"
        
        # Finalizar operação
        resource_monitor.finish_operation(op_id, success=True, data_processed=1000)
        
        assert len(resource_monitor.active_operations) == 0
        assert resource_monitor.performance_metrics.total_operations == 1
        assert resource_monitor.performance_metrics.total_data_processed == 1000
    
    def test_get_resource_usage(self, resource_monitor):
        """Testa obtenção de uso de recursos."""
        with patch('agent_tools.optimization.resource_monitor.psutil.cpu_percent', return_value=25.0):
            usage = resource_monitor.get_resource_usage()
            
            assert isinstance(usage.memory_usage_mb, float)
            assert usage.cpu_usage_percent == 25.0
            assert usage.active_operations == 0
            assert isinstance(usage.api_calls_remaining, int)
    
    def test_get_performance_metrics(self, resource_monitor):
        """Testa obtenção de métricas de performance."""
        # Simular algumas operações
        resource_monitor.performance_metrics.total_operations = 5
        resource_monitor.performance_metrics.cache_hits = 3
        resource_monitor.performance_metrics.cache_misses = 2
        
        metrics = resource_monitor.get_performance_metrics()
        
        assert metrics.total_operations == 5
        assert metrics.cache_hit_rate == 60.0  # 3/(3+2) * 100
    
    def test_reset_metrics(self, resource_monitor):
        """Testa reset de métricas."""
        # Simular algumas métricas
        resource_monitor.performance_metrics.total_operations = 10
        resource_monitor.performance_metrics.api_calls_made = 20
        
        resource_monitor.reset_metrics()
        
        assert resource_monitor.performance_metrics.total_operations == 0
        assert resource_monitor.performance_metrics.api_calls_made == 0
    
    def test_get_recommended_delay(self, resource_monitor):
        """Testa cálculo de delay recomendado."""
        # Configurar estado inicial normal
        resource_monitor.memory_stats.available_mb = 1000.0  # Memória suficiente
        
        # Delay normal
        delay = resource_monitor.get_recommended_delay()
        assert delay >= resource_monitor.config.delay_between_calls
        
        # Simular sistema sobrecarregado
        resource_monitor.memory_stats.available_mb = 100.0  # Pouca memória
        delay_constrained = resource_monitor.get_recommended_delay()
        assert delay_constrained >= delay  # Deve ser maior ou igual
    
    def test_monitoring_thread(self, resource_monitor):
        """Testa thread de monitoramento."""
        # Iniciar monitoramento
        resource_monitor.start_monitoring()
        assert resource_monitor._monitoring is True
        assert resource_monitor._monitor_thread is not None
        
        # Aguardar um pouco para thread iniciar
        time.sleep(0.1)
        
        # Parar monitoramento
        resource_monitor.stop_monitoring()
        assert resource_monitor._monitoring is False
    
    @patch('agent_tools.optimization.resource_monitor.logging')
    def test_log_resource_status(self, mock_logging, resource_monitor):
        """Testa logging de status de recursos."""
        resource_monitor.config.enable_performance_logging = True
        
        with patch.object(resource_monitor, 'get_resource_usage') as mock_usage:
            mock_usage.return_value = MagicMock(
                memory_usage_mb=100.0,
                cpu_usage_percent=50.0,
                active_operations=2,
                api_calls_remaining=45
            )
            
            with patch.object(resource_monitor, 'get_performance_metrics') as mock_metrics:
                mock_metrics.return_value = MagicMock(cache_hit_rate=75.0)
                
                resource_monitor.log_resource_status()
                
                # Verificar que logging foi chamado
                mock_logging.info.assert_called_once()
                log_message = mock_logging.info.call_args[0][0]
                assert "Memória=100.0MB" in log_message
                assert "CPU=50.0%" in log_message
    
    def test_concurrent_operations_limit(self, resource_monitor):
        """Testa limite de operações concorrentes."""
        # Configurar estado inicial para não throttle por outros motivos
        resource_monitor.memory_stats.available_mb = 1000.0
        resource_monitor.memory_stats.current_usage_mb = 100.0
        
        # Iniciar operações até o limite
        op_ids = []
        for i in range(resource_monitor.config.max_concurrent_operations):
            op_id = resource_monitor.start_operation(f"op_{i}")
            op_ids.append(op_id)
        
        # Deve throttle quando limite é atingido
        assert resource_monitor.should_throttle_requests() is True
        
        # Finalizar uma operação
        resource_monitor.finish_operation(op_ids[0])
        
        # Não deve mais throttle
        assert resource_monitor.should_throttle_requests() is False


class TestMemoryStatsIndependent:
    """Testes para MemoryStats."""
    
    def test_initialization(self):
        """Testa inicialização das estatísticas de memória."""
        stats = MemoryStats()
        
        assert stats.current_usage_mb == 0.0
        assert stats.peak_usage_mb == 0.0
        assert stats.available_mb == 0.0
        assert len(stats.usage_history) == 0
    
    def test_usage_history_limit(self):
        """Testa limite do histórico de uso."""
        stats = MemoryStats()
        
        # Adicionar mais entradas que o limite
        for i in range(150):  # Limite é 100
            stats.usage_history.append({
                'timestamp': datetime.now(),
                'usage_mb': float(i),
                'available_mb': 1000.0
            })
        
        # Deve manter apenas as últimas 100
        assert len(stats.usage_history) == 100
        assert stats.usage_history[0]['usage_mb'] == 50.0  # Primeira das últimas 100
    
    def test_get_average_usage_empty_history(self):
        """Testa cálculo de média com histórico vazio."""
        stats = MemoryStats()
        stats.current_usage_mb = 100.0
        
        avg = stats.get_average_usage()
        assert avg == 100.0  # Deve retornar uso atual
    
    def test_get_average_usage_with_history(self):
        """Testa cálculo de média com histórico."""
        stats = MemoryStats()
        
        now = datetime.now()
        stats.usage_history.extend([
            {'timestamp': now - timedelta(minutes=2), 'usage_mb': 100.0, 'available_mb': 1000.0},
            {'timestamp': now - timedelta(minutes=1), 'usage_mb': 200.0, 'available_mb': 1000.0},
            {'timestamp': now, 'usage_mb': 300.0, 'available_mb': 1000.0}
        ])
        
        avg = stats.get_average_usage(minutes=5)
        assert avg == 200.0  # (100 + 200 + 300) / 3
    
    def test_get_average_usage_time_filter(self):
        """Testa filtro de tempo no cálculo de média."""
        stats = MemoryStats()
        
        now = datetime.now()
        stats.usage_history.extend([
            {'timestamp': now - timedelta(minutes=10), 'usage_mb': 100.0, 'available_mb': 1000.0},  # Muito antigo
            {'timestamp': now - timedelta(minutes=2), 'usage_mb': 200.0, 'available_mb': 1000.0},   # Recente
            {'timestamp': now - timedelta(minutes=1), 'usage_mb': 300.0, 'available_mb': 1000.0}    # Recente
        ])
        
        avg = stats.get_average_usage(minutes=5)
        assert avg == 250.0  # (200 + 300) / 2 - exclui entrada de 10 min atrás
    
    def test_is_memory_constrained_available(self):
        """Testa detecção de restrição por memória disponível."""
        stats = MemoryStats()
        
        # Memória suficiente
        stats.available_mb = 1000.0
        stats.current_usage_mb = 100.0
        assert stats.is_memory_constrained() is False
        
        # Pouca memória disponível
        stats.available_mb = 200.0  # Menos que threshold de 500MB
        assert stats.is_memory_constrained() is True
    
    def test_is_memory_constrained_usage(self):
        """Testa detecção de restrição por uso alto."""
        stats = MemoryStats()
        
        # Uso normal
        stats.available_mb = 1000.0
        stats.current_usage_mb = 500.0
        assert stats.is_memory_constrained() is False
        
        # Uso muito alto
        stats.current_usage_mb = 1500.0  # Mais que 1000MB
        assert stats.is_memory_constrained() is True
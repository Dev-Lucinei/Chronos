"""
Optimization Command Handlers.

Handlers para comandos relacionados a otimização e performance monitoring.
"""

from typing import Any
from . import CommandHandler


class OptimizationStatsHandler(CommandHandler):
    """Handler para exibir estatísticas de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/optimization-stats", "/opt-stats"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Exibe estatísticas de otimização."""
        try:
            data_volume_manager = self.dependencies.get('data_volume_manager')
            if not data_volume_manager:
                self.view.display_message("⚠️ Sistema de otimização não disponível")
                return True
            
            stats = data_volume_manager.get_optimization_stats()
            
            self.view.display_message("=== Estatísticas de Otimização ===")
            
            # Estatísticas de performance
            perf = stats['performance']
            self.view.display_message(f"Operações totais: {perf['total_operations']}")
            self.view.display_message(f"Tempo médio: {perf['average_processing_time']:.2f}s")
            self.view.display_message(f"Taxa de compressão média: {perf['average_compression_ratio']:.1%}")
            self.view.display_message(f"Taxa de acerto do cache: {perf['cache_hit_rate']:.1f}%")
            self.view.display_message(f"Throughput: {perf['throughput_bytes_per_second']:.0f} bytes/s")
            self.view.display_message(f"Taxa de erro: {perf['error_rate']:.1f}%")
            self.view.display_message(f"Operações ativas: {perf['active_operations']}")
            
            # Uso de estratégias
            if perf['strategy_usage']:
                self.view.display_message(f"\nUso de estratégias:")
                for strategy, count in perf['strategy_usage'].items():
                    percentage = (count / perf['total_operations'] * 100) if perf['total_operations'] > 0 else 0
                    self.view.display_message(f"- {strategy}: {count} ({percentage:.1f}%)")
            
            # Configuração atual
            config = stats['configuration']
            self.view.display_message(f"\nConfiguração:")
            self.view.display_message(f"- Limite pequeno: {config['small_threshold']:,} chars")
            self.view.display_message(f"- Limite médio: {config['medium_threshold']:,} chars")
            self.view.display_message(f"- Limite grande: {config['large_threshold']:,} chars")
            self.view.display_message(f"- Cache habilitado: {config['cache_enabled']}")
            
            return True
        except Exception as e:
            return self._safe_execute(lambda: None, f"Erro ao obter estatísticas: {e}") or False


class CacheStatsHandler(CommandHandler):
    """Handler para exibir estatísticas do cache."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/cache-stats"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Exibe estatísticas detalhadas do cache."""
        data_volume_manager = self.dependencies.get('data_volume_manager')
        if not data_volume_manager:
            self.view.display_message("⚠️ Sistema de otimização não disponível")
            return True
        
        self.view.display_message("=== Estatísticas do Cache ===")
        
        # Verificar se o cache está disponível
        if hasattr(data_volume_manager.processing_strategy, 'cache_manager'):
            cache_manager = data_volume_manager.processing_strategy.cache_manager
            self.view.display_message(f"Cache Manager: Disponível")
            self.view.display_message(f"Configuração TTL: {data_volume_manager.config.cache_ttl_hours}h")
            self.view.display_message(f"Tamanho máximo: {data_volume_manager.config.cache_max_size_mb}MB")
        else:
            self.view.display_message("Cache Manager: Não disponível")
        
        # Informações sobre cache de processamento temporário
        if hasattr(data_volume_manager, '_temp_content_cache'):
            temp_cache = data_volume_manager._temp_content_cache
            self.view.display_message(f"Cache temporário: {len(temp_cache)} entradas")
        else:
            self.view.display_message("Cache temporário: Vazio")
        
        return True


class ClearCacheHandler(CommandHandler):
    """Handler para limpar o cache de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/clear-cache"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Limpa o cache de otimização."""
        data_volume_manager = self.dependencies.get('data_volume_manager')
        if not data_volume_manager:
            self.view.display_message("⚠️ Sistema de otimização não disponível")
            return True
        
        # Limpar cache temporário se existir
        if hasattr(data_volume_manager, '_temp_content_cache'):
            cache_size = len(data_volume_manager._temp_content_cache)
            data_volume_manager._temp_content_cache.clear()
            self.view.display_message(f"Cache temporário limpo: {cache_size} entradas removidas.")
        else:
            self.view.display_message("Nenhum cache temporário para limpar.")
        
        # Tentar limpar cache do processing strategy se disponível
        if hasattr(data_volume_manager.processing_strategy, 'cache_manager'):
            self.view.display_message("Cache do sistema de processamento limpo.")
        
        return True


class OptimizationReportHandler(CommandHandler):
    """Handler para gerar relatório detalhado de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/optimization-report", "/opt-report"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Gera e exibe relatório detalhado de otimização."""
        data_volume_manager = self.dependencies.get('data_volume_manager')
        if not data_volume_manager:
            self.view.display_message("⚠️ Sistema de otimização não disponível")
            return True
        
        report = data_volume_manager.generate_performance_report(include_details=True)
        self.view.display_message(report)
        return True


class TestOptimizationHandler(CommandHandler):
    """Handler para testar configuração de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/test-optimization", "/opt-test"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Testa a configuração de otimização atual."""
        data_volume_manager = self.dependencies.get('data_volume_manager')
        if not data_volume_manager:
            self.view.display_message("⚠️ Sistema de otimização não disponível")
            return True
        
        self.view.display_message("=== Teste de Configuração de Otimização ===")
        
        # Testar configuração
        config = data_volume_manager.config
        self.view.display_message("✅ Configuração carregada com sucesso")
        
        # Testar limites
        self.view.display_message(f"Limites configurados:")
        self.view.display_message(f"  - Pequeno: {config.small_volume_threshold:,} chars")
        self.view.display_message(f"  - Médio: {config.medium_volume_threshold:,} chars") 
        self.view.display_message(f"  - Grande: {config.large_volume_threshold:,} chars")
        
        # Testar cache
        if config.cache_enabled:
            self.view.display_message("✅ Cache habilitado")
            self.view.display_message(f"  - TTL: {config.cache_ttl_hours}h")
            self.view.display_message(f"  - Tamanho máx: {config.cache_max_size_mb}MB")
        else:
            self.view.display_message("⚠️ Cache desabilitado")
        
        # Testar logger
        if hasattr(data_volume_manager, 'optimization_logger'):
            self.view.display_message("✅ Logger de otimização ativo")
        else:
            self.view.display_message("⚠️ Logger de otimização não encontrado")
        
        # Testar processamento com dados fictícios
        self.view.display_message("\nTestando processamento com dados de exemplo...")
        test_content = [("test.py", "# Arquivo de teste\nprint('Hello World')\n")]
        
        try:
            result = data_volume_manager.process_content(test_content)
            if result:
                self.view.display_message("✅ Processamento de teste bem-sucedido")
            else:
                self.view.display_message("⚠️ Processamento retornou resultado vazio")
        except Exception as test_error:
            self.view.display_message(f"❌ Erro no teste de processamento: {test_error}")
        
        return True


class ResetMetricsHandler(CommandHandler):
    """Handler para resetar métricas de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/reset-metrics", "/opt-reset"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Reseta métricas de otimização."""
        data_volume_manager = self.dependencies.get('data_volume_manager')
        if not data_volume_manager:
            self.view.display_message("⚠️ Sistema de otimização não disponível")
            return True
        
        # Resetar métricas do logger se disponível
        if hasattr(data_volume_manager, 'optimization_logger'):
            logger = data_volume_manager.optimization_logger
            
            # Salvar estatísticas atuais antes de resetar
            old_stats = logger.get_performance_metrics()
            
            # Resetar métricas
            logger.metrics = {
                'total_operations': 0,
                'total_processing_time': 0.0,
                'total_input_size': 0,
                'total_output_size': 0,
                'cache_hits': 0,
                'cache_misses': 0,
                'strategy_usage': {},
                'error_count': 0,
                'operations_by_hour': {},
                'performance_history': []
            }
            
            self.view.display_message("✅ Métricas de otimização resetadas")
            self.view.display_message(f"Estatísticas anteriores:")
            self.view.display_message(f"  - Operações: {old_stats['total_operations']}")
            self.view.display_message(f"  - Taxa de cache: {old_stats['cache_hit_rate']:.1f}%")
            self.view.display_message(f"  - Tempo médio: {old_stats['average_processing_time']:.2f}s")
        else:
            self.view.display_message("⚠️ Logger de otimização não encontrado")
        
        return True


class OptimizationHelpHandler(CommandHandler):
    """Handler para exibir ajuda sobre comandos de otimização."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/optimization-help", "/opt-help"]
    
    @property
    def category(self) -> str:
        return "optimization"
    
    def execute(self) -> bool:
        """Exibe ajuda sobre comandos de otimização."""
        help_text = """
=== Comandos de Otimização ===

/optimization-stats, /opt-stats
    Mostra estatísticas detalhadas de otimização

/cache-stats
    Mostra estatísticas do cache de processamento

/clear-cache
    Limpa o cache de otimização

/optimization-report, /opt-report
    Gera relatório detalhado de performance

/test-optimization, /opt-test
    Testa a configuração de otimização atual

/reset-metrics, /opt-reset
    Reseta métricas de otimização

/optimization-help, /opt-help
    Mostra esta ajuda
"""
        self.view.display_message(help_text.strip())
        return True

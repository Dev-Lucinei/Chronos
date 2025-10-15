"""
Sistema de logging avançado para otimizações.
"""

import logging
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum

from .models import ProcessingType


class LogLevel(Enum):
    """Níveis de log para otimização."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


@dataclass
class OptimizationLogEntry:
    """Entrada de log de otimização."""
    timestamp: str
    operation_id: str
    operation_type: str
    strategy_used: str
    input_size: int
    output_size: int
    processing_time: float
    compression_ratio: float
    cache_hit: bool
    metadata: Dict[str, Any]
    level: str = "INFO"


class OptimizationLogger:
    """
    Logger especializado para operações de otimização.
    Coleta métricas detalhadas e gera relatórios de performance.
    """
    
    def __init__(self, log_file: Optional[str] = None, enable_console: bool = True):
        """
        Inicializa o logger de otimização.
        
        Args:
            log_file: Caminho para arquivo de log. Se None, usa padrão.
            enable_console: Se deve logar no console também.
        """
        self.log_file = log_file or ".optimization_cache/optimization.log"
        self.enable_console = enable_console
        
        # Criar diretório se não existir
        Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
        
        # Configurar logger interno
        self.logger = logging.getLogger("optimization_logger")
        self.logger.setLevel(logging.DEBUG)
        
        # Handler para arquivo
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Handler para console se habilitado
        if enable_console:
            console_handler = logging.StreamHandler()
            console_formatter = logging.Formatter('%(levelname)s - %(message)s')
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # Armazenamento de métricas em memória
        self.metrics = {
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
        
        self.current_operations = {}  # Operações em andamento
        
    def start_operation(self, operation_id: str, operation_type: str, 
                       input_size: int, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Inicia o tracking de uma operação.
        
        Args:
            operation_id: ID único da operação.
            operation_type: Tipo da operação (ex: 'file_processing').
            input_size: Tamanho da entrada em bytes.
            metadata: Metadados adicionais.
        """
        self.current_operations[operation_id] = {
            'start_time': time.time(),
            'operation_type': operation_type,
            'input_size': input_size,
            'metadata': metadata or {}
        }
        
        self.logger.debug(f"Operação iniciada: {operation_id} ({operation_type})")
    
    def end_operation(self, operation_id: str, strategy_used: ProcessingType,
                     output_size: int, compression_ratio: float = 1.0,
                     cache_hit: bool = False, metadata: Optional[Dict[str, Any]] = None) -> None:
        """
        Finaliza o tracking de uma operação.
        
        Args:
            operation_id: ID da operação.
            strategy_used: Estratégia de processamento utilizada.
            output_size: Tamanho da saída em bytes.
            compression_ratio: Taxa de compressão aplicada.
            cache_hit: Se foi um hit de cache.
            metadata: Metadados adicionais.
        """
        if operation_id not in self.current_operations:
            self.logger.warning(f"Operação não encontrada: {operation_id}")
            return
        
        operation = self.current_operations.pop(operation_id)
        processing_time = time.time() - operation['start_time']
        
        # Criar entrada de log
        log_entry = OptimizationLogEntry(
            timestamp=datetime.now().isoformat(),
            operation_id=operation_id,
            operation_type=operation['operation_type'],
            strategy_used=strategy_used.value,
            input_size=operation['input_size'],
            output_size=output_size,
            processing_time=processing_time,
            compression_ratio=compression_ratio,
            cache_hit=cache_hit,
            metadata={**operation['metadata'], **(metadata or {})}
        )
        
        # Salvar entrada
        self._save_log_entry(log_entry)
        
        # Atualizar métricas
        self._update_metrics(log_entry)
        
        self.logger.info(
            f"Operação concluída: {operation_id} - "
            f"{strategy_used.value} - {processing_time:.2f}s - "
            f"Compressão: {compression_ratio:.1%}"
        )
    
    def log_error(self, operation_id: str, error_message: str, 
                  error_type: str = "UNKNOWN") -> None:
        """
        Registra um erro de operação.
        
        Args:
            operation_id: ID da operação.
            error_message: Mensagem de erro.
            error_type: Tipo do erro.
        """
        self.metrics['error_count'] += 1
        
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'operation_id': operation_id,
            'error_type': error_type,
            'error_message': error_message,
            'level': 'ERROR'
        }
        
        # Salvar no arquivo de log
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(f"ERROR - {json.dumps(error_entry, ensure_ascii=False)}\n")
        
        self.logger.error(f"Erro na operação {operation_id}: {error_message}")
        
        # Remover da lista de operações ativas se existir
        if operation_id in self.current_operations:
            del self.current_operations[operation_id]
    
    def log_cache_operation(self, operation: str, key: str, hit: bool = None,
                           size: int = None) -> None:
        """
        Registra operação de cache.
        
        Args:
            operation: Tipo de operação ('get', 'set', 'invalidate').
            key: Chave do cache.
            hit: Se foi hit (para operações 'get').
            size: Tamanho do item (para operações 'set').
        """
        cache_entry = {
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'key': key,
            'hit': hit,
            'size': size,
            'level': 'DEBUG'
        }
        
        # Salvar no arquivo de log se habilitado
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(f"CACHE - {json.dumps(cache_entry, ensure_ascii=False)}\n")
        
        self.logger.debug(f"Cache {operation}: {key} (hit: {hit})")
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Retorna métricas de performance atuais.
        
        Returns:
            Dict com métricas de performance.
        """
        total_ops = self.metrics['total_operations']
        
        if total_ops == 0:
            return {
                'total_operations': 0,
                'average_processing_time': 0.0,
                'average_compression_ratio': 0.0,
                'cache_hit_rate': 0.0,
                'throughput_bytes_per_second': 0.0,
                'error_rate': 0.0
            }
        
        cache_total = self.metrics['cache_hits'] + self.metrics['cache_misses']
        cache_hit_rate = (self.metrics['cache_hits'] / cache_total * 100) if cache_total > 0 else 0.0
        
        avg_processing_time = self.metrics['total_processing_time'] / total_ops
        total_throughput = self.metrics['total_output_size'] / self.metrics['total_processing_time'] if self.metrics['total_processing_time'] > 0 else 0
        
        return {
            'total_operations': total_ops,
            'average_processing_time': avg_processing_time,
            'average_compression_ratio': (self.metrics['total_output_size'] / self.metrics['total_input_size']) if self.metrics['total_input_size'] > 0 else 1.0,
            'cache_hit_rate': cache_hit_rate,
            'throughput_bytes_per_second': total_throughput,
            'error_rate': (self.metrics['error_count'] / total_ops * 100),
            'strategy_usage': dict(self.metrics['strategy_usage']),
            'active_operations': len(self.current_operations)
        }
    
    def get_recent_operations(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Retorna operações recentes.
        
        Args:
            limit: Número máximo de operações para retornar.
            
        Returns:
            Lista de operações recentes.
        """
        return self.metrics['performance_history'][-limit:]
    
    def generate_report(self, include_details: bool = False) -> str:
        """
        Gera relatório de performance.
        
        Args:
            include_details: Se deve incluir detalhes das operações.
            
        Returns:
            Relatório formatado como string.
        """
        metrics = self.get_performance_metrics()
        
        report = [
            "=== Relatório de Performance de Otimização ===",
            f"Total de operações: {metrics['total_operations']}",
            f"Tempo médio de processamento: {metrics['average_processing_time']:.2f}s",
            f"Taxa de compressão média: {metrics['average_compression_ratio']:.1%}",
            f"Taxa de acerto do cache: {metrics['cache_hit_rate']:.1f}%",
            f"Throughput: {metrics['throughput_bytes_per_second']:.0f} bytes/s",
            f"Taxa de erro: {metrics['error_rate']:.1f}%",
            f"Operações ativas: {metrics['active_operations']}",
            "",
            "Uso de estratégias:"
        ]
        
        for strategy, count in metrics['strategy_usage'].items():
            percentage = (count / metrics['total_operations'] * 100) if metrics['total_operations'] > 0 else 0
            report.append(f"  {strategy}: {count} ({percentage:.1f}%)")
        
        if include_details and self.metrics['performance_history']:
            report.extend([
                "",
                "Operações recentes:"
            ])
            
            for op in self.get_recent_operations(5):
                report.append(
                    f"  {op['timestamp']}: {op['strategy_used']} - "
                    f"{op['processing_time']:.2f}s - "
                    f"{op['compression_ratio']:.1%} compressão"
                )
        
        return "\n".join(report)
    
    def _save_log_entry(self, entry: OptimizationLogEntry) -> None:
        """Salva entrada de log no arquivo."""
        with open(self.log_file, 'a', encoding='utf-8') as f:
            entry_dict = asdict(entry)
            f.write(f"OPTIMIZATION - {json.dumps(entry_dict, ensure_ascii=False)}\n")
    
    def _update_metrics(self, entry: OptimizationLogEntry) -> None:
        """Atualiza métricas internas com nova entrada."""
        self.metrics['total_operations'] += 1
        self.metrics['total_processing_time'] += entry.processing_time
        self.metrics['total_input_size'] += entry.input_size
        self.metrics['total_output_size'] += entry.output_size
        
        if entry.cache_hit:
            self.metrics['cache_hits'] += 1
        else:
            self.metrics['cache_misses'] += 1
        
        # Contar uso de estratégias
        strategy = entry.strategy_used
        self.metrics['strategy_usage'][strategy] = self.metrics['strategy_usage'].get(strategy, 0) + 1
        
        # Adicionar ao histórico (manter apenas últimas 100)
        self.metrics['performance_history'].append(asdict(entry))
        if len(self.metrics['performance_history']) > 100:
            self.metrics['performance_history'] = self.metrics['performance_history'][-100:]
        
        # Contar operações por hora
        hour_key = datetime.now().strftime('%Y-%m-%d %H:00')
        self.metrics['operations_by_hour'][hour_key] = self.metrics['operations_by_hour'].get(hour_key, 0) + 1
    
    def cleanup(self) -> None:
        """Limpa recursos do logger."""
        # Finalizar operações pendentes
        for operation_id in list(self.current_operations.keys()):
            self.log_error(operation_id, "Operação interrompida durante cleanup", "CLEANUP")
        
        # Fechar handlers
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)
"""
tool_executor.py: Executor genérico de ferramentas com execução dinâmica.

Este módulo implementa execução robusta de ferramentas descobertas dinamicamente,
com validação de parâmetros, formatação padronizada de resultados e tratamento
completo de erros.
"""

import json
import logging
import inspect
import traceback
import threading
import time
import psutil
import signal
import os
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, field
from enum import Enum

from .models import ToolDefinition, ToolParameter
from .validator import ValidationResult

logger = logging.getLogger(__name__)

class ExecutionStatus(Enum):
    """Status de execução de uma ferramenta."""
    SUCCESS = "success"
    ERROR = "error"
    VALIDATION_ERROR = "validation_error"
    TIMEOUT = "timeout"
    NOT_FOUND = "not_found"
    IMPORT_ERROR = "import_error"

@dataclass
class ResourceUsage:
    """Informações de uso de recursos durante execução."""
    peak_memory_mb: float = 0.0
    cpu_percent: float = 0.0
    execution_time: float = 0.0
    thread_count: int = 0

@dataclass
class ExecutionResult:
    """Resultado da execução de uma ferramenta."""
    status: ExecutionStatus
    result: Any = None
    error_message: Optional[str] = None
    error_type: Optional[str] = None
    execution_time: Optional[float] = None
    tool_name: Optional[str] = None
    validation_issues: Optional[List[str]] = None
    resource_usage: Optional[ResourceUsage] = None
    was_cancelled: bool = False

@dataclass
class ExecutionConfig:
    """Configuração para execução de ferramentas."""
    timeout_seconds: float = 30.0
    max_memory_mb: float = 512.0
    max_cpu_percent: float = 80.0
    enable_resource_monitoring: bool = True
    kill_on_timeout: bool = True

class ParameterValidator:
    """Validador de parâmetros de entrada para ferramentas."""
    
    def __init__(self):
        """Inicializa o validador de parâmetros."""
        self._type_converters = {
            'string': str,
            'integer': int,
            'number': float,
            'boolean': bool,
            'array': list,
            'object': dict
        }
    
    def validate_parameters(self, 
                          tool_def: ToolDefinition, 
                          provided_args: Dict[str, Any]) -> tuple[bool, List[str], Dict[str, Any]]:
        """
        Valida e converte parâmetros de entrada.
        
        Args:
            tool_def: Definição da ferramenta
            provided_args: Argumentos fornecidos
            
        Returns:
            Tupla (is_valid, errors, converted_args)
        """
        errors = []
        converted_args = {}
        
        if not tool_def.parameters:
            # Ferramenta sem parâmetros definidos - aceita qualquer coisa
            return True, [], provided_args
        
        # Cria mapa de parâmetros esperados
        expected_params = {param.name: param for param in tool_def.parameters}
        
        # Valida parâmetros fornecidos
        for param_name, param_value in provided_args.items():
            if param_name in expected_params:
                param_def = expected_params[param_name]
                
                # Tenta converter o tipo
                try:
                    converted_value = self._convert_parameter(param_value, param_def)
                    converted_args[param_name] = converted_value
                except (ValueError, TypeError) as e:
                    errors.append(f"Parâmetro '{param_name}': {e}")
            else:
                # Parâmetro não esperado - adiciona mesmo assim (pode ser usado pela função)
                converted_args[param_name] = param_value
                logger.debug(f"Parâmetro não esperado '{param_name}' será passado para a função")
        
        # Verifica parâmetros obrigatórios ausentes
        for param_name, param_def in expected_params.items():
            if param_name not in provided_args:
                # Considera obrigatório se não tem valor padrão na definição
                errors.append(f"Parâmetro obrigatório '{param_name}' não fornecido")
        
        is_valid = len(errors) == 0
        return is_valid, errors, converted_args
    
    def _convert_parameter(self, value: Any, param_def: ToolParameter) -> Any:
        """
        Converte um parâmetro para o tipo esperado.
        
        Args:
            value: Valor a ser convertido
            param_def: Definição do parâmetro
            
        Returns:
            Valor convertido
            
        Raises:
            ValueError: Se a conversão falhar
        """
        expected_type = param_def.type
        
        # Se já é do tipo correto, retorna
        if expected_type == 'string' and isinstance(value, str):
            return value
        elif expected_type == 'integer' and isinstance(value, int):
            return value
        elif expected_type == 'number' and isinstance(value, (int, float)):
            return float(value)
        elif expected_type == 'boolean' and isinstance(value, bool):
            return value
        elif expected_type == 'array' and isinstance(value, list):
            return value
        elif expected_type == 'object' and isinstance(value, dict):
            return value
        
        # Tenta conversão
        if expected_type in self._type_converters:
            converter = self._type_converters[expected_type]
            
            try:
                if expected_type == 'boolean':
                    # Conversão especial para boolean
                    if isinstance(value, str):
                        return value.lower() in ('true', '1', 'yes', 'on')
                    return bool(value)
                elif expected_type == 'array':
                    # Se recebeu string, tenta fazer parse JSON
                    if isinstance(value, str):
                        return json.loads(value)
                    return list(value)
                elif expected_type == 'object':
                    # Se recebeu string, tenta fazer parse JSON
                    if isinstance(value, str):
                        return json.loads(value)
                    return dict(value)
                else:
                    return converter(value)
                    
            except (ValueError, TypeError, json.JSONDecodeError) as e:
                raise ValueError(f"não pode ser convertido para {expected_type}: {e}")
        
        # Tipo não suportado
        raise ValueError(f"tipo '{expected_type}' não é suportado")

class ResourceMonitor:
    """Monitor de recursos durante execução de ferramentas."""
    
    def __init__(self, config: ExecutionConfig):
        """
        Inicializa o monitor de recursos.
        
        Args:
            config: Configuração de execução
        """
        self.config = config
        self.process = psutil.Process()
        self.monitoring = False
        self.peak_memory = 0.0
        self.peak_cpu = 0.0
        self.start_time = 0.0
        self.thread_count = 0
        self._monitor_thread = None
        self._stop_event = threading.Event()
    
    def start_monitoring(self):
        """Inicia o monitoramento de recursos."""
        if not self.config.enable_resource_monitoring:
            return
        
        self.monitoring = True
        self.start_time = time.time()
        self.peak_memory = 0.0
        self.peak_cpu = 0.0
        self._stop_event.clear()
        
        # Inicia thread de monitoramento
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
    
    def stop_monitoring(self) -> ResourceUsage:
        """
        Para o monitoramento e retorna estatísticas.
        
        Returns:
            Uso de recursos coletado
        """
        if not self.monitoring:
            return ResourceUsage()
        
        self.monitoring = False
        self._stop_event.set()
        
        if self._monitor_thread and self._monitor_thread.is_alive():
            self._monitor_thread.join(timeout=1.0)
        
        execution_time = time.time() - self.start_time
        
        return ResourceUsage(
            peak_memory_mb=self.peak_memory,
            cpu_percent=self.peak_cpu,
            execution_time=execution_time,
            thread_count=self.thread_count
        )
    
    def _monitor_loop(self):
        """Loop principal de monitoramento."""
        while self.monitoring and not self._stop_event.is_set():
            try:
                # Monitora memória
                memory_info = self.process.memory_info()
                memory_mb = memory_info.rss / 1024 / 1024
                self.peak_memory = max(self.peak_memory, memory_mb)
                
                # Monitora CPU
                cpu_percent = self.process.cpu_percent()
                self.peak_cpu = max(self.peak_cpu, cpu_percent)
                
                # Monitora threads
                self.thread_count = self.process.num_threads()
                
                # Verifica limites
                if memory_mb > self.config.max_memory_mb:
                    logger.warning(f"Uso de memória excedeu limite: {memory_mb:.1f}MB > {self.config.max_memory_mb}MB")
                
                if cpu_percent > self.config.max_cpu_percent:
                    logger.warning(f"Uso de CPU excedeu limite: {cpu_percent:.1f}% > {self.config.max_cpu_percent}%")
                
                # Aguarda antes da próxima verificação
                self._stop_event.wait(0.1)  # 100ms
                
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                # Processo pode ter terminado
                break
            except Exception as e:
                logger.error(f"Erro no monitoramento de recursos: {e}")
                break

class ExecutionContext:
    """Contexto de execução com controle de timeout e recursos."""
    
    def __init__(self, config: ExecutionConfig):
        """
        Inicializa o contexto de execução.
        
        Args:
            config: Configuração de execução
        """
        self.config = config
        self.monitor = ResourceMonitor(config)
        self.cancelled = False
        self.executor = ThreadPoolExecutor(max_workers=1)
    
    def execute_with_timeout(self, func: callable, args: Dict[str, Any]) -> tuple[Any, ResourceUsage, bool]:
        """
        Executa função com timeout e monitoramento de recursos.
        
        Args:
            func: Função a ser executada
            args: Argumentos para a função
            
        Returns:
            Tupla (resultado, uso_recursos, foi_cancelado)
            
        Raises:
            TimeoutError: Se exceder o timeout
            Exception: Outros erros de execução
        """
        self.monitor.start_monitoring()
        
        try:
            # Submete execução para thread pool
            future = self.executor.submit(func, **args)
            
            # Aguarda com timeout
            try:
                result = future.result(timeout=self.config.timeout_seconds)
                resource_usage = self.monitor.stop_monitoring()
                return result, resource_usage, False
                
            except FutureTimeoutError:
                # Timeout excedido
                logger.warning(f"Execução excedeu timeout de {self.config.timeout_seconds}s")
                
                if self.config.kill_on_timeout:
                    # Cancela a execução
                    future.cancel()
                    self.cancelled = True
                
                resource_usage = self.monitor.stop_monitoring()
                raise TimeoutError(f"Execução excedeu timeout de {self.config.timeout_seconds} segundos")
        
        finally:
            # Garante que o monitoramento pare
            if self.monitor.monitoring:
                self.monitor.stop_monitoring()
    
    def cleanup(self):
        """Limpa recursos do contexto."""
        try:
            self.executor.shutdown(wait=False)
        except:
            pass

class ToolExecutor:
    """Executor genérico de ferramentas com validação, timeout e controle de recursos."""
    
    def __init__(self, tool_registry=None, default_config: ExecutionConfig = None):
        """
        Inicializa o executor de ferramentas.
        
        Args:
            tool_registry: Registry de ferramentas para obter definições e funções
            default_config: Configuração padrão de execução
        """
        self.tool_registry = tool_registry
        self.parameter_validator = ParameterValidator()
        self.default_config = default_config or ExecutionConfig()
        self._execution_stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'validation_errors': 0,
            'timeout_errors': 0,
            'resource_violations': 0
        }
    
    def execute_tool(self, 
                    tool_name: str, 
                    args: Dict[str, Any], 
                    config: Optional[ExecutionConfig] = None) -> ExecutionResult:
        """
        Executa uma ferramenta dinamicamente com timeout e controle de recursos.
        
        Args:
            tool_name: Nome da ferramenta a ser executada
            args: Argumentos para a ferramenta
            config: Configuração de execução (usa padrão se None)
            
        Returns:
            Resultado da execução
        """
        execution_config = config or self.default_config
        start_time = time.time()
        
        self._execution_stats['total_executions'] += 1
        
        try:
            # 1. Verifica se a ferramenta existe
            if not self.tool_registry:
                return ExecutionResult(
                    status=ExecutionStatus.ERROR,
                    error_message="Registry de ferramentas não configurado",
                    error_type="ConfigurationError",
                    tool_name=tool_name
                )
            
            tool_function = self.tool_registry.get_tool_function(tool_name)
            if not tool_function:
                return ExecutionResult(
                    status=ExecutionStatus.NOT_FOUND,
                    error_message=f"Ferramenta '{tool_name}' não encontrada",
                    error_type="ToolNotFoundError",
                    tool_name=tool_name
                )
            
            # 2. Obtém definição da ferramenta para validação
            tool_definition = self.tool_registry.get_tool_definition(tool_name)
            
            # 3. Valida parâmetros se definição disponível
            if tool_definition:
                is_valid, validation_errors, converted_args = self.parameter_validator.validate_parameters(
                    tool_definition, args
                )
                
                if not is_valid:
                    self._execution_stats['validation_errors'] += 1
                    return ExecutionResult(
                        status=ExecutionStatus.VALIDATION_ERROR,
                        error_message=f"Parâmetros inválidos: {'; '.join(validation_errors)}",
                        error_type="ParameterValidationError",
                        tool_name=tool_name,
                        validation_issues=validation_errors
                    )
                
                # Usa argumentos convertidos
                args = converted_args
            
            # 4. Verifica se é uma função de erro (placeholder)
            if self._is_error_function(tool_function):
                # Executa função de erro para obter detalhes
                error_result = tool_function(**args)
                if isinstance(error_result, dict) and 'error' in error_result:
                    status = ExecutionStatus.IMPORT_ERROR if error_result.get('status') == 'import_error' else ExecutionStatus.ERROR
                    return ExecutionResult(
                        status=status,
                        error_message=error_result['error'],
                        error_type=error_result.get('status', 'UnknownError'),
                        tool_name=tool_name,
                        result=error_result
                    )
            
            # 5. Executa a ferramenta com timeout e monitoramento
            execution_context = ExecutionContext(execution_config)
            
            try:
                result, resource_usage, was_cancelled = execution_context.execute_with_timeout(
                    self._execute_function_safely, 
                    {'func': tool_function, 'args': args}
                )
                
                # 6. Formata resultado
                formatted_result = self._format_result(result)
                
                execution_time = time.time() - start_time
                self._execution_stats['successful_executions'] += 1
                
                return ExecutionResult(
                    status=ExecutionStatus.SUCCESS,
                    result=formatted_result,
                    execution_time=execution_time,
                    tool_name=tool_name,
                    resource_usage=resource_usage,
                    was_cancelled=was_cancelled
                )
                
            except TimeoutError as e:
                self._execution_stats['timeout_errors'] += 1
                execution_time = time.time() - start_time
                
                return ExecutionResult(
                    status=ExecutionStatus.TIMEOUT,
                    error_message=str(e),
                    error_type="TimeoutError",
                    execution_time=execution_time,
                    tool_name=tool_name,
                    was_cancelled=True
                )
                
            except Exception as e:
                self._execution_stats['failed_executions'] += 1
                execution_time = time.time() - start_time
                
                return ExecutionResult(
                    status=ExecutionStatus.ERROR,
                    error_message=str(e),
                    error_type=type(e).__name__,
                    execution_time=execution_time,
                    tool_name=tool_name
                )
            
            finally:
                # Limpa recursos do contexto
                execution_context.cleanup()
        
        except Exception as e:
            # Erro inesperado no executor
            self._execution_stats['failed_executions'] += 1
            execution_time = time.time() - start_time
            
            logger.error(f"Erro inesperado no executor para '{tool_name}': {e}")
            logger.error(traceback.format_exc())
            
            return ExecutionResult(
                status=ExecutionStatus.ERROR,
                error_message=f"Erro interno do executor: {e}",
                error_type="ExecutorError",
                execution_time=execution_time,
                tool_name=tool_name
            )
    
    def _is_error_function(self, func: Any) -> bool:
        """
        Verifica se uma função é um placeholder de erro.
        
        Args:
            func: Função a ser verificada
            
        Returns:
            True se é função de erro
        """
        if not callable(func):
            return False
        
        # Verifica se o nome da função indica erro
        func_name = getattr(func, '__name__', '')
        if 'error_function' in func_name or 'validation_error_function' in func_name:
            return True
        
        # Tenta executar com argumentos vazios para ver se retorna erro
        try:
            result = func()
            if isinstance(result, dict) and 'error' in result:
                return True
        except:
            pass
        
        return False
    
    def _execute_function_safely(self, func: callable, args: Dict[str, Any]) -> Any:
        """
        Executa uma função de forma segura com tratamento de argumentos.
        
        Args:
            func: Função a ser executada
            args: Argumentos para a função
            
        Returns:
            Resultado da função
            
        Raises:
            Exception: Se a execução falhar
        """
        try:
            # Obtém assinatura da função
            sig = inspect.signature(func)
            
            # Filtra argumentos para incluir apenas os que a função aceita
            filtered_args = {}
            for param_name in sig.parameters:
                if param_name in args:
                    filtered_args[param_name] = args[param_name]
            
            # Verifica se há parâmetros obrigatórios faltando
            missing_required = []
            for param_name, param in sig.parameters.items():
                if (param.default == inspect.Parameter.empty and 
                    param.kind not in (inspect.Parameter.VAR_POSITIONAL, inspect.Parameter.VAR_KEYWORD) and
                    param_name not in filtered_args):
                    missing_required.append(param_name)
            
            if missing_required:
                raise ValueError(f"Parâmetros obrigatórios faltando: {', '.join(missing_required)}")
            
            # Executa função
            return func(**filtered_args)
            
        except TypeError as e:
            # Erro de assinatura - tenta execução direta
            if "unexpected keyword argument" in str(e) or "missing" in str(e):
                raise ValueError(f"Argumentos incompatíveis com a função: {e}")
            else:
                # Tenta execução sem filtros
                return func(**args)
        
        except Exception as e:
            # Re-propaga outras exceções
            raise e
    
    def _format_result(self, result: Any) -> Any:
        """
        Formata o resultado para ser compatível com JSON/MCP.
        
        Args:
            result: Resultado bruto da função
            
        Returns:
            Resultado formatado
        """
        if result is None:
            return {"status": "completed", "result": None}
        
        # Se já é um dict com estrutura adequada, retorna
        if isinstance(result, dict):
            return result
        
        # Se é string, retorna como resultado
        if isinstance(result, str):
            return {"status": "completed", "result": result}
        
        # Se é lista, retorna como resultado
        if isinstance(result, list):
            return {"status": "completed", "result": result}
        
        # Para outros tipos, tenta serializar
        try:
            # Tenta converter para JSON para verificar se é serializável
            json.dumps(result)
            return {"status": "completed", "result": result}
        except (TypeError, ValueError):
            # Se não é serializável, converte para string
            return {"status": "completed", "result": str(result)}
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """
        Obtém estatísticas de execução.
        
        Returns:
            Dicionário com estatísticas
        """
        total = self._execution_stats['total_executions']
        success_rate = (self._execution_stats['successful_executions'] / total * 100) if total > 0 else 0
        timeout_rate = (self._execution_stats['timeout_errors'] / total * 100) if total > 0 else 0
        
        return {
            **self._execution_stats,
            'success_rate': round(success_rate, 2),
            'timeout_rate': round(timeout_rate, 2)
        }
    
    def update_default_config(self, **kwargs) -> None:
        """
        Atualiza a configuração padrão de execução.
        
        Args:
            **kwargs: Parâmetros de configuração a serem atualizados
        """
        for key, value in kwargs.items():
            if hasattr(self.default_config, key):
                setattr(self.default_config, key, value)
                logger.info(f"Configuração atualizada: {key} = {value}")
            else:
                logger.warning(f"Configuração desconhecida ignorada: {key}")
    
    def get_config(self) -> ExecutionConfig:
        """
        Obtém a configuração atual de execução.
        
        Returns:
            Configuração de execução
        """
        return self.default_config
    
    def reset_stats(self) -> None:
        """Reseta as estatísticas de execução."""
        self._execution_stats = {
            'total_executions': 0,
            'successful_executions': 0,
            'failed_executions': 0,
            'validation_errors': 0,
            'timeout_errors': 0,
            'resource_violations': 0
        }

# Instância global do executor (será configurada pelo registry)
tool_executor = None

def get_tool_executor():
    """Obtém a instância global do executor."""
    return tool_executor

def set_tool_executor(executor: ToolExecutor):
    """Define a instância global do executor."""
    global tool_executor
    tool_executor = executor
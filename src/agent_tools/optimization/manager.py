"""
Gerenciador central para análise de volume de dados e seleção de estratégias de otimização.
"""

import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta

from .models import (
    OptimizationConfig, DataContext, VolumeAnalysis, VolumeCategory,
    ProcessingType, OptimizationPlan, ProcessingResult, ResourceRequirements,
    BatchConfig, StreamConfig, SummaryConfig, CacheStrategy
)
from .resource_monitor import ResourceMonitor
from .cache_manager import CacheManager
from .processing_strategies import ProcessingStrategy

from ..utils.utils import get_project_files


class DataVolumeManager:
    """Coordenador central para detecção e gerenciamento de grandes volumes de dados."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.resource_monitor = ResourceMonitor(config)
        self.cache_manager = CacheManager(config)
        self.processing_strategy = ProcessingStrategy(config)
        self.logger = logging.getLogger(__name__)
        
        # Iniciar monitoramento de recursos
        self.resource_monitor.start_monitoring()
        
        self.logger.info("DataVolumeManager inicializado")
    
    def analyze_data_volume(self, data_context: DataContext) -> VolumeAnalysis:
        """
        Analisa volume de dados e categoriza complexidade.
        
        Args:
            data_context: Contexto dos dados para analisar.
            
        Returns:
            VolumeAnalysis: Análise completa do volume.
        """
        start_time = time.time()
        
        try:
            # Categorizar volume baseado no tamanho total
            volume_category = self._categorize_volume(data_context.total_size)
            
            # Analisar complexidade dos dados
            complexity_score = self._analyze_complexity(data_context)
            
            # Estimar recursos necessários
            resource_requirements = self._estimate_resource_requirements(
                data_context, volume_category, complexity_score
            )
            
            # Recomendar estratégia
            recommended_strategy = self._recommend_strategy(
                data_context, volume_category, complexity_score
            )
            
            # Estimar tempo de processamento
            estimated_time = self._estimate_processing_time(
                data_context, recommended_strategy, resource_requirements
            )
            
            # Calcular score de confiança
            confidence_score = self._calculate_confidence_score(
                data_context, volume_category, complexity_score
            )
            
            analysis = VolumeAnalysis(
                volume_category=volume_category,
                recommended_strategy=recommended_strategy,
                estimated_processing_time=estimated_time,
                resource_requirements=resource_requirements,
                confidence_score=confidence_score
            )
            
            analysis_time = time.time() - start_time
            self.logger.info(
                f"Análise de volume concluída em {analysis_time:.2f}s: "
                f"{volume_category.value} -> {recommended_strategy.value} "
                f"(confiança: {confidence_score:.2f})"
            )
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Erro na análise de volume: {e}")
            # Retornar análise padrão em caso de erro
            return VolumeAnalysis(
                volume_category=VolumeCategory.MEDIUM,
                recommended_strategy=ProcessingType.DIRECT,
                estimated_processing_time=5,
                resource_requirements=ResourceRequirements(
                    estimated_memory_mb=100,
                    estimated_api_calls=1,
                    estimated_duration_minutes=5
                ),
                confidence_score=0.5
            )
    
    def select_optimization_strategy(self, analysis: VolumeAnalysis) -> OptimizationPlan:
        """
        Seleciona estratégia de otimização baseada na análise.
        
        Args:
            analysis: Análise de volume dos dados.
            
        Returns:
            OptimizationPlan: Plano de otimização selecionado.
        """
        try:
            # Verificar recursos disponíveis
            current_resources = self.resource_monitor.get_resource_usage()
            
            # Ajustar estratégia baseada em recursos
            final_strategy = self._adjust_strategy_for_resources(
                analysis.recommended_strategy, current_resources
            )
            
            # Criar configurações específicas da estratégia
            batch_config = None
            stream_config = None
            summary_config = None
            
            if final_strategy == ProcessingType.BATCH:
                optimal_batch_size = self.resource_monitor.get_optimal_batch_size()
                batch_config = BatchConfig(
                    batch_size=optimal_batch_size,
                    parallel_processing=current_resources.cpu_usage_percent < 50,
                    max_concurrent_batches=min(
                        self.config.max_concurrent_operations,
                        max(1, current_resources.api_calls_remaining // 10)
                    )
                )
            
            elif final_strategy == ProcessingType.STREAM:
                stream_config = StreamConfig(
                    chunk_size=self.config.stream_chunk_size,
                    overlap_size=self.config.stream_overlap_size,
                    preserve_context=True
                )
            
            elif final_strategy == ProcessingType.SUMMARY:
                summary_config = SummaryConfig(
                    compression_ratio=self.config.summary_compression_ratio,
                    preserve_code_blocks=self.config.preserve_code_blocks,
                    preserve_imports=self.config.preserve_imports,
                    preserve_functions=self.config.preserve_functions
                )
            
            # Selecionar estratégia de cache
            cache_strategy = self._select_cache_strategy(analysis, current_resources)
            
            # Estimar duração ajustada
            estimated_duration = self._adjust_duration_for_resources(
                analysis.estimated_processing_time, current_resources
            )
            
            plan = OptimizationPlan(
                strategy=final_strategy,
                batch_config=batch_config,
                stream_config=stream_config,
                summary_config=summary_config,
                cache_strategy=cache_strategy,
                estimated_duration=timedelta(minutes=estimated_duration)
            )
            
            self.logger.info(f"Plano de otimização criado: {final_strategy.value} com cache {cache_strategy.value}")
            return plan
            
        except Exception as e:
            self.logger.error(f"Erro ao selecionar estratégia: {e}")
            # Retornar plano padrão
            return OptimizationPlan(
                strategy=ProcessingType.DIRECT,
                cache_strategy=CacheStrategy.MEMORY
            )
    
    def execute_optimized_processing(self, plan: OptimizationPlan, 
                                   data_context: DataContext) -> ProcessingResult:
        """
        Executa processamento otimizado baseado no plano.
        
        Args:
            plan: Plano de otimização para executar.
            data_context: Contexto dos dados para processar.
            
        Returns:
            ProcessingResult: Resultado do processamento.
        """
        operation_id = self.resource_monitor.start_operation(
            f"optimize_{plan.strategy.value}",
            int(plan.estimated_duration.total_seconds())
        )
        
        try:
            # Verificar cache primeiro
            cache_key = data_context.get_cache_key()
            if plan.cache_strategy != CacheStrategy.NONE:
                cached_result = self.cache_manager.get_cached_result(cache_key)
                if cached_result is not None:
                    self.logger.info(f"Resultado encontrado no cache: {cache_key}")
                    
                    # Marcar como cache hit
                    result = ProcessingResult(
                        processed_content=cached_result,
                        original_size=data_context.total_size,
                        processed_size=len(cached_result),
                        compression_ratio=len(cached_result) / data_context.total_size if data_context.total_size > 0 else 0.0,
                        processing_time=0.0,
                        strategy_used=plan.strategy,
                        cache_hit=True
                    )
                    
                    self.resource_monitor.finish_operation(operation_id, True, data_context.total_size)
                    return result
            
            # Aplicar throttling se necessário
            if self.resource_monitor.should_throttle_requests():
                delay = self.resource_monitor.get_recommended_delay()
                self.logger.info(f"Aplicando throttling: aguardando {delay:.1f}s")
                time.sleep(delay)
            
            # Executar estratégia de processamento
            config = plan.get_config_for_strategy()
            result = self.processing_strategy.execute_strategy(
                plan.strategy, data_context, config
            )
            
            # Armazenar resultado no cache se apropriado
            if (plan.cache_strategy != CacheStrategy.NONE and 
                result.processing_time > 5.0):  # Cache apenas operações demoradas
                
                self.cache_manager.store_result(
                    cache_key, 
                    result.processed_content,
                    self.config.cache_ttl_hours
                )
            
            # Registrar métricas
            self.resource_monitor.finish_operation(
                operation_id, 
                True, 
                data_context.total_size
            )
            
            self.logger.info(
                f"Processamento concluído: {plan.strategy.value} em {result.processing_time:.2f}s "
                f"(compressão: {result.compression_ratio:.2f})"
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Erro no processamento otimizado: {e}")
            self.resource_monitor.finish_operation(operation_id, False, 0)
            
            # Retornar resultado de erro
            return ProcessingResult(
                processed_content="",
                original_size=data_context.total_size,
                processed_size=0,
                compression_ratio=0.0,
                processing_time=0.0,
                strategy_used=plan.strategy,
                metadata={'error': str(e)}
            )
    
    def _categorize_volume(self, total_size: int) -> VolumeCategory:
        """Categoriza volume baseado no tamanho total."""
        if total_size < self.config.small_volume_threshold:
            return VolumeCategory.SMALL
        elif total_size < self.config.medium_volume_threshold:
            return VolumeCategory.MEDIUM
        elif total_size < self.config.large_volume_threshold:
            return VolumeCategory.LARGE
        else:
            return VolumeCategory.XLARGE
    
    def _analyze_complexity(self, data_context: DataContext) -> float:
        """
        Analisa complexidade dos dados.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            float: Score de complexidade (0.0 - 1.0).
        """
        complexity_factors = []
        
        # Fator 1: Número de arquivos
        num_files = len(data_context.files)
        if num_files > 50:
            complexity_factors.append(0.8)
        elif num_files > 20:
            complexity_factors.append(0.6)
        elif num_files > 5:
            complexity_factors.append(0.4)
        else:
            complexity_factors.append(0.2)
        
        # Fator 2: Diversidade de tipos de arquivo
        num_types = len(data_context.file_types)
        if num_types > 5:
            complexity_factors.append(0.7)
        elif num_types > 3:
            complexity_factors.append(0.5)
        else:
            complexity_factors.append(0.3)
        
        # Fator 3: Tamanho médio dos arquivos
        if num_files > 0:
            avg_size = data_context.total_size / num_files
            if avg_size > 100000:  # > 100KB
                complexity_factors.append(0.8)
            elif avg_size > 10000:  # > 10KB
                complexity_factors.append(0.5)
            else:
                complexity_factors.append(0.2)
        
        # Calcular score médio
        return sum(complexity_factors) / len(complexity_factors) if complexity_factors else 0.5
    
    def _estimate_resource_requirements(self, data_context: DataContext, 
                                      volume_category: VolumeCategory,
                                      complexity_score: float) -> ResourceRequirements:
        """Estima recursos necessários para processamento."""
        base_memory = 50  # MB base
        base_api_calls = 1
        base_duration = 2  # minutos
        
        # Ajustar baseado na categoria de volume
        volume_multipliers = {
            VolumeCategory.SMALL: 1.0,
            VolumeCategory.MEDIUM: 2.0,
            VolumeCategory.LARGE: 4.0,
            VolumeCategory.XLARGE: 8.0
        }
        
        multiplier = volume_multipliers[volume_category]
        complexity_multiplier = 1.0 + complexity_score
        
        estimated_memory = int(base_memory * multiplier * complexity_multiplier)
        estimated_api_calls = max(1, int(base_api_calls * multiplier))
        estimated_duration = int(base_duration * multiplier * complexity_multiplier)
        
        return ResourceRequirements(
            estimated_memory_mb=estimated_memory,
            estimated_api_calls=estimated_api_calls,
            estimated_duration_minutes=estimated_duration,
            requires_streaming=volume_category == VolumeCategory.XLARGE and len(data_context.files) == 1,
            requires_batching=len(data_context.files) > 10,
            requires_summarization=volume_category in [VolumeCategory.LARGE, VolumeCategory.XLARGE]
        )
    
    def _recommend_strategy(self, data_context: DataContext, 
                          volume_category: VolumeCategory,
                          complexity_score: float) -> ProcessingType:
        """Recomenda estratégia de processamento."""
        num_files = len(data_context.files)
        
        # Lógica de decisão baseada em múltiplos fatores
        if volume_category == VolumeCategory.SMALL:
            return ProcessingType.DIRECT
        
        elif volume_category == VolumeCategory.XLARGE:
            if num_files == 1:
                return ProcessingType.STREAM
            else:
                return ProcessingType.SUMMARY
        
        elif volume_category in [VolumeCategory.MEDIUM, VolumeCategory.LARGE]:
            if num_files > 20:
                return ProcessingType.BATCH
            elif complexity_score > 0.7:
                return ProcessingType.SUMMARY
            else:
                return ProcessingType.BATCH
        
        return ProcessingType.DIRECT
    
    def _estimate_processing_time(self, data_context: DataContext,
                                strategy: ProcessingType,
                                requirements: ResourceRequirements) -> int:
        """Estima tempo de processamento em minutos."""
        base_time = requirements.estimated_duration_minutes
        
        # Ajustar baseado na estratégia
        strategy_multipliers = {
            ProcessingType.DIRECT: 1.0,
            ProcessingType.BATCH: 1.2,
            ProcessingType.STREAM: 1.5,
            ProcessingType.SUMMARY: 2.0,
            ProcessingType.HYBRID: 2.5
        }
        
        return max(1, int(base_time * strategy_multipliers.get(strategy, 1.0)))
    
    def _calculate_confidence_score(self, data_context: DataContext,
                                  volume_category: VolumeCategory,
                                  complexity_score: float) -> float:
        """Calcula score de confiança da análise."""
        confidence_factors = []
        
        # Fator 1: Qualidade dos dados de entrada
        if data_context.total_size > 0 and data_context.files:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.3)
        
        # Fator 2: Clareza da categorização
        if volume_category in [VolumeCategory.SMALL, VolumeCategory.XLARGE]:
            confidence_factors.append(0.9)  # Casos extremos são mais claros
        else:
            confidence_factors.append(0.7)  # Casos médios têm mais ambiguidade
        
        # Fator 3: Consistência da complexidade
        if 0.2 <= complexity_score <= 0.8:
            confidence_factors.append(0.8)
        else:
            confidence_factors.append(0.6)  # Extremos podem ser menos confiáveis
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def _adjust_strategy_for_resources(self, recommended_strategy: ProcessingType,
                                     current_resources) -> ProcessingType:
        """Ajusta estratégia baseada em recursos disponíveis."""
        # Se recursos estão limitados, usar estratégias mais conservadoras
        if current_resources.is_resource_constrained(self.config):
            if recommended_strategy == ProcessingType.BATCH:
                return ProcessingType.SUMMARY  # Menos intensivo
            elif recommended_strategy == ProcessingType.STREAM:
                return ProcessingType.SUMMARY  # Menos uso de memória
        
        return recommended_strategy
    
    def _select_cache_strategy(self, analysis: VolumeAnalysis, current_resources) -> CacheStrategy:
        """Seleciona estratégia de cache apropriada."""
        if not self.config.cache_enabled:
            return CacheStrategy.NONE
        
        # Para volumes grandes, usar cache híbrido
        if analysis.volume_category in [VolumeCategory.LARGE, VolumeCategory.XLARGE]:
            return CacheStrategy.HYBRID
        
        # Para volumes médios, usar cache em memória
        if analysis.volume_category == VolumeCategory.MEDIUM:
            return CacheStrategy.MEMORY
        
        # Para volumes pequenos, cache pode não ser necessário
        return CacheStrategy.NONE
    
    def _adjust_duration_for_resources(self, estimated_minutes: int, current_resources) -> int:
        """Ajusta duração estimada baseada em recursos."""
        if current_resources.is_resource_constrained(self.config):
            return int(estimated_minutes * 1.5)  # 50% mais tempo se recursos limitados
        
        return estimated_minutes
    
    def get_optimization_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de otimização."""
        cache_stats = self.cache_manager.get_cache_stats()
        performance_metrics = self.resource_monitor.get_performance_metrics()
        resource_usage = self.resource_monitor.get_resource_usage()
        
        return {
            'cache': cache_stats.to_dict(),
            'performance': {
                'total_operations': performance_metrics.total_operations,
                'cache_hit_rate': performance_metrics.cache_hit_rate,
                'average_processing_speed': performance_metrics.average_processing_speed,
                'api_calls_made': performance_metrics.api_calls_made,
                'errors_encountered': performance_metrics.errors_encountered
            },
            'resources': {
                'memory_usage_mb': resource_usage.memory_usage_mb,
                'cpu_usage_percent': resource_usage.cpu_usage_percent,
                'active_operations': resource_usage.active_operations,
                'api_calls_remaining': resource_usage.api_calls_remaining
            }
        }
    
    def cleanup(self) -> None:
        """Limpa recursos e para monitoramento."""
        self.resource_monitor.stop_monitoring()
        self.cache_manager.cleanup_expired_entries()
        self.logger.info("DataVolumeManager finalizado")

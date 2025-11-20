import logging
import uuid
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any, TYPE_CHECKING

# Lazy import para evitar importação circular
if TYPE_CHECKING:
    from ..core.view import ConsoleView

from .processing_strategies import ProcessingStrategy
from .logger import OptimizationLogger
from .models import (
    DataContext, OptimizationConfig, ProcessingType, 
    BatchConfig, StreamConfig, SummaryConfig
)

class DataVolumeManager:
    """
    Gerenciador moderno de grandes volumes usando estratégias otimizadas.
    Substitui a implementação anterior com processamento inteligente e adaptativo.
    """
    
    def __init__(self, view: 'ConsoleView', threshold: int = None):
        self.view = view
        self.config = OptimizationConfig()
        
        # Manter compatibilidade com threshold legado
        if threshold:
            self.config.medium_volume_threshold = threshold
            
        self.processing_strategy = ProcessingStrategy(self.config)
        self.logger = logging.getLogger(__name__)
        
        # Inicializar logger de otimização
        self.optimization_logger = OptimizationLogger(
            enable_console=self.config.enable_performance_logging
        )
        
        self.logger.info(f"DataVolumeManager otimizado inicializado com limites: "
                        f"pequeno={self.config.small_volume_threshold}, "
                        f"médio={self.config.medium_volume_threshold}, "
                        f"grande={self.config.large_volume_threshold}")

    def process_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """
        Processa conteúdo usando estratégias otimizadas automáticas.
        
        Args:
            file_contents: Lista de tuplas (nome_arquivo, conteúdo).
            
        Returns:
            String com contexto processado otimizado.
        """
        if not file_contents:
            return ""
        
        # Gerar ID único para a operação
        operation_id = str(uuid.uuid4())[:8]
        
        # Converter para DataContext
        data_context = self._create_data_context(file_contents)
        
        # Iniciar tracking da operação
        self.optimization_logger.start_operation(
            operation_id=operation_id,
            operation_type="content_processing",
            input_size=data_context.total_size,
            metadata={
                'num_files': len(data_context.files),
                'file_types': data_context.file_types
            }
        )
        
        try:
            # Seleção automática de estratégia
            selected_strategy = self.processing_strategy.select_strategy(data_context)
            
            # Exibir informações para o usuário
            self._display_processing_info(data_context, selected_strategy)
            
            # Executar estratégia otimizada
            result = self.processing_strategy.execute_strategy(selected_strategy, data_context)
            
            # Finalizar tracking da operação
            self.optimization_logger.end_operation(
                operation_id=operation_id,
                strategy_used=selected_strategy,
                output_size=len(result.processed_content),
                compression_ratio=len(result.processed_content) / data_context.total_size if data_context.total_size > 0 else 1.0,
                cache_hit=getattr(result, 'cache_hit', False),
                metadata={
                    'processing_time': getattr(result, 'processing_time', 0.0)
                }
            )
            
            # Log de resultados
            self._log_processing_results(result)
            
            return result.processed_content
            
        except Exception as e:
            # Log do erro
            self.optimization_logger.log_error(
                operation_id=operation_id,
                error_message=str(e),
                error_type=type(e).__name__
            )
            raise

    def process_content_with_strategy(self, file_contents: List[Tuple[str, str]], 
                                    strategy: ProcessingType,
                                    config: Optional[Dict[str, Any]] = None) -> str:
        """
        Processa conteúdo forçando uma estratégia específica.
        
        Args:
            file_contents: Lista de tuplas (nome_arquivo, conteúdo).
            strategy: Estratégia específica a usar.
            config: Configuração específica da estratégia.
            
        Returns:
            String com contexto processado.
        """
        if not file_contents:
            return ""
        
        data_context = self._create_data_context(file_contents)
        
        # Criar configuração específica se fornecida
        strategy_config = self._create_strategy_config(strategy, config)
        
        self.view.display_message(f"Usando estratégia específica: {strategy.value}")
        
        result = self.processing_strategy.execute_strategy(
            strategy, data_context, strategy_config
        )
        
        self._log_processing_results(result)
        return result.processed_content

    def _create_data_context(self, file_contents: List[Tuple[str, str]]) -> DataContext:
        """Cria contexto de dados a partir do conteúdo dos arquivos."""
        files = []
        total_size = 0
        file_types = {}
        
        for filename, content in file_contents:
            # Criar Path fictício para compatibilidade
            file_path = Path(filename)
            files.append(file_path)
            
            # Calcular tamanho
            content_size = len(content)
            total_size += content_size
            
            # Contar tipos de arquivo
            extension = file_path.suffix.lower()
            file_types[extension] = file_types.get(extension, 0) + 1
            
            # Salvar conteúdo temporariamente para processamento
            # (Em implementação real, isso seria otimizado)
            self._temp_content_cache = getattr(self, '_temp_content_cache', {})
            self._temp_content_cache[str(file_path)] = content
        
        # Estimar tokens (aproximadamente 4 chars por token)
        estimated_tokens = total_size // 4
        
        return DataContext(
            files=files,
            total_size=total_size,
            file_types=file_types,
            estimated_tokens=estimated_tokens,
            processing_hints={'has_temp_cache': True}
        )

    def _create_strategy_config(self, strategy: ProcessingType, 
                              config: Optional[Dict[str, Any]]) -> Optional[Any]:
        """Cria configuração específica para a estratégia."""
        if not config:
            return None
            
        if strategy == ProcessingType.BATCH:
            return BatchConfig(
                batch_size=config.get('batch_size', self.config.default_batch_size),
                parallel_processing=config.get('parallel_processing', True),
                max_concurrent_batches=config.get('max_concurrent_batches', 
                                                self.config.max_concurrent_operations)
            )
        elif strategy == ProcessingType.STREAM:
            return StreamConfig(
                chunk_size=config.get('chunk_size', self.config.stream_chunk_size),
                overlap_size=config.get('overlap_size', self.config.stream_overlap_size),
                preserve_context=config.get('preserve_context', True)
            )
        elif strategy == ProcessingType.SUMMARY:
            return SummaryConfig(
                compression_ratio=config.get('compression_ratio', 
                                           self.config.summary_compression_ratio),
                preserve_code_blocks=config.get('preserve_code_blocks', True),
                preserve_imports=config.get('preserve_imports', True),
                preserve_functions=config.get('preserve_functions', True),
                preserve_classes=config.get('preserve_classes', True)
            )
        
        return None

    def _display_processing_info(self, data_context: DataContext, strategy: ProcessingType):
        """Exibe informações sobre o processamento para o usuário."""
        total_files = len(data_context.files)
        total_size_kb = data_context.total_size / 1024
        
        strategy_names = {
            ProcessingType.DIRECT: "Processamento Direto",
            ProcessingType.BATCH: "Processamento em Lotes",
            ProcessingType.STREAM: "Processamento em Stream",
            ProcessingType.SUMMARY: "Sumarização Inteligente"
        }
        
        strategy_name = strategy_names.get(strategy, strategy.value)
        
        if data_context.total_size > self.config.small_volume_threshold:
            # Usar novo método de feedback visual
            details = f"{total_files} arquivos, {total_size_kb:.1f}KB"
            self.view.display_optimization_info(strategy_name, details)
            
            # Mostrar progresso de análise
            self.view.display_progress("Analisando volume de dados...")
        else:
            self.logger.debug(f"Processando {total_files} arquivos com {strategy_name}")

    def _log_processing_results(self, result):
        """Log dos resultados do processamento."""
        if hasattr(result, 'metadata') and result.metadata:
            compression_info = ""
            if hasattr(result, 'compression_ratio') and result.compression_ratio < 1.0:
                reduction_percent = (1 - result.compression_ratio) * 100
                compression_info = f", redução: {reduction_percent:.1f}%"
            
            # Log interno
            if hasattr(result, 'original_size') and hasattr(result, 'processed_size'):
                self.logger.info(
                    f"Processamento concluído: {result.original_size} -> {result.processed_size} chars "
                    f"em {result.processing_time:.2f}s usando {result.strategy_used.value}"
                    f"{compression_info}"
                )
            
            # Feedback visual para o usuário
            metrics = {}
            if hasattr(result, 'processing_time'):
                metrics['Tempo de processamento'] = f"{result.processing_time:.2f}s"
            if hasattr(result, 'compression_ratio'):
                metrics['Taxa de compressão'] = f"{result.compression_ratio:.1%}"
            if hasattr(result, 'strategy_used'):
                metrics['Estratégia utilizada'] = result.strategy_used.value
            
            if metrics:
                self.view.display_performance_metrics(metrics)
            
            # Log de metadados específicos
            if 'chunks_processed' in result.metadata:
                self.logger.debug(f"Chunks processados: {result.metadata['chunks_processed']}")
            if 'batch_size' in result.metadata:
                self.logger.debug(f"Tamanho do lote: {result.metadata['batch_size']}")

    def analyze_data_volume(self, data_context: DataContext) -> Dict[str, Any]:
        """
        Análise inteligente de volume de dados com categorização e estimativas.
        
        Args:
            data_context: Contexto dos dados para analisar.
            
        Returns:
            Dict[str, Any]: Análise completa do volume de dados.
        """
        analysis = {
            'volume_category': self._categorize_volume(data_context),
            'complexity_score': self._calculate_complexity_score(data_context),
            'file_distribution': self._analyze_file_distribution(data_context),
            'estimated_processing_time': self._estimate_processing_time(data_context),
            'resource_requirements': self._estimate_resource_requirements(data_context),
            'recommended_strategy': None,  # Será preenchido pela seleção de estratégia
            'optimization_opportunities': self._identify_optimization_opportunities(data_context),
            'risk_factors': self._identify_risk_factors(data_context)
        }
        
        # Log da análise
        self.logger.info(f"Análise de volume: categoria={analysis['volume_category']}, "
                        f"complexidade={analysis['complexity_score']:.2f}, "
                        f"tempo estimado={analysis['estimated_processing_time']:.1f}s")
        
        return analysis
    
    def _categorize_volume(self, data_context: DataContext) -> str:
        """
        Categoriza o volume de dados baseado em múltiplas métricas.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            str: Categoria do volume (SMALL, MEDIUM, LARGE, XLARGE).
        """
        total_size = data_context.total_size
        num_files = len(data_context.files)
        
        # Categorização baseada em tamanho total
        if total_size < self.config.small_volume_threshold:
            size_category = "SMALL"
        elif total_size < self.config.medium_volume_threshold:
            size_category = "MEDIUM"
        elif total_size < self.config.large_volume_threshold:
            size_category = "LARGE"
        else:
            size_category = "XLARGE"
        
        # Ajustar categoria baseado no número de arquivos
        if num_files > 100:
            # Muitos arquivos podem aumentar a complexidade
            if size_category == "SMALL":
                size_category = "MEDIUM"
            elif size_category == "MEDIUM":
                size_category = "LARGE"
        elif num_files == 1 and total_size > self.config.medium_volume_threshold:
            # Arquivo único muito grande pode ser mais fácil de processar
            if size_category == "XLARGE":
                size_category = "LARGE"
        
        return size_category
    
    def _calculate_complexity_score(self, data_context: DataContext) -> float:
        """
        Calcula score de complexidade baseado em características dos dados.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            float: Score de complexidade (0.0 - 1.0).
        """
        complexity = 0.0
        
        # Fator de número de arquivos
        num_files = len(data_context.files)
        if num_files > 50:
            complexity += 0.3
        elif num_files > 20:
            complexity += 0.2
        elif num_files > 10:
            complexity += 0.1
        
        # Fator de diversidade de tipos de arquivo
        num_types = len(data_context.file_types)
        if num_types > 5:
            complexity += 0.2
        elif num_types > 3:
            complexity += 0.1
        
        # Fator de tamanho médio dos arquivos
        if num_files > 0:
            avg_size = data_context.total_size / num_files
            if avg_size > 100000:  # > 100KB por arquivo
                complexity += 0.2
            elif avg_size > 50000:  # > 50KB por arquivo
                complexity += 0.1
        
        # Fator de estimativa de tokens
        if data_context.estimated_tokens > 50000:
            complexity += 0.3
        elif data_context.estimated_tokens > 20000:
            complexity += 0.2
        
        return min(1.0, complexity)
    
    def _analyze_file_distribution(self, data_context: DataContext) -> Dict[str, Any]:
        """
        Analisa distribuição e características dos arquivos.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            Dict[str, Any]: Análise da distribuição de arquivos.
        """
        files = data_context.files
        file_types = data_context.file_types
        
        # Calcular estatísticas de tamanho (usando cache temporário se disponível)
        file_sizes = []
        if hasattr(self, '_temp_content_cache'):
            for file_path in files:
                content = self._temp_content_cache.get(str(file_path), "")
                file_sizes.append(len(content))
        else:
            # Fallback: estimar tamanho médio
            avg_size = data_context.total_size / max(1, len(files))
            file_sizes = [avg_size] * len(files)
        
        # Estatísticas
        if file_sizes:
            min_size = min(file_sizes)
            max_size = max(file_sizes)
            avg_size = sum(file_sizes) / len(file_sizes)
            
            # Detectar outliers (arquivos muito grandes)
            outlier_threshold = avg_size * 3
            outliers = [size for size in file_sizes if size > outlier_threshold]
        else:
            min_size = max_size = avg_size = 0
            outliers = []
        
        return {
            'total_files': len(files),
            'file_types': dict(file_types),
            'size_stats': {
                'min': min_size,
                'max': max_size,
                'average': avg_size,
                'outliers_count': len(outliers)
            },
            'dominant_type': max(file_types.items(), key=lambda x: x[1])[0] if file_types else 'unknown',
            'has_large_files': max_size > 100000 if file_sizes else False,
            'size_variance': 'high' if outliers else 'low'
        }
    
    def _estimate_processing_time(self, data_context: DataContext) -> float:
        """
        Estima tempo de processamento baseado em heurísticas.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            float: Tempo estimado em segundos.
        """
        # Fatores base para estimativa
        base_time_per_kb = 0.01  # 10ms por KB
        base_time_per_file = 0.1  # 100ms por arquivo
        
        # Tempo baseado no tamanho total
        size_time = (data_context.total_size / 1024) * base_time_per_kb
        
        # Tempo baseado no número de arquivos
        file_time = len(data_context.files) * base_time_per_file
        
        # Fator de complexidade
        complexity = self._calculate_complexity_score(data_context)
        complexity_multiplier = 1 + complexity
        
        # Fator de tipo de arquivo (alguns tipos são mais complexos)
        type_multiplier = 1.0
        for file_type, count in data_context.file_types.items():
            if file_type in ['.py', '.js', '.java', '.cpp']:
                type_multiplier += 0.2 * (count / len(data_context.files))
            elif file_type in ['.md', '.txt', '.rst']:
                type_multiplier += 0.1 * (count / len(data_context.files))
        
        # Estimativa final
        estimated_time = (size_time + file_time) * complexity_multiplier * type_multiplier
        
        # Limites mínimo e máximo razoáveis
        return max(0.5, min(300.0, estimated_time))  # Entre 0.5s e 5min
    
    def _estimate_resource_requirements(self, data_context: DataContext) -> Dict[str, Any]:
        """
        Estima requisitos de recursos para o processamento.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            Dict[str, Any]: Estimativas de recursos necessários.
        """
        total_size_mb = data_context.total_size / (1024 * 1024)
        
        # Estimativa de memória (considerando buffers e processamento)
        memory_mb = max(50, total_size_mb * 2)  # Pelo menos 50MB, até 2x o tamanho dos dados
        
        # Estimativa de chamadas de API
        estimated_api_calls = max(1, data_context.estimated_tokens // 8000)  # ~8k tokens por chamada
        
        # Nível de paralelização recomendado
        parallelization_level = min(4, max(1, len(data_context.files) // 10))
        
        return {
            'estimated_memory_mb': memory_mb,
            'estimated_api_calls': estimated_api_calls,
            'recommended_parallelization': parallelization_level,
            'requires_streaming': total_size_mb > 10,  # > 10MB
            'requires_caching': data_context.estimated_tokens > 10000,
            'disk_space_mb': total_size_mb * 0.5  # Para cache e temporários
        }
    
    def _identify_optimization_opportunities(self, data_context: DataContext) -> List[str]:
        """
        Identifica oportunidades de otimização baseadas na análise.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            List[str]: Lista de oportunidades de otimização.
        """
        opportunities = []
        
        # Análise de arquivos
        num_files = len(data_context.files)
        total_size = data_context.total_size
        
        if num_files > 20:
            opportunities.append("Processamento em lotes pode reduzir overhead de API")
        
        if total_size > self.config.large_volume_threshold:
            opportunities.append("Sumarização inteligente pode reduzir significativamente o volume")
        
        if num_files == 1 and total_size > self.config.medium_volume_threshold:
            opportunities.append("Processamento em stream pode otimizar uso de memória")
        
        # Análise de tipos de arquivo
        if '.py' in data_context.file_types or '.js' in data_context.file_types:
            opportunities.append("Preservação de estruturas de código pode melhorar qualidade")
        
        if '.md' in data_context.file_types or '.txt' in data_context.file_types:
            opportunities.append("Compressão agressiva de documentação pode ser aplicada")
        
        # Análise de cache
        if data_context.estimated_tokens > 5000:
            opportunities.append("Cache de resultados pode acelerar processamentos futuros")
        
        return opportunities
    
    def _identify_risk_factors(self, data_context: DataContext) -> List[str]:
        """
        Identifica fatores de risco no processamento.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            List[str]: Lista de fatores de risco.
        """
        risks = []
        
        # Riscos de volume
        if data_context.total_size > self.config.large_volume_threshold * 2:
            risks.append("Volume muito grande pode exceder limites de API")
        
        if len(data_context.files) > 100:
            risks.append("Muitos arquivos podem causar timeout de processamento")
        
        # Riscos de memória
        estimated_memory = data_context.total_size * 2 / (1024 * 1024)  # MB
        if estimated_memory > 500:
            risks.append("Alto uso de memória pode causar problemas de performance")
        
        # Riscos de API
        if data_context.estimated_tokens > 50000:
            risks.append("Muitos tokens podem atingir limites de rate limiting")
        
        # Riscos de tipos de arquivo
        unknown_types = [t for t in data_context.file_types.keys() if t not in ['.py', '.js', '.md', '.txt', '.json', '.yaml', '.yml']]
        if unknown_types:
            risks.append(f"Tipos de arquivo desconhecidos podem ter processamento subótimo: {unknown_types}")
        
        return risks
    
    def select_optimization_strategy(self, analysis: Dict[str, Any]) -> ProcessingType:
        """
        Seleciona estratégia de otimização baseada na análise completa.
        
        Args:
            analysis: Análise completa do volume de dados.
            
        Returns:
            ProcessingType: Estratégia recomendada.
        """
        volume_category = analysis['volume_category']
        complexity_score = analysis['complexity_score']
        file_distribution = analysis['file_distribution']
        
        # Lógica de decisão baseada em múltiplos fatores
        if volume_category == "SMALL":
            return ProcessingType.DIRECT
        
        elif volume_category == "MEDIUM":
            if file_distribution['total_files'] > 10:
                return ProcessingType.BATCH
            else:
                return ProcessingType.SUMMARY
        
        elif volume_category == "LARGE":
            if file_distribution['total_files'] == 1:
                # Arquivo único grande - usar streaming
                return ProcessingType.STREAM
            elif complexity_score > 0.5:
                # Múltiplos arquivos complexos - usar lotes
                return ProcessingType.BATCH
            else:
                # Múltiplos arquivos simples - usar sumarização
                return ProcessingType.SUMMARY
        
        else:  # XLARGE
            if file_distribution['has_large_files']:
                # Arquivos muito grandes - streaming é necessário
                return ProcessingType.STREAM
            else:
                # Muitos arquivos pequenos - sumarização agressiva
                return ProcessingType.SUMMARY
    
    def create_optimization_plan(self, data_context: DataContext) -> Dict[str, Any]:
        """
        Cria plano completo de otimização baseado na análise.
        
        Args:
            data_context: Contexto dos dados.
            
        Returns:
            Dict[str, Any]: Plano de otimização completo.
        """
        # Realizar análise completa
        analysis = self.analyze_data_volume(data_context)
        
        # Selecionar estratégia
        recommended_strategy = self.select_optimization_strategy(analysis)
        analysis['recommended_strategy'] = recommended_strategy
        
        # Criar configuração específica da estratégia
        strategy_config = self._create_optimal_strategy_config(recommended_strategy, analysis)
        
        # Criar plano de execução
        execution_plan = {
            'strategy': recommended_strategy,
            'strategy_config': strategy_config,
            'analysis': analysis,
            'execution_steps': self._create_execution_steps(recommended_strategy, analysis),
            'fallback_strategies': self._determine_fallback_strategies(recommended_strategy),
            'monitoring_points': self._create_monitoring_points(analysis)
        }
        
        return execution_plan
    
    def _create_optimal_strategy_config(self, strategy: ProcessingType, 
                                      analysis: Dict[str, Any]) -> Optional[Any]:
        """
        Cria configuração otimizada para a estratégia selecionada.
        
        Args:
            strategy: Estratégia selecionada.
            analysis: Análise do volume de dados.
            
        Returns:
            Configuração otimizada para a estratégia.
        """
        file_distribution = analysis['file_distribution']
        resource_requirements = analysis['resource_requirements']
        
        if strategy == ProcessingType.BATCH:
            # Otimizar tamanho do lote baseado no número de arquivos
            optimal_batch_size = min(
                self.config.max_batch_size,
                max(self.config.min_batch_size, file_distribution['total_files'] // 4)
            )
            
            return BatchConfig(
                batch_size=optimal_batch_size,
                parallel_processing=resource_requirements['recommended_parallelization'] > 1,
                max_concurrent_batches=resource_requirements['recommended_parallelization'],
                preserve_order=True
            )
        
        elif strategy == ProcessingType.STREAM:
            # Otimizar chunk size baseado no tamanho dos arquivos
            avg_size = file_distribution['size_stats']['average']
            optimal_chunk_size = min(self.config.stream_chunk_size, max(4096, int(avg_size / 10)))
            
            return StreamConfig(
                chunk_size=optimal_chunk_size,
                overlap_size=min(self.config.stream_overlap_size, optimal_chunk_size // 4),
                preserve_context=True,
                buffer_size=8192
            )
        
        elif strategy == ProcessingType.SUMMARY:
            # Ajustar compressão baseada na complexidade
            complexity_score = analysis['complexity_score']
            adaptive_compression = self.config.summary_compression_ratio
            
            if complexity_score > 0.7:
                adaptive_compression *= 1.2  # Comprimir menos para conteúdo complexo
            elif complexity_score < 0.3:
                adaptive_compression *= 0.8  # Comprimir mais para conteúdo simples
            
            return SummaryConfig(
                compression_ratio=min(0.8, max(0.2, adaptive_compression)),
                preserve_code_blocks='.py' in file_distribution['file_types'],
                preserve_imports='.py' in file_distribution['file_types'],
                preserve_functions='.py' in file_distribution['file_types'],
                preserve_classes='.py' in file_distribution['file_types'],
                max_summary_length=50000
            )
        
        return None
    
    def _create_execution_steps(self, strategy: ProcessingType, 
                              analysis: Dict[str, Any]) -> List[str]:
        """
        Cria passos de execução para a estratégia.
        
        Args:
            strategy: Estratégia selecionada.
            analysis: Análise do volume.
            
        Returns:
            List[str]: Passos de execução.
        """
        base_steps = [
            "Validar contexto de dados",
            "Inicializar recursos necessários",
            "Configurar monitoramento de progresso"
        ]
        
        if strategy == ProcessingType.BATCH:
            base_steps.extend([
                "Dividir arquivos em lotes otimizados",
                "Processar lotes em paralelo",
                "Consolidar resultados dos lotes"
            ])
        elif strategy == ProcessingType.STREAM:
            base_steps.extend([
                "Configurar streaming com overlap",
                "Processar chunks com preservação de contexto",
                "Consolidar chunks processados"
            ])
        elif strategy == ProcessingType.SUMMARY:
            base_steps.extend([
                "Extrair elementos importantes",
                "Aplicar sumarização adaptativa",
                "Combinar elementos preservados"
            ])
        
        base_steps.extend([
            "Validar qualidade do resultado",
            "Atualizar cache se aplicável",
            "Registrar métricas de performance"
        ])
        
        return base_steps
    
    def _determine_fallback_strategies(self, primary_strategy: ProcessingType) -> List[ProcessingType]:
        """
        Determina estratégias de fallback em caso de falha.
        
        Args:
            primary_strategy: Estratégia primária.
            
        Returns:
            List[ProcessingType]: Estratégias de fallback em ordem de preferência.
        """
        fallback_map = {
            ProcessingType.BATCH: [ProcessingType.SUMMARY, ProcessingType.DIRECT],
            ProcessingType.STREAM: [ProcessingType.BATCH, ProcessingType.SUMMARY],
            ProcessingType.SUMMARY: [ProcessingType.BATCH, ProcessingType.DIRECT],
            ProcessingType.DIRECT: [ProcessingType.SUMMARY]
        }
        
        return fallback_map.get(primary_strategy, [ProcessingType.DIRECT])
    
    def _create_monitoring_points(self, analysis: Dict[str, Any]) -> List[str]:
        """
        Cria pontos de monitoramento para o processamento.
        
        Args:
            analysis: Análise do volume.
            
        Returns:
            List[str]: Pontos de monitoramento.
        """
        monitoring_points = [
            "Tempo de processamento",
            "Uso de memória",
            "Taxa de compressão"
        ]
        
        if analysis['resource_requirements']['estimated_api_calls'] > 5:
            monitoring_points.append("Rate limiting de API")
        
        if analysis['volume_category'] in ['LARGE', 'XLARGE']:
            monitoring_points.extend([
                "Progresso de processamento",
                "Qualidade de preservação de contexto"
            ])
        
        return monitoring_points

    def get_optimization_stats(self) -> Dict[str, Any]:
        """
        Retorna estatísticas de otimização.
        
        Returns:
            Dict com estatísticas completas.
        """
        performance_metrics = self.optimization_logger.get_performance_metrics()
        
        return {
            'performance': performance_metrics,
            'configuration': {
                'small_threshold': self.config.small_volume_threshold,
                'medium_threshold': self.config.medium_volume_threshold,
                'large_threshold': self.config.large_volume_threshold,
                'cache_enabled': self.config.cache_enabled,
                'max_concurrent_ops': self.config.max_concurrent_operations
            },
            'recent_operations': self.optimization_logger.get_recent_operations(5)
        }
    
    def generate_performance_report(self, include_details: bool = False) -> str:
        """
        Gera relatório de performance.
        
        Args:
            include_details: Se deve incluir detalhes das operações.
            
        Returns:
            Relatório formatado.
        """
        return self.optimization_logger.generate_report(include_details)
    
    def cleanup(self) -> None:
        """Limpa recursos do gerenciador."""
        if hasattr(self, 'optimization_logger'):
            self.optimization_logger.cleanup()
        
        # Limpar cache temporário se existir
        if hasattr(self, '_temp_content_cache'):
            self._temp_content_cache.clear()

    # Métodos legados para compatibilidade
    def _aggregate_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """Método legado - agora usa processamento direto otimizado."""
        return self.process_content_with_strategy(file_contents, ProcessingType.DIRECT)

    def _summarize_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """Método legado - agora usa sumarização inteligente."""
        return self.process_content_with_strategy(file_contents, ProcessingType.SUMMARY)
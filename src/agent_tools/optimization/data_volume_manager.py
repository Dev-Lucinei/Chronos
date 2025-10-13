import logging
from pathlib import Path
from typing import List, Tuple, Optional, Dict, Any

from ..core.view import ConsoleView
from .processing_strategies import ProcessingStrategy
from .models import (
    DataContext, OptimizationConfig, ProcessingType, 
    BatchConfig, StreamConfig, SummaryConfig
)

class DataVolumeManager:
    """
    Gerenciador moderno de grandes volumes usando estratégias otimizadas.
    Substitui a implementação anterior com processamento inteligente e adaptativo.
    """
    
    def __init__(self, view: ConsoleView, threshold: int = None):
        self.view = view
        self.config = OptimizationConfig()
        
        # Manter compatibilidade com threshold legado
        if threshold:
            self.config.medium_volume_threshold = threshold
            
        self.processing_strategy = ProcessingStrategy(self.config)
        self.logger = logging.getLogger(__name__)
        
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
        
        # Converter para DataContext
        data_context = self._create_data_context(file_contents)
        
        # Seleção automática de estratégia
        selected_strategy = self.processing_strategy.select_strategy(data_context)
        
        # Exibir informações para o usuário
        self._display_processing_info(data_context, selected_strategy)
        
        # Executar estratégia otimizada
        result = self.processing_strategy.execute_strategy(selected_strategy, data_context)
        
        # Log de resultados
        self._log_processing_results(result)
        
        return result.processed_content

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
            self.view.display_message(
                f"Volume grande detectado: {total_files} arquivos, {total_size_kb:.1f}KB. "
                f"Usando {strategy_name} para otimizar o processamento..."
            )
        else:
            self.logger.debug(f"Processando {total_files} arquivos com {strategy_name}")

    def _log_processing_results(self, result):
        """Log dos resultados do processamento."""
        if hasattr(result, 'metadata') and result.metadata:
            compression_info = ""
            if result.compression_ratio < 1.0:
                reduction_percent = (1 - result.compression_ratio) * 100
                compression_info = f", redução: {reduction_percent:.1f}%"
            
            self.logger.info(
                f"Processamento concluído: {result.original_size} -> {result.processed_size} chars "
                f"em {result.processing_time:.2f}s usando {result.strategy_used.value}"
                f"{compression_info}"
            )
            
            # Log de metadados específicos
            if 'chunks_processed' in result.metadata:
                self.logger.debug(f"Chunks processados: {result.metadata['chunks_processed']}")
            if 'batch_size' in result.metadata:
                self.logger.debug(f"Tamanho do lote: {result.metadata['batch_size']}")

    # Métodos legados para compatibilidade
    def _aggregate_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """Método legado - agora usa processamento direto otimizado."""
        return self.process_content_with_strategy(file_contents, ProcessingType.DIRECT)

    def _summarize_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """Método legado - agora usa sumarização inteligente."""
        return self.process_content_with_strategy(file_contents, ProcessingType.SUMMARY)
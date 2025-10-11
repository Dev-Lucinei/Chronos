"""
Estratégias de processamento para diferentes volumes de dados.
"""

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple, Iterator
import logging
import re

from .optimization_models import (
    OptimizationConfig, BatchConfig, StreamConfig, SummaryConfig,
    ProcessingResult, ProcessingType, DataContext
)

from .gemini_api import call_gemini


class BatchProcessor:
    """Processador para múltiplos arquivos pequenos/médios em lotes."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def create_batch_plan(self, files: List[Path], batch_size: int = None) -> List[List[Path]]:
        """
        Cria plano de lotes para processamento.
        
        Args:
            files: Lista de arquivos para processar.
            batch_size: Tamanho do lote. Se None, usa configuração padrão.
            
        Returns:
            List[List[Path]]: Lista de lotes de arquivos.
        """
        if batch_size is None:
            batch_size = self.config.default_batch_size
        
        # Garantir que batch_size está dentro dos limites
        batch_size = max(self.config.min_batch_size, 
                        min(batch_size, self.config.max_batch_size))
        
        batches = []
        for i in range(0, len(files), batch_size):
            batch = files[i:i + batch_size]
            batches.append(batch)
        
        self.logger.info(f"Criado plano de {len(batches)} lotes com tamanho {batch_size}")
        return batches
    
    def process_batch(self, batch: List[Path], batch_config: BatchConfig) -> ProcessingResult:
        """
        Processa um lote de arquivos.
        
        Args:
            batch: Lote de arquivos para processar.
            batch_config: Configuração do lote.
            
        Returns:
            ProcessingResult: Resultado do processamento.
        """
        start_time = time.time()
        
        try:
            # Ler conteúdo de todos os arquivos do lote
            batch_content = []
            total_size = 0
            
            for file_path in batch:
                try:
                    content = file_path.read_text(encoding='utf-8', errors='replace')
                    batch_content.append({
                        'file': str(file_path),
                        'content': content,
                        'size': len(content)
                    })
                    total_size += len(content)
                except Exception as e:
                    self.logger.warning(f"Erro ao ler arquivo {file_path}: {e}")
                    continue
            
            if not batch_content:
                return ProcessingResult(
                    processed_content="",
                    original_size=0,
                    processed_size=0,
                    compression_ratio=0.0,
                    processing_time=time.time() - start_time,
                    strategy_used=ProcessingType.BATCH,
                    metadata={'error': 'Nenhum arquivo válido no lote'}
                )
            
            # Processar lote usando estratégia apropriada
            if batch_config.parallel_processing and len(batch_content) > 1:
                processed_content = self._process_parallel(batch_content, batch_config)
            else:
                processed_content = self._process_sequential(batch_content, batch_config)
            
            processing_time = time.time() - start_time
            
            return ProcessingResult(
                processed_content=processed_content,
                original_size=total_size,
                processed_size=len(processed_content),
                compression_ratio=len(processed_content) / total_size if total_size > 0 else 0.0,
                processing_time=processing_time,
                strategy_used=ProcessingType.BATCH,
                metadata={
                    'batch_size': len(batch_content),
                    'parallel': batch_config.parallel_processing,
                    'files_processed': [item['file'] for item in batch_content]
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao processar lote: {e}")
            return ProcessingResult(
                processed_content="",
                original_size=0,
                processed_size=0,
                compression_ratio=0.0,
                processing_time=time.time() - start_time,
                strategy_used=ProcessingType.BATCH,
                metadata={'error': str(e)}
            )
    
    def _process_sequential(self, batch_content: List[Dict[str, Any]], 
                          batch_config: BatchConfig) -> str:
        """Processa lote sequencialmente."""
        results = []
        
        for item in batch_content:
            # Aplicar processamento individual se necessário
            processed_item = self._process_single_item(item, batch_config)
            results.append(processed_item)
        
        return self._consolidate_results(results, batch_config)
    
    def _process_parallel(self, batch_content: List[Dict[str, Any]], 
                         batch_config: BatchConfig) -> str:
        """Processa lote em paralelo."""
        results = []
        
        with ThreadPoolExecutor(max_workers=batch_config.max_concurrent_batches) as executor:
            # Submeter tarefas
            future_to_item = {
                executor.submit(self._process_single_item, item, batch_config): item
                for item in batch_content
            }
            
            # Coletar resultados
            for future in as_completed(future_to_item):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    item = future_to_item[future]
                    self.logger.warning(f"Erro ao processar item {item['file']}: {e}")
        
        # Ordenar resultados se necessário
        if batch_config.preserve_order:
            results.sort(key=lambda x: x.get('original_index', 0))
        
        return self._consolidate_results(results, batch_config)
    
    def _process_single_item(self, item: Dict[str, Any], 
                           batch_config: BatchConfig) -> Dict[str, Any]:
        """Processa um item individual do lote."""
        # Para agora, apenas retorna o conteúdo
        # Pode ser expandido para aplicar transformações específicas
        return {
            'file': item['file'],
            'content': item['content'],
            'size': item['size'],
            'processed': True
        }
    
    def _consolidate_results(self, results: List[Dict[str, Any]], 
                           batch_config: BatchConfig) -> str:
        """Consolida resultados do lote em uma única string."""
        consolidated = []
        
        for result in results:
            if result.get('processed'):
                file_header = f"--- Arquivo: {result['file']} ---"
                consolidated.append(file_header)
                consolidated.append(result['content'])
                consolidated.append("")  # Linha em branco entre arquivos
        
        return "\n".join(consolidated)


class StreamProcessor:
    """Processador para arquivos individuais muito grandes."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def create_stream_plan(self, large_files: List[Path]) -> List[Dict[str, Any]]:
        """
        Cria plano de streaming para arquivos grandes.
        
        Args:
            large_files: Lista de arquivos grandes para processar.
            
        Returns:
            List[Dict[str, Any]]: Plano de streaming.
        """
        stream_plan = []
        
        for file_path in large_files:
            try:
                file_size = file_path.stat().st_size
                chunk_size = self.config.stream_chunk_size
                
                # Calcular número de chunks
                num_chunks = (file_size + chunk_size - 1) // chunk_size
                
                stream_plan.append({
                    'file': file_path,
                    'size': file_size,
                    'chunk_size': chunk_size,
                    'num_chunks': num_chunks,
                    'overlap_size': self.config.stream_overlap_size
                })
                
            except Exception as e:
                self.logger.warning(f"Erro ao analisar arquivo {file_path}: {e}")
        
        return stream_plan
    
    def process_stream(self, file_path: Path, stream_config: StreamConfig) -> ProcessingResult:
        """
        Processa arquivo grande em stream.
        
        Args:
            file_path: Caminho do arquivo para processar.
            stream_config: Configuração de streaming.
            
        Returns:
            ProcessingResult: Resultado do processamento.
        """
        start_time = time.time()
        
        try:
            file_size = file_path.stat().st_size
            processed_chunks = []
            total_processed_size = 0
            
            # Processar arquivo em chunks
            for chunk_data in self._read_chunks(file_path, stream_config):
                processed_chunk = self._process_chunk(chunk_data, stream_config)
                processed_chunks.append(processed_chunk)
                total_processed_size += len(processed_chunk)
            
            # Consolidar chunks
            final_content = self._consolidate_chunks(processed_chunks, stream_config)
            processing_time = time.time() - start_time
            
            return ProcessingResult(
                processed_content=final_content,
                original_size=file_size,
                processed_size=len(final_content),
                compression_ratio=len(final_content) / file_size if file_size > 0 else 0.0,
                processing_time=processing_time,
                strategy_used=ProcessingType.STREAM,
                metadata={
                    'chunks_processed': len(processed_chunks),
                    'chunk_size': stream_config.chunk_size,
                    'overlap_size': stream_config.overlap_size,
                    'file': str(file_path)
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao processar stream de {file_path}: {e}")
            return ProcessingResult(
                processed_content="",
                original_size=0,
                processed_size=0,
                compression_ratio=0.0,
                processing_time=time.time() - start_time,
                strategy_used=ProcessingType.STREAM,
                metadata={'error': str(e)}
            )
    
    def _read_chunks(self, file_path: Path, stream_config: StreamConfig) -> Iterator[Dict[str, Any]]:
        """Lê arquivo em chunks com overlap."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                chunk_index = 0
                overlap_buffer = ""
                
                while True:
                    # Ler chunk
                    chunk = f.read(stream_config.chunk_size)
                    if not chunk:
                        break
                    
                    # Adicionar overlap do chunk anterior
                    full_chunk = overlap_buffer + chunk
                    
                    # Preparar overlap para próximo chunk
                    if len(chunk) == stream_config.chunk_size:
                        overlap_buffer = chunk[-stream_config.overlap_size:] if stream_config.overlap_size > 0 else ""
                    else:
                        overlap_buffer = ""
                    
                    yield {
                        'index': chunk_index,
                        'content': full_chunk,
                        'size': len(full_chunk),
                        'is_last': len(chunk) < stream_config.chunk_size
                    }
                    
                    chunk_index += 1
                    
        except Exception as e:
            self.logger.error(f"Erro ao ler chunks de {file_path}: {e}")
            raise
    
    def _process_chunk(self, chunk_data: Dict[str, Any], 
                      stream_config: StreamConfig) -> str:
        """Processa um chunk individual."""
        # Para agora, apenas retorna o conteúdo
        # Pode ser expandido para aplicar transformações específicas
        return chunk_data['content']
    
    def _consolidate_chunks(self, chunks: List[str], 
                          stream_config: StreamConfig) -> str:
        """Consolida chunks processados."""
        if stream_config.preserve_context:
            # Remover overlaps duplicados ao consolidar
            consolidated = []
            
            for i, chunk in enumerate(chunks):
                if i == 0:
                    consolidated.append(chunk)
                else:
                    # Remover overlap do início do chunk
                    overlap_size = min(stream_config.overlap_size, len(chunk))
                    chunk_without_overlap = chunk[overlap_size:]
                    consolidated.append(chunk_without_overlap)
            
            return "".join(consolidated)
        else:
            return "".join(chunks)


class SummaryProcessor:
    """Processador para compressão inteligente de conteúdo."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def process_summary(self, content: str, summary_config: SummaryConfig) -> ProcessingResult:
        """
        Processa conteúdo aplicando sumarização inteligente.
        
        Args:
            content: Conteúdo para sumarizar.
            summary_config: Configuração de sumarização.
            
        Returns:
            ProcessingResult: Resultado do processamento.
        """
        start_time = time.time()
        original_size = len(content)
        
        try:
            # Extrair elementos importantes antes da sumarização
            preserved_elements = self._extract_important_elements(content, summary_config)
            
            # Aplicar sumarização ao conteúdo restante
            summarized_content = self._apply_summarization(content, summary_config)
            
            # Combinar elementos preservados com conteúdo sumarizado
            final_content = self._combine_preserved_and_summarized(
                preserved_elements, summarized_content, summary_config
            )
            
            processing_time = time.time() - start_time
            
            return ProcessingResult(
                processed_content=final_content,
                original_size=original_size,
                processed_size=len(final_content),
                compression_ratio=len(final_content) / original_size if original_size > 0 else 0.0,
                processing_time=processing_time,
                strategy_used=ProcessingType.SUMMARY,
                metadata={
                    'compression_ratio': summary_config.compression_ratio,
                    'preserved_elements': len(preserved_elements),
                    'original_lines': content.count('\n'),
                    'final_lines': final_content.count('\n')
                }
            )
            
        except Exception as e:
            self.logger.error(f"Erro ao processar sumarização: {e}")
            return ProcessingResult(
                processed_content=content,  # Retornar original em caso de erro
                original_size=original_size,
                processed_size=original_size,
                compression_ratio=1.0,
                processing_time=time.time() - start_time,
                strategy_used=ProcessingType.SUMMARY,
                metadata={'error': str(e)}
            )
    
    def _extract_important_elements(self, content: str, 
                                  summary_config: SummaryConfig) -> Dict[str, List[str]]:
        """Extrai elementos importantes que devem ser preservados."""
        preserved = {
            'imports': [],
            'functions': [],
            'classes': [],
            'code_blocks': []
        }
        
        lines = content.split('\n')
        
        for line in lines:
            line_stripped = line.strip()
            
            # Preservar imports
            if summary_config.preserve_imports and (
                line_stripped.startswith('import ') or 
                line_stripped.startswith('from ')
            ):
                preserved['imports'].append(line)
            
            # Preservar definições de função
            if summary_config.preserve_functions and (
                line_stripped.startswith('def ') or
                line_stripped.startswith('async def ')
            ):
                preserved['functions'].append(line)
            
            # Preservar definições de classe
            if summary_config.preserve_classes and line_stripped.startswith('class '):
                preserved['classes'].append(line)
        
        # Preservar blocos de código (entre ``` ou indentados)
        if summary_config.preserve_code_blocks:
            preserved['code_blocks'] = self._extract_code_blocks(content)
        
        return preserved
    
    def _extract_code_blocks(self, content: str) -> List[str]:
        """Extrai blocos de código do conteúdo."""
        code_blocks = []
        
        # Blocos com ```
        code_block_pattern = r'```[\s\S]*?```'
        code_blocks.extend(re.findall(code_block_pattern, content))
        
        # Blocos indentados (heurística simples)
        lines = content.split('\n')
        current_block = []
        in_code_block = False
        
        for line in lines:
            if line.startswith('    ') or line.startswith('\t'):  # Indentado
                if not in_code_block:
                    in_code_block = True
                    current_block = [line]
                else:
                    current_block.append(line)
            else:
                if in_code_block and current_block:
                    code_blocks.append('\n'.join(current_block))
                    current_block = []
                in_code_block = False
        
        # Adicionar último bloco se necessário
        if in_code_block and current_block:
            code_blocks.append('\n'.join(current_block))
        
        return code_blocks
    
    def _apply_summarization(self, content: str, summary_config: SummaryConfig) -> str:
        """Aplica sumarização usando API Gemini."""
        try:
            target_length = int(len(content) * summary_config.compression_ratio)
            
            prompt = f"""
            Resuma o seguinte conteúdo de forma concisa, mantendo as informações mais importantes.
            O resumo deve ter aproximadamente {target_length} caracteres.
            
            Foque em:
            - Conceitos principais e ideias centrais
            - Informações técnicas relevantes
            - Estrutura e organização do conteúdo
            
            Conteúdo para resumir:
            ---
            {content}
            ---
            """
            
            summary = call_gemini(prompt)
            
            # Garantir que não excede o tamanho máximo
            if len(summary) > summary_config.max_summary_length:
                summary = summary[:summary_config.max_summary_length] + "..."
            
            return summary
            
        except Exception as e:
            self.logger.warning(f"Erro na sumarização via API: {e}")
            # Fallback: truncar conteúdo
            target_length = int(len(content) * summary_config.compression_ratio)
            return content[:target_length] + "..." if len(content) > target_length else content
    
    def _combine_preserved_and_summarized(self, preserved_elements: Dict[str, List[str]], 
                                        summarized_content: str,
                                        summary_config: SummaryConfig) -> str:
        """Combina elementos preservados com conteúdo sumarizado."""
        result_parts = []
        
        # Adicionar imports preservados
        if preserved_elements['imports']:
            result_parts.append("# Imports preservados")
            result_parts.extend(preserved_elements['imports'])
            result_parts.append("")
        
        # Adicionar classes preservadas
        if preserved_elements['classes']:
            result_parts.append("# Classes identificadas")
            result_parts.extend(preserved_elements['classes'])
            result_parts.append("")
        
        # Adicionar funções preservadas
        if preserved_elements['functions']:
            result_parts.append("# Funções identificadas")
            result_parts.extend(preserved_elements['functions'])
            result_parts.append("")
        
        # Adicionar conteúdo sumarizado
        result_parts.append("# Resumo do conteúdo")
        result_parts.append(summarized_content)
        
        # Adicionar blocos de código preservados
        if preserved_elements['code_blocks']:
            result_parts.append("")
            result_parts.append("# Blocos de código preservados")
            for i, block in enumerate(preserved_elements['code_blocks']):
                result_parts.append(f"## Bloco {i+1}")
                result_parts.append(block)
                result_parts.append("")
        
        return "\n".join(result_parts)


class ProcessingStrategy:
    """Coordenador de estratégias de processamento."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.batch_processor = BatchProcessor(config)
        self.stream_processor = StreamProcessor(config)
        self.summary_processor = SummaryProcessor(config)
        self.logger = logging.getLogger(__name__)
    
    def select_strategy(self, data_context: DataContext) -> ProcessingType:
        """
        Seleciona estratégia de processamento baseada no contexto.
        
        Args:
            data_context: Contexto dos dados para processar.
            
        Returns:
            ProcessingType: Estratégia recomendada.
        """
        total_size = data_context.total_size
        num_files = len(data_context.files)
        
        # Estratégia baseada no tamanho total e número de arquivos
        if total_size < self.config.small_volume_threshold:
            return ProcessingType.DIRECT
        
        elif total_size > self.config.large_volume_threshold:
            if num_files == 1:
                # Arquivo único muito grande - usar streaming
                return ProcessingType.STREAM
            else:
                # Múltiplos arquivos grandes - usar sumarização
                return ProcessingType.SUMMARY
        
        else:
            # Volume médio - usar processamento em lotes
            return ProcessingType.BATCH
    
    def execute_strategy(self, strategy: ProcessingType, data_context: DataContext,
                        config: Any = None) -> ProcessingResult:
        """
        Executa estratégia de processamento selecionada.
        
        Args:
            strategy: Estratégia para executar.
            data_context: Contexto dos dados.
            config: Configuração específica da estratégia.
            
        Returns:
            ProcessingResult: Resultado do processamento.
        """
        self.logger.info(f"Executando estratégia {strategy.value} para {len(data_context.files)} arquivos")
        
        if strategy == ProcessingType.BATCH:
            batch_config = config or BatchConfig(
                batch_size=self.config.default_batch_size,
                parallel_processing=False,
                max_concurrent_batches=self.config.max_concurrent_operations
            )
            
            # Processar todos os arquivos em lotes
            all_batches = self.batch_processor.create_batch_plan(
                data_context.files, batch_config.batch_size
            )
            
            # Para simplicidade, processar primeiro lote
            # Em implementação completa, processaria todos os lotes
            if all_batches:
                return self.batch_processor.process_batch(all_batches[0], batch_config)
        
        elif strategy == ProcessingType.STREAM:
            stream_config = config or StreamConfig(
                chunk_size=self.config.stream_chunk_size,
                overlap_size=self.config.stream_overlap_size,
                preserve_context=True
            )
            
            # Processar primeiro arquivo grande
            if data_context.files:
                return self.stream_processor.process_stream(data_context.files[0], stream_config)
        
        elif strategy == ProcessingType.SUMMARY:
            summary_config = config or SummaryConfig(
                compression_ratio=self.config.summary_compression_ratio,
                preserve_code_blocks=self.config.preserve_code_blocks,
                preserve_imports=self.config.preserve_imports,
                preserve_functions=self.config.preserve_functions
            )
            
            # Ler todo o conteúdo e sumarizar
            all_content = []
            for file_path in data_context.files:
                try:
                    content = file_path.read_text(encoding='utf-8', errors='replace')
                    all_content.append(f"--- {file_path.name} ---\n{content}")
                except Exception as e:
                    self.logger.warning(f"Erro ao ler {file_path}: {e}")
            
            combined_content = "\n\n".join(all_content)
            return self.summary_processor.process_summary(combined_content, summary_config)
        
        # Fallback para processamento direto
        return ProcessingResult(
            processed_content="Processamento direto não implementado",
            original_size=data_context.total_size,
            processed_size=0,
            compression_ratio=0.0,
            processing_time=0.0,
            strategy_used=ProcessingType.DIRECT
        )
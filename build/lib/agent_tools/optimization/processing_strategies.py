"""
Estratégias de processamento para diferentes volumes de dados.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Any, Tuple, Iterator
import logging
import re

from .models import (
    OptimizationConfig, BatchConfig, StreamConfig, SummaryConfig,
    ProcessingResult, ProcessingType, DataContext
)

from ..api.gemini_api import call_gemini


class BatchProcessor:
    """Processador para múltiplos arquivos pequenos/médios em lotes."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
    
    def create_optimized_batch_plan(self, files: List[Path], target_batch_size: int = None) -> List[List[Path]]:
        """
        Cria plano de lotes otimizado baseado no tamanho dos arquivos.
        
        Args:
            files: Lista de arquivos para processar.
            target_batch_size: Tamanho alvo do lote. Se None, usa configuração padrão.
            
        Returns:
            List[List[Path]]: Lista de lotes otimizados.
        """
        if target_batch_size is None:
            target_batch_size = self.config.default_batch_size
        
        # Garantir que batch_size está dentro dos limites
        target_batch_size = max(self.config.min_batch_size, 
                               min(target_batch_size, self.config.max_batch_size))
        
        # Analisar tamanhos dos arquivos para otimização
        file_sizes = []
        for file_path in files:
            try:
                size = file_path.stat().st_size
                file_sizes.append((file_path, size))
            except Exception as e:
                self.logger.warning("Erro ao obter tamanho de %s: %s", file_path, e)
                file_sizes.append((file_path, 0))
        
        # Ordenar por tamanho para distribuição equilibrada
        file_sizes.sort(key=lambda x: x[1])
        
        # Criar lotes balanceados
        batches = self._create_balanced_batches(file_sizes, target_batch_size)
        
        self.logger.info("Criado plano otimizado de %d lotes com tamanho alvo %d", 
                        len(batches), target_batch_size)
        return batches
    
    def create_batch_plan(self, files: List[Path], batch_size: int = None) -> List[List[Path]]:
        """
        Cria plano de lotes para processamento (método legado).
        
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
        
        self.logger.info("Criado plano de %d lotes com tamanho %d", len(batches), batch_size)
        return batches
    
    def _create_balanced_batches(self, file_sizes: List[Tuple[Path, int]], 
                                target_batch_size: int) -> List[List[Path]]:
        """
        Cria lotes balanceados baseados no tamanho dos arquivos.
        
        Args:
            file_sizes: Lista de tuplas (arquivo, tamanho).
            target_batch_size: Tamanho alvo do lote.
            
        Returns:
            List[List[Path]]: Lotes balanceados.
        """
        batches = []
        current_batch = []
        current_batch_size = 0
        
        # Distribuir arquivos tentando equilibrar o tamanho total por lote
        for file_path, size in file_sizes:
            # Se adicionar este arquivo exceder muito o tamanho alvo, criar novo lote
            if (len(current_batch) >= target_batch_size or 
                (current_batch and current_batch_size + size > self._get_max_batch_size_bytes())):
                
                if current_batch:
                    batches.append(current_batch)
                    current_batch = []
                    current_batch_size = 0
            
            current_batch.append(file_path)
            current_batch_size += size
        
        # Adicionar último lote se não estiver vazio
        if current_batch:
            batches.append(current_batch)
        
        return batches
    
    def _get_max_batch_size_bytes(self) -> int:
        """Calcula tamanho máximo em bytes para um lote."""
        # Estimar ~1MB por lote como limite razoável
        return 1024 * 1024
    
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
                    self.logger.warning("Erro ao ler arquivo %s: %s", file_path, e)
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
            self.logger.error("Erro ao processar lote: %s", e)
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
                    self.logger.warning("Erro ao processar item %s: %s", item['file'], e)
        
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
    
    def process_all_batches(self, files: List[Path], batch_config: BatchConfig) -> ProcessingResult:
        """
        Processa todos os arquivos em múltiplos lotes com consolidação final.
        
        Args:
            files: Lista de todos os arquivos para processar.
            batch_config: Configuração do processamento em lotes.
            
        Returns:
            ProcessingResult: Resultado consolidado de todos os lotes.
        """
        start_time = time.time()
        
        try:
            # Criar plano de lotes otimizado
            all_batches = self.create_optimized_batch_plan(files, batch_config.batch_size)
            
            if not all_batches:
                return ProcessingResult(
                    processed_content="",
                    original_size=0,
                    processed_size=0,
                    compression_ratio=0.0,
                    processing_time=time.time() - start_time,
                    strategy_used=ProcessingType.BATCH,
                    metadata={'error': 'Nenhum lote criado'}
                )
            
            # Processar lotes
            batch_results = []
            total_original_size = 0
            
            if batch_config.parallel_processing and len(all_batches) > 1:
                batch_results = self._process_batches_parallel(all_batches, batch_config)
            else:
                batch_results = self._process_batches_sequential(all_batches, batch_config)
            
            # Consolidar resultados de todos os lotes
            consolidated_content = self._consolidate_batch_results(batch_results)
            
            # Calcular métricas totais
            for result in batch_results:
                total_original_size += result.original_size
            
            processing_time = time.time() - start_time
            final_size = len(consolidated_content)
            
            return ProcessingResult(
                processed_content=consolidated_content,
                original_size=total_original_size,
                processed_size=final_size,
                compression_ratio=final_size / total_original_size if total_original_size > 0 else 0.0,
                processing_time=processing_time,
                strategy_used=ProcessingType.BATCH,
                metadata={
                    'total_batches': len(all_batches),
                    'total_files': len(files),
                    'parallel_processing': batch_config.parallel_processing,
                    'batch_results': [r.metadata for r in batch_results]
                }
            )
            
        except Exception as e:
            self.logger.error("Erro ao processar todos os lotes: %s", e)
            return ProcessingResult(
                processed_content="",
                original_size=0,
                processed_size=0,
                compression_ratio=0.0,
                processing_time=time.time() - start_time,
                strategy_used=ProcessingType.BATCH,
                metadata={'error': str(e)}
            )
    
    def _process_batches_sequential(self, batches: List[List[Path]], 
                                  batch_config: BatchConfig) -> List[ProcessingResult]:
        """Processa lotes sequencialmente."""
        results = []
        
        for i, batch in enumerate(batches):
            self.logger.info("Processando lote %d de %d (%d arquivos)", 
                           i + 1, len(batches), len(batch))
            
            result = self.process_batch(batch, batch_config)
            results.append(result)
            
            # Pequena pausa entre lotes para evitar sobrecarga
            if i < len(batches) - 1:
                time.sleep(0.1)
        
        return results
    
    def _process_batches_parallel(self, batches: List[List[Path]], 
                                batch_config: BatchConfig) -> List[ProcessingResult]:
        """Processa lotes em paralelo com controle de concorrência."""
        results = []
        max_workers = min(batch_config.max_concurrent_batches, len(batches))
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submeter tarefas de lote
            future_to_batch = {
                executor.submit(self.process_batch, batch, batch_config): (i, batch)
                for i, batch in enumerate(batches)
            }
            
            # Coletar resultados mantendo ordem
            batch_results = [None] * len(batches)
            
            for future in as_completed(future_to_batch):
                batch_index, batch = future_to_batch[future]
                try:
                    result = future.result()
                    batch_results[batch_index] = result
                    self.logger.info("Lote %d concluído (%d arquivos)", 
                                   batch_index + 1, len(batch))
                except Exception as e:
                    self.logger.error("Erro ao processar lote %d: %s", batch_index + 1, e)
                    # Criar resultado de erro para manter ordem
                    batch_results[batch_index] = ProcessingResult(
                        processed_content="",
                        original_size=0,
                        processed_size=0,
                        compression_ratio=0.0,
                        processing_time=0.0,
                        strategy_used=ProcessingType.BATCH,
                        metadata={'error': str(e), 'batch_index': batch_index}
                    )
            
            # Filtrar resultados None (não deveria acontecer)
            results = [r for r in batch_results if r is not None]
        
        return results
    
    def _consolidate_batch_results(self, batch_results: List[ProcessingResult]) -> str:
        """Consolida resultados de múltiplos lotes."""
        consolidated_parts = []
        
        for i, result in enumerate(batch_results):
            if result.processed_content:
                batch_header = f"\n=== LOTE {i + 1} ===\n"
                consolidated_parts.append(batch_header)
                consolidated_parts.append(result.processed_content)
                
                # Adicionar informações do lote se disponível
                if 'files_processed' in result.metadata:
                    files_info = f"\n--- Arquivos processados: {len(result.metadata['files_processed'])} ---\n"
                    consolidated_parts.append(files_info)
        
        return "\n".join(consolidated_parts)
    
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
    """Processador para arquivos individuais muito grandes com leitura em chunks."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self._context_buffer = {}  # Buffer para preservar contexto entre chunks
    
    def create_stream_plan(self, large_files: List[Path]) -> List[Dict[str, Any]]:
        """
        Cria plano de streaming otimizado para arquivos grandes.
        
        Args:
            large_files: Lista de arquivos grandes para processar.
            
        Returns:
            List[Dict[str, Any]]: Plano de streaming com análise de memória.
        """
        stream_plan = []
        
        for file_path in large_files:
            try:
                file_size = file_path.stat().st_size
                
                # Calcular chunk size baseado no tamanho do arquivo e memória disponível
                optimal_chunk_size = self._calculate_optimal_chunk_size(file_size)
                overlap_size = min(self.config.stream_overlap_size, optimal_chunk_size // 4)
                
                # Calcular número de chunks
                num_chunks = (file_size + optimal_chunk_size - 1) // optimal_chunk_size
                
                # Estimar uso de memória
                estimated_memory_mb = (optimal_chunk_size * 2) / (1024 * 1024)  # Buffer duplo
                
                stream_plan.append({
                    'file': file_path,
                    'size': file_size,
                    'chunk_size': optimal_chunk_size,
                    'num_chunks': num_chunks,
                    'overlap_size': overlap_size,
                    'estimated_memory_mb': estimated_memory_mb,
                    'requires_incremental': file_size > 10 * 1024 * 1024  # > 10MB
                })
                
                self.logger.info(f"Plano de stream para {file_path.name}: {num_chunks} chunks de {optimal_chunk_size} bytes")
                
            except Exception as e:
                self.logger.warning(f"Erro ao analisar arquivo {file_path}: {e}")
        
        return stream_plan
    
    def _calculate_optimal_chunk_size(self, file_size: int) -> int:
        """
        Calcula tamanho ótimo de chunk baseado no tamanho do arquivo.
        
        Args:
            file_size: Tamanho do arquivo em bytes.
            
        Returns:
            int: Tamanho ótimo do chunk.
        """
        base_chunk_size = self.config.stream_chunk_size
        
        # Ajustar chunk size baseado no tamanho do arquivo
        if file_size < 1024 * 1024:  # < 1MB
            return min(base_chunk_size, file_size // 4)
        elif file_size < 10 * 1024 * 1024:  # < 10MB
            return base_chunk_size
        elif file_size < 100 * 1024 * 1024:  # < 100MB
            return base_chunk_size * 2
        else:  # >= 100MB
            return base_chunk_size * 4
    
    def process_stream(self, file_path: Path, stream_config: StreamConfig) -> ProcessingResult:
        """
        Processa arquivo grande em stream com processamento incremental.
        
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
            context_state = {}  # Estado para preservar contexto entre chunks
            
            self.logger.info(f"Iniciando processamento em stream de {file_path.name} ({file_size} bytes)")
            
            # Processar arquivo em chunks com preservação de contexto
            chunk_count = 0
            for chunk_data in self._read_chunks_with_memory_management(file_path, stream_config):
                chunk_count += 1
                
                # Processar chunk com contexto preservado
                processed_chunk, updated_context = self._process_chunk_incremental(
                    chunk_data, stream_config, context_state
                )
                
                # Atualizar contexto para próximo chunk
                context_state = updated_context
                
                processed_chunks.append(processed_chunk)
                total_processed_size += len(processed_chunk)
                
                # Log de progresso a cada 10 chunks
                if chunk_count % 10 == 0:
                    progress = (chunk_count * stream_config.chunk_size) / file_size * 100
                    self.logger.info(f"Progresso: {progress:.1f}% ({chunk_count} chunks processados)")
                
                # Limpeza de memória periódica
                if chunk_count % 50 == 0:
                    self._cleanup_memory_buffers()
            
            # Consolidar chunks com preservação de contexto
            final_content = self._consolidate_chunks_with_context(
                processed_chunks, stream_config, context_state
            )
            
            processing_time = time.time() - start_time
            
            self.logger.info(f"Stream processado: {chunk_count} chunks em {processing_time:.2f}s")
            
            return ProcessingResult(
                processed_content=final_content,
                original_size=file_size,
                processed_size=len(final_content),
                compression_ratio=len(final_content) / file_size if file_size > 0 else 0.0,
                processing_time=processing_time,
                strategy_used=ProcessingType.STREAM,
                metadata={
                    'chunks_processed': chunk_count,
                    'chunk_size': stream_config.chunk_size,
                    'overlap_size': stream_config.overlap_size,
                    'file': str(file_path),
                    'context_preserved': stream_config.preserve_context,
                    'memory_optimized': True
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
    
    def _read_chunks_with_memory_management(self, file_path: Path, stream_config: StreamConfig) -> Iterator[Dict[str, Any]]:
        """
        Lê arquivo em chunks com gerenciamento otimizado de memória.
        
        Args:
            file_path: Caminho do arquivo.
            stream_config: Configuração de streaming.
            
        Yields:
            Dict[str, Any]: Dados do chunk com metadados.
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace', buffering=stream_config.buffer_size) as f:
                chunk_index = 0
                overlap_buffer = ""
                file_position = 0
                
                while True:
                    # Ler chunk com buffer otimizado
                    chunk = f.read(stream_config.chunk_size)
                    if not chunk:
                        break
                    
                    # Adicionar overlap do chunk anterior
                    full_chunk = overlap_buffer + chunk
                    
                    # Detectar quebras de linha para melhor contexto
                    if stream_config.preserve_context and stream_config.overlap_size > 0:
                        overlap_buffer = self._extract_context_overlap(chunk, stream_config.overlap_size)
                    else:
                        overlap_buffer = chunk[-stream_config.overlap_size:] if stream_config.overlap_size > 0 else ""
                    
                    # Calcular posição no arquivo
                    chunk_start = file_position
                    file_position += len(chunk)
                    
                    yield {
                        'index': chunk_index,
                        'content': full_chunk,
                        'size': len(full_chunk),
                        'is_last': len(chunk) < stream_config.chunk_size,
                        'file_position': chunk_start,
                        'overlap_applied': len(overlap_buffer) > 0,
                        'encoding_errors': 0  # Pode ser expandido para contar erros
                    }
                    
                    chunk_index += 1
                    
                    # Limpeza de memória a cada 100 chunks
                    if chunk_index % 100 == 0:
                        import gc
                        gc.collect()
                    
        except Exception as e:
            self.logger.error(f"Erro ao ler chunks de {file_path}: {e}")
            raise
    
    def _extract_context_overlap(self, chunk: str, overlap_size: int) -> str:
        """
        Extrai overlap preservando contexto de linhas completas.
        
        Args:
            chunk: Conteúdo do chunk.
            overlap_size: Tamanho desejado do overlap.
            
        Returns:
            str: Overlap otimizado para contexto.
        """
        if overlap_size <= 0 or len(chunk) <= overlap_size:
            return chunk[-overlap_size:] if overlap_size > 0 else ""
        
        # Tentar encontrar quebra de linha próxima ao final
        overlap_start = len(chunk) - overlap_size
        
        # Procurar quebra de linha nos últimos overlap_size caracteres
        last_newline = chunk.rfind('\n', overlap_start)
        
        if last_newline != -1 and last_newline > overlap_start - 100:  # Não muito longe
            return chunk[last_newline + 1:]
        else:
            # Fallback para overlap simples
            return chunk[-overlap_size:]
    
    def _process_chunk_incremental(self, chunk_data: Dict[str, Any], 
                                  stream_config: StreamConfig, 
                                  context_state: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """
        Processa um chunk individual com preservação de contexto incremental.
        
        Args:
            chunk_data: Dados do chunk.
            stream_config: Configuração de streaming.
            context_state: Estado do contexto entre chunks.
            
        Returns:
            Tuple[str, Dict[str, Any]]: Conteúdo processado e contexto atualizado.
        """
        content = chunk_data['content']
        chunk_index = chunk_data['index']
        
        # Aplicar processamento baseado no contexto
        if stream_config.preserve_context:
            processed_content, updated_context = self._process_with_context_preservation(
                content, context_state, chunk_index
            )
        else:
            processed_content = self._process_simple_chunk(content)
            updated_context = context_state.copy()
        
        # Adicionar metadados do chunk
        updated_context['last_chunk_index'] = chunk_index
        updated_context['last_chunk_size'] = len(content)
        
        return processed_content, updated_context
    
    def _process_with_context_preservation(self, content: str, 
                                         context_state: Dict[str, Any], 
                                         chunk_index: int) -> Tuple[str, Dict[str, Any]]:
        """
        Processa conteúdo preservando contexto entre chunks.
        
        Args:
            content: Conteúdo do chunk.
            context_state: Estado atual do contexto.
            chunk_index: Índice do chunk.
            
        Returns:
            Tuple[str, Dict[str, Any]]: Conteúdo processado e contexto atualizado.
        """
        # Inicializar contexto se for o primeiro chunk
        if 'code_blocks' not in context_state:
            context_state.update({
                'code_blocks': [],
                'function_definitions': [],
                'class_definitions': [],
                'import_statements': [],
                'incomplete_structures': {}
            })
        
        # Detectar estruturas importantes no chunk
        lines = content.split('\n')
        processed_lines = []
        
        for line_num, line in enumerate(lines):
            stripped_line = line.strip()
            
            # Detectar e preservar imports
            if stripped_line.startswith(('import ', 'from ')):
                context_state['import_statements'].append(line)
                processed_lines.append(f"[IMPORT] {line}")
            
            # Detectar definições de função
            elif stripped_line.startswith(('def ', 'async def ')):
                context_state['function_definitions'].append(line)
                processed_lines.append(f"[FUNCTION] {line}")
            
            # Detectar definições de classe
            elif stripped_line.startswith('class '):
                context_state['class_definitions'].append(line)
                processed_lines.append(f"[CLASS] {line}")
            
            # Detectar blocos de código
            elif stripped_line.startswith('```'):
                if 'in_code_block' not in context_state:
                    context_state['in_code_block'] = True
                    processed_lines.append("[CODE_BLOCK_START]")
                else:
                    context_state['in_code_block'] = False
                    processed_lines.append("[CODE_BLOCK_END]")
            
            else:
                processed_lines.append(line)
        
        processed_content = '\n'.join(processed_lines)
        
        # Adicionar informações de contexto no início do chunk (exceto primeiro)
        if chunk_index > 0:
            context_info = self._generate_context_header(context_state)
            processed_content = context_info + processed_content
        
        return processed_content, context_state
    
    def _process_simple_chunk(self, content: str) -> str:
        """
        Processa chunk sem preservação de contexto.
        
        Args:
            content: Conteúdo do chunk.
            
        Returns:
            str: Conteúdo processado.
        """
        # Processamento básico - pode ser expandido
        return content
    
    def _generate_context_header(self, context_state: Dict[str, Any]) -> str:
        """
        Gera cabeçalho com informações de contexto.
        
        Args:
            context_state: Estado do contexto.
            
        Returns:
            str: Cabeçalho de contexto.
        """
        header_parts = ["\n--- CONTEXTO DO CHUNK ANTERIOR ---"]
        
        if context_state.get('import_statements'):
            header_parts.append(f"Imports detectados: {len(context_state['import_statements'])}")
        
        if context_state.get('function_definitions'):
            header_parts.append(f"Funções detectadas: {len(context_state['function_definitions'])}")
        
        if context_state.get('class_definitions'):
            header_parts.append(f"Classes detectadas: {len(context_state['class_definitions'])}")
        
        if context_state.get('in_code_block'):
            header_parts.append("Dentro de bloco de código")
        
        header_parts.append("--- FIM DO CONTEXTO ---\n")
        
        return '\n'.join(header_parts)
    
    def _consolidate_chunks_with_context(self, chunks: List[str], 
                                       stream_config: StreamConfig,
                                       final_context: Dict[str, Any]) -> str:
        """
        Consolida chunks processados com preservação inteligente de contexto.
        
        Args:
            chunks: Lista de chunks processados.
            stream_config: Configuração de streaming.
            final_context: Contexto final do processamento.
            
        Returns:
            str: Conteúdo consolidado.
        """
        if not chunks:
            return ""
        
        if stream_config.preserve_context:
            consolidated = self._smart_consolidate_with_context(chunks, stream_config, final_context)
        else:
            consolidated = self._simple_consolidate(chunks, stream_config)
        
        # Adicionar resumo final se contexto foi preservado
        if stream_config.preserve_context and final_context:
            summary = self._generate_final_summary(final_context)
            consolidated = summary + "\n" + consolidated
        
        return consolidated
    
    def _smart_consolidate_with_context(self, chunks: List[str], 
                                      stream_config: StreamConfig,
                                      final_context: Dict[str, Any]) -> str:
        """
        Consolidação inteligente removendo overlaps e duplicatas de contexto.
        
        Args:
            chunks: Lista de chunks.
            stream_config: Configuração de streaming.
            final_context: Contexto final.
            
        Returns:
            str: Conteúdo consolidado.
        """
        consolidated = []
        
        for i, chunk in enumerate(chunks):
            if i == 0:
                # Primeiro chunk - incluir completo
                consolidated.append(chunk)
            else:
                # Chunks subsequentes - remover overlap e cabeçalhos de contexto duplicados
                processed_chunk = self._remove_overlap_and_context_headers(
                    chunk, stream_config.overlap_size
                )
                consolidated.append(processed_chunk)
        
        return "".join(consolidated)
    
    def _simple_consolidate(self, chunks: List[str], stream_config: StreamConfig) -> str:
        """
        Consolidação simples removendo apenas overlaps.
        
        Args:
            chunks: Lista de chunks.
            stream_config: Configuração de streaming.
            
        Returns:
            str: Conteúdo consolidado.
        """
        if not chunks:
            return ""
        
        consolidated = [chunks[0]]  # Primeiro chunk completo
        
        for chunk in chunks[1:]:
            # Remover overlap do início
            overlap_size = min(stream_config.overlap_size, len(chunk))
            chunk_without_overlap = chunk[overlap_size:]
            consolidated.append(chunk_without_overlap)
        
        return "".join(consolidated)
    
    def _remove_overlap_and_context_headers(self, chunk: str, overlap_size: int) -> str:
        """
        Remove overlap e cabeçalhos de contexto duplicados.
        
        Args:
            chunk: Conteúdo do chunk.
            overlap_size: Tamanho do overlap.
            
        Returns:
            str: Chunk limpo.
        """
        lines = chunk.split('\n')
        
        # Remover overlap baseado em linhas
        if overlap_size > 0:
            # Estimar número de linhas no overlap
            estimated_overlap_lines = max(1, overlap_size // 50)  # ~50 chars por linha
            lines = lines[estimated_overlap_lines:]
        
        # Remover cabeçalhos de contexto
        cleaned_lines = []
        skip_context_header = False
        
        for line in lines:
            if "--- CONTEXTO DO CHUNK ANTERIOR ---" in line:
                skip_context_header = True
                continue
            elif "--- FIM DO CONTEXTO ---" in line:
                skip_context_header = False
                continue
            elif not skip_context_header:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _generate_final_summary(self, context_state: Dict[str, Any]) -> str:
        """
        Gera resumo final do processamento com contexto.
        
        Args:
            context_state: Estado final do contexto.
            
        Returns:
            str: Resumo final.
        """
        summary_parts = ["=== RESUMO DO ARQUIVO PROCESSADO ==="]
        
        if context_state.get('import_statements'):
            summary_parts.append(f"Total de imports: {len(context_state['import_statements'])}")
        
        if context_state.get('function_definitions'):
            summary_parts.append(f"Total de funções: {len(context_state['function_definitions'])}")
        
        if context_state.get('class_definitions'):
            summary_parts.append(f"Total de classes: {len(context_state['class_definitions'])}")
        
        summary_parts.append("=" * 40)
        
        return '\n'.join(summary_parts)
    
    def _cleanup_memory_buffers(self):
        """Limpa buffers de memória para otimização."""
        if hasattr(self, '_context_buffer'):
            # Manter apenas os últimos 10 contextos
            if len(self._context_buffer) > 10:
                oldest_keys = list(self._context_buffer.keys())[:-10]
                for key in oldest_keys:
                    del self._context_buffer[key]
        
        # Forçar garbage collection
        import gc
        gc.collect()


class SummaryProcessor:
    """Processador para compressão inteligente de conteúdo com detecção automática."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self._content_type_cache = {}  # Cache para análise de tipo de conteúdo
    
    def create_summary_plan(self, content: str, target_compression: float = None) -> Dict[str, Any]:
        """
        Cria plano de sumarização baseado na análise do conteúdo.
        
        Args:
            content: Conteúdo para analisar.
            target_compression: Ratio de compressão desejado.
            
        Returns:
            Dict[str, Any]: Plano de sumarização.
        """
        content_analysis = self._analyze_content_type(content)
        
        if target_compression is None:
            target_compression = self.config.summary_compression_ratio
        
        # Ajustar compressão baseado na análise
        adaptive_compression = self._calculate_adaptive_compression_ratio(
            content_analysis, target_compression
        )
        
        plan = {
            'original_size': len(content),
            'target_compression_ratio': adaptive_compression,
            'estimated_final_size': int(len(content) * adaptive_compression),
            'content_analysis': content_analysis,
            'preservation_strategy': self._determine_preservation_strategy(content_analysis),
            'summarization_approach': self._determine_summarization_approach(content_analysis)
        }
        
        self.logger.info(f"Plano de sumarização: {len(content)} chars -> {plan['estimated_final_size']} chars "
                        f"(ratio: {adaptive_compression:.2f})")
        
        return plan
    
    def _determine_preservation_strategy(self, content_analysis: Dict[str, Any]) -> Dict[str, bool]:
        """
        Determina estratégia de preservação baseada no tipo de conteúdo.
        
        Args:
            content_analysis: Análise do conteúdo.
            
        Returns:
            Dict[str, bool]: Estratégia de preservação.
        """
        strategy = {
            'preserve_imports': content_analysis['has_imports'],
            'preserve_functions': content_analysis['has_functions'],
            'preserve_classes': content_analysis['has_classes'],
            'preserve_code_blocks': content_analysis['code_lines'] > content_analysis['total_lines'] * 0.3,
            'preserve_comments': content_analysis['comment_lines'] > 5,
            'preserve_docstrings': content_analysis['documentation_lines'] > 10
        }
        
        return strategy
    
    def _determine_summarization_approach(self, content_analysis: Dict[str, Any]) -> str:
        """
        Determina abordagem de sumarização baseada no conteúdo.
        
        Args:
            content_analysis: Análise do conteúdo.
            
        Returns:
            str: Tipo de abordagem.
        """
        if content_analysis['language'] == 'python' and content_analysis['complexity_score'] > 0.3:
            return 'technical_code'
        elif content_analysis['documentation_lines'] > content_analysis['code_lines']:
            return 'documentation_heavy'
        elif content_analysis['code_lines'] > content_analysis['total_lines'] * 0.7:
            return 'code_heavy'
        else:
            return 'mixed_content'
    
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
        """
        Extrai elementos importantes com detecção automática avançada.
        
        Args:
            content: Conteúdo para analisar.
            summary_config: Configuração de sumarização.
            
        Returns:
            Dict[str, List[str]]: Elementos importantes categorizados.
        """
        preserved = {
            'imports': [],
            'functions': [],
            'classes': [],
            'code_blocks': [],
            'docstrings': [],
            'comments': [],
            'constants': [],
            'decorators': [],
            'type_hints': [],
            'error_handling': []
        }
        
        lines = content.split('\n')
        current_function = None
        current_class = None
        in_docstring = False
        docstring_delimiter = None
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Detectar início/fim de docstrings
            if '"""' in line or "'''" in line:
                if not in_docstring:
                    in_docstring = True
                    docstring_delimiter = '"""' if '"""' in line else "'''"
                    if summary_config.preserve_functions or summary_config.preserve_classes:
                        preserved['docstrings'].append(line)
                elif docstring_delimiter in line:
                    in_docstring = False
                    if summary_config.preserve_functions or summary_config.preserve_classes:
                        preserved['docstrings'].append(line)
                continue
            
            # Se estamos em docstring, preservar
            if in_docstring:
                if summary_config.preserve_functions or summary_config.preserve_classes:
                    preserved['docstrings'].append(line)
                continue
            
            # Preservar imports com análise avançada
            if summary_config.preserve_imports and (
                line_stripped.startswith('import ') or 
                line_stripped.startswith('from ')
            ):
                preserved['imports'].append(line)
            
            # Preservar definições de função com contexto
            elif summary_config.preserve_functions and (
                line_stripped.startswith('def ') or
                line_stripped.startswith('async def ')
            ):
                current_function = line_stripped
                preserved['functions'].append(line)
                
                # Capturar assinatura completa se continua na próxima linha
                if not line_stripped.endswith(':'):
                    j = i + 1
                    while j < len(lines) and not lines[j].strip().endswith(':'):
                        preserved['functions'].append(lines[j])
                        j += 1
                    if j < len(lines):
                        preserved['functions'].append(lines[j])  # Linha final com ':'
            
            # Preservar definições de classe com herança
            elif summary_config.preserve_classes and line_stripped.startswith('class '):
                current_class = line_stripped
                preserved['classes'].append(line)
                
                # Capturar herança se continua na próxima linha
                if not line_stripped.endswith(':'):
                    j = i + 1
                    while j < len(lines) and not lines[j].strip().endswith(':'):
                        preserved['classes'].append(lines[j])
                        j += 1
                    if j < len(lines):
                        preserved['classes'].append(lines[j])  # Linha final com ':'
            
            # Detectar decorators
            elif line_stripped.startswith('@'):
                preserved['decorators'].append(line)
            
            # Detectar constantes (variáveis em maiúsculo)
            elif re.match(r'^[A-Z_][A-Z0-9_]*\s*=', line_stripped):
                preserved['constants'].append(line)
            
            # Detectar type hints importantes
            elif ': ' in line_stripped and ('List[' in line or 'Dict[' in line or 'Optional[' in line):
                preserved['type_hints'].append(line)
            
            # Detectar tratamento de erro
            elif line_stripped.startswith(('try:', 'except', 'finally:', 'raise ', 'assert ')):
                preserved['error_handling'].append(line)
            
            # Detectar comentários importantes (com TODO, FIXME, NOTE, etc.)
            elif line_stripped.startswith('#') and any(keyword in line_stripped.upper() 
                                                     for keyword in ['TODO', 'FIXME', 'NOTE', 'WARNING', 'IMPORTANT']):
                preserved['comments'].append(line)
        
        # Preservar blocos de código com análise avançada
        if summary_config.preserve_code_blocks:
            preserved['code_blocks'] = self._extract_code_blocks_advanced(content)
        
        return preserved
    
    def _extract_code_blocks_advanced(self, content: str) -> List[Dict[str, Any]]:
        """
        Extrai blocos de código com análise avançada e categorização.
        
        Args:
            content: Conteúdo para analisar.
            
        Returns:
            List[Dict[str, Any]]: Blocos de código com metadados.
        """
        code_blocks = []
        
        # Blocos com ``` (markdown/documentação)
        markdown_pattern = r'```(\w+)?\n([\s\S]*?)```'
        for match in re.finditer(markdown_pattern, content):
            language = match.group(1) or 'unknown'
            code_content = match.group(2)
            code_blocks.append({
                'type': 'markdown',
                'language': language,
                'content': match.group(0),
                'size': len(code_content),
                'importance': self._calculate_code_importance(code_content, 'markdown')
            })
        
        # Blocos indentados (código Python)
        lines = content.split('\n')
        current_block = []
        in_code_block = False
        block_start_line = 0
        
        for line_num, line in enumerate(lines):
            # Detectar início de bloco indentado
            if (line.startswith('    ') or line.startswith('\t')) and line.strip():
                if not in_code_block:
                    in_code_block = True
                    current_block = [line]
                    block_start_line = line_num
                else:
                    current_block.append(line)
            
            # Detectar fim de bloco ou linha vazia dentro do bloco
            elif in_code_block:
                if line.strip() == '':
                    current_block.append(line)  # Manter linhas vazias dentro do bloco
                else:
                    # Fim do bloco
                    if current_block:
                        block_content = '\n'.join(current_block)
                        code_blocks.append({
                            'type': 'indented',
                            'language': 'python',
                            'content': block_content,
                            'size': len(block_content),
                            'start_line': block_start_line,
                            'end_line': line_num - 1,
                            'importance': self._calculate_code_importance(block_content, 'python')
                        })
                        current_block = []
                    in_code_block = False
        
        # Adicionar último bloco se necessário
        if in_code_block and current_block:
            block_content = '\n'.join(current_block)
            code_blocks.append({
                'type': 'indented',
                'language': 'python',
                'content': block_content,
                'size': len(block_content),
                'start_line': block_start_line,
                'end_line': len(lines) - 1,
                'importance': self._calculate_code_importance(block_content, 'python')
            })
        
        # Ordenar por importância
        code_blocks.sort(key=lambda x: x['importance'], reverse=True)
        
        return code_blocks
    
    def _calculate_code_importance(self, code_content: str, language: str) -> float:
        """
        Calcula importância de um bloco de código baseado em heurísticas.
        
        Args:
            code_content: Conteúdo do código.
            language: Linguagem do código.
            
        Returns:
            float: Score de importância (0.0 - 1.0).
        """
        importance = 0.0
        lines = code_content.split('\n')
        
        # Fatores que aumentam importância
        for line in lines:
            line_stripped = line.strip()
            
            # Definições de função/classe
            if line_stripped.startswith(('def ', 'class ', 'async def ')):
                importance += 0.3
            
            # Imports
            elif line_stripped.startswith(('import ', 'from ')):
                importance += 0.2
            
            # Tratamento de erro
            elif line_stripped.startswith(('try:', 'except', 'raise ', 'assert ')):
                importance += 0.15
            
            # Decorators
            elif line_stripped.startswith('@'):
                importance += 0.1
            
            # Comentários importantes
            elif line_stripped.startswith('#') and any(keyword in line_stripped.upper() 
                                                     for keyword in ['TODO', 'FIXME', 'IMPORTANT']):
                importance += 0.1
            
            # Constantes
            elif re.match(r'^[A-Z_][A-Z0-9_]*\s*=', line_stripped):
                importance += 0.05
        
        # Normalizar baseado no tamanho
        if len(lines) > 0:
            importance = min(1.0, importance / len(lines) * 10)  # Normalizar
        
        # Bonus para blocos maiores (até certo ponto)
        size_bonus = min(0.2, len(lines) / 50)
        importance += size_bonus
        
        return min(1.0, importance)
    
    def _apply_summarization(self, content: str, summary_config: SummaryConfig) -> str:
        """
        Aplica sumarização adaptativa baseada no tipo de conteúdo.
        
        Args:
            content: Conteúdo para sumarizar.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Conteúdo sumarizado.
        """
        try:
            # Analisar tipo de conteúdo para sumarização adaptativa
            content_analysis = self._analyze_content_type(content)
            
            # Ajustar estratégia baseada no tipo de conteúdo
            adaptive_ratio = self._calculate_adaptive_compression_ratio(
                content_analysis, summary_config.compression_ratio
            )
            
            target_length = int(len(content) * adaptive_ratio)
            
            # Criar prompt especializado baseado no tipo de conteúdo
            prompt = self._create_specialized_prompt(content, content_analysis, target_length)
            
            summary = call_gemini(prompt)
            
            # Pós-processamento do resumo
            summary = self._post_process_summary(summary, summary_config, content_analysis)
            
            # Garantir que não excede o tamanho máximo
            if len(summary) > summary_config.max_summary_length:
                summary = summary[:summary_config.max_summary_length] + "..."
            
            return summary
            
        except Exception as e:
            self.logger.warning(f"Erro na sumarização via API: {e}")
            # Fallback inteligente baseado no tipo de conteúdo
            return self._intelligent_fallback_summary(content, summary_config)
    
    def _analyze_content_type(self, content: str) -> Dict[str, Any]:
        """
        Analisa o tipo e características do conteúdo.
        
        Args:
            content: Conteúdo para analisar.
            
        Returns:
            Dict[str, Any]: Análise do conteúdo.
        """
        lines = content.split('\n')
        analysis = {
            'total_lines': len(lines),
            'code_lines': 0,
            'comment_lines': 0,
            'blank_lines': 0,
            'documentation_lines': 0,
            'has_functions': False,
            'has_classes': False,
            'has_imports': False,
            'language': 'unknown',
            'complexity_score': 0.0
        }
        
        in_docstring = False
        
        for line in lines:
            line_stripped = line.strip()
            
            if not line_stripped:
                analysis['blank_lines'] += 1
            elif '"""' in line or "'''" in line:
                in_docstring = not in_docstring
                analysis['documentation_lines'] += 1
            elif in_docstring:
                analysis['documentation_lines'] += 1
            elif line_stripped.startswith('#'):
                analysis['comment_lines'] += 1
            else:
                analysis['code_lines'] += 1
                
                # Detectar características específicas
                if line_stripped.startswith(('def ', 'async def ')):
                    analysis['has_functions'] = True
                    analysis['complexity_score'] += 0.1
                elif line_stripped.startswith('class '):
                    analysis['has_classes'] = True
                    analysis['complexity_score'] += 0.15
                elif line_stripped.startswith(('import ', 'from ')):
                    analysis['has_imports'] = True
                elif any(keyword in line_stripped for keyword in ['if ', 'for ', 'while ', 'try:']):
                    analysis['complexity_score'] += 0.05
        
        # Determinar linguagem provável
        if analysis['has_functions'] or analysis['has_classes'] or analysis['has_imports']:
            analysis['language'] = 'python'
        elif any(keyword in content.lower() for keyword in ['function', 'var ', 'const ', 'let ']):
            analysis['language'] = 'javascript'
        elif any(keyword in content.lower() for keyword in ['public class', 'private ', 'package ']):
            analysis['language'] = 'java'
        elif any(keyword in content.lower() for keyword in ['#include', 'int main', 'std::']):
            analysis['language'] = 'cpp'
        elif '```' in content or content.count('#') > analysis['total_lines'] * 0.1:
            analysis['language'] = 'markdown'
        
        # Normalizar complexity score
        if analysis['total_lines'] > 0:
            analysis['complexity_score'] = min(1.0, analysis['complexity_score'] / analysis['total_lines'] * 10)
        
        return analysis
    
    def _calculate_adaptive_compression_ratio(self, content_analysis: Dict[str, Any], 
                                            base_ratio: float) -> float:
        """
        Calcula ratio de compressão adaptativo baseado na análise do conteúdo.
        
        Args:
            content_analysis: Análise do conteúdo.
            base_ratio: Ratio base de compressão.
            
        Returns:
            float: Ratio adaptativo.
        """
        adaptive_ratio = base_ratio
        
        # Ajustar baseado na complexidade
        if content_analysis['complexity_score'] > 0.5:
            # Conteúdo complexo - comprimir menos
            adaptive_ratio = min(0.8, adaptive_ratio * 1.3)
        elif content_analysis['complexity_score'] < 0.2:
            # Conteúdo simples - pode comprimir mais
            adaptive_ratio = max(0.2, adaptive_ratio * 0.8)
        
        # Ajustar baseado no tipo de linguagem
        if content_analysis['language'] == 'python':
            # Python tem estrutura clara - pode comprimir moderadamente
            adaptive_ratio = adaptive_ratio * 1.1
        elif content_analysis['language'] == 'markdown':
            # Markdown pode ser comprimido mais agressivamente
            adaptive_ratio = adaptive_ratio * 0.7
        
        # Ajustar baseado na proporção de documentação
        doc_ratio = content_analysis['documentation_lines'] / max(1, content_analysis['total_lines'])
        if doc_ratio > 0.3:
            # Muito texto - pode comprimir mais
            adaptive_ratio = adaptive_ratio * 0.8
        
        return max(0.1, min(0.9, adaptive_ratio))
    
    def _create_specialized_prompt(self, content: str, content_analysis: Dict[str, Any], 
                                 target_length: int) -> str:
        """
        Cria prompt especializado baseado no tipo de conteúdo.
        
        Args:
            content: Conteúdo original.
            content_analysis: Análise do conteúdo.
            target_length: Tamanho alvo do resumo.
            
        Returns:
            str: Prompt especializado.
        """
        language = content_analysis['language']
        complexity = content_analysis['complexity_score']
        
        if language == 'python':
            prompt = f"""
Analise e resuma o seguinte código Python, preservando elementos críticos:

INSTRUÇÕES ESPECÍFICAS:
- Mantenha todas as definições de função e classe (assinaturas)
- Preserve imports importantes
- Mantenha docstrings principais
- Resuma comentários longos mantendo informações técnicas
- Preserve estruturas de controle importantes
- Tamanho alvo: aproximadamente {target_length} caracteres

CÓDIGO:
{content}

RESUMO TÉCNICO:"""
        
        elif language == 'markdown':
            prompt = f"""
Resuma o seguinte documento Markdown preservando estrutura e informações importantes:

INSTRUÇÕES:
- Mantenha títulos e estrutura hierárquica
- Preserve blocos de código importantes
- Resuma parágrafos longos mantendo pontos principais
- Mantenha links e referências importantes
- Tamanho alvo: aproximadamente {target_length} caracteres

DOCUMENTO:
{content}

RESUMO ESTRUTURADO:"""
        
        elif complexity > 0.5:
            prompt = f"""
Resuma o seguinte conteúdo técnico complexo preservando informações críticas:

INSTRUÇÕES:
- Mantenha definições e estruturas importantes
- Preserve lógica de negócio principal
- Resuma explicações mantendo conceitos técnicos
- Mantenha exemplos importantes
- Tamanho alvo: aproximadamente {target_length} caracteres

CONTEÚDO:
{content}

RESUMO TÉCNICO:"""
        
        else:
            prompt = f"""
Resuma o seguinte conteúdo mantendo informações essenciais:

INSTRUÇÕES:
- Preserve pontos principais e conceitos importantes
- Mantenha estrutura lógica
- Resuma explicações longas
- Tamanho alvo: aproximadamente {target_length} caracteres

CONTEÚDO:
{content}

RESUMO:"""
        
        return prompt
    
    def _post_process_summary(self, summary: str, summary_config: SummaryConfig,
                            content_analysis: Dict[str, Any]) -> str:
        """
        Pós-processa o resumo para garantir qualidade e formato.
        
        Args:
            summary: Resumo gerado.
            summary_config: Configuração de sumarização.
            content_analysis: Análise do conteúdo original.
            
        Returns:
            str: Resumo pós-processado.
        """
        # Remover possíveis artefatos do prompt
        summary = summary.strip()
        
        # Remover repetições de cabeçalhos
        lines = summary.split('\n')
        cleaned_lines = []
        prev_line = ""
        
        for line in lines:
            # Evitar linhas duplicadas consecutivas
            if line.strip() != prev_line.strip():
                cleaned_lines.append(line)
            prev_line = line
        
        summary = '\n'.join(cleaned_lines)
        
        # Adicionar cabeçalho informativo se configurado
        if summary_config.add_metadata_header:
            header = self._create_summary_header(content_analysis, len(summary))
            summary = header + "\n\n" + summary
        
        return summary
    
    def _create_summary_header(self, content_analysis: Dict[str, Any], summary_size: int) -> str:
        """
        Cria cabeçalho informativo para o resumo.
        
        Args:
            content_analysis: Análise do conteúdo.
            summary_size: Tamanho do resumo.
            
        Returns:
            str: Cabeçalho do resumo.
        """
        compression_ratio = summary_size / max(1, content_analysis['total_lines'] * 50)  # Estimar tamanho original
        
        header = f"""=== RESUMO AUTOMÁTICO ===
Linguagem: {content_analysis['language']}
Linhas originais: {content_analysis['total_lines']}
Complexidade: {content_analysis['complexity_score']:.2f}
Compressão: {compression_ratio:.2f}
========================"""
        
        return header
    
    def _intelligent_fallback_summary(self, content: str, summary_config: SummaryConfig) -> str:
        """
        Fallback inteligente quando API não está disponível.
        
        Args:
            content: Conteúdo original.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Resumo usando heurísticas locais.
        """
        lines = content.split('\n')
        target_lines = max(10, int(len(lines) * summary_config.compression_ratio))
        
        # Extrair linhas importantes usando heurísticas
        important_lines = []
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            importance_score = 0
            
            # Definições têm alta importância
            if line_stripped.startswith(('def ', 'class ', 'import ', 'from ')):
                importance_score = 10
            
            # Comentários importantes
            elif line_stripped.startswith('#') and any(keyword in line_stripped.upper() 
                                                     for keyword in ['TODO', 'FIXME', 'IMPORTANT']):
                importance_score = 8
            
            # Docstrings
            elif '"""' in line or "'''" in line:
                importance_score = 7
            
            # Linhas com palavras-chave importantes
            elif any(keyword in line_stripped.lower() 
                    for keyword in ['error', 'exception', 'warning', 'critical', 'main']):
                importance_score = 6
            
            # Linhas não vazias têm importância básica
            elif line_stripped:
                importance_score = 1
            
            if importance_score > 0:
                important_lines.append((importance_score, i, line))
        
        # Ordenar por importância e selecionar as melhores
        important_lines.sort(key=lambda x: x[0], reverse=True)
        selected_lines = important_lines[:target_lines]
        
        # Reordenar por posição original
        selected_lines.sort(key=lambda x: x[1])
        
        # Construir resumo
        summary_lines = [line for _, _, line in selected_lines]
        
        # Adicionar indicadores de omissão
        final_summary = []
        prev_line_num = -1
        
        for _, line_num, line in selected_lines:
            if line_num > prev_line_num + 1:
                final_summary.append("    # ... (conteúdo omitido) ...")
            final_summary.append(line)
            prev_line_num = line_num
        
        return '\n'.join(final_summary)
    
    def _combine_preserved_and_summarized(self, preserved_elements: Dict[str, List[str]], 
                                        summarized_content: str,
                                        summary_config: SummaryConfig) -> str:
        """
        Combina elementos preservados com conteúdo sumarizado de forma inteligente.
        
        Args:
            preserved_elements: Elementos importantes preservados.
            summarized_content: Conteúdo sumarizado.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Conteúdo final combinado.
        """
        combined_parts = []
        
        # Adicionar cabeçalho se configurado
        if summary_config.add_metadata_header:
            combined_parts.append("=== CONTEÚDO PROCESSADO COM PRESERVAÇÃO INTELIGENTE ===\n")
        
        # Adicionar imports primeiro
        if preserved_elements.get('imports'):
            combined_parts.append("# === IMPORTS PRESERVADOS ===")
            combined_parts.extend(preserved_elements['imports'])
            combined_parts.append("")
        
        # Adicionar constantes
        if preserved_elements.get('constants'):
            combined_parts.append("# === CONSTANTES ===")
            combined_parts.extend(preserved_elements['constants'])
            combined_parts.append("")
        
        # Adicionar classes preservadas
        if preserved_elements.get('classes'):
            combined_parts.append("# === CLASSES PRESERVADAS ===")
            combined_parts.extend(preserved_elements['classes'])
            combined_parts.append("")
        
        # Adicionar funções preservadas
        if preserved_elements.get('functions'):
            combined_parts.append("# === FUNÇÕES PRESERVADAS ===")
            combined_parts.extend(preserved_elements['functions'])
            combined_parts.append("")
        
        # Adicionar blocos de código importantes
        if preserved_elements.get('code_blocks'):
            combined_parts.append("# === BLOCOS DE CÓDIGO IMPORTANTES ===")
            for block in preserved_elements['code_blocks'][:5]:  # Limitar a 5 blocos mais importantes
                if isinstance(block, dict):
                    combined_parts.append(f"# Bloco {block['type']} (importância: {block['importance']:.2f})")
                    combined_parts.append(block['content'])
                else:
                    combined_parts.append(str(block))
                combined_parts.append("")
        
        # Adicionar conteúdo sumarizado
        if summarized_content.strip():
            combined_parts.append("# === CONTEÚDO SUMARIZADO ===")
            combined_parts.append(summarized_content)
            combined_parts.append("")
        
        # Adicionar comentários importantes no final
        if preserved_elements.get('comments'):
            combined_parts.append("# === COMENTÁRIOS IMPORTANTES ===")
            combined_parts.extend(preserved_elements['comments'])
        
        return '\n'.join(combined_parts)
    
    def _calculate_adaptive_compression_ratio(self, content_analysis: Dict[str, Any], 
                                            base_ratio: float) -> float:
        """
        Calcula ratio de compressão adaptativo baseado no tipo de conteúdo.
        
        Args:
            content_analysis: Análise do conteúdo.
            base_ratio: Ratio base de compressão.
            
        Returns:
            float: Ratio adaptativo.
        """
        adaptive_ratio = base_ratio
        
        # Ajustar baseado na complexidade
        complexity = content_analysis['complexity_score']
        if complexity > 0.5:
            # Conteúdo complexo - comprimir menos
            adaptive_ratio = min(0.8, base_ratio + 0.2)
        elif complexity < 0.1:
            # Conteúdo simples - pode comprimir mais
            adaptive_ratio = max(0.1, base_ratio - 0.1)
        
        # Ajustar baseado na proporção de documentação
        total_lines = content_analysis['total_lines']
        if total_lines > 0:
            doc_ratio = content_analysis['documentation_lines'] / total_lines
            if doc_ratio > 0.3:
                # Muito texto/documentação - comprimir mais agressivamente
                adaptive_ratio = max(0.2, adaptive_ratio - 0.1)
        
        return adaptive_ratio
    
    def _create_specialized_prompt(self, content: str, content_analysis: Dict[str, Any], 
                                 target_length: int) -> str:
        """
        Cria prompt especializado baseado no tipo de conteúdo.
        
        Args:
            content: Conteúdo original.
            content_analysis: Análise do conteúdo.
            target_length: Tamanho alvo do resumo.
            
        Returns:
            str: Prompt especializado.
        """
        language = content_analysis['language']
        
        if language == 'python':
            focus_areas = [
                "- Estrutura das classes e funções principais",
                "- Imports e dependências importantes",
                "- Lógica de negócio e algoritmos centrais",
                "- Tratamento de erros e validações"
            ]
        elif language == 'javascript':
            focus_areas = [
                "- Funções e componentes principais",
                "- Estrutura de dados e APIs",
                "- Event handlers e lógica de UI",
                "- Configurações e constantes"
            ]
        else:
            focus_areas = [
                "- Conceitos principais e ideias centrais",
                "- Informações técnicas relevantes",
                "- Estrutura e organização do conteúdo",
                "- Elementos críticos para compreensão"
            ]
        
        focus_text = '\n'.join(focus_areas)
        
        return f"""
        Resuma o seguinte conteúdo de {language} de forma concisa e técnica.
        O resumo deve ter aproximadamente {target_length} caracteres.
        
        Foque especificamente em:
        {focus_text}
        
        Mantenha a terminologia técnica e preserve nomes de funções/classes importantes.
        
        Conteúdo para resumir:
        ---
        {content}
        ---
        """
    
    def _post_process_summary(self, summary: str, summary_config: SummaryConfig,
                            content_analysis: Dict[str, Any]) -> str:
        """
        Pós-processa o resumo para melhorar qualidade.
        
        Args:
            summary: Resumo inicial.
            summary_config: Configuração de sumarização.
            content_analysis: Análise do conteúdo.
            
        Returns:
            str: Resumo pós-processado.
        """
        # Adicionar metadados do conteúdo
        metadata_lines = []
        
        if content_analysis['has_functions']:
            metadata_lines.append(f"[Contém {content_analysis['code_lines']} linhas de código com funções]")
        
        if content_analysis['has_classes']:
            metadata_lines.append(f"[Contém definições de classes]")
        
        if content_analysis['language'] != 'unknown':
            metadata_lines.append(f"[Linguagem: {content_analysis['language']}]")
        
        if metadata_lines:
            summary = '\n'.join(metadata_lines) + '\n\n' + summary
        
        return summary
    
    def _intelligent_fallback_summary(self, content: str, summary_config: SummaryConfig) -> str:
        """
        Fallback inteligente quando API falha.
        
        Args:
            content: Conteúdo original.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Resumo de fallback.
        """
        target_length = int(len(content) * summary_config.compression_ratio)
        
        # Extrair primeiras linhas importantes
        lines = content.split('\n')
        important_lines = []
        
        for line in lines[:50]:  # Primeiras 50 linhas
            line_stripped = line.strip()
            
            # Priorizar linhas com definições importantes
            if (line_stripped.startswith(('def ', 'class ', 'import ', 'from ')) or
                line_stripped.startswith('#') and any(keyword in line_stripped.upper() 
                                                    for keyword in ['TODO', 'FIXME', 'NOTE'])):
                important_lines.append(line)
        
        # Se não encontrou linhas importantes suficientes, pegar início do conteúdo
        if len('\n'.join(important_lines)) < target_length:
            fallback_content = content[:target_length]
            if len(content) > target_length:
                fallback_content += "\n\n[... conteúdo truncado ...]"
            return fallback_content
        
        return '\n'.join(important_lines)
    
    def _combine_preserved_and_summarized(self, preserved_elements: Dict[str, List[str]], 
                                        summarized_content: str,
                                        summary_config: SummaryConfig) -> str:
        """
        Combina elementos preservados com conteúdo sumarizado de forma organizada.
        
        Args:
            preserved_elements: Elementos importantes preservados.
            summarized_content: Conteúdo sumarizado.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Conteúdo final combinado.
        """
        result_parts = []
        
        # Cabeçalho com estatísticas
        stats = self._generate_preservation_stats(preserved_elements)
        result_parts.append("=== RESUMO INTELIGENTE ===")
        result_parts.append(stats)
        result_parts.append("")
        
        # Seção 1: Imports e dependências
        if preserved_elements['imports']:
            result_parts.append("## 📦 IMPORTS E DEPENDÊNCIAS")
            result_parts.extend(preserved_elements['imports'])
            result_parts.append("")
        
        # Seção 2: Estrutura principal (classes e funções)
        structure_items = []
        if preserved_elements['classes']:
            structure_items.extend([f"[CLASS] {item}" for item in preserved_elements['classes']])
        if preserved_elements['functions']:
            structure_items.extend([f"[FUNCTION] {item}" for item in preserved_elements['functions']])
        
        if structure_items:
            result_parts.append("## 🏗️ ESTRUTURA PRINCIPAL")
            result_parts.extend(structure_items)
            result_parts.append("")
        
        # Seção 3: Elementos especiais
        special_elements = []
        if preserved_elements['decorators']:
            special_elements.extend([f"[DECORATOR] {item}" for item in preserved_elements['decorators']])
        if preserved_elements['constants']:
            special_elements.extend([f"[CONSTANT] {item}" for item in preserved_elements['constants']])
        if preserved_elements['error_handling']:
            special_elements.extend([f"[ERROR_HANDLING] {item}" for item in preserved_elements['error_handling']])
        
        if special_elements:
            result_parts.append("## ⚙️ ELEMENTOS ESPECIAIS")
            result_parts.extend(special_elements[:10])  # Limitar a 10 itens
            if len(special_elements) > 10:
                result_parts.append(f"... e mais {len(special_elements) - 10} elementos")
            result_parts.append("")
        
        # Seção 4: Resumo do conteúdo
        result_parts.append("## 📄 RESUMO DO CONTEÚDO")
        result_parts.append(summarized_content)
        result_parts.append("")
        
        # Seção 5: Comentários importantes
        if preserved_elements['comments']:
            result_parts.append("## 💬 COMENTÁRIOS IMPORTANTES")
            result_parts.extend(preserved_elements['comments'][:5])  # Primeiros 5
            result_parts.append("")
        
        # Seção 6: Docstrings preservadas
        if preserved_elements['docstrings']:
            result_parts.append("## 📚 DOCUMENTAÇÃO")
            # Combinar docstrings relacionadas
            combined_docstrings = self._combine_related_docstrings(preserved_elements['docstrings'])
            result_parts.extend(combined_docstrings[:3])  # Primeiras 3 seções
            result_parts.append("")
        
        # Seção 7: Blocos de código mais importantes
        if preserved_elements['code_blocks']:
            result_parts.append("## 💻 BLOCOS DE CÓDIGO IMPORTANTES")
            
            # Filtrar e ordenar blocos por importância
            important_blocks = [block for block in preserved_elements['code_blocks'] 
                              if isinstance(block, dict) and block.get('importance', 0) > 0.3]
            
            for i, block in enumerate(important_blocks[:3]):  # Top 3 blocos
                if isinstance(block, dict):
                    importance = block.get('importance', 0)
                    block_type = block.get('type', 'unknown')
                    result_parts.append(f"### Bloco {i+1} (Importância: {importance:.2f}, Tipo: {block_type})")
                    result_parts.append(block.get('content', str(block)))
                else:
                    result_parts.append(f"### Bloco {i+1}")
                    result_parts.append(str(block))
                result_parts.append("")
        
        return "\n".join(result_parts)
    
    def _generate_preservation_stats(self, preserved_elements: Dict[str, List[str]]) -> str:
        """
        Gera estatísticas dos elementos preservados.
        
        Args:
            preserved_elements: Elementos preservados.
            
        Returns:
            str: Estatísticas formatadas.
        """
        stats = []
        
        for category, items in preserved_elements.items():
            if items and category != 'code_blocks':  # code_blocks tem estrutura diferente
                stats.append(f"{category.title()}: {len(items)}")
        
        # Tratar code_blocks separadamente
        if preserved_elements.get('code_blocks'):
            code_blocks = preserved_elements['code_blocks']
            if isinstance(code_blocks, list) and code_blocks:
                if isinstance(code_blocks[0], dict):
                    stats.append(f"Code blocks: {len(code_blocks)}")
                else:
                    stats.append(f"Code blocks: {len(code_blocks)}")
        
        return " | ".join(stats) if stats else "Nenhum elemento especial preservado"
    
    def _combine_related_docstrings(self, docstrings: List[str]) -> List[str]:
        """
        Combina docstrings relacionadas em seções coerentes.
        
        Args:
            docstrings: Lista de linhas de docstring.
            
        Returns:
            List[str]: Docstrings combinadas.
        """
        if not docstrings:
            return []
        
        combined = []
        current_section = []
        
        for line in docstrings:
            if line.strip().startswith('"""') or line.strip().startswith("'''"):
                if current_section:
                    combined.append('\n'.join(current_section))
                    current_section = []
                current_section.append(line)
            else:
                current_section.append(line)
        
        # Adicionar última seção
        if current_section:
            combined.append('\n'.join(current_section))
        
        return combined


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
                parallel_processing=True,  # Habilitar processamento paralelo por padrão
                max_concurrent_batches=self.config.max_concurrent_operations
            )
            
            # Processar todos os arquivos em lotes com consolidação completa
            return self.batch_processor.process_all_batches(data_context.files, batch_config)
        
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
        """
        Fallback inteligente quando API falha.
        
        Args:
            content: Conteúdo original.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Resumo usando heurísticas locais.
        """
        lines = content.split('\n')
        target_lines = max(5, int(len(lines) * summary_config.compression_ratio))
        
        # Extrair linhas importantes usando heurísticas
        important_lines = []
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            importance_score = 0
            
            # Definições têm alta importância
            if line_stripped.startswith(('def ', 'class ', 'import ', 'from ')):
                importance_score = 10
            
            # Comentários importantes
            elif line_stripped.startswith('#') and any(keyword in line_stripped.upper() 
                                                     for keyword in ['TODO', 'FIXME', 'IMPORTANT']):
                importance_score = 8
            
            # Docstrings
            elif '"""' in line or "'''" in line:
                importance_score = 7
            
            # Linhas com palavras-chave importantes
            elif any(keyword in line_stripped.lower() 
                    for keyword in ['error', 'exception', 'warning', 'critical', 'main']):
                importance_score = 6
            
            # Linhas não vazias têm importância básica
            elif line_stripped:
                importance_score = 1
            
            if importance_score > 0:
                important_lines.append((importance_score, i, line))
        
        # Ordenar por importância e selecionar as melhores
        important_lines.sort(key=lambda x: x[0], reverse=True)
        selected_lines = important_lines[:target_lines]
        
        # Reordenar por posição original
        selected_lines.sort(key=lambda x: x[1])
        
        # Construir resumo
        summary_lines = [line for _, _, line in selected_lines]
        
        # Adicionar indicadores de omissão
        final_summary = []
        prev_line_num = -1
        
        for _, line_num, line in selected_lines:
            if line_num > prev_line_num + 1:
                final_summary.append("    # ... (conteúdo omitido) ...")
            final_summary.append(line)
            prev_line_num = line_num
        
        return '\n'.join(final_summary)
    
    def _combine_preserved_and_summarized(self, preserved_elements: Dict[str, List[str]], 
                                        summarized_content: str,
                                        summary_config: SummaryConfig) -> str:
        """
        Combina elementos preservados com conteúdo sumarizado.
        
        Args:
            preserved_elements: Elementos importantes preservados.
            summarized_content: Conteúdo sumarizado.
            summary_config: Configuração de sumarização.
            
        Returns:
            str: Conteúdo final combinado.
        """
        combined_parts = []
        
        # Adicionar imports primeiro
        if preserved_elements.get('imports'):
            combined_parts.append("# === IMPORTS PRESERVADOS ===")
            combined_parts.extend(preserved_elements['imports'])
            combined_parts.append("")
        
        # Adicionar constantes
        if preserved_elements.get('constants'):
            combined_parts.append("# === CONSTANTES ===")
            combined_parts.extend(preserved_elements['constants'])
            combined_parts.append("")
        
        # Adicionar classes preservadas
        if preserved_elements.get('classes'):
            combined_parts.append("# === CLASSES PRESERVADAS ===")
            combined_parts.extend(preserved_elements['classes'])
            combined_parts.append("")
        
        # Adicionar funções preservadas
        if preserved_elements.get('functions'):
            combined_parts.append("# === FUNÇÕES PRESERVADAS ===")
            combined_parts.extend(preserved_elements['functions'])
            combined_parts.append("")
        
        # Adicionar blocos de código importantes
        if preserved_elements.get('code_blocks'):
            combined_parts.append("# === BLOCOS DE CÓDIGO IMPORTANTES ===")
            for block in preserved_elements['code_blocks'][:3]:  # Limitar a 3 blocos mais importantes
                if isinstance(block, dict):
                    combined_parts.append(f"# Bloco {block['type']} (importância: {block['importance']:.2f})")
                    combined_parts.append(block['content'])
                else:
                    combined_parts.append(str(block))
                combined_parts.append("")
        
        # Adicionar conteúdo sumarizado
        if summarized_content.strip():
            combined_parts.append("# === CONTEÚDO SUMARIZADO ===")
            combined_parts.append(summarized_content)
            combined_parts.append("")
        
        # Adicionar comentários importantes no final
        if preserved_elements.get('comments'):
            combined_parts.append("# === COMENTÁRIOS IMPORTANTES ===")
            combined_parts.extend(preserved_elements['comments'])
        
        return '\n'.join(combined_parts)


class ProcessingStrategyFactory:
    """Factory para criar estratégias de processamento baseadas no contexto."""
    
    def __init__(self, config: OptimizationConfig):
        self.config = config
        self.batch_processor = BatchProcessor(config)
        self.stream_processor = StreamProcessor(config)
        self.summary_processor = SummaryProcessor(config)
    
    def create_strategy(self, processing_type: ProcessingType):
        """
        Cria estratégia de processamento baseada no tipo.
        
        Args:
            processing_type: Tipo de processamento desejado.
            
        Returns:
            Processador apropriado.
        """
        if processing_type == ProcessingType.BATCH:
            return self.batch_processor
        elif processing_type == ProcessingType.STREAM:
            return self.stream_processor
        elif processing_type == ProcessingType.SUMMARY:
            return self.summary_processor
        else:
            # Fallback para processamento direto
            return None
    
    def get_recommended_strategy(self, data_context: DataContext) -> ProcessingType:
        """
        Recomenda estratégia baseada no contexto dos dados.
        
        Args:
            data_context: Contexto dos dados para processar.
            
        Returns:
            ProcessingType: Estratégia recomendada.
        """
        total_size = data_context.total_size
        num_files = len(data_context.files)
        
        # Lógica de decisão baseada em heurísticas
        if total_size > self.config.large_volume_threshold:
            if num_files == 1:
                # Arquivo único muito grande - usar streaming
                return ProcessingType.STREAM
            else:
                # Múltiplos arquivos grandes - usar sumarização
                return ProcessingType.SUMMARY
        elif total_size > self.config.medium_volume_threshold:
            if num_files > 10:
                # Muitos arquivos médios - usar lotes
                return ProcessingType.BATCH
            else:
                # Poucos arquivos médios - usar sumarização leve
                return ProcessingType.SUMMARY
        else:
            # Volume pequeno - processamento direto
            return ProcessingType.DIRECT
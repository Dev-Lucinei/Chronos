import sys
import os
from pathlib import Path
from textwrap import dedent

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from ..optimization.processing_strategies import ProcessingStrategy
from ..optimization.models import (
    DataContext, OptimizationConfig, ProcessingType,
    SummaryConfig, BatchConfig
)
from ..utils.ui_feedback import ui

def _get_single_file_report(file_path: str, source_code: str) -> str:
    """Gera um relatório de qualidade para um único arquivo."""
    prompt = f"""
    Você é um revisor de código sênior.
    Sua tarefa é analisar o código-fonte Python fornecido e gerar um relatório de qualidade conciso.

    No seu relatório, avalie os seguintes pontos:
    1.  **Legibilidade e Clareza:** O código é bem formatado e fácil de entender?
    2.  **Complexidade:** Existem funções ou lógicas excessivamente complexas?
    3.  **Boas Práticas:** O código segue as convenções da comunidade Python (PEP 8)?
    4.  **Sugestões de Refatoração:** Forneça exemplos específicos de como o código poderia ser melhorado.

    **Código-Fonte para Análise:**
    ---
    # Arquivo: {file_path}
    {source_code}
    ---
    """
    return call_gemini(dedent(prompt))

def analyze_code_quality(path_to_analyze: str) -> str:
    """
    Analisa qualidade de código usando estratégias inteligentes de processamento.
    """
    project_name = Path(path_to_analyze).name

    if not os.path.exists(path_to_analyze):
        return f"Erro: O caminho '{path_to_analyze}' não foi encontrado."

    # --- Lógica para Arquivo Único ---
    if os.path.isfile(path_to_analyze):
        ui.log(f"📄 Analisando arquivo único: {project_name}")
        try:
            source_code = Path(path_to_analyze).read_text(encoding="utf-8", errors="replace")
            # Para arquivos únicos muito grandes, usar estratégia de stream
            if len(source_code) > 300_000: # Usar um valor fixo ou do config
                config = OptimizationConfig() # Carregar config padrão
                return _analyze_large_single_file(project_name, source_code, config)
            else:
                with ui.progress("Analisando arquivo..."):
                    return _get_single_file_report(project_name, source_code)
        except Exception as e:
            return f"Erro ao ler o arquivo: {e}"

    # Configuração otimizada para análise de qualidade
    config = OptimizationConfig(
        small_volume_threshold=15_000,  # Mais conservador para análise detalhada
        medium_volume_threshold=75_000,
        large_volume_threshold=300_000,
        summary_compression_ratio=0.4,  # Menos compressão para preservar detalhes
        preserve_functions=True,
        preserve_imports=True,
        preserve_code_blocks=True
    )
    
    processing_strategy = ProcessingStrategy(config)

    # --- Lógica para Diretório (agora o único caso restante) ---
    if not os.path.isdir(path_to_analyze):
        return f"Erro: O caminho '{path_to_analyze}' não é um arquivo ou diretório válido."

    ui.log(f"🔍 Analisando projeto '{project_name}' com estratégias inteligentes...")
    
    found_files = get_project_files(path_to_analyze, file_extensions=['.py'])
    if not found_files:
        return f"Erro: Nenhum arquivo .py encontrado no diretório '{path_to_analyze}'."

    # Calcular métricas do projeto
    total_chars = 0
    file_types = {}
    
    for file_path in found_files:
        try:
            content = file_path.read_text(encoding="utf-8", errors="replace")
            total_chars += len(content)
            ext = file_path.suffix.lower()
            file_types[ext] = file_types.get(ext, 0) + 1
        except Exception as e:
            ui.log(f"⚠️ Ignorando arquivo {file_path}: {e}", level="warning")

    ui.log(f"📊 Projeto: {len(found_files)} arquivos, {total_chars:,} caracteres")

    # Criar contexto de dados
    data_context = DataContext(
        files=found_files,
        total_size=total_chars,
        file_types=file_types,
        estimated_tokens=total_chars // 4
    )

    # Selecionar estratégia automaticamente
    selected_strategy = processing_strategy.select_strategy(data_context)
    ui.log(f"🎯 Estratégia selecionada: {selected_strategy.value}", level="success")

    # Processar baseado na estratégia
    if selected_strategy == ProcessingType.DIRECT:
        return _analyze_small_project(found_files, path_to_analyze, project_name)
    elif selected_strategy == ProcessingType.BATCH:
        return _analyze_with_batch_strategy(found_files, path_to_analyze, project_name, config)
    elif selected_strategy == ProcessingType.SUMMARY:
        return _analyze_with_summary_strategy(found_files, path_to_analyze, project_name, config)
    else:
        # STREAM para múltiplos arquivos é tratado como BATCH neste contexto
        return _analyze_with_batch_strategy(found_files, path_to_analyze, project_name, config)


def _analyze_small_project(files: list, project_path: str, project_name: str) -> str:
    """Analisa projeto pequeno de uma vez."""
    ui.log("📝 Análise direta de projeto pequeno...")
    
    project_files = []
    with ui.progress("Lendo arquivos...", total=len(files)) as p:
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                relative_path = file_path.relative_to(project_path)
                project_files.append((str(relative_path), content))
                p.update(advance=1, description=f"Lendo {file_path.name}")
            except Exception as e:
                ui.log(f"⚠️ Erro ao ler {file_path}: {e}", level="warning")
    
    source_code = "\n---\n".join([f"# Arquivo: {path}\n\n{content}" for path, content in project_files])
    
    prompt = f"""
    Você é um revisor de código sênior e especialista em arquitetura de software.
    Analise este projeto Python e gere um relatório de qualidade holístico.

    **Estrutura da Análise:**
    1. **Visão Geral da Arquitetura:** Organização e responsabilidades dos componentes
    2. **Qualidade do Código:** Legibilidade, complexidade e consistência
    3. **Boas Práticas:** Conformidade com PEP 8 e padrões Python
    4. **Sugestões de Refatoração:** Melhorias específicas com exemplos

    **Código-Fonte do Projeto:**
    ---
    {source_code}
    ---
    """
    
    with ui.progress("Gerando relatório final..."):
        return call_gemini(dedent(prompt))


def _analyze_with_batch_strategy(files: list, project_path: str, project_name: str, config: OptimizationConfig) -> str:
    """Analisa projeto usando estratégia de lotes."""
    ui.log("📦 Análise em lotes otimizados...")
    
    # Criar lotes de arquivos
    batch_size = config.default_batch_size
    batches = [files[i:i + batch_size] for i in range(0, len(files), batch_size)]
    
    individual_reports = []
    
    with ui.progress("Processando lotes...", total=len(batches)) as p:
        for batch_num, batch in enumerate(batches, 1):
            p.update(description=f"Processando lote {batch_num}/{len(batches)} ({len(batch)} arquivos)...")
            
            for file_path in batch:
                try:
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    relative_path = file_path.relative_to(project_path)
                    report = _get_single_file_report(str(relative_path), content)
                    individual_reports.append(f"### 📄 {relative_path}\n\n{report}\n")
                except Exception as e:
                    ui.log(f"⚠️ Erro ao processar {file_path}: {e}", level="warning")
            
            p.update(advance=1)
    
    # Síntese final inteligente
    ui.log("🧠 Gerando síntese inteligente do projeto...")
    
    synthesis_prompt = f"""
    Você é um arquiteto de software sênior. Sintetize os relatórios de qualidade abaixo em uma análise holística.

    **Foque em:**
    1. **Padrões Arquiteturais:** Arquitetura geral e interações entre componentes
    2. **Consistência:** Padrões de código, nomeação e estrutura entre arquivos
    3. **Problemas Recorrentes:** Code smells e problemas que aparecem em múltiplos arquivos
    4. **Recomendações Estratégicas:** 3-5 melhorias de alto impacto para o projeto

    **Relatórios Individuais:**
    ---
    {chr(10).join(individual_reports)}
    ---
    """
    
    with ui.progress("Finalizando síntese..."):
        final_report = call_gemini(dedent(synthesis_prompt))
    return f"# 🎯 Relatório de Qualidade: {project_name}\n\n" + final_report


def _analyze_with_summary_strategy(files: list, project_path: str, project_name: str, config: OptimizationConfig) -> str:
    """Analisa projeto usando estratégia de sumarização inteligente."""
    ui.log("🧠 Análise com sumarização inteligente...")
    
    # Configuração específica para análise de qualidade
    summary_config = SummaryConfig(
        compression_ratio=0.4,  # Preservar mais detalhes
        preserve_functions=True,
        preserve_classes=True,
        preserve_imports=True,
        preserve_code_blocks=True
    )
    
    # Combinar todo o código
    combined_content = ""
    with ui.progress("Lendo e combinando arquivos...", total=len(files)) as p:
        for file_path in files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                relative_path = file_path.relative_to(project_path)
                combined_content += f"--- {relative_path} ---\n{content}\n\n"
                p.update(advance=1)
            except Exception as e:
                ui.log(f"⚠️ Erro ao ler {file_path}: {e}", level="warning")
    
    # Usar SummaryProcessor
    processing_strategy = ProcessingStrategy(config)
    with ui.progress("Processando sumário..."):
        result = processing_strategy.summary_processor.process_summary(combined_content, summary_config)
    
    # Análise de qualidade sobre o conteúdo sumarizado
    quality_prompt = f"""
    Você é um revisor de código sênior. Analise o projeto sumarizado abaixo e gere um relatório de qualidade.

    **Estrutura da Análise:**
    1. **Arquitetura e Organização:** Como o projeto está estruturado
    2. **Qualidade Geral:** Padrões de código e boas práticas observadas
    3. **Pontos de Atenção:** Áreas que precisam de melhoria
    4. **Recomendações:** Sugestões específicas de refatoração

    **Projeto Sumarizado:**
    ---
    {result.processed_content}
    ---
    
    **Métricas do Processamento:**
    - Tamanho original: {result.original_size:,} caracteres
    - Tamanho processado: {result.processed_size:,} caracteres
    - Taxa de compressão: {result.compression_ratio:.2%}
    """
    
    with ui.progress("Gerando relatório final..."):
        quality_analysis = call_gemini(dedent(quality_prompt))
    
    return f"""# 🎯 Relatório de Qualidade (Análise Inteligente): {project_name}

## 📊 Métricas de Processamento
- **Arquivos analisados:** {len(files)}
- **Tamanho original:** {result.original_size:,} caracteres
- **Conteúdo processado:** {result.processed_size:,} caracteres
- **Compressão aplicada:** {result.compression_ratio:.1%}
- **Tempo de processamento:** {result.processing_time:.2f}s

---

{quality_analysis}
"""


def _analyze_large_single_file(filename: str, content: str, config: OptimizationConfig) -> str:
    """Analisa arquivo único muito grande usando estratégia de stream."""
    ui.log(f"🌊 Análise em stream de arquivo grande ({len(content):,} chars)...")
    
    # Dividir em chunks para análise
    chunk_size = config.stream_chunk_size
    chunks = []
    
    for i in range(0, len(content), chunk_size):
        chunk = content[i:i + chunk_size]
        chunks.append(chunk)
    
    ui.log(f"📊 Arquivo dividido em {len(chunks)} chunks para análise...")
    
    # Analisar chunks importantes (primeiro, último e alguns do meio)
    important_chunks = []
    if len(chunks) > 0:
        important_chunks.append(("Início", chunks[0]))
    if len(chunks) > 2:
        mid_idx = len(chunks) // 2
        important_chunks.append(("Meio", chunks[mid_idx]))
    if len(chunks) > 1:
        important_chunks.append(("Final", chunks[-1]))
    
    chunk_analyses = []
    with ui.progress("Analisando chunks...", total=len(important_chunks)) as p:
        for section, chunk in important_chunks:
            analysis = _get_single_file_report(f"{filename} - {section}", chunk)
            chunk_analyses.append(f"### 📍 Análise da seção: {section}\n\n{analysis}\n")
            p.update(advance=1)
    
    # Síntese final
    synthesis_prompt = f"""
    Você é um revisor de código sênior. Analise as seções de um arquivo grande e gere um relatório consolidado.

    **Arquivo:** {filename} ({len(content):,} caracteres, {len(chunks)} chunks)

    **Foque em:**
    1. **Estrutura Geral:** Como o arquivo está organizado
    2. **Qualidade do Código:** Padrões observados nas diferentes seções
    3. **Complexidade:** Avaliação da complexidade geral
    4. **Recomendações:** Sugestões para melhorar a manutenibilidade

    **Análises das Seções:**
    ---
    {chr(10).join(chunk_analyses)}
    ---
    """
    
    with ui.progress("Gerando síntese final..."):
        final_analysis = call_gemini(dedent(synthesis_prompt))
    
    return f"""# 🎯 Relatório de Qualidade (Arquivo Grande): {filename}

## 📊 Métricas do Arquivo
- **Tamanho:** {len(content):,} caracteres
- **Chunks analisados:** {len(important_chunks)} de {len(chunks)} total
- **Estratégia:** Análise em stream com amostragem

---

{final_analysis}
"""

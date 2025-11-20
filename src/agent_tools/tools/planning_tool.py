"""
Ferramenta de planejamento otimizada com análise inteligente de contexto.
"""

from textwrap import dedent
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from ..utils.ui_feedback import ui

# Lazy imports para evitar importação circular
if TYPE_CHECKING:
    from ..optimization.data_volume_manager import DataVolumeManager
    from ..optimization.models import ProcessingType
    from ..core.view import ConsoleView

def create_action_plan(task_description: str = None, context_content: str = None, 
                      project_path: str = None) -> str:
    """
    Gera plano de ação usando análise inteligente de contexto.
    
    Args:
        task_description: Descrição da tarefa.
        context_content: Conteúdo de contexto adicional.
        project_path: Caminho do projeto para análise de código.
        
    Returns:
        String com resultado da criação do plano.
    """
    if not task_description and not context_content and not project_path:
        return "Erro: É necessário fornecer descrição da tarefa, contexto ou caminho do projeto."

    ui.log("📋 Gerando plano de ação com análise inteligente...")

    # Processar contexto usando estratégias otimizadas
    with ui.progress("Analisando contexto...") as p:
        processed_context = _process_planning_context(task_description, context_content, project_path)
        p.update(advance=1) # Indicate completion of this step

    prompt = f"""
    Você é um gerente de projetos de software de IA especializado em planejamento técnico.
    
    Crie um plano de ação detalhado e acionável baseado no contexto analisado.
    
    A saída DEVE ser EXCLUSIVAMENTE um documento YAML estruturado, sem texto adicional.

    **Estrutura YAML Obrigatória:**
    
    ```yaml
    project_plan:
      metadata:
        created_date: [data atual]
        complexity_level: [low/medium/high]
        estimated_duration: [estimativa em semanas]
        
      phases:
        - name: "Fase 1: [Nome da Fase]"
          description: "[Descrição da fase]"
          estimated_duration: "[duração estimada]"
          tasks:
            - id: "T1.1"
              description: "[Descrição clara e atômica da tarefa]"
              deliverable: "[Resultado esperado]"
              estimated_hours: [número]
              dependencies: []
              priority: [high/medium/low]
              
        - name: "Fase 2: [Nome da Fase]"
          # ... mais fases
    ```

    **Diretrizes:**
    - Tarefas devem ser específicas e executáveis
    - Incluir dependências realistas entre tarefas
    - Estimar horas de trabalho para cada tarefa
    - Organizar em fases lógicas de desenvolvimento
    - Considerar testes e validação em cada fase
    - Incluir tarefas de documentação quando apropriado

    **Contexto Analisado:**
    ---
    {processed_context}
    ---
    """

    try:
        # Gerar plano usando contexto processado
        with ui.progress("Gerando plano de ação...") as p:
            action_plan = call_gemini(dedent(prompt))
            p.update(advance=1) # Indicate completion of this step

        # Salvar plano
        output_filename = "action_plan.yaml"
        try:
            Path(output_filename).write_text(action_plan, encoding="utf-8")
            return f"""✅ Plano de ação gerado com sucesso!
📄 Arquivo salvo: {output_filename}
🧠 Contexto processado com estratégias inteligentes

---
{action_plan}"""
        except Exception as e:
            return f"Erro ao salvar plano: {e}\n\n---\n{action_plan}"

    except Exception as e:
        return f"Erro ao gerar plano de ação: {e}"


def create_technical_roadmap(project_path: str, goals: str = None, timeframe: str = "6 meses") -> str:
    """
    Cria roadmap técnico baseado na análise do projeto atual.
    
    Args:
        project_path: Caminho do projeto.
        goals: Objetivos específicos para o roadmap.
        timeframe: Prazo para o roadmap.
        
    Returns:
        String com roadmap técnico.
    """
    if not Path(project_path).exists():
        return f"Erro: Projeto não encontrado em '{project_path}'"

    ui.log(f"🗺️ Criando roadmap técnico para {timeframe}...")

    try:
        # Analisar projeto atual
        project_files = get_project_files(project_path, file_extensions=['.py'])
        if not project_files:
            return "Nenhum arquivo Python encontrado no projeto."

        # Processar código do projeto
        file_contents = []
        with ui.progress("Lendo arquivos do projeto...", total=len(project_files)) as p:
            for file_path in project_files:
                try:
                    relative_path = file_path.relative_to(project_path)
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    file_contents.append((str(relative_path), content))
                    p.update(advance=1)
                except Exception as e:
                    ui.log(f"⚠️ Erro ao ler {file_path}: {e}", level="warning")

        if not file_contents:
            return "Erro: Não foi possível ler arquivos do projeto."

        # Usar estratégia otimizada (importação dinâmica)
        from ..core.view import ConsoleView
        from ..optimization.data_volume_manager import DataVolumeManager
        from ..optimization.models import ProcessingType
        
        console_view = ConsoleView()
        volume_manager = DataVolumeManager(console_view)
        
        roadmap_config = {
            'compression_ratio': 0.4,
            'preserve_functions': True,
            'preserve_classes': True,
            'preserve_imports': True
        }
        
        with ui.progress("Processando conteúdo do projeto...") as p:
            processed_content = volume_manager.process_content_with_strategy(
                file_contents, ProcessingType.SUMMARY, roadmap_config
            )
            p.update(advance=1) # Indicate completion of this step

        # Gerar roadmap
        with ui.progress("Gerando roadmap técnico...") as p:
            roadmap = _generate_technical_roadmap(
                processed_content, Path(project_path).name, goals, timeframe
            )
            p.update(advance=1) # Indicate completion of this step

        # Salvar roadmap
        output_path = Path(project_path) / "TECHNICAL_ROADMAP.md"
        try:
            output_path.write_text(roadmap, encoding="utf-8")
            return f"✅ Roadmap técnico criado: {output_path}"
        except Exception as e:
            return f"Erro ao salvar roadmap: {e}\n\n---\n{roadmap}"

    except Exception as e:
        return f"Erro ao criar roadmap: {e}"


def estimate_project_complexity(project_path: str) -> str:
    """
    Estima a complexidade de um projeto para planejamento.
    
    Args:
        project_path: Caminho do projeto.
        
    Returns:
        String com análise de complexidade.
    """
    if not Path(project_path).exists():
        return f"Erro: Projeto não encontrado em '{project_path}'"

    ui.log("🔍 Analisando complexidade do projeto...")

    try:
        project_files = get_project_files(project_path, file_extensions=['.py'])
        if not project_files:
            return "Nenhum arquivo Python encontrado."

        # Métricas básicas
        total_files = len(project_files)
        total_lines = 0
        total_chars = 0
        
        with ui.progress("Calculando métricas...", total=len(project_files)) as p:
            for file_path in project_files:
                try:
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    total_lines += len(content.split('\n'))
                    total_chars += len(content)
                    p.update(advance=1)
                except Exception:
                    continue

        # Processar amostra para análise qualitativa
        sample_files = project_files[:5]  # Primeiros 5 arquivos
        file_contents = []
        
        for file_path in sample_files:
            try:
                relative_path = file_path.relative_to(project_path)
                content = file_path.read_text(encoding="utf-8", errors="replace")
                file_contents.append((str(relative_path), content))
            except Exception:
                continue

        if file_contents:
            # Importação dinâmica
            from ..core.view import ConsoleView
            from ..optimization.data_volume_manager import DataVolumeManager
            from ..optimization.models import ProcessingType
            
            console_view = ConsoleView()
            volume_manager = DataVolumeManager(console_view)
            
            with ui.progress("Analisando amostra de código...") as p:
                processed_sample = volume_manager.process_content_with_strategy(
                    file_contents, ProcessingType.SUMMARY, {
                        'compression_ratio': 0.3,
                        'preserve_functions': True,
                        'preserve_classes': True
                    }
                )
                p.update(advance=1) # Indicate completion of this step
        else:
            processed_sample = "Não foi possível processar amostra do código."

        # Gerar análise de complexidade
        with ui.progress("Gerando relatório de complexidade...") as p:
            complexity_analysis = _generate_complexity_analysis(
                Path(project_path).name, total_files, total_lines, total_chars, processed_sample
            )
            p.update(advance=1) # Indicate completion of this step

        return complexity_analysis

    except Exception as e:
        return f"Erro ao analisar complexidade: {e}"


def _process_planning_context(task_description: Optional[str], 
                            context_content: Optional[str],
                            project_path: Optional[str]) -> str:
    """
    Processa contexto para planejamento usando estratégias otimizadas.
    
    Args:
        task_description: Descrição da tarefa.
        context_content: Contexto adicional.
        project_path: Caminho do projeto.
        
    Returns:
        String com contexto processado.
    """
    context_parts = []
    
    if task_description:
        context_parts.append(f"## 🎯 Descrição da Tarefa\n{task_description}")
    
    if context_content:
        context_parts.append(f"## 📄 Contexto Adicional\n{context_content}")
    
    # Analisar projeto se fornecido
    if project_path and Path(project_path).exists():
        try:
            project_files = get_project_files(project_path, file_extensions=['.py'])
            if project_files:
                file_contents = []
                for file_path in project_files[:8]:  # Limitar para planejamento
                    try:
                        relative_path = file_path.relative_to(project_path)
                        content = file_path.read_text(encoding="utf-8", errors="replace")
                        file_contents.append((str(relative_path), content))
                    except Exception:
                        continue
                
                if file_contents:
                    # Importação dinâmica
                    from ..core.view import ConsoleView
                    from ..optimization.data_volume_manager import DataVolumeManager
                    from ..optimization.models import ProcessingType
                    
                    console_view = ConsoleView()
                    volume_manager = DataVolumeManager(console_view)
                    
                    processed_code = volume_manager.process_content_with_strategy(
                        file_contents, ProcessingType.SUMMARY, {
                            'compression_ratio': 0.4,
                            'preserve_functions': True,
                            'preserve_classes': True,
                            'preserve_imports': True
                        }
                    )
                    
                    context_parts.append(f"## 💻 Análise do Projeto Atual\n{processed_code}")
        except Exception as e:
            context_parts.append(f"## ⚠️ Erro na Análise do Projeto\n{str(e)}")
    
    return "\n\n".join(context_parts) if context_parts else "Contexto limitado fornecido."


def _generate_technical_roadmap(processed_content: str, project_name: str, 
                              goals: Optional[str], timeframe: str) -> str:
    """
    Gera roadmap técnico detalhado.
    
    Args:
        processed_content: Conteúdo processado do projeto.
        project_name: Nome do projeto.
        goals: Objetivos específicos.
        timeframe: Prazo do roadmap.
        
    Returns:
        String com roadmap em Markdown.
    """
    prompt = f"""
    Você é um CTO experiente criando um roadmap técnico estratégico.
    
    Crie um roadmap técnico para o projeto "{project_name}" com prazo de {timeframe}.

    **Estrutura do Roadmap:**
    
    # 🗺️ Roadmap Técnico - {project_name}
    
    ## 🎯 Objetivos Estratégicos
    [Objetivos principais para o período]
    
    ## 📊 Situação Atual
    [Análise do estado atual do projeto]
    
    ## 🚀 Marcos Principais
    
    ### Q1 - Fundação
    - **Objetivo:** [objetivo do trimestre]
    - **Entregas:**
      - [ ] Entrega 1
      - [ ] Entrega 2
    
    ### Q2 - Desenvolvimento
    - **Objetivo:** [objetivo do trimestre]
    - **Entregas:**
      - [ ] Entrega 1
      - [ ] Entrega 2
    
    ## 🔧 Melhorias Técnicas
    [Refatorações e otimizações planejadas]
    
    ## 📈 Métricas de Sucesso
    [Como medir o progresso]
    
    ## ⚠️ Riscos e Mitigações
    [Principais riscos identificados]

    **Objetivos Específicos:**
    {goals or "Melhorar qualidade, performance e manutenibilidade do código"}

    **Análise do Projeto:**
    ---
    {processed_content}
    ---
    """

    return call_gemini(dedent(prompt))


def _generate_complexity_analysis(project_name: str, total_files: int, total_lines: int, 
                                total_chars: int, processed_sample: str) -> str:
    """
    Gera análise de complexidade do projeto.
    
    Args:
        project_name: Nome do projeto.
        total_files: Total de arquivos.
        total_lines: Total de linhas.
        total_chars: Total de caracteres.
        processed_sample: Amostra processada do código.
        
    Returns:
        String com análise de complexidade.
    """
    # Calcular métricas de complexidade
    if total_files == 0:
        complexity_level = "unknown"
    elif total_files < 10 and total_lines < 1000:
        complexity_level = "low"
    elif total_files < 50 and total_lines < 10000:
        complexity_level = "medium"
    else:
        complexity_level = "high"

    prompt = f"""
    Você é um analista de software sênior especializado em estimativas de projeto.
    
    Analise a complexidade do projeto "{project_name}" e forneça estimativas de planejamento.

    **Estrutura da Análise:**
    
    # 📊 Análise de Complexidade - {project_name}
    
    ## 📈 Métricas Quantitativas
    - **Arquivos:** {total_files}
    - **Linhas de código:** {total_lines:,}
    - **Tamanho:** {total_chars:,} caracteres
    - **Complexidade estimada:** {complexity_level.upper()}
    
    ## 🔍 Análise Qualitativa
    [Baseado na amostra de código analisada]
    
    ## ⏱️ Estimativas de Tempo
    - **Desenvolvimento de features:** [estimativa]
    - **Refatoração:** [estimativa]
    - **Testes:** [estimativa]
    - **Documentação:** [estimativa]
    
    ## 👥 Recursos Recomendados
    [Tamanho e perfil da equipe recomendada]
    
    ## 🎯 Recomendações de Planejamento
    [Sugestões específicas para o planejamento]
    
    ## ⚠️ Fatores de Risco
    [Aspectos que podem impactar o cronograma]

    **Amostra de Código Analisada:**
    ---
    {processed_sample}
    ---
    """

    return call_gemini(dedent(prompt))
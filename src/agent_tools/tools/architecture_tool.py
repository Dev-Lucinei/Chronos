"""
Ferramenta de arquitetura otimizada com análise inteligente de contexto.
"""

from textwrap import dedent
from pathlib import Path
from typing import Optional

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from ..core.view import ConsoleView

# Importação lazy para evitar problemas de inicialização
def get_data_volume_manager():
    try:
        from ..optimization.data_volume_manager import DataVolumeManager
        from ..optimization.models import ProcessingType
        return DataVolumeManager, ProcessingType
    except ImportError as e:
        # Fallback se houver problemas de importação
        return None, None

def propose_architecture(requirements_spec: str = None, context_content: str = None, 
                        project_path: str = None) -> str:
    """
    Propõe arquitetura usando análise inteligente de contexto e requisitos.
    
    Args:
        requirements_spec: Especificação de requisitos em YAML.
        context_content: Conteúdo de contexto adicional.
        project_path: Caminho para projeto existente (para análise de código).
        
    Returns:
        String com proposta de arquitetura em Markdown.
    """
    if not requirements_spec and not context_content and not project_path:
        return "Erro: É necessário fornecer requisitos, contexto ou caminho do projeto."

    # Processar contexto usando estratégias otimizadas
    processed_context = _process_architecture_context(
        requirements_spec, context_content, project_path
    )

    prompt = f"""
    Você é um arquiteto de software sênior especializado em design de sistemas.
    
    Projete uma arquitetura de alto nível baseada no contexto analisado.

    **Estrutura da Proposta:**
    
    # 🏗️ Proposta de Arquitetura
    
    ## 🎯 Visão Geral
    [Tipo de arquitetura escolhida e justificativa]
    
    ## 📊 Análise do Contexto
    [Resumo dos requisitos e restrições identificadas]
    
    ## 🏛️ Arquitetura Proposta
    [Descrição detalhada da arquitetura]
    
    ## 📐 Diagrama de Componentes
    ```mermaid
    graph TD
        [Diagrama usando sintaxe Mermaid]
    ```
    
    ## 🔧 Componentes Principais
    [Descrição de cada componente e suas responsabilidades]
    
    ## 🔄 Fluxos de Dados
    [Como os dados fluem entre componentes]
    
    ## 📋 Decisões Arquiteturais
    [Principais decisões e trade-offs]
    
    ## 🚀 Estratégia de Implementação
    [Fases de implementação recomendadas]

    **Contexto Analisado:**
    ---
    {processed_context}
    ---
    """

    architecture_proposal = call_gemini(dedent(prompt))
    return architecture_proposal


def analyze_existing_architecture(project_path: str) -> str:
    """
    Analisa a arquitetura de um projeto existente.
    
    Args:
        project_path: Caminho para o projeto.
        
    Returns:
        String com análise da arquitetura atual.
    """
    if not Path(project_path).exists():
        return f"Erro: Caminho '{project_path}' não encontrado."

    print(f"🔍 Analisando arquitetura do projeto: {Path(project_path).name}")

    try:
        # Obter arquivos do projeto
        project_files = get_project_files(project_path, file_extensions=['.py'])
        if not project_files:
            return "Nenhum arquivo Python encontrado no projeto."

        # Preparar conteúdo para análise
        file_contents = []
        for file_path in project_files:
            try:
                relative_path = file_path.relative_to(project_path)
                content = file_path.read_text(encoding="utf-8", errors="replace")
                file_contents.append((str(relative_path), content))
            except Exception as e:
                print(f"⚠️ Erro ao ler {file_path}: {e}")

        if not file_contents:
            return "Erro: Não foi possível ler arquivos do projeto."

        # Usar estratégia otimizada para análise arquitetural
        console_view = ConsoleView()
        DataVolumeManager, ProcessingType = get_data_volume_manager()
        
        if DataVolumeManager is None:
            # Fallback simples se não conseguir importar
            return _simple_context_processing(requirements_spec, context_content, project_path)
        
        volume_manager = DataVolumeManager(console_view)
        
        # Configuração para análise arquitetural
        arch_config = {
            'compression_ratio': 0.4,  # Preservar estrutura
            'preserve_functions': True,
            'preserve_classes': True,
            'preserve_imports': True,
            'preserve_code_blocks': True
        }
        
        processed_content = volume_manager.process_content_with_strategy(
            file_contents, ProcessingType.SUMMARY, arch_config
        )

        # Gerar análise arquitetural
        analysis = _generate_architecture_analysis(processed_content, Path(project_path).name)
        return analysis

    except Exception as e:
        return f"Erro ao analisar arquitetura: {e}"


def _process_architecture_context(requirements_spec: Optional[str], 
                                context_content: Optional[str],
                                project_path: Optional[str]) -> str:
    """
    Processa todo o contexto disponível para análise arquitetural.
    
    Args:
        requirements_spec: Especificação de requisitos.
        context_content: Conteúdo de contexto.
        project_path: Caminho do projeto.
        
    Returns:
        String com contexto processado.
    """
    context_parts = []
    
    # Adicionar requisitos
    if requirements_spec:
        context_parts.append(f"## 📋 Especificação de Requisitos\n{requirements_spec}")
    
    # Adicionar contexto adicional
    if context_content:
        context_parts.append(f"## 📄 Contexto Adicional\n{context_content}")
    
    # Processar código do projeto se fornecido
    if project_path and Path(project_path).exists():
        try:
            project_files = get_project_files(project_path, file_extensions=['.py'])
            if project_files:
                file_contents = []
                for file_path in project_files[:10]:  # Limitar a 10 arquivos principais
                    try:
                        relative_path = file_path.relative_to(project_path)
                        content = file_path.read_text(encoding="utf-8", errors="replace")
                        file_contents.append((str(relative_path), content))
                    except Exception:
                        continue
                
                if file_contents:
                    # Usar estratégia otimizada
                    console_view = ConsoleView()
                    DataVolumeManager, ProcessingType = get_data_volume_manager()
                    
                    if DataVolumeManager is None:
                        # Fallback simples
                        processed_code = "\n".join([f"# {file}\n{content[:1000]}..." 
                                                  for file, content in files_content[:5]])
                    else:
                        volume_manager = DataVolumeManager(console_view)
                    
                    processed_code = volume_manager.process_content_with_strategy(
                        file_contents, ProcessingType.SUMMARY, {
                            'compression_ratio': 0.3,
                            'preserve_functions': True,
                            'preserve_classes': True,
                            'preserve_imports': True
                        }
                    )
                    
                    context_parts.append(f"## 💻 Análise do Código Existente\n{processed_code}")
        except Exception as e:
            context_parts.append(f"## ⚠️ Erro ao Analisar Projeto\n{str(e)}")
    
    return "\n\n".join(context_parts) if context_parts else "Contexto limitado fornecido."


def _generate_architecture_analysis(processed_content: str, project_name: str) -> str:
    """
    Gera análise detalhada da arquitetura atual.
    
    Args:
        processed_content: Conteúdo processado do projeto.
        project_name: Nome do projeto.
        
    Returns:
        String com análise da arquitetura.
    """
    prompt = f"""
    Você é um arquiteto de software sênior especializado em análise de sistemas.
    
    Analise a arquitetura do projeto "{project_name}" baseado no código fornecido.

    **Estrutura da Análise:**
    
    # 🔍 Análise Arquitetural - {project_name}
    
    ## 📊 Visão Geral
    [Resumo da arquitetura identificada]
    
    ## 🏗️ Padrões Arquiteturais
    [Padrões de design identificados]
    
    ## 📦 Estrutura de Componentes
    [Organização dos módulos e componentes]
    
    ## 🔄 Dependências e Acoplamento
    [Análise das dependências entre componentes]
    
    ## ✅ Pontos Fortes
    [Aspectos positivos da arquitetura atual]
    
    ## ⚠️ Pontos de Atenção
    [Áreas que podem ser melhoradas]
    
    ## 📐 Diagrama da Arquitetura Atual
    ```mermaid
    graph TD
        [Representação da arquitetura atual]
    ```
    
    ## 💡 Recomendações Iniciais
    [Sugestões de melhoria de alto nível]

    **Código Analisado:**
    ---
    {processed_content}
    ---
    """

    return call_gemini(dedent(prompt))

def _simple_context_processing(requirements_spec: str = None, context_content: str = None, 
                              project_path: str = None) -> str:
    """
    Processamento simples de contexto quando DataVolumeManager não está disponível.
    """
    context_parts = []
    
    if requirements_spec:
        context_parts.append(f"## 📋 Requisitos\n{requirements_spec}")
    
    if context_content:
        context_parts.append(f"## 📄 Contexto Adicional\n{context_content}")
    
    if project_path:
        try:
            project_files = get_project_files(project_path)
            if project_files:
                # Processamento simples - apenas os primeiros arquivos
                sample_files = project_files[:5]
                context_parts.append(f"## 💻 Estrutura do Projeto\n")
                context_parts.append(f"Arquivos encontrados: {len(project_files)}")
                context_parts.append(f"Amostra: {', '.join(sample_files)}")
        except Exception as e:
            context_parts.append(f"## ⚠️ Erro ao Analisar Projeto\n{str(e)}")
    
    return "\n\n".join(context_parts) if context_parts else "Contexto limitado fornecido."
"""
Ferramenta de documentação otimizada com estratégias inteligentes de processamento.
"""

from pathlib import Path
from textwrap import dedent
from typing import List, Tuple, Dict, Any

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from ..optimization.data_volume_manager import DataVolumeManager
from ..optimization.models import ProcessingType, SummaryConfig
from ..core.view import ConsoleView
from ..utils.ui_feedback import ui
from ..utils.ast_analyzer import extract_code_structure

def generate_project_documentation(project_path: str) -> str:
    """
    Gera documentação de projeto usando estratégias inteligentes de processamento.
    
    Args:
        project_path: Caminho para o diretório do projeto.
        
    Returns:
        String com mensagem de sucesso ou erro.
    """
    try:
        files_to_document = get_project_files(project_path, file_extensions=['.py'])
        if not files_to_document:
            return "Nenhum arquivo .py encontrado no diretório especificado."

        ui.log(f"Gerando documentação para {len(files_to_document)} arquivos...")

        # Preparar conteúdo dos arquivos com progress bar
        file_contents = []
        total_size = 0
        
        with ui.progress("Carregando arquivos...", total=len(files_to_document)) as pb:
            for idx, file_path in enumerate(files_to_document):
                try:
                    relative_path = file_path.relative_to(Path(project_path).parent)
                except ValueError:
                    relative_path = file_path
                
                try:
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    file_contents.append((str(relative_path).replace('\\', '/'), content))
                    total_size += len(content)
                    pb.update(advance=1, description=f"Lendo {file_path.name}")
                except Exception as e:
                    ui.log(f"Erro ao ler {file_path}: {e}", level="warning")
                    continue

        if not file_contents:
            return "Erro: Não foi possível ler nenhum arquivo do projeto."

        ui.log(f"📊 Total de conteúdo: {total_size:,} caracteres")

        # Usar DataVolumeManager otimizado
        console_view = ConsoleView()
        volume_manager = DataVolumeManager(view=console_view)
        
        # Configurar para documentação (preservar estruturas importantes)
        doc_config = {
            'compression_ratio': 0.5,  # Compressão moderada para documentação
            'preserve_functions': True,
            'preserve_classes': True,
            'preserve_imports': True,
            'preserve_code_blocks': True
        }
        
        # Processar conteúdo com estratégia otimizada
        with ui.progress("Processando conteúdo..."):
            processed_content = volume_manager.process_content_with_strategy(
                file_contents, ProcessingType.SUMMARY, doc_config
            )

        # Gerar documentação usando o conteúdo processado
        with ui.progress("Gerando documentação com IA..."):
            documentation = _generate_documentation_from_processed_content(
                processed_content, Path(project_path).name
            )

        # Salvar documentação
        output_path = Path(project_path) / "README_gerado.md"
        try:
            output_path.write_text(documentation, encoding="utf-8")
            success_message = (
                f"✅ Documentação gerada com sucesso!\n"
                f"📄 Arquivo salvo: {str(output_path).replace('\\', '/')}\n"
                f"📊 Processamento: {total_size:,} → {len(processed_content):,} caracteres"
            )
            return success_message
        except Exception as e:
            return f"Erro ao salvar o arquivo de documentação: {e}"

    except Exception as e:
        return f"Erro ao processar arquivos do projeto: {e}"


def _generate_documentation_from_processed_content(processed_content: str, project_name: str) -> str:
    """
    Gera documentação a partir do conteúdo processado.
    
    Args:
        processed_content: Conteúdo já processado pelas estratégias de otimização.
        project_name: Nome do projeto.
        
    Returns:
        String com a documentação em Markdown.
    """
    prompt = f"""
    Você é um escritor técnico de software sênior especializado em documentação de projetos Python.
    
    Gere uma documentação abrangente em Markdown para o projeto "{project_name}" baseada no conteúdo processado fornecido.

    **Estrutura Obrigatória:**
    
    # {project_name}
    
    ## 🎯 Visão Geral
    [Parágrafo descrevendo o propósito e funcionalidade principal]
    
    ## 🏗️ Arquitetura
    [Como os componentes interagem? Qual a filosofia do projeto?]
    
    ## 📦 Componentes Principais
    [Seção para cada módulo/ferramenta importante, explicando propósito e uso]
    
    ## 🚀 Como Começar
    [Instruções de instalação e configuração]
    
    ## 📋 Uso
    [Exemplos práticos de como usar as ferramentas]
    
    ## 🔧 Configuração
    [Configurações importantes e personalizações]

    **Diretrizes:**
    - Use emojis para tornar a documentação mais visual
    - Inclua exemplos de código quando apropriado
    - Seja claro e conciso
    - Foque na usabilidade prática
    - Organize a informação de forma lógica

    **Conteúdo Processado do Projeto:**
    ---
    {processed_content}
    ---
    """

    return call_gemini(dedent(prompt))


def generate_api_documentation(project_path: str, focus_on_apis: bool = True) -> str:
    """
    Gera documentação focada em APIs e interfaces públicas.
    
    Args:
        project_path: Caminho para o diretório do projeto.
        focus_on_apis: Se deve focar apenas em APIs públicas.
        
    Returns:
        String com mensagem de sucesso ou erro.
    """
    try:
        files_to_document = get_project_files(project_path, file_extensions=['.py'])
        if not files_to_document:
            return "Nenhum arquivo .py encontrado no diretório especificado."

        ui.log(f"🔌 Gerando documentação de API para {len(files_to_document)} arquivos...")

        # Preparar conteúdo focado em APIs
        file_contents = []
        with ui.progress("Extraindo APIs com AST...", total=len(files_to_document)) as pb:
            for file_path in files_to_document:
                try:
                    relative_path = file_path.relative_to(Path(project_path).parent)
                except ValueError:
                    relative_path = file_path
                
                try:
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    
                    # Filtrar apenas funções e classes públicas se solicitado
                    if focus_on_apis:
                        content = _extract_public_apis(content)
                    
                    if content.strip():  # Só adicionar se há conteúdo relevante
                        file_contents.append((str(relative_path).replace('\\', '/'), content))
                    
                    pb.update(advance=1)
                except Exception as e:
                    ui.log(f"⚠️ Erro ao ler {file_path}: {e}", level="warning")
                    continue

        if not file_contents:
            return "Erro: Não foi possível extrair APIs do projeto."

        # Usar estratégia otimizada para APIs
        console_view = ConsoleView()
        volume_manager = DataVolumeManager(console_view)
        
        # Configuração específica para documentação de API
        api_config = {
            'compression_ratio': 0.3,  # Menos compressão para preservar detalhes de API
            'preserve_functions': True,
            'preserve_classes': True,
            'preserve_imports': True,
            'preserve_code_blocks': False  # Focar em assinaturas, não implementação
        }
        
        with ui.progress("Processando estrutura da API..."):
            processed_content = volume_manager.process_content_with_strategy(
                file_contents, ProcessingType.SUMMARY, api_config
            )

        # Gerar documentação de API
        with ui.progress("Gerando referência de API..."):
            api_documentation = _generate_api_documentation_from_content(
                processed_content, Path(project_path).name
            )

        # Salvar documentação de API
        output_path = Path(project_path) / "API_REFERENCE.md"
        try:
            output_path.write_text(api_documentation, encoding="utf-8")
            return f"✅ Documentação de API gerada: {str(output_path).replace('\\', '/')}"
        except Exception as e:
            return f"Erro ao salvar documentação de API: {e}"

    except Exception as e:
        return f"Erro ao gerar documentação de API: {e}"


def _extract_public_apis(content: str) -> str:
    """
    Extrai apenas APIs públicas usando AST.
    
    Args:
        content: Conteúdo do arquivo.
        
    Returns:
        String formatada com assinaturas e docstrings.
    """
    try:
        structure = extract_code_structure(content)
        if "error" in structure:
            return f"# Erro ao analisar arquivo: {structure['error']}"
        
        return _format_ast_to_string(structure)
    except Exception as e:
        return f"# Erro na extração AST: {str(e)}"

def _format_ast_to_string(structure: Dict[str, Any]) -> str:
    """Converte estrutura AST em string formatada para documentação."""
    lines = []
    
    # Docstring do módulo
    if structure.get('docstring'):
        lines.append(f'"""{structure["docstring"]}"""\n')
    
    # Imports (opcional, pode ser útil para contexto)
    # for imp in structure.get('imports', []):
    #     lines.append(imp)
    # if structure.get('imports'):
    #     lines.append("")

    # Classes
    for cls in structure.get('classes', []):
        # Ignorar classes privadas
        if cls['name'].startswith('_'):
            continue

        decorators = [f"@{d}" for d in cls['decorators']]
        lines.extend(decorators)
        
        bases = f"({', '.join(cls['bases'])})" if cls['bases'] else ""
        lines.append(f"class {cls['name']}{bases}:")
        
        if cls['docstring']:
            lines.append(f'    """{cls["docstring"]}"""')
        
        # Métodos
        has_methods = False
        for method in cls['methods']:
            # Ignorar métodos privados, exceto __init__ se quiser
            if method['name'].startswith('_') and method['name'] != '__init__':
                continue
                
            has_methods = True
            decorators = [f"    @{d}" for d in method['decorators']]
            lines.extend(decorators)
            
            args = ", ".join(method['args'])
            ret = f" -> {method['returns']}" if method['returns'] else ""
            lines.append(f"    def {method['name']}({args}){ret}:")
            
            if method['docstring']:
                lines.append(f'        """{method["docstring"]}"""')
            lines.append("        ...")
            lines.append("")
            
        if not has_methods:
            lines.append("    ...")
        lines.append("")

    # Funções
    for func in structure.get('functions', []):
        # Ignorar funções privadas
        if func['name'].startswith('_'):
            continue
            
        decorators = [f"@{d}" for d in func['decorators']]
        lines.extend(decorators)
        
        args = ", ".join(func['args'])
        ret = f" -> {func['returns']}" if func['returns'] else ""
        lines.append(f"def {func['name']}({args}){ret}:")
        
        if func['docstring']:
            lines.append(f'    """{func["docstring"]}"""')
        lines.append("    ...")
        lines.append("")

    return "\n".join(lines)


def _generate_api_documentation_from_content(processed_content: str, project_name: str) -> str:
    """
    Gera documentação de API a partir do conteúdo processado.
    
    Args:
        processed_content: Conteúdo processado das APIs.
        project_name: Nome do projeto.
        
    Returns:
        String com documentação de API em Markdown.
    """
    prompt = f"""
    Você é um especialista em documentação de APIs Python.
    
    Gere uma referência completa de API em Markdown para o projeto "{project_name}".

    **Estrutura da Documentação:**
    
    # 🔌 API Reference - {project_name}
    
    ## 📋 Índice
    [Lista de módulos e suas principais funções/classes]
    
    ## 📦 Módulos
    
    ### [Nome do Módulo]
    [Descrição do módulo]
    
    #### Classes
    - **ClassName**: Descrição breve
      - `method_name(params)`: Descrição do método
    
    #### Funções
    - **function_name(params)**: Descrição e uso
    
    ## 💡 Exemplos de Uso
    [Exemplos práticos de como usar as APIs]

    **Diretrizes:**
    - Documente todas as funções e classes públicas
    - Inclua parâmetros e tipos de retorno quando possível
    - Adicione exemplos de uso para APIs principais
    - Use formatação clara e consistente
    - Organize por módulos/arquivos

    **Conteúdo da API (Extraído via AST):**
    ---
    {processed_content}
    ---
    """

    return call_gemini(dedent(prompt))
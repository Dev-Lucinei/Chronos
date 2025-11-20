"""
Ferramenta otimizada para Análise de Impacto Sistêmico com processamento inteligente.

Analisa requisitos em relação ao código-fonte usando estratégias otimizadas
para identificar componentes afetados, estimar riscos e propor testes.
"""

import json
from textwrap import dedent
from typing import Dict, Any, Optional
from pathlib import Path

from ..api.gemini_api import call_gemini
from ..utils.utils import get_project_files
from ..optimization.data_volume_manager import DataVolumeManager
from ..optimization.models import ProcessingType
from ..core.view import ConsoleView

def analyze_impact(requirements_content: str, codebase_context: str = None, 
                  project_path: str = None) -> Dict[str, Any]:
    """
    Analisa impacto de requisitos usando processamento inteligente de contexto.

    Args:
        requirements_content: Documento de requisitos em Markdown.
        codebase_context: Contexto de código-fonte (opcional).
        project_path: Caminho do projeto para análise automática (opcional).

    Returns:
        Dicionário estruturado com análise de impacto.
    """
    if not requirements_content:
        raise ValueError("O conteúdo dos requisitos não pode ser vazio.")

    print("🔍 Iniciando análise de impacto com processamento inteligente...")

    # Processar contexto do código usando estratégias otimizadas
    processed_codebase = _process_codebase_context(codebase_context, project_path)

    prompt = dedent(f"""
        Você é um Arquiteto de Software Sênior especializado em Análise de Impacto Sistêmico.
        
        Analise os requisitos fornecidos e o contexto do código-fonte processado para prever 
        o impacto das mudanças no sistema.

        **Instruções:**
        1. Identifique componentes **diretamente impactados** (criação/modificação)
        2. Identifique componentes **indiretamente impactados** (dependências, testes)
        3. Estime o **nível de risco** (low/medium/high) baseado na complexidade
        4. Proponha **estratégia de teste** específica para validar as mudanças
        5. Identifique **dependências críticas** que podem ser afetadas

        **Formato da Saída:**
        Responda APENAS com um objeto JSON válido seguindo este schema:
        {{
          "direct_impact": ["caminho/arquivo1.py", "modulo/componente.py"],
          "indirect_impact": ["tests/test_arquivo1.py", "docs/api.md"],
          "risk_level": "low|medium|high",
          "risk_factors": ["fator1", "fator2"],
          "testing_strategy": "Descrição detalhada da estratégia de teste",
          "critical_dependencies": ["dependencia1", "dependencia2"],
          "estimated_effort_hours": 24,
          "implementation_phases": ["fase1", "fase2"],
          "rollback_strategy": "Estratégia de rollback em caso de problemas"
        }}

        **Requisitos para Análise:**
        ---
        {requirements_content}
        ---

        **Contexto do Código-Fonte Processado:**
        ---
        {processed_codebase}
        ---
    """)

    try:
        response_text = call_gemini(prompt)
        
        # Tentar parsear JSON
        try:
            # Limpar resposta se estiver envolvida em blocos de código markdown
            cleaned_response = response_text.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]  # Remove ```json
            if cleaned_response.startswith('```'):
                cleaned_response = cleaned_response[3:]   # Remove ```
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]  # Remove ``` final
            
            cleaned_response = cleaned_response.strip()
            
            result = json.loads(cleaned_response)
            
            # Validar estrutura básica
            required_fields = ["direct_impact", "indirect_impact", "risk_level", "testing_strategy"]
            for field in required_fields:
                if field not in result:
                    result[field] = _get_default_value(field)
            
            print(f"✅ Análise concluída - Risco: {result.get('risk_level', 'unknown').upper()}")
            return result
            
        except json.JSONDecodeError:
            # Fallback: extrair informações da resposta em texto
            print("⚠️ Resposta não é JSON válido, extraindo informações...")
            return _extract_impact_from_text(response_text)
            
    except Exception as e:
        raise RuntimeError(f"Erro ao chamar API para análise de impacto: {e}") from e


def analyze_impact_from_project(requirements_content: str, project_path: str) -> Dict[str, Any]:
    """
    Analisa impacto usando análise completa do projeto.
    
    Args:
        requirements_content: Conteúdo dos requisitos.
        project_path: Caminho do projeto.
        
    Returns:
        Dicionário com análise de impacto detalhada.
    """
    if not Path(project_path).exists():
        raise ValueError(f"Projeto não encontrado: {project_path}")

    print(f"🔍 Analisando impacto no projeto: {Path(project_path).name}")

    # Analisar estrutura do projeto
    project_structure = _analyze_project_structure(project_path)
    
    # Processar código do projeto
    processed_code = _process_project_code(project_path)
    
    # Combinar contextos
    combined_context = f"""
## 📁 Estrutura do Projeto
{project_structure}

## 💻 Código Processado
{processed_code}
"""

    # Executar análise de impacto
    impact_analysis = analyze_impact(requirements_content, combined_context)
    
    # Enriquecer com informações específicas do projeto
    impact_analysis["project_metrics"] = _calculate_project_metrics(project_path)
    impact_analysis["affected_modules"] = _identify_affected_modules(
        impact_analysis.get("direct_impact", []), project_path
    )
    
    return impact_analysis


def estimate_change_complexity(requirements_content: str, project_path: str = None) -> Dict[str, Any]:
    """
    Estima complexidade de mudanças baseada nos requisitos.
    
    Args:
        requirements_content: Conteúdo dos requisitos.
        project_path: Caminho do projeto (opcional).
        
    Returns:
        Dicionário com estimativa de complexidade.
    """
    print("📊 Estimando complexidade das mudanças...")

    context = ""
    if project_path and Path(project_path).exists():
        context = _process_project_code(project_path, sample_only=True)

    prompt = f"""
    Você é um especialista em estimativas de software.
    
    Analise os requisitos e estime a complexidade das mudanças necessárias.
    
    Responda APENAS com JSON seguindo este schema:
    {{
      "complexity_score": 1-10,
      "complexity_level": "low|medium|high",
      "estimated_hours": 24,
      "confidence_level": 0.8,
      "complexity_factors": ["fator1", "fator2"],
      "similar_changes": ["exemplo1", "exemplo2"],
      "recommendations": ["recomendação1", "recomendação2"]
    }}

    **Requisitos:**
    ---
    {requirements_content}
    ---

    **Contexto do Projeto:**
    ---
    {context or "Contexto de projeto não fornecido"}
    ---
    """

    try:
        response = call_gemini(dedent(prompt))
        
        # Limpar resposta se estiver envolvida em blocos de código markdown
        cleaned_response = response.strip()
        if cleaned_response.startswith('```json'):
            cleaned_response = cleaned_response[7:]  # Remove ```json
        if cleaned_response.startswith('```'):
            cleaned_response = cleaned_response[3:]   # Remove ```
        if cleaned_response.endswith('```'):
            cleaned_response = cleaned_response[:-3]  # Remove ``` final
        
        cleaned_response = cleaned_response.strip()
        
        return json.loads(cleaned_response)
    except (json.JSONDecodeError, Exception) as e:
        print(f"⚠️ Erro na estimativa: {e}")
        return {
            "complexity_score": 5,
            "complexity_level": "medium",
            "estimated_hours": 40,
            "confidence_level": 0.5,
            "complexity_factors": ["Análise limitada"],
            "error": str(e)
        }


def _process_codebase_context(codebase_context: Optional[str], 
                            project_path: Optional[str]) -> str:
    """
    Processa contexto do código usando estratégias otimizadas.
    
    Args:
        codebase_context: Contexto fornecido diretamente.
        project_path: Caminho do projeto para análise.
        
    Returns:
        String com contexto processado.
    """
    if codebase_context and project_path:
        # Combinar contexto fornecido com análise do projeto
        project_context = _process_project_code(project_path)
        return f"## Contexto Fornecido\n{codebase_context}\n\n## Análise do Projeto\n{project_context}"
    
    elif codebase_context:
        return codebase_context
    
    elif project_path:
        return _process_project_code(project_path)
    
    else:
        return "Nenhum contexto de código-fonte fornecido."


def _process_project_code(project_path: str, sample_only: bool = False) -> str:
    """
    Processa código do projeto usando estratégias otimizadas.
    
    Args:
        project_path: Caminho do projeto.
        sample_only: Se deve processar apenas uma amostra.
        
    Returns:
        String com código processado.
    """
    try:
        project_files = get_project_files(project_path, file_extensions=['.py'])
        if not project_files:
            return "Nenhum arquivo Python encontrado no projeto."

        # Limitar arquivos se for apenas amostra
        if sample_only:
            project_files = project_files[:5]

        # Preparar conteúdo
        file_contents = []
        for file_path in project_files:
            try:
                relative_path = file_path.relative_to(project_path)
                content = file_path.read_text(encoding="utf-8", errors="replace")
                file_contents.append((str(relative_path), content))
            except Exception as e:
                print(f"⚠️ Erro ao ler {file_path}: {e}")

        if not file_contents:
            return "Erro ao processar arquivos do projeto."

        # Usar estratégia otimizada
        console_view = ConsoleView()
        volume_manager = DataVolumeManager(console_view)
        
        # Configuração para análise de impacto
        impact_config = {
            'compression_ratio': 0.3,  # Preservar mais detalhes
            'preserve_functions': True,
            'preserve_classes': True,
            'preserve_imports': True,
            'preserve_code_blocks': True
        }
        
        processed_content = volume_manager.process_content_with_strategy(
            file_contents, ProcessingType.SUMMARY, impact_config
        )
        
        return processed_content

    except Exception as e:
        return f"Erro ao processar projeto: {str(e)}"


def _analyze_project_structure(project_path: str) -> str:
    """
    Analisa estrutura do projeto.
    
    Args:
        project_path: Caminho do projeto.
        
    Returns:
        String com análise da estrutura.
    """
    try:
        project_files = get_project_files(project_path, file_extensions=['.py'])
        
        # Organizar por diretórios
        directories = {}
        for file_path in project_files:
            try:
                relative_path = file_path.relative_to(project_path)
                dir_name = str(relative_path.parent)
                if dir_name not in directories:
                    directories[dir_name] = []
                directories[dir_name].append(relative_path.name)
            except Exception:
                continue

        # Gerar estrutura
        structure_lines = []
        for dir_name, files in sorted(directories.items()):
            structure_lines.append(f"📁 {dir_name}/")
            for file_name in sorted(files):
                structure_lines.append(f"  📄 {file_name}")

        return "\n".join(structure_lines)

    except Exception as e:
        return f"Erro ao analisar estrutura: {str(e)}"


def _calculate_project_metrics(project_path: str) -> Dict[str, Any]:
    """
    Calcula métricas básicas do projeto.
    
    Args:
        project_path: Caminho do projeto.
        
    Returns:
        Dicionário com métricas.
    """
    try:
        project_files = get_project_files(project_path, file_extensions=['.py'])
        
        total_files = len(project_files)
        total_lines = 0
        total_chars = 0
        
        for file_path in project_files:
            try:
                content = file_path.read_text(encoding="utf-8", errors="replace")
                total_lines += len(content.split('\n'))
                total_chars += len(content)
            except Exception:
                continue

        return {
            "total_files": total_files,
            "total_lines": total_lines,
            "total_chars": total_chars,
            "avg_lines_per_file": total_lines // total_files if total_files > 0 else 0
        }

    except Exception:
        return {"error": "Não foi possível calcular métricas"}


def _identify_affected_modules(direct_impact: list, project_path: str) -> list:
    """
    Identifica módulos afetados baseado no impacto direto.
    
    Args:
        direct_impact: Lista de arquivos diretamente impactados.
        project_path: Caminho do projeto.
        
    Returns:
        Lista de módulos afetados.
    """
    affected_modules = []
    
    for file_path in direct_impact:
        # Extrair módulo do caminho
        if '/' in file_path:
            module = file_path.split('/')[0]
            if module not in affected_modules:
                affected_modules.append(module)
        else:
            # Arquivo na raiz
            module = file_path.replace('.py', '')
            if module not in affected_modules:
                affected_modules.append(module)
    
    return affected_modules


def _get_default_value(field: str) -> Any:
    """
    Retorna valor padrão para campos obrigatórios.
    
    Args:
        field: Nome do campo.
        
    Returns:
        Valor padrão apropriado.
    """
    defaults = {
        "direct_impact": [],
        "indirect_impact": [],
        "risk_level": "medium",
        "testing_strategy": "Testes unitários e de integração recomendados",
        "risk_factors": ["Análise limitada"],
        "estimated_effort_hours": 40
    }
    
    return defaults.get(field, "N/A")


def _extract_impact_from_text(response_text: str) -> Dict[str, Any]:
    """
    Extrai informações de impacto de resposta em texto.
    
    Args:
        response_text: Resposta em texto da API.
        
    Returns:
        Dicionário com informações extraídas.
    """
    # Implementação básica de extração
    risk_level = "medium"
    if "high" in response_text.lower():
        risk_level = "high"
    elif "low" in response_text.lower():
        risk_level = "low"

    return {
        "direct_impact": ["Análise manual necessária"],
        "indirect_impact": ["Testes relacionados"],
        "risk_level": risk_level,
        "testing_strategy": "Análise manual da resposta necessária",
        "raw_response": response_text,
        "extraction_method": "text_fallback"
    }
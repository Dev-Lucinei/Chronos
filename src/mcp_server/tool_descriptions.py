"""
Sistema de descrições aprimoradas para ferramentas MCP.

Este módulo fornece descrições detalhadas e precisas para todas as ferramentas
do servidor MCP, seguindo as melhores práticas de clareza e especificidade.
"""

from typing import Dict, Any
from .models import ToolDefinition, ToolParameter

# Mapeamento de melhorias de descrição para ferramentas problemáticas
ENHANCED_DESCRIPTIONS = {
    "analyze_code_quality": {
        "description": (
            "Executa análise completa de qualidade de código Python usando linting (PEP8), "
            "análise de complexidade ciclomática e verificação de boas práticas. "
            "Retorna um relatório detalhado em formato Markdown com problemas encontrados, "
            "suas localizações específicas e sugestões de melhoria."
        ),
        "parameters": [
            ToolParameter(
                name="path_to_analyze",
                type="string",
                description="Caminho absoluto ou relativo para arquivo .py ou diretório contendo arquivos Python para análise"
            )
        ],
        "returns": "String em formato Markdown contendo relatório de qualidade com seções: Visão Geral, Problemas Encontrados (com números de linha), Métricas de Complexidade e Sugestões de Refatoração",
        "examples": [
            "analyze_code_quality('src/main.py') -> Relatório markdown com problemas de PEP8 e complexidade",
            "analyze_code_quality('src/') -> Análise de todos os arquivos .py no diretório"
        ]
    },
    
    "generate_project_documentation": {
        "description": (
            "Gera documentação completa do projeto em formato Markdown baseada na análise "
            "automática de docstrings, estrutura de código e comentários. "
            "Cria arquivo README_gerado.md no diretório do projeto com seções estruturadas "
            "incluindo visão geral, arquitetura, componentes e instruções de uso."
        ),
        "parameters": [
            ToolParameter(
                name="project_path",
                type="string", 
                description="Caminho para o diretório raiz do projeto Python a ser documentado"
            )
        ],
        "returns": "String confirmando sucesso/erro e caminho do arquivo gerado. O arquivo README_gerado.md é salvo no diretório do projeto",
        "examples": [
            "generate_project_documentation('./my_project') -> '✅ Documentação gerada: ./my_project/README_gerado.md'"
        ]
    },
    
    "propose_architecture": {
        "description": (
            "Analisa requisitos e código existente para propor arquitetura de software detalhada. "
            "Gera documento Markdown com diagrama Mermaid, descrição de componentes, "
            "fluxos de dados e decisões arquiteturais. Suporta análise de projetos existentes "
            "ou criação de arquitetura para novos projetos baseada em especificações."
        ),
        "parameters": [
            ToolParameter(
                name="requirements_spec",
                type="string",
                description="Especificação de requisitos em formato YAML ou texto livre (opcional se project_path fornecido)"
            ),
            ToolParameter(
                name="context_content", 
                type="string",
                description="Contexto adicional sobre o projeto, restrições técnicas ou preferências (opcional)"
            ),
            ToolParameter(
                name="project_path",
                type="string",
                description="Caminho para projeto existente para análise arquitetural (opcional se requirements_spec fornecido)"
            )
        ],
        "returns": "String em formato Markdown contendo proposta arquitetural completa com diagrama Mermaid, componentes, fluxos e estratégia de implementação",
        "examples": [
            "propose_architecture(requirements_spec='...', project_path='./src') -> Documento markdown com arquitetura proposta"
        ]
    },
    
    "analyze_existing_architecture": {
        "description": (
            "Examina a arquitetura atual de um projeto Python existente através de análise "
            "estática do código. Identifica padrões arquiteturais, dependências entre módulos, "
            "pontos fortes e fracos. Gera relatório Markdown com diagrama da arquitetura atual "
            "e recomendações de melhoria."
        ),
        "parameters": [
            ToolParameter(
                name="project_path",
                type="string",
                description="Caminho para o diretório raiz do projeto Python a ser analisado"
            )
        ],
        "returns": "String em formato Markdown com análise arquitetural incluindo diagrama Mermaid da estrutura atual, padrões identificados e recomendações",
        "examples": [
            "analyze_existing_architecture('./my_project') -> Relatório markdown com análise da arquitetura atual"
        ]
    },
    
    "auto_correct": {
        "description": (
            "Analisa erros de código Python e gera correções automáticas baseadas em "
            "heurísticas e análise de IA. Suporta correção de erros de sintaxe, lógica, "
            "performance e estilo. Retorna plano de correção com código corrigido e "
            "explicações detalhadas. Funciona melhor quando contexto de erro é fornecido."
        ),
        "parameters": [
            ToolParameter(
                name="error_info",
                type="string",
                description="Mensagem de erro completa (traceback, SyntaxError, etc.) ou descrição do problema. Pode ser None para análise geral"
            ),
            ToolParameter(
                name="original_code", 
                type="string",
                description="Código Python original que contém o problema a ser corrigido"
            ),
            ToolParameter(
                name="context",
                type="object",
                description="Contexto adicional como descrição da tarefa, requisitos ou informações do projeto (opcional)"
            )
        ],
        "returns": "Objeto CorrectionPlan serializado como JSON contendo: código original, código corrigido, lista de sugestões com confiança, resumo das correções",
        "examples": [
            "auto_correct('NameError: name \"x\" is not defined', 'print(x)') -> Plano com sugestão de inicialização da variável",
            "auto_correct('SyntaxError: invalid syntax', 'def func(') -> Plano com correção de parênteses"
        ]
    },
    
    "create_action_plan": {
        "description": (
            "Cria plano de ação detalhado em formato YAML estruturado para desenvolvimento "
            "de software. Analisa descrição da tarefa e contexto do projeto para gerar "
            "fases de implementação, tarefas específicas com estimativas de tempo, "
            "dependências e prioridades. Salva arquivo action_plan.yaml no diretório atual."
        ),
        "parameters": [
            ToolParameter(
                name="task_description",
                type="string", 
                description="Descrição detalhada da tarefa ou feature a ser implementada (opcional se project_path fornecido)"
            ),
            ToolParameter(
                name="context_content",
                type="string",
                description="Contexto adicional sobre requisitos, restrições ou preferências técnicas (opcional)"
            ),
            ToolParameter(
                name="project_path",
                type="string",
                description="Caminho para projeto existente para análise de contexto (opcional se task_description fornecido)"
            )
        ],
        "returns": "String confirmando criação do arquivo action_plan.yaml seguida do conteúdo YAML estruturado com fases, tarefas, estimativas e dependências",
        "examples": [
            "create_action_plan('Implementar sistema de login', project_path='./app') -> Arquivo YAML com plano estruturado"
        ]
    },
    
    "scaffold_test_file": {
        "description": (
            "Gera esqueleto de arquivo de teste pytest para um arquivo de código Python. "
            "Analisa funções e classes públicas no código fonte e cria funções de teste "
            "correspondentes com estrutura básica e placeholders 'assert False'. "
            "Inclui imports necessários e comentários TODO para guiar implementação."
        ),
        "parameters": [
            ToolParameter(
                name="source_file_path",
                type="string",
                description="Caminho para o arquivo Python (.py) para o qual gerar testes"
            ),
            ToolParameter(
                name="framework",
                type="string", 
                description="Framework de teste a usar. Atualmente suporta apenas 'pytest' (padrão: 'pytest')"
            )
        ],
        "returns": "String contendo código Python completo do arquivo de teste com imports, funções de teste e comentários TODO",
        "examples": [
            "scaffold_test_file('src/utils.py', 'pytest') -> Código Python com testes esqueleto para todas as funções públicas"
        ]
    }
}

def enhance_tool_definition(tool_def: ToolDefinition) -> ToolDefinition:
    """
    Aprimora uma definição de ferramenta com descrição mais detalhada.
    
    Args:
        tool_def: Definição original da ferramenta
        
    Returns:
        ToolDefinition aprimorada com descrição detalhada
    """
    if tool_def.name in ENHANCED_DESCRIPTIONS:
        enhancement = ENHANCED_DESCRIPTIONS[tool_def.name]
        
        # Criar nova definição com descrição aprimorada
        enhanced_def = ToolDefinition(
            name=tool_def.name,
            description=enhancement["description"],
            parameters=enhancement.get("parameters", tool_def.parameters)
        )
        
        # Adicionar informações extras como metadados
        if hasattr(enhanced_def, 'metadata'):
            enhanced_def.metadata = {
                "returns": enhancement.get("returns", ""),
                "examples": enhancement.get("examples", [])
            }
        
        return enhanced_def
    
    return tool_def

def get_tool_usage_examples(tool_name: str) -> list[str]:
    """
    Obtém exemplos de uso para uma ferramenta específica.
    
    Args:
        tool_name: Nome da ferramenta
        
    Returns:
        Lista de exemplos de uso
    """
    if tool_name in ENHANCED_DESCRIPTIONS:
        return ENHANCED_DESCRIPTIONS[tool_name].get("examples", [])
    return []

def get_tool_return_format(tool_name: str) -> str:
    """
    Obtém descrição do formato de retorno de uma ferramenta.
    
    Args:
        tool_name: Nome da ferramenta
        
    Returns:
        Descrição do formato de retorno
    """
    if tool_name in ENHANCED_DESCRIPTIONS:
        return ENHANCED_DESCRIPTIONS[tool_name].get("returns", "Formato de retorno não especificado")
    return "Formato de retorno não especificado"

def validate_tool_parameters(tool_name: str, provided_params: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Valida se os parâmetros fornecidos estão corretos para uma ferramenta.
    
    Args:
        tool_name: Nome da ferramenta
        provided_params: Parâmetros fornecidos pelo usuário
        
    Returns:
        Tupla (is_valid, list_of_errors)
    """
    if tool_name not in ENHANCED_DESCRIPTIONS:
        return True, []  # Não validar ferramentas não conhecidas
    
    enhancement = ENHANCED_DESCRIPTIONS[tool_name]
    expected_params = enhancement.get("parameters", [])
    errors = []
    
    # Verificar parâmetros obrigatórios
    required_params = [p.name for p in expected_params if not p.description.endswith("(opcional)")]
    
    for required_param in required_params:
        if required_param not in provided_params:
            errors.append(f"Parâmetro obrigatório '{required_param}' não fornecido")
    
    # Verificar tipos básicos
    for param in expected_params:
        if param.name in provided_params:
            value = provided_params[param.name]
            if param.type == "string" and not isinstance(value, str):
                errors.append(f"Parâmetro '{param.name}' deve ser string, recebido {type(value).__name__}")
            elif param.type == "object" and not isinstance(value, dict):
                errors.append(f"Parâmetro '{param.name}' deve ser object/dict, recebido {type(value).__name__}")
    
    return len(errors) == 0, errors

def generate_tool_help(tool_name: str) -> str:
    """
    Gera ajuda detalhada para uma ferramenta específica.
    
    Args:
        tool_name: Nome da ferramenta
        
    Returns:
        String com ajuda formatada
    """
    if tool_name not in ENHANCED_DESCRIPTIONS:
        return f"Ajuda não disponível para a ferramenta '{tool_name}'"
    
    enhancement = ENHANCED_DESCRIPTIONS[tool_name]
    
    help_text = f"""
# 🔧 {tool_name}

## Descrição
{enhancement['description']}

## Parâmetros
"""
    
    for param in enhancement.get("parameters", []):
        optional = "(opcional)" if param.description.endswith("(opcional)") else "(obrigatório)"
        help_text += f"- **{param.name}** ({param.type}) {optional}: {param.description}\n"
    
    help_text += f"\n## Formato de Retorno\n{enhancement.get('returns', 'Não especificado')}\n"
    
    examples = enhancement.get("examples", [])
    if examples:
        help_text += "\n## Exemplos de Uso\n"
        for example in examples:
            help_text += f"```\n{example}\n```\n"
    
    return help_text.strip()

def get_all_enhanced_tools() -> list[str]:
    """
    Retorna lista de todas as ferramentas com descrições aprimoradas.
    
    Returns:
        Lista de nomes de ferramentas aprimoradas
    """
    return list(ENHANCED_DESCRIPTIONS.keys())

def create_tools_documentation() -> str:
    """
    Cria documentação completa de todas as ferramentas aprimoradas.
    
    Returns:
        String com documentação em formato Markdown
    """
    doc = "# 📚 Documentação das Ferramentas MCP\n\n"
    doc += "Esta documentação fornece descrições detalhadas e precisas de todas as ferramentas disponíveis.\n\n"
    
    for tool_name in sorted(ENHANCED_DESCRIPTIONS.keys()):
        doc += generate_tool_help(tool_name) + "\n\n---\n\n"
    
    return doc
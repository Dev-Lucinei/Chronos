import logging
import os
from typing import Optional, Dict, Any
from ...agent_tools.api.ai_provider_manager import AIProviderManager
from ...agent_tools.api.providers import GeminiProvider, GroqProvider

try:
    from ...agent_tools.api.providers import OllamaProvider

    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False

logger = logging.getLogger(__name__)


class AIService:
    """
    Serviço para gerenciamento de contexto e prompts com fallback multi-modelo.
    Usa AIProviderManager para orquestrar Gemini, Groq e Ollama automaticamente.
    """

    PROMPTS_DIR = os.path.join(
        os.path.dirname(__file__), "..", "..", "agent_tools", "config", "prompts"
    )

    def __init__(self):
        # Inicializar providers em ordem de prioridade
        providers = [
            GeminiProvider(),  # Primeiro tenta Gemini (com múltiplas chaves)
            GroqProvider(),  # Fallback para Groq (grátis, rápido)
        ]

        # Adicionar Ollama apenas se disponível
        if OLLAMA_AVAILABLE:
            providers.append(OllamaProvider())

        self.provider_manager = AIProviderManager(providers)
        logger.info("AIService initialized with multi-provider fallback")

    def _load_prompt(self, filename: str) -> str:
        """Carrega um template de prompt de um arquivo."""
        try:
            prompt_path = os.path.join(self.PROMPTS_DIR, filename)
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Arquivo de prompt não encontrado: {filename}")
            return ""

    def _build_prompt_with_context(self, prompt: str, context: Optional[Dict[str, Any]]) -> str:
        """Constrói prompt completo com contexto"""
        parts = [prompt]

        if context:
            if context.get("current_file"):
                parts.append(f"\n\nArquivo atual: {context['current_file']}")

            if context.get("selected_code"):
                parts.append(f"\n\nCódigo selecionado:\n```\n{context['selected_code']}\n```")

            if context.get("workspace_root"):
                parts.append(f"\n\nDiretório do projeto: {context['workspace_root']}")

        return "\n".join(parts)

    async def generate_response(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        temperature: float = 0.7,
        return_metadata: bool = False,
    ):
        """
        Gera resposta usando o Provider Manager (fallback automático)
        """
        full_prompt = self._build_prompt_with_context(prompt, context)

        # Delega para o AIProviderManager que tenta providers em ordem
        return await self.provider_manager.generate(full_prompt, return_metadata=return_metadata)


# Instância global do serviço
ai_service = AIService()


async def explain_code(code: str, context: Optional[Dict[str, Any]] = None) -> str:
    """Explica o código fornecido"""
    template = ai_service._load_prompt("explain_code.prompt")
    if not template:
        return "Erro: Template de prompt 'explain_code.prompt' não encontrado."

    prompt = template.format(code=code)
    return await ai_service.generate_response(prompt, context)


async def generate_tests(code: str, context: Optional[Dict[str, Any]] = None) -> str:
    """Gera testes unitários para o código"""
    template = ai_service._load_prompt("generate_tests.prompt")
    if not template:
        return "Erro: Template de prompt 'generate_tests.prompt' não encontrado."

    prompt = template.format(code=code)
    return await ai_service.generate_response(prompt, context)


async def refactor_code(code: str, context: Optional[Dict[str, Any]] = None) -> str:
    """Sugere refatorações para o código"""
    template = ai_service._load_prompt("refactor_code.prompt")
    if not template:
        return "Erro: Template de prompt 'refactor_code.prompt' não encontrado."

    prompt = template.format(code=code)
    return await ai_service.generate_response(prompt, context)


async def find_bugs(code: str, context: Optional[Dict[str, Any]] = None) -> str:
    """Encontra bugs potenciais no código"""
    template = ai_service._load_prompt("find_bugs.prompt")
    if not template:
        return "Erro: Template de prompt 'find_bugs.prompt' não encontrado."

    prompt = template.format(code=code)
    return await ai_service.generate_response(prompt, context)


async def chat_with_context(message: str, context: Optional[Dict[str, Any]] = None) -> str:
    """
    Chat com consciência de contexto e orquestração inteligente.
    Usa o AgentOrchestrator compartilhado para interpretação de intenção.
    """
    from ...agent_tools.core.orchestrator import AgentOrchestrator
    from ...agent_tools.optimization.data_volume_manager import DataVolumeManager
    from ..mcp.adapters import execute_tool
    from ..mcp.schema import ExecutionContext

    # Instanciar orquestrador (stateless para este uso, ou singleton se preferir)
    # Nota: No backend, não temos ConversationManager completo ainda, então usamos modo simplificado
    data_volume_manager = DataVolumeManager()
    orchestrator = AgentOrchestrator(tool_registry=None, data_volume_manager=data_volume_manager)

    # 1. Interpretar Intenção
    intent_data = await orchestrator.interpret_intent_async(message)
    intent = intent_data.get("intent", "chat")
    parameters = intent_data.get("parameters", {})

    # 2. Mapear para ferramenta MCP
    # Mapeamento simples, idealmente estaria no Orchestrator ou Registry compartilhado
    tool_mapping = {
        "decompose_tasks": "planning_tool",
        "create_plan": "planning_tool",
        "generate_spec": "requirements_tool",
        "propose_design": "architecture_tool",
        "generate_docs": "docs_tool",
        "analyze_quality": "quality_tool",
        "scaffold_tests": "testing_tool",
        "explain_code": "explain_code",
        "refactor_code": "refactor_code",
        "find_bugs": "find_bugs",
        "chat": "chat",
    }
    tool_name = tool_mapping.get(intent, "chat")

    # 3. Executar Ferramenta
    exec_context = ExecutionContext(**context) if context else None

    if tool_name == "chat":
        # Se for chat puro, otimiza o contexto antes de responder
        logger.info("Intenção de 'chat' detectada. Otimizando contexto antes de responder.")

        # Prepara os parâmetros como o orchestrator faria para otimização
        params_for_optimization = {"context_files": []}  # Simula a ausência de arquivos específicos
        if context and context.get("current_file"):
            params_for_optimization["context_files"].append(context["current_file"])

        optimized_params = orchestrator.prepare_tool_parameters(params_for_optimization)
        optimized_context_content = optimized_params.get("context_content", "")

        # Criar o prompt final apenas com o conteúdo otimizado
        final_prompt = f"{message}\n\nContexto Relevante:\n{optimized_context_content}"

        # Chamar generate_response sem o contexto original para evitar duplicação
        return await ai_service.generate_response(final_prompt, context=None)

    # Executar ferramenta via adapters
    result = await execute_tool(tool_name, parameters, exec_context)

    # Construir uma resposta JSON estruturada para o frontend
    if result.success:
        return {
            "status": "success",
            "tool_name": tool_name,
            "title": f"✅ Ferramenta '{tool_name}' executada com sucesso!",
            "content": result.result,
            "content_type": "markdown",  # Assumindo que o resultado é markdown
        }
    else:
        return {
            "status": "error",
            "tool_name": tool_name,
            "title": f"❌ Erro ao executar a ferramenta '{tool_name}'",
            "content": result.error,
            "content_type": "text",
        }

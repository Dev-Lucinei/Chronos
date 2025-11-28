"""
Providers package - Exporta todos os provedores de IA
"""

from .gemini_provider import GeminiProvider
from .groq_provider import GroqProvider

# Import condicional para OllamaProvider
try:
    from .ollama_provider import OllamaProvider

    __all__ = ["GeminiProvider", "GroqProvider", "OllamaProvider"]
except ImportError:
    # aiohttp não disponível, OllamaProvider não será carregado
    __all__ = ["GeminiProvider", "GroqProvider"]

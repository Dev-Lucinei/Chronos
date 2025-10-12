"""
Integrações com APIs externas.

Este módulo contém as integrações com serviços externos:
- Gemini API: Interface com Google Generative AI
"""

from .gemini_api import call_gemini, get_available_models

__all__ = [
    'call_gemini',
    'get_available_models'
]

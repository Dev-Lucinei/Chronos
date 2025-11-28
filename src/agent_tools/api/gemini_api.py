"""Gemini API wrapper with retry decorator.

Provides synchronous and asynchronous call functions that automatically retry on
quota errors, switching API keys when needed.
"""

import os
import sys
import logging
import time
import google.generativeai as genai
from dotenv import load_dotenv
from typing import List

# Local import of the retry decorator (lazy import inside decorator to avoid circular deps)
from .retry_decorator import retry_with_backoff

# Load environment variables
load_dotenv()

# Gather all GEMINI_API_KEY* variables
API_KEYS = sorted(
    [value for key, value in os.environ.items() if key.startswith("GEMINI_API_KEY") and value]
)
CURRENT_KEY_INDEX = 0


def _configure_api(api_key: str) -> bool:
    """Configure the Gemini API with the given key."""
    try:
        genai.configure(api_key=api_key)
        logging.info(
            f"API Gemini configurada com sucesso com a chave de índice {CURRENT_KEY_INDEX}."
        )
        return True
    except Exception as e:
        logging.error(
            f"Erro ao configurar a API Gemini com a chave de índice {CURRENT_KEY_INDEX}: {e}"
        )
        return False


def _switch_api_key() -> bool:
    """Switch to the next available API key when quota is exhausted."""
    global CURRENT_KEY_INDEX
    CURRENT_KEY_INDEX += 1
    if CURRENT_KEY_INDEX < len(API_KEYS):
        logging.warning(
            f"Cota da chave anterior excedida. Tentando a próxima chave (índice {CURRENT_KEY_INDEX})..."
        )
        return _configure_api(API_KEYS[CURRENT_KEY_INDEX])
    else:
        logging.error("Todas as chaves de API disponíveis excederam a cota.")
        return False


# Initial configuration
if not API_KEYS:
    logging.critical("Nenhuma variável de ambiente GEMINI_API_KEY foi encontrada.")
    IS_CONFIGURED = False
else:
    IS_CONFIGURED = _configure_api(API_KEYS[CURRENT_KEY_INDEX])


def get_available_models() -> List[str]:
    """List models that support content generation."""
    if not IS_CONFIGURED:
        logging.error("A API não está configurada para listar modelos.")
        return []
    try:
        usable_models = []
        for m in genai.list_models():
            if "generateContent" in m.supported_generation_methods:
                usable_models.append(m.name)
        return usable_models
    except Exception as e:
        logging.error(f"Erro ao listar os modelos: {e}")
        return []


PRIORITY_ORDER = [
    "models/gemini-2.0-flash",
    "models/gemini-2.0-pro",
    "models/gemini-2.0-flash-001",
    "gemini-flash-latest",
    "gemini-pro-latest",
]


def _priority_rank(name: str) -> int:
    n = name.lower()
    for i, pat in enumerate(PRIORITY_ORDER):
        if pat in n:
            return len(PRIORITY_ORDER) - i
    # Heuristic fallback
    base = 0
    if "3" in n and "pro" in n:
        base = 100
    elif "2.5" in n and "pro" in n:
        base = 90
    elif "2.5" in n and "flash" in n:
        base = 80
    elif "2.0" in n and "pro" in n:
        base = 70
    elif "2.0" in n and "flash" in n:
        base = 60
    return base


def check_model_quota(model_name: str) -> bool:
    """Return True if model can be called without quota error."""
    if not IS_CONFIGURED:
        return False
    try:
        model = genai.GenerativeModel(model_name)
        model.generate_content("ping")
        return True
    except Exception as e:
        msg = str(e).lower()
        if "resource_exhausted" in msg or "quota" in msg or "exceeded" in msg:
            return False
        return False


def get_models_with_quota_sorted() -> List[str]:
    """Return models with quota, sorted by priority."""
    models = get_available_models()
    with_quota = [m for m in models if check_model_quota(m)]
    return sorted(with_quota, key=_priority_rank, reverse=True)


# Cache manager import (kept at module level)
from ..utils.cache_manager import cache


@retry_with_backoff(max_retries=3, backoff_factor=2.0)
def call_gemini(
    prompt: str, model_name: str = "gemini-pro-latest", timeout: int = 60, use_cache: bool = True
) -> str:
    """Call Gemini API with retry and optional caching.

    Args:
        prompt: Text prompt.
        model_name: Preferred model name.
        timeout: Seconds before giving up.
        use_cache: Whether to use the simple cache.
    """
    if not IS_CONFIGURED:
        return "Erro: A API não está configurada. Verifique sua chave de API."

    if use_cache:
        cached_response = cache.get(prompt, model_name)
        if cached_response:
            return cached_response

    def _make_call():
        while True:
            try_models = []
            prioritized = get_models_with_quota_sorted()
            if model_name and model_name not in try_models:
                try_models.append(model_name)
            try_models.extend([m for m in prioritized if m not in try_models])
            if not try_models:
                try_models = get_available_models()

            for m in try_models:
                try:
                    model = genai.GenerativeModel(m)
                    response = model.generate_content(prompt)
                    if use_cache and response.text:
                        cache.set(prompt, model_name, response.text)
                    return response.text
                except Exception as e:
                    msg = str(e).lower()
                    if "resource_exhausted" in msg or "quota" in msg or "exceeded" in msg:
                        continue
                    logging.error(f"Erro ao chamar modelo '{m}': {e}")
                    continue
            if _switch_api_key():
                continue
            return "Erro: Todas as chaves de API disponíveis excederam a cota ou falharam."

    try:
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_make_call)
            try:
                return future.result(timeout=timeout)
            except concurrent.futures.TimeoutError:
                return f"Erro: Timeout na chamada da API após {timeout} segundos."
            except KeyboardInterrupt:
                return "Operação cancelada pelo usuário."
    except Exception as e:
        return f"Erro inesperado na execução da API: {e}"


import asyncio


@retry_with_backoff(max_retries=3, backoff_factor=2.0)
async def call_gemini_async(prompt: str, model_name: str = None) -> str:
    """Asynchronous version of call_gemini for FastAPI usage."""
    if not IS_CONFIGURED:
        return "Erro: A API não está configurada. Verifique sua chave de API."

    target_model = model_name

    async def _make_call():
        while True:
            try_models = []
            prioritized = get_models_with_quota_sorted()
            if target_model and target_model not in try_models:
                try_models.append(target_model)
            try_models.extend([m for m in prioritized if m not in try_models])
            if not try_models:
                try_models = get_available_models()
            for m in try_models:
                try:
                    model = genai.GenerativeModel(m)
                    logging.info(f"Chamando modelo {m}...")
                    response = await model.generate_content_async(prompt)
                    return response.text
                except Exception as e:
                    msg = str(e).lower()
                    if "resource_exhausted" in msg or "quota" in msg or "exceeded" in msg:
                        logging.warning(f"Cota excedida para modelo '{m}'. Tentando próximo...")
                        continue
                    logging.error(f"Erro ao chamar modelo '{m}': {e}")
                    continue
            if _switch_api_key():
                continue
            return "Erro: Todas as chaves de API disponíveis excederam a cota ou falharam."

    try:
        return await asyncio.wait_for(_make_call(), timeout=30.0)
    except asyncio.TimeoutError:
        logging.error("Timeout na chamada assíncrona do Gemini.")
        return "Erro: Timeout na resposta da IA (30s)."
    except Exception as e:
        logging.error(f"Erro inesperado no call_gemini_async: {e}")
        return f"Erro: {str(e)}"


def start_chat_session(model_name: str = "gemini-2.0-pro"):
    """Start an interactive chat session with the specified model."""
    if not IS_CONFIGURED:
        logging.error("A API não está configurada para iniciar a sessão de chat.")
        return None
    try:
        model = genai.GenerativeModel(model_name)
        chat = model.start_chat(history=[])
        return chat
    except Exception as e:
        logging.error(f"Erro ao iniciar a sessão de chat: {e}")
        return None


if __name__ == "__main__":
    print("Testando a listagem de modelos disponíveis...")
    models = get_available_models()
    if models:
        print("Modelos que suportam 'generateContent':")
        for model in models:
            print(f"- {model}")
    else:
        print("Nenhum modelo utilizável encontrado ou ocorreu um erro.")
    print("\nTeste concluído.")

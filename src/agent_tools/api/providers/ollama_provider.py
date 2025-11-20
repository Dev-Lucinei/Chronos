"""
Ollama Provider - Modelos locais (offline)
"""

import os
import logging
import asyncio
from typing import Optional
import aiohttp
from dotenv import load_dotenv

from ..ai_provider_manager import (
    AIProvider,
    QuotaExceededError,
    APIKeyError,
    TimeoutError
)

logger = logging.getLogger(__name__)
load_dotenv()


class OllamaProvider(AIProvider):
    """Provider para Ollama (modelos locais)"""
    
    def __init__(self):
        super().__init__("Ollama")
        
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.enabled = os.getenv("OLLAMA_ENABLED", "false").lower() == "true"
        self.last_model_used = None
        
        # Modelos em ordem de prioridade
        self.models = [
            'llama3',      # Mais rápido e eficiente
            'mistral',     # Fallback
            'codellama',   # Para código
        ]
        
        if self.enabled:
            logger.info(f"Ollama initialized (base_url: {self.base_url})")
        else:
            logger.info("Ollama disabled (set OLLAMA_ENABLED=true to enable)")
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Gera resposta usando Ollama"""
        if not self.enabled:
            raise APIKeyError("Ollama is disabled (set OLLAMA_ENABLED=true)")
        
        timeout = kwargs.get('timeout', 60)  # Ollama pode ser mais lento
        
        for model in self.models:
            try:
                async def _generate():
                    async with aiohttp.ClientSession() as session:
                        async with session.post(
                            f"{self.base_url}/api/generate",
                            json={
                                "model": model,
                                "prompt": prompt,
                                "stream": False,
                            },
                            timeout=aiohttp.ClientTimeout(total=timeout)
                        ) as response:
                            if response.status == 200:
                                data = await response.json()
                                return data.get("response", "")
                            elif response.status == 404:
                                # Modelo não encontrado
                                raise Exception(f"Model {model} not found")
                            else:
                                text = await response.text()
                                raise Exception(f"HTTP {response.status}: {text}")
                
                result = await _generate()
                self.last_model_used = model  # Armazenar modelo usado
                logger.info(f"Ollama success with model: {model}")
                return result
                
            except asyncio.TimeoutError:
                logger.warning(f"Ollama timeout for model {model}")
                raise TimeoutError(f"Timeout after {timeout}s")
                
            except aiohttp.ClientConnectorError:
                logger.error("Cannot connect to Ollama. Is it running? (ollama serve)")
                raise APIKeyError("Ollama not running at " + self.base_url)
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Modelo não encontrado
                if 'not found' in error_msg or '404' in error_msg:
                    logger.warning(f"Ollama model {model} not found, trying next")
                    continue
                
                # Outro erro
                else:
                    logger.error(f"Ollama error for {model}: {e}")
                    raise
        
        raise Exception("All Ollama models failed. Run 'ollama pull llama3' to download a model.")
    
    async def is_available(self) -> bool:
        """Verifica se Ollama está disponível"""
        if not self.enabled:
            return False
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.base_url}/api/tags",
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except Exception as e:
            logger.warning(f"Ollama availability check failed: {e}")
            return False

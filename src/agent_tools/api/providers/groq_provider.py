"""
Groq Provider - API rápida e gratuita
"""

import os
import logging
import asyncio
from typing import Optional
from dotenv import load_dotenv

from ..ai_provider_manager import (
    AIProvider,
    QuotaExceededError,
    APIKeyError,
    TimeoutError
)

logger = logging.getLogger(__name__)
load_dotenv()


class GroqProvider(AIProvider):
    """Provider para Groq (https://console.groq.com)"""
    
    def __init__(self):
        super().__init__("Groq")
        self.api_key = os.getenv("GROQ_API_KEY")
        self.last_model_used = None
        
        # Modelos em ordem de prioridade (velocidade + qualidade)
        self.models = [
            'llama-3.3-70b-versatile',  # Mais recente, muito rápido
            'mixtral-8x7b-32768',        # Fallback
        ]
        
        self.client = None
        if self.api_key:
            try:
                from groq import AsyncGroq
                self.client = AsyncGroq(api_key=self.api_key)
                logger.info("Groq initialized successfully")
            except ImportError:
                logger.error("groq library not installed. Run: pip install groq")
        else:
            logger.warning("GROQ_API_KEY not found in environment")
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Gera resposta usando Groq"""
        if not self.api_key:
            raise APIKeyError("GROQ_API_KEY not configured")
        
        if not self.client:
            raise APIKeyError("Groq client not initialized (library missing?)")
        
        timeout = kwargs.get('timeout', 30)
        
        for model in self.models:
            try:
                async def _generate():
                    response = await self.client.chat.completions.create(
                        model=model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                        max_tokens=4096,
                    )
                    return response.choices[0].message.content
                
                result = await asyncio.wait_for(_generate(), timeout=timeout)
                self.last_model_used = model  # Armazenar modelo usado
                logger.info(f"Groq success with model: {model}")
                return result
                
            except asyncio.TimeoutError:
                logger.warning(f"Groq timeout for model {model}")
                raise TimeoutError(f"Timeout after {timeout}s")
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Quota excedida
                if 'rate limit' in error_msg or 'quota' in error_msg or '429' in error_msg:
                    logger.warning(f"Groq quota exceeded for {model}")
                    raise QuotaExceededError("Groq rate limit exceeded")
                
                # API key inválida
                elif 'api key' in error_msg or 'unauthorized' in error_msg or '401' in error_msg:
                    raise APIKeyError(f"Invalid Groq API key: {e}")
                
                # Modelo não disponível
                elif 'not found' in error_msg or '404' in error_msg:
                    logger.warning(f"Groq model {model} not available, trying next")
                    continue
                
                # Outro erro
                else:
                    logger.error(f"Groq error for {model}: {e}")
                    raise
        
        raise Exception("All Groq models failed")
    
    async def is_available(self) -> bool:
        """Verifica se Groq está disponível"""
        if not self.api_key or not self.client:
            return False
        
        try:
            # Teste rápido
            await asyncio.wait_for(
                self.client.chat.completions.create(
                    model=self.models[0],
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=10,
                ),
                timeout=5
            )
            return True
        except asyncio.TimeoutError:
            return True  # Timeout não significa indisponível
        except Exception as e:
            error_msg = str(e).lower()
            if 'rate limit' in error_msg or '429' in error_msg:
                return True  # Rate limit significa que está disponível
            logger.warning(f"Groq availability check failed: {e}")
            return False

"""
Gemini Provider - Suporte a múltiplas chaves de API com fallback
"""

import os
import logging
import asyncio
from typing import Optional, List
import google.generativeai as genai
from dotenv import load_dotenv

from ..ai_provider_manager import (
    AIProvider, 
    QuotaExceededError, 
    APIKeyError, 
    TimeoutError
)

logger = logging.getLogger(__name__)
load_dotenv()


class GeminiProvider(AIProvider):
    """Provider para Google Gemini com múltiplas chaves"""
    
    def __init__(self):
        super().__init__("Gemini")
        
        # Carregar todas as chaves disponíveis
        self.api_keys = self._load_api_keys()
        self.current_key_index = 0
        self.last_model_used = None  # Rastrear modelo usado
        
        # Modelos em ordem de prioridade
        self.models = [
            'models/gemini-2.0-flash',
            'models/gemini-2.0-pro',
            'models/gemini-2.0-flash-001',
            'gemini-flash-latest',
            'gemini-pro-latest',
        ]
        
        if self.api_keys:
            self._configure_api(self.api_keys[self.current_key_index])
            logger.info(f"Gemini initialized with {len(self.api_keys)} API key(s)")
        else:
            logger.warning("No Gemini API keys found in environment")
    
    def _load_api_keys(self) -> List[str]:
        """Carrega todas as chaves GEMINI_API_KEY_* do .env"""
        keys = []
        
        # Chave principal
        main_key = os.getenv("GEMINI_API_KEY")
        if main_key:
            keys.append(main_key)
        
        # Chaves alternativas (GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc)
        index = 1
        while True:
            key = os.getenv(f"GEMINI_API_KEY_{index}")
            if not key:
                break
            keys.append(key)
            index += 1
        
        return keys
    
    def _configure_api(self, api_key: str) -> bool:
        """Configura Gemini com a chave fornecida"""
        try:
            genai.configure(api_key=api_key)
            return True
        except Exception as e:
            logger.error(f"Failed to configure Gemini: {e}")
            return False
    
    def _switch_to_next_key(self) -> bool:
        """Troca para a próxima chave disponível"""
        self.current_key_index += 1
        if self.current_key_index < len(self.api_keys):
            logger.info(f"Switching to Gemini API key #{self.current_key_index + 1}")
            return self._configure_api(self.api_keys[self.current_key_index])
        return False
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Gera resposta usando Gemini"""
        if not self.api_keys:
            raise APIKeyError("No Gemini API keys configured")
        
        timeout = kwargs.get('timeout', 30)
        
        # Tenta cada modelo até encontrar um com quota
        for model_name in self.models:
            try:
                async def _generate():
                    model = genai.GenerativeModel(model_name)
                    response = await model.generate_content_async(prompt)
                    return response.text
                
                # Aplica timeout
                result = await asyncio.wait_for(_generate(), timeout=timeout)
                self.last_model_used = model_name  # Armazenar modelo usado
                return result
                
            except asyncio.TimeoutError:
                logger.warning(f"Gemini timeout for model {model_name}")
                raise TimeoutError(f"Timeout after {timeout}s")
                
            except Exception as e:
                error_msg = str(e).lower()
                
                # Quota excedida
                if 'quota' in error_msg or 'resource_exhausted' in error_msg or '429' in error_msg:
                    logger.warning(f"Quota exceeded for {model_name}")
                    
                    # Tentar próxima chave
                    if self._switch_to_next_key():
                        continue  # Retry com nova chave
                    else:
                        raise QuotaExceededError("All Gemini API keys quota exceeded")
                
                # API key inválida
                elif 'api key' in error_msg or 'invalid' in error_msg or '401' in error_msg:
                    raise APIKeyError(f"Invalid Gemini API key: {e}")
                
                # Modelo não disponível, tentar próximo
                elif 'not found' in error_msg or '404' in error_msg:
                    logger.warning(f"Model {model_name} not available, trying next")
                    continue
                
                # Outro erro
                else:
                    logger.error(f"Gemini error for {model_name}: {e}")
                    raise
        
        raise QuotaExceededError("All Gemini models failed")
    
    async def is_available(self) -> bool:
        """Verifica se Gemini está disponível"""
        if not self.api_keys:
            return False
        
        try:
            # Teste simples com timeout curto
            model = genai.GenerativeModel(self.models[0])
            await asyncio.wait_for(
                model.generate_content_async("test"),
                timeout=5
            )
            return True
        except asyncio.TimeoutError:
            return True  # Timeout não significa indisponível
        except Exception as e:
            error_msg = str(e).lower()
            # Quota excedida ainda significa "disponível" (só sem quota)
            if 'quota' in error_msg or '429' in error_msg:
                return True
            logger.warning(f"Gemini availability check failed: {e}")
            return False

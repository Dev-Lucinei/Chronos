"""
AI Provider Manager - Sistema de Fallback Multi-Modelo

Gerencia múltiplos provedores de IA com fallback automático quando um falha.
Ordem de prioridade: Gemini → Groq → Ollama
"""

import logging
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
import asyncio

logger = logging.getLogger(__name__)


class ProviderError(Exception):
    """Erro base de provider"""
    pass


class QuotaExceededError(ProviderError):
    """Quota excedida - tentar próximo provider"""
    pass


class APIKeyError(ProviderError):
    """API key inválida - pular provider"""
    pass


class TimeoutError(ProviderError):
    """Timeout - tentar próximo"""
    pass


class AIProvider(ABC):
    """Interface base para provedores de IA"""
    
    def __init__(self, name: str):
        self.name = name
        self._available = None
    
    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> str:
        """Gera resposta para o prompt"""
        pass
    
    @abstractmethod
    async def is_available(self) -> bool:
        """Verifica se o provider está disponível"""
        pass
    
    def get_name(self) -> str:
        return self.name


class AIProviderManager:
    """Gerenciador de provedores com fallback automático"""
    
    def __init__(self, providers: List[AIProvider]):
        self.providers = providers
        logger.info(f"AIProviderManager initialized with {len(providers)} providers")
    
    async def generate(self, prompt: str, max_retries: int = 3, return_metadata: bool = False, **kwargs) -> str:
        """
        Tenta gerar resposta usando providers em ordem de prioridade.
        
        Args:
            prompt: Texto para gerar resposta
            max_retries: Tentativas por provider
            return_metadata: Se True, retorna (resposta, metadata)
            **kwargs: Argumentos adicionais para o provider
            
        Returns:
            Resposta gerada OU (resposta, metadata) se return_metadata=True
            
        Raises:
            ProviderError: Se todos os providers falharem
        """
        errors = []
        
        for provider in self.providers:
            # Verificar disponibilidade
            try:
                available = await provider.is_available()
                if not available:
                    logger.warning(f"[{provider.get_name()}] Not available, skipping")
                    continue
            except Exception as e:
                logger.error(f"[{provider.get_name()}] Availability check failed: {e}")
                continue
            
            # Tentar gerar resposta
            for attempt in range(max_retries):
                try:
                    logger.info(f"[{provider.get_name()}] Attempting generation (attempt {attempt + 1}/{max_retries})")
                    result = await provider.generate(prompt, **kwargs)
                    
                    # Obter modelo usado (se disponível)
                    model_used = getattr(provider, 'last_model_used', 'unknown')
                    
                    logger.info(f"[{provider.get_name()}] ✅ Success (model: {model_used})")
                    
                    if return_metadata:
                        metadata = {
                            'provider': provider.get_name(),
                            'model': model_used,
                            'attempt': attempt + 1
                        }
                        return (result, metadata)
                    return result
                    
                except QuotaExceededError as e:
                    logger.warning(f"[{provider.get_name()}] Quota exceeded: {e}")
                    errors.append(f"{provider.get_name()}: Quota exceeded")
                    break  # Não retry, próximo provider
                    
                except TimeoutError as e:
                    logger.warning(f"[{provider.get_name()}] Timeout: {e}")
                    errors.append(f"{provider.get_name()}: Timeout")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)  # Backoff
                    else:
                        break
                        
                except APIKeyError as e:
                    logger.error(f"[{provider.get_name()}] API key error: {e}")
                    errors.append(f"{provider.get_name()}: Invalid API key")
                    break  # Não retry, próximo provider
                    
                except Exception as e:
                    logger.error(f"[{provider.get_name()}] Error: {e}")
                    errors.append(f"{provider.get_name()}: {str(e)}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                    else:
                        break
        
        # Todos falharam
        error_msg = "All AI providers failed:\n" + "\n".join(f"  - {err}" for err in errors)
        logger.error(error_msg)
        raise ProviderError(error_msg)
    
    async def health_check(self) -> Dict[str, bool]:
        """Verifica saúde de todos os providers"""
        health = {}
        for provider in self.providers:
            try:
                health[provider.get_name()] = await provider.is_available()
            except Exception as e:
                logger.error(f"Health check failed for {provider.get_name()}: {e}")
                health[provider.get_name()] = False
        return health

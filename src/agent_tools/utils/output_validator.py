"""
Módulo de validação de output para garantir que as respostas do LLM estejam no formato esperado.
Implementa lógica de 'Self-Correction' (tentar novamente com feedback de erro).
"""

import json
import yaml
import logging
from typing import Any, Dict, Union, Literal
from ..api.gemini_api import call_gemini

def validate_and_parse(
    content: str, 
    format: Literal['json', 'yaml'], 
    retry_count: int = 2,
    original_prompt: str = None
) -> Union[Dict[str, Any], list, None]:
    """
    Tenta parsear o conteúdo. Se falhar, pede para o LLM corrigir.
    
    Args:
        content: String retornada pelo LLM.
        format: 'json' ou 'yaml'.
        retry_count: Número de tentativas de correção.
        original_prompt: Prompt original (opcional, para contexto na correção).
        
    Returns:
        Objeto parseado ou None se falhar após retries.
    """
    
    # Tentar limpar blocos de código markdown (```json ... ```)
    cleaned_content = _clean_markdown_blocks(content)
    
    try:
        if format == 'json':
            return json.loads(cleaned_content)
        elif format == 'yaml':
            return yaml.safe_load(cleaned_content)
    except Exception as e:
        if retry_count > 0:
            logging.warning(f"Falha no parse ({format}): {e}. Tentando auto-correção ({retry_count} restantes)...")
            return _attempt_self_correction(content, str(e), format, retry_count - 1)
        else:
            logging.error(f"Falha final no parse ({format}): {e}")
            return None

def _clean_markdown_blocks(text: str) -> str:
    """Remove delimitadores de código markdown."""
    text = text.strip()
    if text.startswith("```"):
        # Encontrar primeira quebra de linha
        first_newline = text.find("\n")
        if first_newline != -1:
            # Remover primeira linha (```json)
            text = text[first_newline+1:]
    
    if text.endswith("```"):
        # Remover últimos 3 chars
        text = text[:-3]
        
    return text.strip()

def _attempt_self_correction(bad_content: str, error_msg: str, format: str, retries_left: int) -> Any:
    """Chama o LLM para corrigir o formato."""
    correction_prompt = f"""
    Você gerou um output que falhou na validação de formato {format.upper()}.
    
    **Erro:** {error_msg}
    
    **Seu Output Inválido:**
    ---
    {bad_content}
    ---
    
    **Tarefa:** Corrija o formato e retorne APENAS o {format.upper()} válido, sem explicações ou blocos de código markdown.
    """
    
    new_content = call_gemini(correction_prompt)
    return validate_and_parse(new_content, format, retries_left)

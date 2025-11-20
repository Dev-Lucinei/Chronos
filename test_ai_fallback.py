"""
Script para testar o sistema de fallback multi-provider
"""

import asyncio
import sys
import os

# Adicionar diretório raiz ao path
sys.path.insert(0, os.path.abspath('.'))

from src.backend.services.ai_service import ai_service

async def test_fallback():
    print("🧪 Testando AI Service com Fallback Multi-Provider\n")
    print("=" * 60)
    
    # Teste 1: Prompt simples
    print("\n📝 Teste 1: Prompt Simples")
    print("-" * 60)
    
    try:
        response, metadata = await ai_service.generate_response(
            "Say 'Hello' in one word",
            return_metadata=True
        )
        print(f"🤖 Provider: {metadata['provider']} | Modelo: {metadata['model']}")
        print(f"✅ Resposta: {response}")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # Teste 2: Explain Code
    print("\n📝 Teste 2: Explain Code")
    print("-" * 60)
    
    code = "def hello(): return 'world'"
    template = ai_service._load_prompt('explain_code.prompt')
    
    if template:
        prompt = template.format(code=code)
    else:
        prompt = f"Explain this code:\n```python\n{code}\n```"
    
    try:
        response, metadata = await ai_service.generate_response(prompt, return_metadata=True)
        print(f"🤖 Provider: {metadata['provider']} | Modelo: {metadata['model']}")
        print(f"✅ Resposta (primeiras 200 chars): {response[:200]}...")
    except Exception as e:
        print(f"❌ Erro: {e}")
    
    # Teste 3: Health Check
    print("\n📝 Teste 3: Health Check dos Providers")
    print("-" * 60)
    
    health = await ai_service.provider_manager.health_check()
    for provider_name, is_healthy in health.items():
        status = "✅ Disponível" if is_healthy else "❌ Indisponível"
        print(f"  {provider_name}: {status}")
    
    print("\n" + "=" * 60)
    print("✅ Testes concluídos!")

if __name__ == "__main__":
    asyncio.run(test_fallback())

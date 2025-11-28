import google.generativeai as genai
import os
from dotenv import load_dotenv
import time

load_dotenv()

key = os.getenv("GEMINI_API_KEY")
import pytest

if not key:
    pytest.skip("GEMINI_API_KEY not set or using dummy key")

genai.configure(api_key=key)

print("🔍 Listando modelos disponíveis...\n")
models = []
for m in genai.list_models():
    if "generateContent" in m.supported_generation_methods:
        models.append(m.name)
        print(f"✅ {m.name}")

print(f"\n📊 Total: {len(models)} modelos\n")

# Testar o primeiro modelo disponível
if models:
    test_model = models[0]
    print(f"🧪 Testando {test_model}...")
    start = time.time()
    try:
        model = genai.GenerativeModel(test_model)
        response = model.generate_content("Say 'hello' in one word")
        duration = time.time() - start
        print(f"✅ Sucesso em {duration:.2f}s: {response.text}")
    except Exception as e:
        duration = time.time() - start
        print(f"❌ Falhou em {duration:.2f}s: {e}")

import os
import sys
import google.generativeai as genai
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env na raiz do projeto
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

def configure_api():
    """Configura a API Gemini com a chave fornecida."""
    if not API_KEY:
        print("Erro: A variável de ambiente GEMINI_API_KEY não foi encontrada.", file=sys.stderr)
        print("Por favor, crie um arquivo .env na raiz do projeto com o conteúdo: GEMINI_API_KEY='SUA_CHAVE_AQUI'", file=sys.stderr)
        sys.exit(1)
    try:
        genai.configure(api_key=API_KEY)
        return True
    except Exception as e:
        print(f"Erro ao configurar a API Gemini: {e}", file=sys.stderr)
        sys.exit(1)

# Configura a API no momento da importação do módulo
IS_CONFIGURED = configure_api()

def get_available_models() -> list[str]:
    """
    Lista todos os modelos disponíveis que suportam geração de conteúdo.
    """
    if not IS_CONFIGURED:
        print("Erro: A API não está configurada.", file=sys.stderr)
        return []
    try:
        usable_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                usable_models.append(m.name)
        return usable_models
    except Exception as e:
        print(f"Erro ao listar os modelos: {e}", file=sys.stderr)
        return []

def call_gemini(prompt: str, model_name: str = "gemini-pro-latest") -> str:
    """
    Faz uma chamada para a API Gemini com o prompt fornecido.

    Args:
        prompt: O prompt a ser enviado para o modelo.
        model_name: O nome do modelo a ser usado (padrão: gemini-1.0-pro).

    Returns:
        A resposta do modelo como uma string.
    """
    if not IS_CONFIGURED:
        return "Erro: A API não está configurada. Verifique sua chave de API."

    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Erro durante a chamada da API Gemini: {e}"

def start_chat_session(model_name: str = "gemini-1.0-pro"):
    """
    Inicia uma sessão de chat interativo com o modelo Gemini.

    Args:
        model_name: O nome do modelo a ser usado (padrão: gemini-1.0-pro).

    Returns:
        Um objeto ChatSession.
    """
    if not IS_CONFIGURED:
        print("Erro: A API não está configurada. Verifique sua chave de API.", file=sys.stderr)
        return None

    try:
        model = genai.GenerativeModel(model_name)
        # Inicia o chat com um histórico vazio
        chat = model.start_chat(history=[])
        return chat
    except Exception as e:
        print(f"Erro ao iniciar a sessão de chat: {e}", file=sys.stderr)
        return None

if __name__ == '__main__':
    # Exemplo de uso e teste
    print("Testando a listagem de modelos disponíveis...")
    models = get_available_models()
    if models:
        print("Modelos que suportam 'generateContent':")
        for model in models:
            print(f"- {model}")
    else:
        print("Nenhum modelo utilizável encontrado ou ocorreu um erro.")

    print("\nTeste concluído.")
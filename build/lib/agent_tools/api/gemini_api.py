import os
import sys
import logging
import google.generativeai as genai
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env na raiz do projeto
load_dotenv()

# Carrega todas as chaves de API disponíveis (GEMINI_API_KEY, GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc.)
API_KEYS = sorted(
    [value for key, value in os.environ.items() if key.startswith("GEMINI_API_KEY") and value]
)
CURRENT_KEY_INDEX = 0


def _configure_api(api_key: str) -> bool:
    """Configura a API Gemini com a chave fornecida."""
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
    """Tenta alternar para a próxima chave de API disponível."""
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


# Configura a API no momento da importação do módulo
if not API_KEYS:
    logging.critical("Nenhuma variável de ambiente GEMINI_API_KEY foi encontrada.")
    IS_CONFIGURED = False
else:
    IS_CONFIGURED = _configure_api(API_KEYS[CURRENT_KEY_INDEX])


def get_available_models() -> list[str]:
    """
    Lista todos os modelos disponíveis que suportam geração de conteúdo.
    """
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


def call_gemini(prompt: str, model_name: str = "gemini-pro-latest") -> str:
    """
    Faz uma chamada para a API Gemini com o prompt fornecido.

    Args:
        prompt: O prompt a ser enviado para o modelo.
        model_name: O nome do modelo a ser usado (padrão: gemini-2.0-pro).

    Returns:
        A resposta do modelo como uma string.
    """
    if not IS_CONFIGURED:
        return "Erro: A API não está configurada. Verifique sua chave de API."

    while True:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            # Verifica se o erro é de cota excedida
            if "resource_exhausted" in str(e).lower() or "quota" in str(e).lower():
                if _switch_api_key():
                    continue  # Tenta novamente com a nova chave
                else:
                    return f"Erro: Todas as chaves de API excederam a cota. Último erro: {e}"
            else:
                # Para outros tipos de erro, retorna a mensagem diretamente
                logging.error(f"Erro inesperado durante a chamada da API Gemini: {e}")
                return f"Erro durante a chamada da API Gemini: {e}"


def start_chat_session(model_name: str = "gemini-2.0-pro"):
    """
    Inicia uma sessão de chat interativo com o modelo Gemini.

    Args:
        model_name: O nome do modelo a ser usado (padrão: gemini-2.0-pro).

    Returns:
        Um objeto ChatSession.
    """
    if not IS_CONFIGURED:
        logging.error("A API não está configurada para iniciar a sessão de chat.")
        return None

    try:
        model = genai.GenerativeModel(model_name)
        # Inicia o chat com um histórico vazio
        chat = model.start_chat(history=[])
        return chat
    except Exception as e:
        logging.error(f"Erro ao iniciar a sessão de chat: {e}")
        return None


if __name__ == "__main__":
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

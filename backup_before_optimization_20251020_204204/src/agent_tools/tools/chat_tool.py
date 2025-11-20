import sys
import os

from ..api.gemini_api import start_chat_session, get_available_models
from ..core.view import ConsoleView

def main():
    """
    Função principal para iniciar e gerenciar o chat interativo.
    """
    view = ConsoleView()
    view.display_message("--- Iniciando Chat Interativo com o Agente Gemini ---")

    available_models = get_available_models()
    selected_model = view.prompt_for_model_choice(available_models)

    if not selected_model:
        return

    view.display_message(f"Você selecionou: {selected_model}\n")
    view.display_message("Iniciando sessão de chat... Digite 'sair' ou 'exit' para encerrar.")
    view.display_message("-" * 60)

    chat_session = start_chat_session(model_name=selected_model)

    if not chat_session:
        print("ERRO FATAL: Não foi possível iniciar a sessão de chat.", file=sys.stderr)
        return

    while True:
        try:
            user_input = view.get_user_input()

            if user_input.lower() in ["sair", "exit", "quit"]:
                view.show_shutdown_message()
                break
            
            response = chat_session.send_message(user_input)
            view.display_message(f"\nAgente: {response.text}\n")

        except (KeyboardInterrupt, EOFError):
            view.show_shutdown_message()
            break
        except Exception as e:
            view.display_error(f"\nOcorreu um erro inesperado durante o chat: {e}")
            break

if __name__ == "__main__":
    main()

import sys
import os

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import start_chat_session, get_available_models

def choose_model() -> str | None:
    """
    Lista os modelos disponíveis e solicita que o usuário escolha um.
    """
    print("Buscando modelos disponíveis...")
    available_models = get_available_models()
    
    # Filtra para incluir apenas modelos 'gemini'
    gemini_models = [m for m in available_models if 'gemini' in m]

    if not gemini_models:
        print("Nenhum modelo Gemini compatível encontrado.", file=sys.stderr)
        return None

    print("\nPor favor, escolha um modelo para o chat:")
    for i, model_name in enumerate(gemini_models):
        print(f"  [{i + 1}] {model_name}")

    while True:
        try:
            choice = input(f"Digite o número do modelo (1-{len(gemini_models)}): ")
            choice_index = int(choice) - 1
            if 0 <= choice_index < len(gemini_models):
                selected_model = gemini_models[choice_index]
                print(f"Você selecionou: {selected_model}\n")
                return selected_model
            else:
                print("Seleção inválida. Por favor, tente novamente.")
        except ValueError:
            print("Entrada inválida. Por favor, digite um número.")
        except (KeyboardInterrupt, EOFError):
            print("\nSeleção de modelo cancelada.")
            return None


def main():
    """
    Função principal para iniciar e gerenciar o chat interativo.
    """
    print("--- Iniciando Chat Interativo com o Agente Gemini ---")
    
    selected_model = choose_model()
    if not selected_model:
        return

    print("Iniciando sessão de chat... Digite 'sair' ou 'exit' para encerrar.")
    print("-" * 60)

    chat_session = start_chat_session(model_name=selected_model)

    if not chat_session:
        print("ERRO FATAL: Não foi possível iniciar a sessão de chat.", file=sys.stderr)
        return

    while True:
        try:
            user_input = input("Você: ")

            if user_input.lower() in ["sair", "exit", "quit"]:
                print("\n--- Sessão de chat encerrada. ---")
                break
            
            response = chat_session.send_message(user_input)
            print(f"\nAgente: {response.text}\n")

        except (KeyboardInterrupt, EOFError):
            print("\n\n--- Sessão de chat encerrada pelo usuário. ---")
            break
        except Exception as e:
            print(f"\nOcorreu um erro inesperado durante o chat: {e}", file=sys.stderr)
            break

if __name__ == "__main__":
    main()
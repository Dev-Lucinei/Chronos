import sys
from typing import List

class ConsoleView:
    """Responsável por toda a entrada e saída do console."""

    def get_user_input(self) -> str:
        """Captura a entrada do usuário."""
        return input("Você: ")

    def display_message(self, message: str, is_agent: bool = True):
        """Exibe uma mensagem formatada no console."""
        prefix = "Agente: " if is_agent else ""
        full_message = f"{prefix}{message}\n"
        # Imprime de forma segura, lidando com possíveis erros de codificação no console
        safe_message = full_message.encode(sys.stdout.encoding, errors='replace').decode(sys.stdout.encoding)
        print(safe_message)

    def display_error(self, message: str):
        """Exibe uma mensagem de erro formatada no console."""
        full_message = f"ERRO: {message}"
        # Garante que a mensagem de erro também seja impressa de forma segura
        safe_message = full_message.encode(sys.stderr.encoding, errors='replace').decode(sys.stderr.encoding)
        print(safe_message, file=sys.stderr)

    def display_tool_list(self, tools: dict):
        """Exibe a lista de ferramentas disponíveis."""
        self.display_message("As seguintes ferramentas estão disponíveis:", is_agent=False)
        for intent, script in tools.items():
            self.display_message(f"  - {intent} (executa '{script}')", is_agent=False)

    def show_startup_message(self):
        print("--- Agente de Codificação Iniciado ---\nDigite 'sair' ou 'exit' para encerrar a sessão.\n" + "---" * 10)

    def show_shutdown_message(self):
        print("\n\n--- Sessão do Agente encerrada pelo usuário. ---")

    def prompt_for_model_choice(self, available_models: List[str]) -> str:
        """
        Filtra os modelos Gemini, exibe uma lista numerada e captura a escolha do usuário.
        Retorna o nome do modelo escolhido.
        """
        # Filtra para incluir apenas modelos 'gemini' e remove duplicatas
        gemini_models = sorted(list(set([m for m in available_models if 'gemini' in m])))

        if not gemini_models:
            self.display_error("Nenhum modelo Gemini compatível encontrado.")
            sys.exit(1)

        self.display_message("\nPor favor, escolha um modelo para o raciocínio do agente:", is_agent=False)
        for i, model_name in enumerate(gemini_models):
            # Exibe sem o prefixo "Agente: "
            print(f"  [{i + 1}] {model_name}")

        while True:
            try:
                choice = input(f"Digite o número do modelo (1-{len(gemini_models)}): ")
                choice_index = int(choice) - 1
                if 0 <= choice_index < len(gemini_models):
                    return gemini_models[choice_index]
                else:
                    self.display_error("Seleção inválida. Por favor, tente novamente.")
            except (ValueError, IndexError):
                self.display_error("Entrada inválida. Por favor, digite um número da lista.")
            except (KeyboardInterrupt, EOFError):
                self.show_shutdown_message()
                sys.exit(0)

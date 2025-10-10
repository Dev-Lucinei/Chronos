import sys

class ConsoleView:
    """Responsável por toda a entrada e saída do console."""

    def get_user_input(self) -> str:
        """Captura a entrada do usuário."""
        return input("Você: ")

    def display_message(self, message: str, is_agent: bool = True):
        """Exibe uma mensagem formatada no console."""
        prefix = "Agente: " if is_agent else ""
        print(f"{prefix}{message}\n")

    def display_tool_list(self, tools: dict):
        """Exibe a lista de ferramentas disponíveis."""
        self.display_message("As seguintes ferramentas estão disponíveis:", is_agent=False)
        for intent, script in tools.items():
            self.display_message(f"  - {intent} (executa '{script}')", is_agent=False)

    def show_startup_message(self):
        print("--- Agente de Codificação Iniciado ---\nDigite 'sair' ou 'exit' para encerrar a sessão.\n" + "---" * 10)

    def show_shutdown_message(self):
        print("\n\n--- Sessão do Agente encerrada pelo usuário. ---")
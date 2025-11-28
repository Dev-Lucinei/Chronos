import sys
from typing import List


class ConsoleView:
    """Responsável por toda a entrada e saída do console."""

    def _safe_print(self, message: str, file=None) -> None:
        """
        Helper centralizado para impressão segura com encoding/decoding.

        Este método garante que mensagens sejam impressas corretamente,
        independentemente do encoding do terminal, usando fallback robusto
        para erros de encoding.

        Args:
            message: A mensagem a ser impressa
            file: Arquivo de destino (stdout ou stderr). Se None, usa stdout.

        Returns:
            None

        Note:
            Em caso de erro de encoding, usa 'replace' para substituir
            caracteres problemáticos e garante que a mensagem seja exibida.
            Se houver erro crítico, faz fallback para print básico em stderr.
        """
        try:
            target_file = file or sys.stdout
            encoding = target_file.encoding or "utf-8"
            safe_message = message.encode(encoding, errors="replace").decode(encoding)
            print(safe_message, file=target_file)
        except Exception as e:
            # Fallback para print básico em caso de erro crítico
            print(f"[Erro de encoding: {e}] {message}", file=sys.stderr)

    def get_user_input(self) -> str:
        """Captura a entrada do usuário."""
        return input("Você: ")

    def display_message(self, message: str, is_agent: bool = True):
        """Exibe uma mensagem formatada no console."""
        prefix = "Agente: " if is_agent else ""
        full_message = f"{prefix}{message}\n"
        self._safe_print(full_message)

    def display_error(self, message: str):
        """Exibe uma mensagem de erro formatada no console."""
        full_message = f"ERRO: {message}"
        self._safe_print(full_message, sys.stderr)

    def display_progress(self, message: str, step: int = None, total: int = None):
        """Exibe uma mensagem de progresso formatada."""
        if step is not None and total is not None:
            progress_info = f"[{step}/{total}]"
            full_message = f"🔄 {progress_info} {message}"
        else:
            full_message = f"🔄 {message}"
        self._safe_print(full_message)

    def display_optimization_info(self, strategy: str, details: str = None):
        """Exibe informações sobre otimização aplicada."""
        if details:
            full_message = f"⚡ Otimização: {strategy} - {details}"
        else:
            full_message = f"⚡ Otimização: {strategy}"
        self._safe_print(full_message)

    def display_performance_metrics(self, metrics: dict):
        """Exibe métricas de performance de forma formatada."""
        self.display_message("📊 Métricas de Performance:", is_agent=False)
        for key, value in metrics.items():
            if isinstance(value, float):
                formatted_value = f"{value:.2f}"
            else:
                formatted_value = str(value)
            self.display_message(f"  • {key}: {formatted_value}", is_agent=False)

    def display_tool_list(self, tools: dict):
        """Exibe a lista de ferramentas disponíveis."""
        self.display_message("As seguintes ferramentas estão disponíveis:", is_agent=False)
        for intent, script in tools.items():
            self.display_message(f"  - {intent} (executa '{script}')", is_agent=False)

    def show_startup_message(self):
        """Exibe mensagem de inicialização do agente."""
        startup_msg = (
            "--- Agente de Codificação Iniciado ---\nDigite 'sair' ou 'exit' para encerrar a sessão.\n"
            + "---" * 10
        )
        self._safe_print(startup_msg)

    def show_shutdown_message(self):
        """Exibe mensagem de encerramento do agente."""
        self._safe_print("\n\n--- Sessão do Agente encerrada pelo usuário. ---")

    def prompt_for_model_choice(self, available_models: List[str]) -> str:
        """
        Filtra os modelos Gemini, exibe uma lista numerada e captura a escolha do usuário.
        Retorna o nome do modelo escolhido.
        """
        # Filtra para incluir apenas modelos 'gemini' e remove duplicatas
        gemini_models = sorted(list(set([m for m in available_models if "gemini" in m])))

        if not gemini_models:
            self.display_error("Nenhum modelo Gemini compatível encontrado.")
            sys.exit(1)

        self.display_message(
            "\nPor favor, escolha um modelo para o raciocínio do agente:", is_agent=False
        )
        for i, model_name in enumerate(gemini_models):
            # Exibe sem o prefixo "Agente: "
            self._safe_print(f"  [{i + 1}] {model_name}")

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

import sys


class ToolRegistry:
    """
    Gerencia o registro e a descoberta de ferramentas disponíveis para o agente.
    Mapeia intenções a caminhos de scripts de ferramentas.
    """

    def __init__(self):
        self._tools = {}

    def register_tool(self, intent: str, tool_script_path: str):
        """
        Registra uma ferramenta associando uma intenção a um script.
        Args:
            intent: A intenção que esta ferramenta pode cumprir (ex: 'analyze_quality').
            tool_script_path: O caminho relativo ou absoluto para o script da ferramenta.
        """
        self._tools[intent] = tool_script_path
        print(
            f"DEBUG: Ferramenta '{intent}' registrada com script '{tool_script_path}'.",
            file=sys.stderr,
        )

    def get_tool_path(self, intent: str) -> str | None:
        """
        Retorna o caminho do script da ferramenta associada a uma intenção.
        Args:
            intent: A intenção a ser buscada.
        Returns:
            O caminho do script da ferramenta ou None se não encontrada.
        """
        return self._tools.get(intent)

    def list_tools(self) -> dict:
        """
        Lista todas as ferramentas registradas.
        """
        return self._tools

from tool_registry import ToolRegistry

class ApplicationState:
    """Gerencia todo o estado da aplicação (o Modelo)."""
    def __init__(self):
        self.tool_registry = ToolRegistry()
        self.conversation_history = []
        self.reasoning_model = None

    def add_to_history(self, user_message: str, agent_message: str):
        """Adiciona uma interação ao histórico da conversa."""
        self.conversation_history.append({"user": user_message, "agent": agent_message})

    def get_history(self) -> list:
        """Retorna o histórico completo da conversa."""
        return self.conversation_history

    def set_reasoning_model(self, model_name: str):
        """Define o modelo de IA a ser usado para raciocínio."""
        self.reasoning_model = model_name
"""
Intent Resolution Strategies.

Este módulo define as estratégias para resolução de intenção offline.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
import re
import logging

logger = logging.getLogger(__name__)


class IntentStrategy(ABC):
    """Classe base para estratégias de intenção."""

    def __init__(self, file_loader: Callable[[str], Optional[str]] = None):
        self.file_loader = file_loader

    @property
    @abstractmethod
    def intent_name(self) -> str:
        """Nome da intenção que esta estratégia resolve."""
        pass

    @property
    @abstractmethod
    def keywords(self) -> List[str]:
        """Lista de palavras-chave que acionam esta estratégia."""
        pass

    def matches(self, user_input: str) -> bool:
        """Verifica se o input do usuário corresponde a esta estratégia."""
        user_lower = user_input.lower()
        return any(keyword in user_lower for keyword in self.keywords)

    @abstractmethod
    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        """Extrai parâmetros do input do usuário."""
        pass

    def _find_filename(self, text: str, extensions: List[str]) -> Optional[str]:
        """Helper para encontrar nomes de arquivo no texto."""
        patterns = [
            r"['\"]([^'\"]+\.[a-zA-Z0-9]+)['\"]",  # Quoted filenames
            r"\b([\w\-\.]+\.[a-zA-Z0-9]+)\b",  # Unquoted filenames
        ]

        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if any(match.endswith(ext) for ext in extensions):
                    return match
        return None


class DecomposeTasksStrategy(IntentStrategy):
    @property
    def intent_name(self) -> str:
        return "decompose_tasks"

    @property
    def keywords(self) -> List[str]:
        return ["decomp", "tarefa", "task", "plano"]

    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        parameters = {}
        filename = self._find_filename(user_input, [".md"])

        if filename:
            content = None
            if self.file_loader:
                content = self.file_loader(filename)

            if content:
                parameters["design_document"] = content
            else:
                parameters[
                    "design_document"
                ] = f"# Design do arquivo {filename}\n\nConteúdo não pôde ser carregado."
        else:
            if ":" in user_input:
                parameters["design_document"] = user_input.split(":", 1)[1].strip()
            else:
                parameters["design_document"] = "# Design Básico\n\nDetalhes pendentes."

        return parameters


class ExecuteSafelyStrategy(IntentStrategy):
    @property
    def intent_name(self) -> str:
        return "execute_safely"

    @property
    def keywords(self) -> List[str]:
        return ["execut", "rodar", "run"]

    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        parameters = {}
        code_match = re.search(r"código[:\s]*(.+)", user_input, re.IGNORECASE)
        parameters["code"] = code_match.group(1).strip() if code_match else 'print("Hello World")'
        return parameters


class ValidateImplementationStrategy(IntentStrategy):
    @property
    def intent_name(self) -> str:
        return "validate_implementation"

    @property
    def keywords(self) -> List[str]:
        return [
            "valid",
            "verific",
            "check",
            "validation_tool",
            "aderencia",
            "aderência",
            "analise.*código",
            "analisar.*código",
            "valide.*implementação",
        ]

    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        parameters = {}
        filename = self._find_filename(user_input, [".py"])

        if filename:
            parameters["implementation_code"] = filename  # Será carregado depois pelo Orchestrator
            parameters["task_description"] = f"Validar implementação de {filename}"
        else:
            parameters["implementation_code"] = "# Código não especificado"
            parameters["task_description"] = "Validar implementação"

        return parameters


class ChatStrategy(IntentStrategy):
    @property
    def intent_name(self) -> str:
        return "chat"

    @property
    def keywords(self) -> List[str]:
        return ["chat", "conversa", "fale"]

    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        return {"message": user_input}


# Estratégias simples que não requerem extração complexa
class SimpleIntentStrategy(IntentStrategy):
    def __init__(self, name: str, keywords: List[str], file_loader=None):
        super().__init__(file_loader)
        self._name = name
        self._keywords = keywords

    @property
    def intent_name(self) -> str:
        return self._name

    @property
    def keywords(self) -> List[str]:
        return self._keywords

    def extract_parameters(self, user_input: str) -> Dict[str, Any]:
        return {}

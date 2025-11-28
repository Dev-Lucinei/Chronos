"""Modelos para o servidor MCP."""

from dataclasses import dataclass
from typing import List, Any, Optional


@dataclass
class ToolParameter:
    """Parâmetro de uma ferramenta."""

    name: str
    type: str
    description: str
    required: bool = True


@dataclass
class ToolDefinition:
    """Definição de uma ferramenta."""

    name: str
    description: str
    parameters: List[ToolParameter]
    function: Optional[Any] = None

"""
Modelos de dados Pydantic para o servidor MCP.

Define os schemas para as requisições e respostas do protocolo,
garantindo a validação e a documentação automática da API.
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any


class ToolParameter(BaseModel):
    """Define um parâmetro para uma ferramenta."""

    name: str = Field(..., description="O nome do parâmetro.")
    type: str = Field(..., description="O tipo de dado do parâmetro (ex: 'string', 'integer').")
    description: str = Field(..., description="Uma descrição do que o parâmetro faz.")


class ToolDefinition(BaseModel):
    """Define o schema para uma única ferramenta que pode ser chamada."""

    name: str = Field(..., description="O nome da ferramenta.")
    description: str = Field(..., description="Uma descrição detalhada do que a ferramenta faz.")
    parameters: List[ToolParameter] = Field(
        default_factory=list, description="Uma lista de parâmetros que a ferramenta aceita."
    )


class ToolCallRequest(BaseModel):
    """Representa o corpo da requisição para uma chamada de ferramenta."""

    args: Dict[str, Any] = Field(
        ..., description="Um dicionário de argumentos para a chamada da ferramenta."
    )


class ToolExecutionResponse(BaseModel):
    """Representa a resposta da execução de uma ferramenta."""

    result: Any = Field(..., description="O resultado da execução da ferramenta.")

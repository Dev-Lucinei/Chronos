from textwrap import dedent
from ..methodology.spec_tool import generate_spec

def create_requirements_spec(task_description: str) -> str:
    """
    Usa a API Gemini para transformar uma descrição de tarefa em uma especificação YAML/Markdown estruturada.
    
    NOTA: Esta função agora é um wrapper para `agent_tools.methodology.spec_tool.generate_spec`
    para evitar duplicação de lógica. A saída agora é Markdown estruturado em vez de YAML puro,
    o que é mais rico e alinhado com o padrão do projeto.
    """
    try:
        # Reutiliza a lógica robusta do spec_tool
        result = generate_spec(task_description)
        return result.get("requirements_content", "")
    except Exception as e:
        return f"Erro ao gerar especificações: {str(e)}"

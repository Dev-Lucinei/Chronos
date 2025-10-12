from textwrap import dedent
from pathlib import Path

from ..api.gemini_api import call_gemini

def create_action_plan(task_description: str = None, context_content: str = None) -> str:
    """
    Usa a API Gemini para gerar um plano de ação detalhado a partir de uma descrição de tarefa ou do conteúdo de arquivos de contexto.
    """
    if not task_description and not context_content:
        return "Erro: É necessário fornecer uma descrição da tarefa ou arquivos de contexto para criar um plano."

    context_str = ""
    if task_description:
        context_str += f"Descrição da Tarefa: {task_description}\n\n"

    if context_content:
        context_str += f"Arquivos de Contexto:\n{context_content}"

    prompt = f"""
       Você é um gerente de projetos de software de IA, encarregado de criar um plano de ação detalhado e acionável para um desenvolvedor.
       A saída DEVE ser EXCLUSIVAMENTE um documento YAML estruturado, sem qualquer texto adicional, introdução ou conclusão.

O plano deve ser técnico, prático e de fácil execução, aderindo rigorosamente à seguinte estrutura YAML:

`project_plan`: (Chave principal)
  `phases`: (Lista)
    - `name`: (String) Título descritivo da fase (ex: "Fase 1: Análise e Planejamento").
      `tasks`: (Lista)
        - `id`: (String) Identificador único para a tarefa (ex: T1.1).
          `description`: (String) Descrição clara e atômica da tarefa a ser executada.
          `deliverable`: (String) Resultado ou artefato esperado após a conclusão da tarefa.
          `dependencies`: (Lista de Strings) Lista de IDs de tarefas precedentes (use `[]` se não houver dependências).

O plano deve cobrir um ciclo de vida completo de desenvolvimento de software de IA, com fases lógicas e tarefas bem definidas. Mesmo na ausência de um contexto de projeto específico, gere um plano modelo robusto e aplicável, mantendo um tom estritamente técnico e objetivo.
    
    
    **Contexto do Projeto Fornecido:**
    ---
    {context_str}
    ---
    """

    try:
        # Chama a API Gemini para gerar o plano
        action_plan = call_gemini(dedent(prompt))

        # Salva o plano em um arquivo local
        output_filename = "action_plan.yaml"
        try:
            Path(output_filename).write_text(action_plan, encoding="utf-8")
            return f"Plano de ação gerado com sucesso e salvo como '{output_filename}'.\n\n---\n{action_plan}"
        except Exception as e:
            return f"Erro ao salvar o plano de ação no arquivo: {e}\n\n---\n{action_plan}"

    except Exception as e:
        return f"Erro ao gerar o plano de ação: {e}"

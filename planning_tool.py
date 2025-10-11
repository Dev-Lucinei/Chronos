import sys
import os
from textwrap import dedent
from pathlib import Path

from .gemini_api import call_gemini

def create_action_plan(task_description: str = None, context_files: list[str] = None) -> str:
    """
    Usa a API Gemini para gerar um plano de ação detalhado a partir de uma descrição de tarefa ou do conteúdo de arquivos de contexto.
    """
    if not task_description and not context_files:
        return "Erro: É necessário fornecer uma descrição da tarefa ou arquivos de contexto para criar um plano."

    context_str = ""
    if task_description:
        context_str += f"Descrição da Tarefa: {task_description}\n\n"

    if context_files:
        aggregated_content = ""
        for file_path in context_files:
            try:
                content = Path(file_path).read_text(encoding="utf-8")
                aggregated_content += f"--- Conteúdo de: {os.path.basename(file_path)} ---\n{content}\n\n"
            except FileNotFoundError:
                return f"Erro: O arquivo de contexto '{file_path}' não foi encontrado."
            except Exception as e:
                return f"Erro ao ler o arquivo '{file_path}': {e}"
        
        if aggregated_content:
            context_str += f"Arquivos de Contexto:\n{aggregated_content}"

    prompt = f"""
       Você é um gerente de projetos de software de IA, encarregado de criar um plano de ação detalhado e acionável para um desenvolvedor. A saída DEVE ser EXCLUSIVAMENTE um documento YAML estruturado, sem qualquer texto adicional, introdução ou conclusão.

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
        return action_plan
    except Exception as e:
        return f"Erro ao gerar o plano de ação: {e}"

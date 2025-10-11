import sys
import os
from pathlib import Path
from textwrap import dedent

from .gemini_api import call_gemini

def generate_project_documentation(project_path: str) -> str:
    """
    Usa a API Gemini para gerar a documentação de um projeto inteiro,
    varrendo seus arquivos e agregando o conteúdo.
    """
    aggregated_code = ""
    files_to_document = []

    # Ignorar o ambiente virtual e arquivos __pycache__
    excluded_dirs = {'venv', '__pycache__', '.git', '.checkpoints'}

    try:
        for root, dirs, files in os.walk(project_path):
            # Remove diretórios excluídos da busca para não percorrê-los
            dirs[:] = [d for d in dirs if d not in excluded_dirs]

            for file in files:
                if file.endswith(".py"):
                    file_path = Path(root) / file
                    files_to_document.append(file_path)

        if not files_to_document:
            return "Nenhum arquivo .py encontrado no diretório especificado."

        aggregated_code += "--- CONTEÚDO DOS ARQUIVOS DO PROJETO ---\n\n"
        for file_path in files_to_document:
            # Use um caminho relativo para a documentação
            try:
                relative_path = file_path.relative_to(Path(project_path).parent)
            except ValueError:
                relative_path = file_path
            aggregated_code += f"### Arquivo: {str(relative_path).replace('\\', '/')} ###\n"
            aggregated_code += "```python\n"
            aggregated_code += file_path.read_text(encoding="utf-8")
            aggregated_code += "\n```\n\n"

    except Exception as e:
        return f"Erro ao ler os arquivos do projeto: {e}"

    prompt = f"""
    Você é um escritor técnico de software sênior. Sua tarefa é gerar uma documentação abrangente e de alto nível para um novo projeto de software, no formato de um arquivo README.md.

    Analise o conteúdo agregado de todos os arquivos de código-fonte do projeto fornecidos abaixo.

    Sua documentação em Markdown deve incluir as seguintes seções:
    1.  **Visão Geral do Projeto:** Um parágrafo descrevendo o propósito e a funcionalidade principal do projeto.
    2.  **Arquitetura e Filosofia:** Como as ferramentas interagem? Qual é a ideia central por trás delas?
    3.  **Descrição das Ferramentas:** Uma seção para cada arquivo `.py`, explicando seu propósito e como usá-lo a partir da linha de comando.
    4.  **Como Começar:** Instruções claras sobre como configurar o ambiente e instalar as dependências (a partir do `requirements.txt`).

    Seja claro, conciso e organize bem a informação.

    {aggregated_code}
    """

    documentation = call_gemini(dedent(prompt))

    # Salva a documentação em um arquivo README_gerado.md no diretório do projeto
    output_path = Path(project_path) / "README_gerado.md"
    try:
        output_path.write_text(documentation, encoding="utf-8")
        success_message = f"Documentação gerada com sucesso e salva em: {str(output_path).replace('\\', '/')}"
        return success_message
    except Exception as e:
        error_message = f"Erro ao salvar o arquivo de documentação: {e}"
        return error_message

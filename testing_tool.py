import argparse
import sys
import os
from pathlib import Path
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def scaffold_test_file(source_file_path: str, framework: str = "pytest") -> str:
    """
    Usa a API Gemini para gerar um esqueleto de arquivo de teste para um arquivo de código-fonte.
    """
    try:
        source_code = Path(source_file_path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"Erro: O arquivo de origem '{source_file_path}' não foi encontrado."
    except Exception as e:
        return f"Erro ao ler o arquivo de origem: {e}"

    if framework == "pytest":
        prompt = f"""
        Você é um engenheiro de software especialista em testes. Sua tarefa é criar um arquivo de teste inicial (scaffold) para o código-fonte Python fornecido.

        Analise o código-fonte abaixo e, para cada função ou método de classe público, crie uma função de teste correspondente com um `assert False, "Teste não implementado"`.
        - Use o framework pytest.
        - Inclua os imports necessários.
        - Adicione comentários 'TODO' para guiar o desenvolvedor.

        A saída deve ser apenas o código Python do arquivo de teste.

        **Código-Fonte:**
        ---
        # Arquivo: {Path(source_file_path).name}
        {source_code}
        ---
        """
        test_scaffold = call_gemini(dedent(prompt))
        return test_scaffold
    else:
        return f"# O framework '{framework}' não é suportado nesta versão."


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Cria o esqueleto de um novo arquivo de teste usando a API Gemini."
    )
    parser.add_argument("source_file", type=str, help="Caminho para o arquivo de código-fonte.")
    parser.add_argument(
        "--framework",
        type=str,
        default="pytest",
        choices=["pytest"],
        help="O framework de teste a ser usado.",
    )
    args = parser.parse_args()

    print(f"--- Esqueleto de Teste para {args.source_file} (Gerado pela API) ---")
    test_content = scaffold_test_file(args.source_file, args.framework)
    print(test_content)
    print("--- Fim do Esqueleto de Teste ---")

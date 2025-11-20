"""
Ferramenta de testes com suporte a geração de scaffold e execução.
"""

import subprocess
from pathlib import Path
from textwrap import dedent
from typing import Optional, Tuple

from ..api.gemini_api import call_gemini
from ..utils.ui_feedback import ui

def scaffold_test_file(source_file_path: str, framework: str = "pytest") -> str:
    """
    Usa a API Gemini para gerar um esqueleto de arquivo de teste para um arquivo de código-fonte.
    """
    if not Path(source_file_path).exists():
        return f"Erro: O arquivo de origem '{source_file_path}' não foi encontrado."

    ui.log(f"🧪 Gerando testes para: {Path(source_file_path).name}")

    try:
        with ui.progress("Lendo arquivo de origem..."):
            source_code = Path(source_file_path).read_text(encoding="utf-8")
    except Exception as e:
        return f"Erro ao ler o arquivo de origem: {e}"

    if framework == "pytest":
        prompt = f"""
        Você é um engenheiro de software especialista em testes.
        Sua tarefa é criar um arquivo de teste inicial (scaffold) para o código-fonte Python fornecido.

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
        
        with ui.progress("Gerando scaffold de testes com IA..."):
            test_scaffold = call_gemini(dedent(prompt))
            
        return test_scaffold
    else:
        return f"# O framework '{framework}' não é suportado nesta versão."

def run_tests(test_path: str, verbose: bool = False) -> Tuple[bool, str]:
    """
    Executa testes usando pytest.

    Args:
        test_path: Caminho para o arquivo ou diretório de testes.
        verbose: Se True, exibe saída detalhada (-v).

    Returns:
        Tuple[bool, str]: (Sucesso, Saída do comando)
    """
    if not Path(test_path).exists():
        return False, f"Erro: Caminho de teste '{test_path}' não encontrado."

    ui.log(f"🚀 Executando testes em: {test_path}")

    command = ["pytest", test_path]
    if verbose:
        command.append("-v")

    try:
        with ui.progress("Rodando testes..."):
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False  # Não levantar exceção em caso de falha nos testes
            )

        output = result.stdout
        if result.stderr:
            output += "\nErrors:\n" + result.stderr

        if result.returncode == 0:
            ui.log("✅ Todos os testes passaram!", style="green")
            return True, output
        else:
            ui.log("❌ Alguns testes falharam.", style="red")
            return False, output

    except FileNotFoundError:
        return False, "Erro: 'pytest' não encontrado. Certifique-se de que está instalado."
    except Exception as e:
        return False, f"Erro inesperado ao executar testes: {e}"

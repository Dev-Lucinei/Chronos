import argparse
import sys
import os
from pathlib import Path
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

def analyze_code_quality(file_path: str) -> str:
    """
    Usa a API Gemini para analisar a qualidade de um arquivo de código-fonte.
    """
    try:
        source_code = Path(file_path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return f"Erro: O arquivo '{file_path}' não foi encontrado."
    except Exception as e:
        return f"Erro ao ler o arquivo: {e}"

    prompt = f"""
    Você é um revisor de código sênior e especialista em qualidade de software. Sua tarefa é analisar o código-fonte Python fornecido e gerar um relatório de qualidade.

    No seu relatório em Markdown, avalie os seguintes pontos:
    1.  **Legibilidade:** O código é claro, bem formatado e fácil de entender?
    2.  **Complexidade:** Existem funções ou classes excessivamente complexas (alta complexidade ciclomática)?
    3.  **Boas Práticas:** O código segue as convenções da comunidade Python (PEP 8)? Ele faz um bom tratamento de erros?
    4.  **Sugestões de Refatoração:** Forneça exemplos específicos de como o código poderia ser melhorado.

    Seja crítico e forneça feedback construtivo.

    **Código-Fonte para Análise:**
    ---
    # Arquivo: {Path(file_path).name}
    {source_code}
    ---
    """

    quality_report = call_gemini(dedent(prompt))
    return quality_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Analisa a qualidade do código de um arquivo usando a API Gemini."
    )
    parser.add_argument("file_path", type=str, help="Caminho para o arquivo de código a ser analisado.")
    args = parser.parse_args()

    print(f"--- Relatório de Qualidade para {args.file_path} (Gerado pela API) ---")
    report = analyze_code_quality(args.file_path)
    print(report)
    print("--- Fim do Relatório ---")

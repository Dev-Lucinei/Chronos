import argparse
import sys
import os
from pathlib import Path
from textwrap import dedent

# Garante que o diretório 'agent_tools' esteja no path para o import funcionar
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gemini_api import call_gemini

# Limite aproximado de caracteres para evitar exceder o limite de tokens da API.
# Um token é aproximadamente 4 caracteres.
TOKEN_LIMIT_THRESHOLD = 100000

def _get_single_file_report(file_path: str, source_code: str) -> str:
    """Gera um relatório de qualidade para um único arquivo."""
    prompt = f"""
    Você é um revisor de código sênior. Sua tarefa é analisar o código-fonte Python fornecido e gerar um relatório de qualidade conciso.

    No seu relatório, avalie os seguintes pontos:
    1.  **Legibilidade e Clareza:** O código é bem formatado e fácil de entender?
    2.  **Complexidade:** Existem funções ou lógicas excessivamente complexas?
    3.  **Boas Práticas:** O código segue as convenções da comunidade Python (PEP 8)?
    4.  **Sugestões de Refatoração:** Forneça exemplos específicos de como o código poderia ser melhorado.

    **Código-Fonte para Análise:**
    ---
    # Arquivo: {file_path}
    {source_code}
    ---
    """
    return call_gemini(dedent(prompt))

def _get_project_files(path_to_analyze: str) -> tuple[list[tuple[str, str]], int]:
    """Varre um diretório e retorna uma lista de arquivos Python com seu conteúdo, e o total de caracteres."""
    project_files = []
    total_chars = 0
    for root, _, files in os.walk(path_to_analyze):
        for file in files:
            if file.endswith('.py'):
                file_path = Path(root) / file
                relative_path = file_path.relative_to(path_to_analyze)
                try:
                    content = file_path.read_text(encoding="utf-8", errors="replace")
                    total_chars += len(content)
                    project_files.append((str(relative_path), content))
                except Exception as e:
                    # Ignora arquivos que não podem ser lidos, mas registra o erro
                    print(f"DEBUG: Ignorando arquivo {file_path} devido a erro de leitura: {e}", file=sys.stderr)
                    continue
    return project_files, total_chars

def analyze_code_quality(path_to_analyze: str) -> str:
    """
    Usa a API Gemini para analisar a qualidade de um arquivo ou diretório, usando uma estratégia de lotes se necessário.
    """
    project_name = Path(path_to_analyze).name

    if not os.path.exists(path_to_analyze):
        return f"Erro: O caminho '{path_to_analyze}' não foi encontrado."

    # --- Lógica para Diretório ---
    if os.path.isdir(path_to_analyze):
        print(f"DEBUG: Analisando o diretório '{project_name}'. Calculando tamanho...", file=sys.stderr)
        project_files, total_chars = _get_project_files(path_to_analyze)

        if not project_files:
            return f"Erro: Nenhum arquivo .py encontrado no diretório '{path_to_analyze}'."

        print(f"DEBUG: Total de caracteres do projeto: {total_chars}", file=sys.stderr)

        # Se o projeto for grande, analisa em lotes
        if total_chars > TOKEN_LIMIT_THRESHOLD:
            print("DEBUG: Projeto grande detectado. Iniciando análise em lotes...", file=sys.stderr)
            individual_reports = []
            for rel_path, content in project_files:
                print(f"DEBUG: Analisando arquivo individual: {rel_path}...", file=sys.stderr)
                report = _get_single_file_report(rel_path, content)
                individual_reports.append(f"### Relatório para: {rel_path}\n\n{report}\n")
            
            print("DEBUG: Todos os arquivos analisados. Gerando relatório de síntese final...", file=sys.stderr)
            synthesis_prompt = f"""
            Você é um arquiteto de software sênior. Abaixo estão relatórios de qualidade de código para múltiplos arquivos de um mesmo projeto. Sua tarefa é sintetizar esses relatórios em uma única análise holística e de alto nível do projeto inteiro.

            Em sua síntese, foque em:
            1.  **Padrões Arquiteturais:** Identifique a arquitetura geral (se houver) e como os componentes interagem.
            2.  **Consistência e Coesão:** Aponte consistências (ou inconsistências) no estilo de código, nomeação e padrões entre os arquivos.
            3.  **Problemas Recorrentes:** Identifique problemas de qualidade ou "code smells" que aparecem em múltiplos arquivos.
            4.  **Recomendações Estratégicas:** Forneça de 3 a 5 recomendações de refatoração de alto nível que teriam o maior impacto positivo no projeto como um todo.

            Não apenas resuma os relatórios. Crie uma nova análise coesa a partir deles.

            **Relatórios Individuais para Síntese:**
            ---
            {"\n---\n".join(individual_reports)}
            ---
            """
            final_report = call_gemini(dedent(synthesis_prompt))
            return f"# Relatório de Síntese do Projeto: {project_name}\n\n" + final_report

        # Se o projeto for pequeno, analisa de uma vez
        else:
            print("DEBUG: Projeto pequeno. Analisando de uma só vez...", file=sys.stderr)
            source_code = "\n---\n".join([f"# Arquivo: {path}\n\n{content}" for path, content in project_files])
            prompt = f"""
            Você é um revisor de código sênior e especialista em arquitetura de software. Sua tarefa é analisar um projeto Python composto por múltiplos arquivos, fornecido abaixo, e gerar um relatório de qualidade holístico.

            No seu relatório em Markdown, avalie os seguintes pontos:
            1.  **Visão Geral da Arquitetura:** Descreva a arquitetura geral do projeto. Os componentes estão bem organizados e com responsabilidades claras?
            2.  **Qualidade do Código:** Avalie a qualidade geral do código em termos de legibilidade, complexidade e consistência entre os arquivos.
            3.  **Boas Práticas:** O código segue as convenções da comunidade Python (PEP 8)? O tratamento de erros é robusto?
            4.  **Sugestões de Refatoração:** Forneça exemplos específicos de como o código poderia ser melhorado, considerando o impacto no projeto como um todo.

            **Código-Fonte do Projeto para Análise:**
            ---
            {source_code}
            ---
            """
            return call_gemini(dedent(prompt))

    # --- Lógica para Arquivo Único ---
    elif os.path.isfile(path_to_analyze):
        print(f"DEBUG: Analisando arquivo único: {project_name}", file=sys.stderr)
        try:
            source_code = Path(path_to_analyze).read_text(encoding="utf-8", errors="replace")
            return _get_single_file_report(project_name, source_code)
        except Exception as e:
            return f"Erro ao ler o arquivo: {e}"
    else:
        return f"Erro: O caminho '{path_to_analyze}' não é um arquivo ou diretório válido."

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Analisa a qualidade do código de um arquivo ou diretório usando a API Gemini."
    )
    parser.add_argument("path", type=str, help="Caminho para o arquivo ou diretório de código a ser analisado.")
    args = parser.parse_args()

    print(f"--- Relatório de Qualidade para {args.path} (Gerado pela API) ---")
    report = analyze_code_quality(args.path)
    # Imprime o relatório de forma segura, lidando com possíveis erros de codificação no console
    print(report.encode(sys.stdout.encoding, errors='replace').decode(sys.stdout.encoding))
    print("--- Fim do Relatório ---")

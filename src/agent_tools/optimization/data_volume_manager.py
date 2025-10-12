import logging
from textwrap import dedent
from typing import List, Tuple

from ..api.gemini_api import call_gemini
from ..core.view import ConsoleView

class DataVolumeManager:
    """
    Gerencia o processamento de grandes volumes de dados de contexto,
    orquestrando a sumarização para otimizar as chamadas à API.
    """
    def __init__(self, view: ConsoleView, threshold: int):
        self.view = view
        self.threshold = threshold
        logging.info(f"DataVolumeManager inicializado com um limite de {self.threshold} caracteres.")

    def process_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """
        Processa uma lista de conteúdos de arquivo. Se o tamanho total exceder
        o limite, orquestra a sumarização. Caso contrário, apenas agrega o conteúdo.

        Args:
            file_contents: Uma lista de tuplas, onde cada tupla contém (nome_do_arquivo, conteúdo).

        Returns:
            Uma string única contendo o contexto agregado ou sumarizado.
        """
        total_chars = sum(len(content) for _, content in file_contents)

        if total_chars > self.threshold:
            logging.info(f"Contexto grande detectado ({total_chars} chars). Iniciando sumarização...")
            self.view.display_message("O contexto fornecido é grande. Realizando sumarização para otimizar a análise...")
            return self._summarize_content(file_contents)
        else:
            logging.debug("Contexto pequeno. Agregando conteúdo diretamente.")
            return self._aggregate_content(file_contents)

    def _aggregate_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """Simplesmente concatena o conteúdo de todos os arquivos."""
        aggregated_content = ""
        for filename, content in file_contents:
            aggregated_content += f"--- Conteúdo de: {filename} ---\n{content}\n\n"
        return aggregated_content

    def _summarize_content(self, file_contents: List[Tuple[str, str]]) -> str:
        """
        Executa um processo de sumarização em duas etapas:
        1. Gera um resumo individual para cada arquivo.
        2. Gera uma síntese final a partir dos resumos individuais.
        """
        individual_summaries = []
        for filename, content in file_contents:
            logging.debug(f"Sumarizando arquivo: {filename}")
            summary_prompt = f"Resuma o seguinte arquivo de código chamado '{filename}' de forma concisa, focando em seu propósito principal, funções e classes mais importantes:\n\n---\n{content}\n---"
            summary = call_gemini(dedent(summary_prompt))
            individual_summaries.append(f"## Resumo de: {filename}\n{summary}")

        logging.info("Todos os arquivos foram sumarizados individualmente. Gerando síntese final.")
        
        synthesis_prompt = f"""
        Abaixo estão resumos de múltiplos arquivos de um projeto.
        Sua tarefa é criar uma síntese coesa que sirva como um contexto geral do projeto.
        Combine as informações para dar uma visão holística da arquitetura, componentes principais e seus propósitos.

        Resumos Individuais:
        ---
        {''.join(individual_summaries)}
        ---
        """
        final_summary = call_gemini(dedent(synthesis_prompt))
        logging.info("Sumarização do contexto concluída.")
        return final_summary

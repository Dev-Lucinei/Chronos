import os
from pathlib import Path
from typing import List

# Conjunto padrão de diretórios e arquivos a serem ignorados ao analisar um projeto.
DEFAULT_EXCLUDED_DIRS = {"venv", "__pycache__", ".git", ".checkpoints", "node_modules", ".vscode"}
DEFAULT_EXCLUDED_FILES = {".env"}


def get_project_files(project_path: str, file_extensions: List[str] = None) -> List[Path]:
    """
    Varre um diretório de projeto e retorna uma lista de caminhos de arquivo,
    respeitando as exclusões padrão.

    Args:
        project_path: O caminho para o diretório do projeto.
        file_extensions: Uma lista de extensões de arquivo para incluir (ex: ['.py', '.md']).
                         Se None, todos os arquivos são incluídos.

    Returns:
        Uma lista de objetos Path para cada arquivo correspondente.
    """
    if file_extensions is None:
        file_extensions = [""]  # Inclui todos os arquivos se nenhuma extensão for especificada

    found_files = []
    for root, dirs, files in os.walk(project_path):
        # Remove diretórios excluídos da busca para não percorrê-los
        dirs[:] = [d for d in dirs if d not in DEFAULT_EXCLUDED_DIRS]

        for file in files:
            if file in DEFAULT_EXCLUDED_FILES:
                continue

            if any(file.endswith(ext) for ext in file_extensions):
                found_files.append(Path(root) / file)

    return found_files

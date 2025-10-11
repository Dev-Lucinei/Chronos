"""
Configurações e fixtures compartilhadas para testes.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest


# Adiciona o diretório raiz do projeto ao sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

if project_root not in sys.path:
    sys.path.insert(0, project_root)
    print(f"DEBUG: Adicionado ao sys.path para testes: {project_root}", file=sys.stderr)


@pytest.fixture
def temp_dir():
    """Cria um diretório temporário para testes."""
    temp_path = tempfile.mkdtemp()
    yield Path(temp_path)
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_files(temp_dir):
    """Cria arquivos de exemplo para testes."""
    files = {}

    # Arquivo pequeno
    small_file = temp_dir / "small.py"
    small_content = "def hello():\n    return 'Hello World'"
    small_file.write_text(small_content)
    files['small'] = (small_file, small_content)

    # Arquivo médio
    medium_file = temp_dir / "medium.py"
    medium_content = "# " + "A" * 5000 + "\ndef function():\n    pass"
    medium_file.write_text(medium_content)
    files['medium'] = (medium_file, medium_content)

    # Arquivo grande
    large_file = temp_dir / "large.py"
    large_content = "# " + "B" * 60000 + "\ndef big_function():\n    pass"
    large_file.write_text(large_content)
    files['large'] = (large_file, large_content)

    return files


@pytest.fixture
def mock_optimization_config():
    """Mock da configuração de otimização."""
    from agent_tools.optimization_models import OptimizationConfig
    return OptimizationConfig(
        small_volume_threshold=1000,
        medium_volume_threshold=10000,
        large_volume_threshold=50000,
        cache_enabled=True,
        cache_ttl_hours=1
    )


@pytest.fixture
def mock_gemini_api():
    """Mock da API Gemini para testes."""
    with patch('agent_tools.gemini_api.call_gemini') as mock:
        mock.return_value = "Mocked Gemini response"
        yield mock
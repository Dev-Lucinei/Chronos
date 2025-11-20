"""
Configuração de fixtures para testes de performance
"""

import pytest
import asyncio


def pytest_configure(config):
    """Configuração global do pytest"""
    config.addinivalue_line(
        "markers", "asyncio: mark test as async"
    )


@pytest.fixture(scope="session")
def event_loop():
    """Cria event loop para testes async"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

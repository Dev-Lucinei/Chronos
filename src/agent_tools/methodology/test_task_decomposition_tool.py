import unittest

from src.agent_tools.methodology.task_decomposition_tool import decompose_into_tasks
import re


class TestTaskDecompositionTool(unittest.TestCase):
    def test_decompose_into_tasks_initial(self):
        """
        Testa a função com um documento de design de exemplo para garantir que ela retorna uma estrutura válida.
        """
        # Exemplo de um documento de design simplificado
        design_document = """
# Documento de Design Técnico

## 3. Proposta de Arquitetura
### 3.1. Visão Geral da Arquitetura
Serão criados os seguintes novos componentes:
- **`src/utils/formatter.py`**: Novo formatador.

Os seguintes componentes existentes serão modificados:
- **`src/main.py`**: Para integrar o formatador.
"""

        # Executa a função
        tasks_document = decompose_into_tasks(design_document)

        # Verifica se a saída é uma string e contém o cabeçalho esperado
        self.assertIsInstance(tasks_document, str)
        self.assertIn("# Plano de Implementação - Tarefas", tasks_document)


if __name__ == "__main__":
    unittest.main()

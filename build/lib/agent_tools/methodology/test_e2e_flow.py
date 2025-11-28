import unittest
from unittest.mock import patch

from src.agent_tools.methodology.conductor import MethodologyConductor


class TestE2EFlow(unittest.TestCase):
    @patch("src.agent_tools.methodology.conductor.propose_design")
    @patch("src.agent_tools.methodology.conductor.analyze_impact")
    @patch("src.agent_tools.methodology.conductor.create_spec")
    def test_spec_impact_design_flow(
        self, mock_create_spec, mock_analyze_impact, mock_propose_design
    ):
        """Testa o fluxo de ponta a ponta: spec -> impact -> design."""
        # 1. Definição da Entrada
        user_request = "Criar uma nova ferramenta para converter arquivos CSV para JSON."

        # 2. Configuração dos Mocks
        spec_output = "# Especificação: Ferramenta CSV para JSON"
        impact_output = {"files_to_create": ["src/tools/csv_to_json.py"]}
        final_design_output = "# Documento de Design Técnico"

        mock_create_spec.return_value = spec_output
        mock_analyze_impact.return_value = impact_output
        mock_propose_design.return_value = final_design_output

        # 3. Execução
        conductor = MethodologyConductor()
        result = conductor.execute_flow("spec-impact-design", user_request)

        # 4. Verificação
        mock_create_spec.assert_called_once_with(user_request)
        mock_analyze_impact.assert_called_once_with(spec_output)
        mock_propose_design.assert_called_once_with(spec_output, impact_output)
        self.assertEqual(result, final_design_output)

    @patch("src.agent_tools.methodology.conductor.decompose_into_tasks")
    @patch("src.agent_tools.methodology.conductor.propose_design")
    @patch("src.agent_tools.methodology.conductor.analyze_impact")
    @patch("src.agent_tools.methodology.conductor.create_spec")
    def test_full_planning_flow(
        self, mock_create_spec, mock_analyze_impact, mock_propose_design, mock_decompose_tasks
    ):
        """Testa o fluxo completo de planejamento: spec -> impact -> design -> tasks."""
        user_request = "Criar uma nova ferramenta."

        mock_create_spec.return_value = "spec"
        mock_analyze_impact.return_value = {"impact": "data"}
        mock_propose_design.return_value = "design"
        mock_decompose_tasks.return_value = "tasks"

        conductor = MethodologyConductor()
        result = conductor.execute_flow("spec-impact-design-tasks", user_request)

        mock_decompose_tasks.assert_called_once_with("design")
        self.assertEqual(result, "tasks")


if __name__ == "__main__":
    unittest.main()

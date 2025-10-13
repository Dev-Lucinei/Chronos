import logging
from typing import Dict, Any

from .spec_tool import create_spec
from .impact_analysis_tool import analyze_impact
from .design_tool import propose_design
from .task_decomposition_tool import decompose_into_tasks

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class MethodologyConductor:
    """
    Orquestra a execução de fluxos de trabalho metodológicos,
    conectando as saídas de uma ferramenta às entradas da próxima.
    """

    def __init__(self):
        self.flows = {
            'spec-impact-design': self._execute_spec_impact_design,
            'spec-impact-design-tasks': self._execute_spec_impact_design_tasks
        }
        logging.info("MethodologyConductor inicializado com os fluxos disponíveis.")

    def execute_flow(self, flow_name: str, initial_input: Any) -> Any:
        """
        Executa um fluxo de trabalho pré-definido.
        """
        flow_to_execute = self.flows.get(flow_name)
        if not flow_to_execute:
            raise ValueError(f"Fluxo '{flow_name}' não encontrado.")
        
        logging.info(f"Iniciando o fluxo: {flow_name}")
        return flow_to_execute(initial_input)

    def _execute_spec_impact_design(self, user_request: str) -> str:
        """Executa o fluxo: spec -> impact -> design."""
        spec_document = create_spec(user_request)
        impact_analysis_result = analyze_impact(spec_document)
        design_document = propose_design(spec_document, impact_analysis_result)
        logging.info("Fluxo 'spec-impact-design' concluído com sucesso.")
        return design_document

    def _execute_spec_impact_design_tasks(self, user_request: str) -> str:
        """Executa o fluxo completo: spec -> impact -> design -> tasks."""
        design_document = self._execute_spec_impact_design(user_request)
        tasks_document = decompose_into_tasks(design_document)
        logging.info("Fluxo 'spec-impact-design-tasks' concluído com sucesso.")
        return tasks_document
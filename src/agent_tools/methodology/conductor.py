import logging
from typing import Dict, Any

from .spec_tool import generate_spec
from .impact_analyzer import analyze_impact
from .design_tool import propose_design
from .task_decomposition_tool import decompose_into_tasks
from .sandbox_executor import execute_safely, create_safe_config
from .validation_tool import validate_implementation
from .self_correction_tool import auto_correct

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_development_cycle(initial_request: str, flow_name: str = 'spec-impact-design-tasks') -> str:
    """
    Função standalone para executar ciclo de desenvolvimento metodológico.
    
    Args:
        initial_request: Solicitação inicial do usuário.
        flow_name: Nome do fluxo a executar (padrão: 'spec-impact-design-tasks').
        
    Returns:
        String com resultado do fluxo executado.
    """
    conductor = MethodologyConductor()
    return conductor.execute_flow(flow_name, initial_request)

class MethodologyConductor:
    """
    Orquestra a execução de fluxos de trabalho metodológicos,
    conectando as saídas de uma ferramenta às entradas da próxima.
    """

    def __init__(self):
        self.flows = {
            'spec-impact-design': self._execute_spec_impact_design,
            'spec-impact-design-tasks': self._execute_spec_impact_design_tasks,
            'full-development-cycle': self._execute_full_development_cycle,
            'validate-and-correct': self._execute_validate_and_correct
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
        spec_result = generate_spec(user_request)
        spec_document = spec_result["requirements_content"]
        impact_analysis_result = analyze_impact(spec_document, codebase_context=None)
        design_document = propose_design(spec_document, impact_analysis_result)
        logging.info("Fluxo 'spec-impact-design' concluído com sucesso.")
        return design_document

    def _execute_spec_impact_design_tasks(self, user_request: str) -> str:
        """Executa o fluxo completo: spec -> impact -> design -> tasks."""
        design_document = self._execute_spec_impact_design(user_request)
        tasks_document = decompose_into_tasks(design_document)
        logging.info("Fluxo 'spec-impact-design-tasks' concluído com sucesso.")
        return tasks_document
    
    def _execute_full_development_cycle(self, user_request: str) -> Dict[str, Any]:
        """Executa ciclo completo: planejamento -> implementação -> validação -> correção."""
        
        # Fase 1: Planejamento
        logging.info("Iniciando fase de planejamento...")
        tasks_document = self._execute_spec_impact_design_tasks(user_request)
        
        # Fase 2: Simulação de implementação (para demonstração)
        logging.info("Simulando implementação...")
        sample_implementation = self._generate_sample_implementation(user_request)
        
        # Fase 3: Validação
        logging.info("Validando implementação...")
        validation_result = validate_implementation(
            task_description=user_request,
            implementation_code=sample_implementation
        )
        
        # Fase 4: Correção (se necessário)
        correction_plan = None
        if not validation_result.passed:
            logging.info("Aplicando correções...")
            correction_plan = auto_correct(
                error_info=validation_result.summary,
                original_code=sample_implementation,
                context={'task_description': user_request},
                validation_result=validation_result
            )
        
        return {
            'planning': tasks_document,
            'implementation': sample_implementation,
            'validation': validation_result,
            'correction': correction_plan,
            'final_code': correction_plan.corrected_code if correction_plan else sample_implementation
        }
    
    def _execute_validate_and_correct(self, implementation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Executa apenas validação e correção de código existente."""
        
        task_description = implementation_data.get('task_description', '')
        code = implementation_data.get('code', '')
        
        if not task_description or not code:
            raise ValueError("task_description e code são obrigatórios")
        
        # Validação
        validation_result = validate_implementation(task_description, code)
        
        # Correção se necessário
        correction_plan = None
        if not validation_result.passed:
            correction_plan = auto_correct(
                error_info=validation_result.summary,
                original_code=code,
                context={'task_description': task_description},
                validation_result=validation_result
            )
        
        return {
            'validation': validation_result,
            'correction': correction_plan,
            'final_code': correction_plan.corrected_code if correction_plan else code
        }
    
    def _generate_sample_implementation(self, user_request: str) -> str:
        """Gera implementação de exemplo para demonstração."""
        
        # Esta é uma implementação simplificada para demonstração
        # Em um sistema real, isso seria feito por uma ferramenta de geração de código
        
        if 'json' in user_request.lower() and 'validar' in user_request.lower():
            return '''
import json
from typing import Dict, Any, List

def validate_json_file(file_path: str, schema: Dict[str, Any] = None) -> Dict[str, Any]:
    """Valida arquivo JSON."""
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        if schema:
            # Validação básica de schema (implementação simplificada)
            pass
        
        return {"valid": True, "data": data}
    except json.JSONDecodeError as e:
        return {"valid": False, "error": str(e)}
    except FileNotFoundError:
        return {"valid": False, "error": "Arquivo não encontrado"}

# Exemplo de uso
result = validate_json_file("test.json")
print(result)
'''
        else:
            return f'''
def solve_task():
    """Implementação para: {user_request}"""
    # TODO: Implementar funcionalidade
    pass

# Executar tarefa
solve_task()
'''
"""
MethodologyConductor: O orquestrador central do Agente Metodológico.

Este módulo contém a classe `MethodologyConductor`, que atua como uma máquina de estados
para guiar o processo de desenvolvimento de software de forma autônoma,
invocando as Ferramentas Metodológicas na sequência correta.
"""

import logging
from enum import Enum, auto
from typing import Dict, Any

# Placeholder para as futuras ferramentas metodológicas.
# Serão importadas à medida que forem sendo criadas.
from .spec_tool import generate_spec
from .impact_analysis_tool import analyze_impact
# from .design_tool import propose_design
# from .task_decomposition_tool import decompose_into_tasks

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DevelopmentState(Enum):
    """Define os estados do ciclo de vida de desenvolvimento do agente."""
    IDLE = auto()
    ANALYZING_REQUIREMENTS = auto()
    ANALYZING_IMPACT = auto()
    PLANNING_DESIGN = auto()
    PLANNING_TASKS = auto()
    EXECUTING = auto()
    VALIDATING = auto()
    CORRECTING = auto()
    DOCUMENTING = auto()
    FINISHED = auto()
    FAILED = auto()

class MethodologyConductor:
    """
    Orquestra o fluxo de trabalho de desenvolvimento metodológico.

    Atributos:
        state (DevelopmentState): O estado atual do processo.
        artifacts (Dict[str, Any]): Um dicionário para armazenar os artefatos
                                     gerados (requisitos, design, etc.).
        error_log (str): Armazena a última mensagem de erro.
    """

    def __init__(self):
        """Inicializa o MethodologyConductor."""
        self.state = DevelopmentState.IDLE
        self.artifacts: Dict[str, Any] = {}
        self.error_log: str = ""
        logging.info("MethodologyConductor inicializado no estado IDLE.")

    def run_development_cycle(self, initial_request: str):
        """
        Inicia e executa o ciclo de desenvolvimento completo.

        Args:
            initial_request: A solicitação inicial do usuário para a funcionalidade.
        
        Returns:
            str: Relatório do ciclo de desenvolvimento executado.
        """
        logging.info(f"Iniciando ciclo de desenvolvimento para: '{initial_request}'")
        self.artifacts['initial_request'] = initial_request
        self.state = DevelopmentState.ANALYZING_REQUIREMENTS

        while self.state not in [DevelopmentState.FINISHED, DevelopmentState.FAILED]:
            self._execute_current_step()

        if self.state == DevelopmentState.FINISHED:
            logging.info("Ciclo de desenvolvimento concluído com sucesso.")
            return self._generate_final_report()
        elif self.state == DevelopmentState.FAILED:
            logging.error(f"Ciclo de desenvolvimento falhou. Erro: {self.error_log}")
            return f"❌ Ciclo de desenvolvimento falhou: {self.error_log}"
    
    def _generate_final_report(self) -> str:
        """Gera relatório final do ciclo de desenvolvimento."""
        report = f"""
=== Relatório do Ciclo de Desenvolvimento Metodológico ===

**Solicitação Inicial:** {self.artifacts.get('initial_request', 'N/A')}

**Artefatos Gerados:**

1. **Especificação de Requisitos:**
{self.artifacts.get('requirements_content', 'Não gerado')}

2. **Análise de Impacto:**
- Componentes Diretos: {self.artifacts.get('impact_analysis', {}).get('direct_impact', [])}
- Componentes Indiretos: {self.artifacts.get('impact_analysis', {}).get('indirect_impact', [])}
- Nível de Risco: {self.artifacts.get('impact_analysis', {}).get('risk_level', 'N/A')}
- Estratégia de Teste: {self.artifacts.get('impact_analysis', {}).get('testing_strategy', 'N/A')}

3. **Design:** {self.artifacts.get('design_content', 'Em desenvolvimento')}

**Status Final:** ✅ Concluído com sucesso
**Estados Executados:** ANALYZING_REQUIREMENTS → ANALYZING_IMPACT → PLANNING_DESIGN
"""
        return report.strip()

    def _execute_current_step(self):
        """Executa a lógica para o estado atual da máquina de estados."""
        state_handlers = {
            DevelopmentState.ANALYZING_REQUIREMENTS: self._handle_requirement_analysis,
            DevelopmentState.ANALYZING_IMPACT: self._handle_impact_analysis,
            DevelopmentState.PLANNING_DESIGN: self._handle_design_planning,
            # Adicionar outros handlers aqui conforme são implementados
        }

        handler = state_handlers.get(self.state)
        if handler:
            try:
                handler()
            except Exception as e:
                self.error_log = f"Erro inesperado no estado {self.state.name}: {e}"
                self.state = DevelopmentState.FAILED
        else:
            self.error_log = f"Nenhum handler definido para o estado: {self.state.name}"
            self.state = DevelopmentState.FAILED

    def _handle_requirement_analysis(self):
        """
        Handler para o estado ANALYZING_REQUIREMENTS.
        Invoca a spec_tool para gerar os requisitos.
        """
        logging.info("Estado: Análise de Requisitos. Invocando spec_tool...")
        # Chama a ferramenta real para gerar os requisitos.
        result = generate_spec(self.artifacts['initial_request'])
        self.artifacts['requirements_content'] = result['requirements_content']
        logging.info("Requisitos gerados com sucesso.")
        self.state = DevelopmentState.ANALYZING_IMPACT # Transição para o próximo estado

    def _handle_impact_analysis(self):
        """
        Handler para o estado ANALYZING_IMPACT.
        Invoca a impact_analysis_tool.
        """
        logging.info("Estado: Análise de Impacto. Invocando impact_analysis_tool...")
        # Por enquanto, o contexto do código-fonte é simulado.
        # Uma implementação futura irá escanear o projeto.
        codebase_context = "Estrutura de arquivos atual: agent_tools/, tests/, run_agent.py"
        
        result = analyze_impact(self.artifacts['requirements_content'], codebase_context)
        self.artifacts['impact_analysis'] = result
        logging.info("Análise de impacto concluída.")
        self.state = DevelopmentState.PLANNING_DESIGN # Transição para o próximo estado

    def _handle_design_planning(self):
        """Handler para o estado PLANNING_DESIGN."""
        logging.info("Estado: Planejamento do Design. Invocando design_tool...")
        # Placeholder
        print("... (simulando chamada à design_tool) ...")
        self.artifacts['design_content'] = "# Design Simulado"
        logging.info("Design proposto com sucesso.")
        # A próxima transição seria para PLANNING_TASKS
        self.state = DevelopmentState.FINISHED # Finalizando por enquanto

def run_development_cycle(initial_request: str) -> str:
    """
    Função wrapper para execução do ciclo de desenvolvimento metodológico.
    
    Esta função é chamada pelo sistema de ferramentas do agent_tools.
    
    Args:
        initial_request: A solicitação inicial do usuário para a funcionalidade.
    
    Returns:
        str: Relatório do ciclo de desenvolvimento executado.
    """
    conductor = MethodologyConductor()
    return conductor.run_development_cycle(initial_request)
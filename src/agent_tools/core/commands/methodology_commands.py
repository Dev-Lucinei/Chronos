"""
Methodology Command Handlers.

Handlers para comandos relacionados à metodologia e documentação.
"""

from typing import Any
from . import CommandHandler


class SpecHelpHandler(CommandHandler):
    """Handler para exibir ajuda sobre geração de especificações."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/spec"]
    
    @property
    def category(self) -> str:
        return "methodology"
    
    def execute(self) -> bool:
        """Exibe ajuda sobre geração de especificações."""
        help_text = """
=== Geração de Especificações ===

Use: "Gere uma especificação para [descrição da funcionalidade]"

Exemplos:
- "Gere uma especificação para sistema de login"
- "Crie requisitos para API de pagamentos"
- "Especifique um sistema de notificações"

A ferramenta irá gerar:
- User Stories estruturadas
- Critérios de aceitação no formato EARS
- Requisitos não-funcionais
- Documento em formato Markdown
"""
        self.view.display_message(help_text.strip())
        return True


class ImpactHelpHandler(CommandHandler):
    """Handler para exibir ajuda sobre análise de impacto."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/impact"]
    
    @property
    def category(self) -> str:
        return "methodology"
    
    def execute(self) -> bool:
        """Exibe ajuda sobre análise de impacto."""
        help_text = """
=== Análise de Impacto Sistêmico ===

Use: "Analise o impacto de [mudança/requisito]"

Exemplos:
- "Analise o impacto de adicionar autenticação OAuth"
- "Qual o impacto de mudar o banco de dados?"
- "Avalie o impacto desta nova funcionalidade"

A ferramenta irá analisar:
- Componentes diretamente impactados
- Componentes indiretamente afetados
- Nível de risco (low/medium/high)
- Estratégia de testes recomendada
"""
        self.view.display_message(help_text.strip())
        return True


class MethodologyHelpHandler(CommandHandler):
    """Handler para exibir ajuda sobre ciclo metodológico."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/methodology"]
    
    @property
    def category(self) -> str:
        return "methodology"
    
    def execute(self) -> bool:
        """Exibe ajuda sobre o ciclo metodológico completo."""
        help_text = """
=== Desenvolvimento Metodológico ===

Use: "Execute metodologia para [projeto/funcionalidade]"

Exemplos:
- "Execute metodologia para sistema de e-commerce"
- "Inicie desenvolvimento metodológico para API REST"
- "Aplique metodologia completa para dashboard"

O ciclo metodológico inclui:
1. Análise de Requisitos (spec_tool)
2. Análise de Impacto (impact_analysis_tool)
3. Planejamento de Design
4. Decomposição de Tarefas
5. Execução e Validação

Estados da máquina:
- ANALYZING_REQUIREMENTS ✅
- ANALYZING_IMPACT ✅
- PLANNING_DESIGN ⚠️ (em desenvolvimento)
- PLANNING_TASKS ⚠️ (em desenvolvimento)
- EXECUTING ⚠️ (em desenvolvimento)
"""
        self.view.display_message(help_text.strip())
        return True


class MethodologyCommandsHelpHandler(CommandHandler):
    """Handler para exibir todos os comandos metodológicos."""
    
    @property
    def command_names(self) -> list[str]:
        return ["/methodology-help"]
    
    @property
    def category(self) -> str:
        return "methodology"
    
    def execute(self) -> bool:
        """Exibe todos os comandos metodológicos disponíveis."""
        help_text = """
=== Comandos Metodológicos ===

/spec
    Ajuda sobre geração de especificações

/impact  
    Ajuda sobre análise de impacto sistêmico

/methodology
    Ajuda sobre o ciclo metodológico completo

/methodology-help
    Mostra esta ajuda

=== Comandos de Linguagem Natural ===
- "Gere uma especificação para..."
- "Analise o impacto de..."
- "Execute metodologia para..."
- "Crie requisitos para..."
- "Avalie mudanças em..."

=== Status das Ferramentas ===
✅ spec_tool - Funcional
✅ impact_analysis_tool - Funcional  
⚠️ methodology_conductor - Parcialmente funcional
🔄 design_tool - Em desenvolvimento
🔄 task_decomposition_tool - Em desenvolvimento
"""
        self.view.display_message(help_text.strip())
        return True

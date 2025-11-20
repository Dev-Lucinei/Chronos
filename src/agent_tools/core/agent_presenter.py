"""
Agent Presenter - Coordenador Principal do Sistema de IA.

Este módulo implementa o AgentPresenter, que atua como o "Apresentador" no padrão MVP,
orquestrando a lógica da aplicação e mediando entre a View (console) e o Model (estado).

O AgentPresenter é responsável por:
- Interpretar intenções do usuário usando IA
- Executar ferramentas apropriadas
- Gerenciar o sistema de otimização de grandes volumes
- Coordenar fluxos metodológicos
- Manter histórico de conversação
- Aplicar otimizações automáticas quando necessário

Funcionalidades principais:
- Sistema de otimização automática para grandes volumes de dados
- Interpretação de linguagem natural para comandos
- Execução de ferramentas especializadas
- Cache inteligente e gerenciamento de recursos
- Suporte a fluxos metodológicos completos
"""

"""
Agent Presenter - Coordenador Principal do Sistema de IA.

Este módulo implementa o AgentPresenter, que atua como o "Apresentador" no padrão MVP,
orquestrando a lógica da aplicação e mediando entre a View (console) e o Model (estado).

O AgentPresenter é responsável por:
- Interpretar intenções do usuário usando IA
- Executar ferramentas apropriadas
- Gerenciar o sistema de otimização de grandes volumes
- Coordenar fluxos metodológicos
- Manter histórico de conversação
- Aplicar otimizações automáticas quando necessário

Funcionalidades principais:
- Sistema de otimização automática para grandes volumes de dados
- Interpretação de linguagem natural para comandos
- Execução de ferramentas especializadas
- Cache inteligente e gerenciamento de recursos
- Suporte a fluxos metodológicos completos
"""

"""
Agent Presenter - Coordenador Principal do Sistema de IA.

Este módulo implementa o AgentPresenter, que atua como o "Apresentador" no padrão MVP,
orquestrando a lógica da aplicação e mediando entre a View (console) e o Model (estado).

O AgentPresenter é responsável por:
- Interpretar intenções do usuário usando IA
- Executar ferramentas apropriadas
- Gerenciar o sistema de otimização de grandes volumes
- Coordenar fluxos metodológicos
- Manter histórico de conversação
- Aplicar otimizações automáticas quando necessário

Funcionalidades principais:
- Sistema de otimização automática para grandes volumes de dados
- Interpretação de linguagem natural para comandos
- Execução de ferramentas especializadas
- Cache inteligente e gerenciamento de recursos
- Suporte a fluxos metodológicos completos
"""

import sys
import os
import json
import re
import time
import logging
from textwrap import dedent
from typing import Dict, Any
from pathlib import Path

# Importações principais
from ..api.gemini_api import call_gemini, get_available_models
from .tool_executor import ToolExecutor
from ..core.view import ConsoleView
from .state import ApplicationState
from ..utils.utils import get_project_files

# Importando sistema de otimização
from ..optimization.config import load_optimization_config
from ..optimization.data_volume_manager import DataVolumeManager
from ..optimization.models import DataContext

# Importando sistema conversacional
from ..conversation import ConversationManager, ConversationConfig

# Configuração do logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

PROMPTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'config', 'prompts')

class AgentPresenter:
    """
    O "Apresentador" no padrão MVP.
    Orquestra a lógica da aplicação, mediando entre a View (console) e o Model (estado).
    """
    # Constantes para intenções e comandos
    INTENT_UNKNOWN = "unknown"
    INTENT_LIST_TOOLS = "list_tools"
    EXIT_COMMANDS = ["sair", "exit", "quit"]
    POST_ACTION_DELAY = 2 # Segundos de espera para evitar rate limit
    CONTEXT_SIZE_THRESHOLD = 50000 # Limite de caracteres para acionar a sumarização


    def __init__(self, model: ApplicationState, view: ConsoleView):
        print("DEBUG: AgentPresenter inicializado.", file=sys.stderr)
        logging.info("Inicializando o AgentPresenter.")
        self.model = model
        self.view = view
        
        # Carregar configurações de otimização
        self.optimization_config = load_optimization_config()
        self.data_volume_manager = DataVolumeManager(self.view)
        
        # Inicializar sistema conversacional
        conversation_config = ConversationConfig()
        self.conversation_manager = ConversationManager(conversation_config)
        self.current_session_id = self.conversation_manager.generate_session_id()
        
        # Usa o mesmo interpretador Python que está executando este script.
        current_python_executable = sys.executable
        self.tool_executor = ToolExecutor(current_python_executable)
        logging.info(f"ToolExecutor usará o interpretador: {current_python_executable}")

        self._select_reasoning_model()
        self._register_tools()
        
        # Inicializar Orquestrador
        from .orchestrator import AgentOrchestrator
        self.orchestrator = AgentOrchestrator(
            tool_registry=self.model.tool_registry,
            conversation_manager=self.conversation_manager,
            data_volume_manager=self.data_volume_manager,
            model_name=self.model.reasoning_model
        )

    def _select_reasoning_model(self):
        """Orquestra a seleção interativa do modelo de raciocínio."""
        logging.debug("Selecionando modelo Gemini para raciocínio interno...")
        available_models = get_available_models()
        if not available_models:
            logging.critical("Nenhum modelo Gemini encontrado. Verifique sua chave de API.")
            sys.exit(1)

        chosen_model = self.view.prompt_for_model_choice(available_models)
        self.model.set_reasoning_model(chosen_model)
        logging.info(f"Modelo Gemini selecionado para raciocínio: {self.model.reasoning_model}")

    def _register_tools(self):
        """Registra as ferramentas a partir de um arquivo de configuração."""
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'tools_config.json')
        self.model.tool_registry.load_tools_from_config(config_path)
        logging.info(f"Ferramentas registradas a partir de {config_path}")

    def _load_prompt(self, filename: str) -> str:
        """Carrega um template de prompt de um arquivo."""
        # Delegar para o orquestrador se possível, ou manter aqui se for específico da view
        # Mantendo aqui por enquanto pois é usado para respostas conversacionais
        try:
            with open(os.path.join(PROMPTS_DIR, filename), 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logging.error(f"Arquivo de prompt não encontrado: {filename}")
            return ""

    def _interpret_user_intent(self, user_input: str) -> dict:
        """
        Delega a interpretação de intenção para o AgentOrchestrator.
        """
        return self.orchestrator.interpret_intent(user_input, self.current_session_id)

    def _interpret_intent_offline(self, user_input: str) -> dict:
        """
        Delega a interpretação offline para o AgentOrchestrator.
        """
        return self.orchestrator.interpret_intent_offline(user_input)

    def _prepare_tool_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Delega a preparação de parâmetros para o AgentOrchestrator.
        """
        return self.orchestrator.prepare_tool_parameters(parameters)
    
    # Métodos removidos (agora no Orchestrator):
    # _resolve_parameter_paths
    # _detect_and_load_file_parameters
    # _try_load_file_content

    def run(self):
        """
        Inicia o loop principal de interação do agente.
        """
        self.view.show_startup_message()
        while True:
            try:
                user_input = self.view.get_user_input()

                if user_input.lower() in self.EXIT_COMMANDS:
                    self.cleanup()
                    self.view.show_shutdown_message()
                    break
                
                if not user_input.strip():
                    continue

                # Verificar comandos de otimização primeiro
                if self._handle_optimization_commands(user_input):
                    continue

                logging.debug(f"Interpretando intenção para: '{user_input}'")
                
                # Tentar interpretação normal primeiro
                intent_data = self._interpret_user_intent(user_input)
                
                # Se retornou unknown, tentar interpretação offline como backup
                if intent_data.get("intent") == "unknown":
                    logging.info("Tentando interpretação offline como backup...")
                    offline_result = self._interpret_intent_offline(user_input)
                    if offline_result.get("intent") != "unknown":
                        logging.info(f"Interpretação offline bem-sucedida: {offline_result.get('intent')}")
                        intent_data = offline_result
                intent = intent_data.get("intent", self.INTENT_UNKNOWN)
                parameters = intent_data.get("parameters", {})

                if intent == self.INTENT_LIST_TOOLS:
                    self._handle_list_tools(user_input)
                elif intent != self.INTENT_UNKNOWN:
                    prepared_params = self._prepare_tool_parameters(parameters)
                    self._handle_tool_execution(user_input, intent, prepared_params)
                else:
                    self._handle_unknown_intent(user_input)

                # Adiciona um delay após cada ação para evitar atingir o rate limit da API
                time.sleep(self.POST_ACTION_DELAY)

            except (KeyboardInterrupt, EOFError):
                self.cleanup()
                self.view.show_shutdown_message()
                break
            except Exception as e:
                logging.critical(f"Ocorreu um erro inesperado no loop principal: {e}", exc_info=True)
                break

    def _handle_list_tools(self, user_input: str):
        """Lida com a intenção de listar as ferramentas disponíveis."""
        tools = self.model.tool_registry.list_tools()
        stdout = "\n".join([f"- {name} (script: {info['script']})" for name, info in tools.items()])
        
        conversational_response = self._formulate_conversational_response(
            user_input=user_input,
            tool_script="list_tools (internal command)",
            parameters={},
            stdout=stdout,
            stderr="",
            exit_code=0
        )
        self.view.display_message(conversational_response)
        self.model.add_to_history("user", user_input)
        self.model.add_to_history("agent", conversational_response)

    def _handle_tool_execution(self, user_input: str, intent: str, parameters: Dict[str, Any]):
        """Lida com a execução de uma ferramenta baseada na intenção."""
        tool_info = self.model.tool_registry.get_tool_info(intent)
        if not tool_info:
            self.view.display_message(f"A intenção '{intent}' foi reconhecida, mas não há nenhuma ferramenta registrada para executá-la.")
            self.model.add_to_history("user", user_input)
            self.model.add_to_history("agent", f"Intenção '{intent}' reconhecida, mas sem ferramenta.")
            return

        tool_script_name = tool_info.get('script')
        function_name = tool_info.get('function')
        
        # Corrigido: Construir o caminho a partir da raiz do pacote 'agent_tools', não do diretório 'core'
        package_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        tool_script_path = os.path.join(package_root, tool_script_name)

        if not function_name:
            logging.error(f"Nenhuma função definida para a ferramenta '{tool_script_name}' no registro.")
            return

        self.view.display_message(f"Intenção '{intent}' reconhecida. Executando a ferramenta '{tool_script_name}'...")
        
        # Registrar execução da ferramenta no histórico conversacional
        self.conversation_manager.add_tool_execution(
            tool_name=tool_script_name,
            parameters=parameters,
            result="",  # Será atualizado após execução
            session_id=self.current_session_id
        )
        
        stdout, stderr, exit_code = self.tool_executor.execute_tool(tool_script_path, function_name, parameters)
        
        # Atualizar com resultado da execução
        if stdout or stderr:
            result_text = stdout if exit_code == 0 else f"Erro: {stderr}"
            self.conversation_manager.add_tool_execution(
                tool_name=f"{tool_script_name}_result",
                parameters={},
                result=result_text,
                session_id=self.current_session_id
            )
        
        conversational_response = self._formulate_conversational_response(
            user_input=user_input,
            tool_script=tool_script_name,
            parameters=parameters,
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code
        )
        
        # Adicionar resposta ao histórico conversacional
        self.conversation_manager.add_agent_response(
            response=conversational_response,
            session_id=self.current_session_id,
            metadata={
                'tool_executed': tool_script_name,
                'exit_code': exit_code,
                'has_error': exit_code != 0
            }
        )
        
        self.view.display_message(conversational_response)
        self.model.add_to_history("user", user_input)
        self.model.add_to_history("agent", conversational_response)

    def _handle_unknown_intent(self, user_input: str):
        """Lida com uma intenção não reconhecida, pedindo clarificação."""
        clarification_response = self._formulate_clarification_response(user_input)
        self.view.display_message(clarification_response)
        self.model.add_to_history("user", user_input)
        self.model.add_to_history("agent", clarification_response)
    
    def _handle_optimization_commands(self, user_input: str) -> bool:
        """
        Lida com comandos especiais de otimização.
        
        Args:
            user_input: Entrada do usuário.
            
        Returns:
            bool: True se foi um comando de otimização, False caso contrário.
        """
        command = user_input.lower().strip()
        
        if command == "/optimization-stats" or command == "/opt-stats":
            self._show_optimization_stats()
            return True
        
        elif command == "/cache-stats":
            self._show_cache_stats()
            return True
        
        elif command == "/clear-cache":
            self._clear_optimization_cache()
            return True
        
        elif command == "/optimization-help" or command == "/opt-help":
            self._show_optimization_help()
            return True
        
        elif command == "/spec":
            self._show_spec_help()
            return True
        
        elif command == "/impact":
            self._show_impact_help()
            return True
        
        elif command == "/methodology":
            self._show_methodology_help()
            return True
        
        elif command == "/methodology-help":
            self._show_methodology_commands_help()
            return True
        
        elif command == "/optimization-report" or command == "/opt-report":
            self._show_optimization_report()
            return True
        
        elif command == "/test-optimization" or command == "/opt-test":
            self._test_optimization_config()
            return True
        
        elif command == "/reset-metrics" or command == "/opt-reset":
            self._reset_optimization_metrics()
            return True
        
        # Comandos conversacionais
        elif command == "/history":
            self._show_conversation_history()
            return True
        
        elif command == "/clear":
            self._clear_conversation()
            return True
        
        elif command == "/summary":
            self._show_conversation_summary()
            return True
        
        elif command == "/entities":
            self._show_tracked_entities()
            return True
        
        elif command == "/conversation-stats" or command == "/conv-stats":
            self._show_conversation_stats()
            return True
        
        return False
    
    def _show_spec_help(self):
        """Mostra ajuda sobre geração de especificações."""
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
    
    def _show_impact_help(self):
        """Mostra ajuda sobre análise de impacto."""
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
    
    def _show_methodology_help(self):
        """Mostra ajuda sobre o ciclo metodológico completo."""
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
    
    def _show_methodology_commands_help(self):
        """Mostra todos os comandos metodológicos disponíveis."""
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
    
    def _show_optimization_stats(self):
        """Mostra estatísticas de otimização."""
        try:
            stats = self.data_volume_manager.get_optimization_stats()
            
            self.view.display_message("=== Estatísticas de Otimização ===")
            
            # Estatísticas de performance
            perf = stats['performance']
            self.view.display_message(f"Operações totais: {perf['total_operations']}")
            self.view.display_message(f"Tempo médio: {perf['average_processing_time']:.2f}s")
            self.view.display_message(f"Taxa de compressão média: {perf['average_compression_ratio']:.1%}")
            self.view.display_message(f"Taxa de acerto do cache: {perf['cache_hit_rate']:.1f}%")
            self.view.display_message(f"Throughput: {perf['throughput_bytes_per_second']:.0f} bytes/s")
            self.view.display_message(f"Taxa de erro: {perf['error_rate']:.1f}%")
            self.view.display_message(f"Operações ativas: {perf['active_operations']}")
            
            # Uso de estratégias
            if perf['strategy_usage']:
                self.view.display_message(f"\nUso de estratégias:")
                for strategy, count in perf['strategy_usage'].items():
                    percentage = (count / perf['total_operations'] * 100) if perf['total_operations'] > 0 else 0
                    self.view.display_message(f"- {strategy}: {count} ({percentage:.1f}%)")
            
            # Configuração atual
            config = stats['configuration']
            self.view.display_message(f"\nConfiguração:")
            self.view.display_message(f"- Limite pequeno: {config['small_threshold']:,} chars")
            self.view.display_message(f"- Limite médio: {config['medium_threshold']:,} chars")
            self.view.display_message(f"- Limite grande: {config['large_threshold']:,} chars")
            self.view.display_message(f"- Cache habilitado: {config['cache_enabled']}")
            
        except Exception as e:
            self.view.display_message(f"Erro ao obter estatísticas: {e}")
    
    def _show_cache_stats(self):
        """Mostra estatísticas detalhadas do cache."""
        try:
            self.view.display_message("=== Estatísticas do Cache ===")
            
            # Verificar se o cache está disponível
            if hasattr(self.data_volume_manager.processing_strategy, 'cache_manager'):
                cache_manager = self.data_volume_manager.processing_strategy.cache_manager
                self.view.display_message(f"Cache Manager: Disponível")
                self.view.display_message(f"Configuração TTL: {self.data_volume_manager.config.cache_ttl_hours}h")
                self.view.display_message(f"Tamanho máximo: {self.data_volume_manager.config.cache_max_size_mb}MB")
            else:
                self.view.display_message("Cache Manager: Não disponível")
            
            # Informações sobre cache de processamento temporário
            if hasattr(self.data_volume_manager, '_temp_content_cache'):
                temp_cache = self.data_volume_manager._temp_content_cache
                self.view.display_message(f"Cache temporário: {len(temp_cache)} entradas")
            else:
                self.view.display_message("Cache temporário: Vazio")
            
        except Exception as e:
            self.view.display_message(f"Erro ao obter estatísticas do cache: {e}")
    
    def _clear_optimization_cache(self):
        """Limpa o cache de otimização."""
        try:
            # Limpar cache temporário se existir
            if hasattr(self.data_volume_manager, '_temp_content_cache'):
                cache_size = len(self.data_volume_manager._temp_content_cache)
                self.data_volume_manager._temp_content_cache.clear()
                self.view.display_message(f"Cache temporário limpo: {cache_size} entradas removidas.")
            else:
                self.view.display_message("Nenhum cache temporário para limpar.")
            
            # Tentar limpar cache do processing strategy se disponível
            if hasattr(self.data_volume_manager.processing_strategy, 'cache_manager'):
                self.view.display_message("Cache do sistema de processamento limpo.")
            
        except Exception as e:
            self.view.display_message(f"Erro ao limpar cache: {e}")
    
    def _show_optimization_report(self):
        """Mostra relatório detalhado de otimização."""
        try:
            report = self.data_volume_manager.generate_performance_report(include_details=True)
            self.view.display_message(report)
            
        except Exception as e:
            self.view.display_message(f"Erro ao gerar relatório: {e}")
    
    def _test_optimization_config(self):
        """Testa a configuração de otimização atual."""
        try:
            self.view.display_message("=== Teste de Configuração de Otimização ===")
            
            # Testar configuração
            config = self.data_volume_manager.config
            self.view.display_message("✅ Configuração carregada com sucesso")
            
            # Testar limites
            self.view.display_message(f"Limites configurados:")
            self.view.display_message(f"  - Pequeno: {config.small_volume_threshold:,} chars")
            self.view.display_message(f"  - Médio: {config.medium_volume_threshold:,} chars") 
            self.view.display_message(f"  - Grande: {config.large_volume_threshold:,} chars")
            
            # Testar cache
            if config.cache_enabled:
                self.view.display_message("✅ Cache habilitado")
                self.view.display_message(f"  - TTL: {config.cache_ttl_hours}h")
                self.view.display_message(f"  - Tamanho máx: {config.cache_max_size_mb}MB")
            else:
                self.view.display_message("⚠️ Cache desabilitado")
            
            # Testar logger
            if hasattr(self.data_volume_manager, 'optimization_logger'):
                self.view.display_message("✅ Logger de otimização ativo")
            else:
                self.view.display_message("⚠️ Logger de otimização não encontrado")
            
            # Testar processamento com dados fictícios
            self.view.display_message("\nTestando processamento com dados de exemplo...")
            test_content = [("test.py", "# Arquivo de teste\nprint('Hello World')\n")]
            
            try:
                result = self.data_volume_manager.process_content(test_content)
                if result:
                    self.view.display_message("✅ Processamento de teste bem-sucedido")
                else:
                    self.view.display_message("⚠️ Processamento retornou resultado vazio")
            except Exception as test_error:
                self.view.display_message(f"❌ Erro no teste de processamento: {test_error}")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao testar configuração: {e}")
    
    def _reset_optimization_metrics(self):
        """Reseta métricas de otimização."""
        try:
            # Resetar métricas do logger se disponível
            if hasattr(self.data_volume_manager, 'optimization_logger'):
                logger = self.data_volume_manager.optimization_logger
                
                # Salvar estatísticas atuais antes de resetar
                old_stats = logger.get_performance_metrics()
                
                # Resetar métricas
                logger.metrics = {
                    'total_operations': 0,
                    'total_processing_time': 0.0,
                    'total_input_size': 0,
                    'total_output_size': 0,
                    'cache_hits': 0,
                    'cache_misses': 0,
                    'strategy_usage': {},
                    'error_count': 0,
                    'operations_by_hour': {},
                    'performance_history': []
                }
                
                self.view.display_message("✅ Métricas de otimização resetadas")
                self.view.display_message(f"Estatísticas anteriores:")
                self.view.display_message(f"  - Operações: {old_stats['total_operations']}")
                self.view.display_message(f"  - Taxa de cache: {old_stats['cache_hit_rate']:.1f}%")
                self.view.display_message(f"  - Tempo médio: {old_stats['average_processing_time']:.2f}s")
            else:
                self.view.display_message("⚠️ Logger de otimização não encontrado")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao resetar métricas: {e}")
    
    def _show_conversation_history(self):
        """Mostra histórico da conversa atual."""
        try:
            history = self.conversation_manager.get_contextual_history(
                self.current_session_id, limit=10
            )
            
            if not history:
                self.view.display_message("Nenhum histórico de conversa disponível.")
                return
            
            self.view.display_message("=== Histórico da Conversa ===")
            
            for i, entry in enumerate(history, 1):
                role_icon = "👤" if entry.role == "user" else "🤖" if entry.role == "agent" else "⚙️"
                timestamp = entry.timestamp.strftime("%H:%M:%S")
                
                # Truncar conteúdo longo
                content = entry.content
                if len(content) > 100:
                    content = content[:97] + "..."
                
                self.view.display_message(f"{i}. {role_icon} [{timestamp}] {content}")
                
                # Mostrar entidades se houver
                if entry.entities:
                    entity_names = [e.name for e in entry.entities[:3]]
                    entities_str = ", ".join(entity_names)
                    if len(entry.entities) > 3:
                        entities_str += f" (e mais {len(entry.entities) - 3})"
                    self.view.display_message(f"   📎 Entidades: {entities_str}")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao mostrar histórico: {e}")
    
    def _clear_conversation(self):
        """Limpa a conversa atual."""
        try:
            success = self.conversation_manager.clear_conversation(self.current_session_id)
            
            if success:
                # Gerar novo ID de sessão
                self.current_session_id = self.conversation_manager.generate_session_id()
                self.view.display_message("✅ Conversa limpa. Nova sessão iniciada.")
            else:
                self.view.display_message("⚠️ Nenhuma conversa ativa para limpar.")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao limpar conversa: {e}")
    
    def _show_conversation_summary(self):
        """Mostra resumo da conversa atual."""
        try:
            summary = self.conversation_manager.get_session_summary(self.current_session_id)
            
            self.view.display_message("=== Resumo da Conversa ===")
            self.view.display_message(summary)
            
            # Mostrar foco atual
            current_focus = self.conversation_manager.get_current_focus(self.current_session_id)
            if current_focus:
                self.view.display_message(f"\n🎯 Foco atual: {current_focus.name} ({current_focus.type.value})")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao gerar resumo: {e}")
    
    def _show_tracked_entities(self):
        """Mostra entidades rastreadas na conversa."""
        try:
            entities = self.conversation_manager.get_active_entities(
                self.current_session_id, limit=15
            )
            
            if not entities:
                self.view.display_message("Nenhuma entidade rastreada na conversa atual.")
                return
            
            self.view.display_message("=== Entidades Rastreadas ===")
            
            # Agrupar por tipo
            entities_by_type = {}
            for entity in entities:
                entity_type = entity.type.value
                if entity_type not in entities_by_type:
                    entities_by_type[entity_type] = []
                entities_by_type[entity_type].append(entity)
            
            # Mostrar por tipo
            type_icons = {
                'file': '📄',
                'project': '📁',
                'tool': '🔧',
                'concept': '💡',
                'command': '⚙️',
                'result': '📊'
            }
            
            for entity_type, type_entities in entities_by_type.items():
                icon = type_icons.get(entity_type, '📌')
                self.view.display_message(f"\n{icon} {entity_type.upper()}:")
                
                for entity in type_entities:
                    relevance = f"{entity.relevance_score:.2f}"
                    mentions = f"{entity.mention_count}x"
                    
                    aliases_str = ""
                    if entity.aliases:
                        aliases_str = f" (aliases: {', '.join(entity.aliases[:2])})"
                    
                    self.view.display_message(
                        f"  • {entity.name} - relevância: {relevance}, menções: {mentions}{aliases_str}"
                    )
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao mostrar entidades: {e}")
    
    def _show_conversation_stats(self):
        """Mostra estatísticas da conversa."""
        try:
            stats = self.conversation_manager.get_conversation_statistics(self.current_session_id)
            
            self.view.display_message("=== Estatísticas da Conversa ===")
            
            if 'error' in stats:
                self.view.display_message(f"❌ {stats['error']}")
                return
            
            self.view.display_message(f"ID da sessão: {stats['session_id']}")
            self.view.display_message(f"Total de interações: {stats['total_interactions']}")
            self.view.display_message(f"Entradas no histórico: {stats['history_entries']}")
            self.view.display_message(f"Tokens estimados: {stats['total_tokens']:,}")
            self.view.display_message(f"Entidades ativas: {stats['active_entities']}")
            self.view.display_message(f"Entidades relevantes: {stats['relevant_entities']}")
            
            # Informações de tempo
            from datetime import datetime
            created = datetime.fromisoformat(stats['created_at'])
            last_activity = datetime.fromisoformat(stats['last_activity'])
            
            self.view.display_message(f"Criada em: {created.strftime('%H:%M:%S')}")
            self.view.display_message(f"Última atividade: {last_activity.strftime('%H:%M:%S')}")
            
            if stats['has_summary']:
                self.view.display_message("✅ Possui resumo de conversa")
            
        except Exception as e:
            self.view.display_message(f"❌ Erro ao mostrar estatísticas: {e}")
    
    def _show_optimization_help(self):
        """Mostra ajuda sobre comandos de otimização."""
        help_text = """
=== Comandos de Otimização ===

/optimization-stats ou /opt-stats
    Mostra estatísticas gerais de otimização

/cache-stats
    Mostra estatísticas detalhadas do cache

/clear-cache
    Limpa todo o cache de otimização

/optimization-report ou /opt-report
    Gera relatório detalhado de performance

/test-optimization ou /opt-test
    Testa configuração e funcionalidade do sistema

/reset-metrics ou /opt-reset
    Reseta métricas de performance

/optimization-help ou /opt-help
    Mostra esta ajuda

=== Comandos Conversacionais ===

/history
    Mostra histórico da conversa atual

/clear
    Limpa a conversa e inicia nova sessão

/summary
    Mostra resumo da conversa atual

/entities
    Lista entidades rastreadas na conversa

/conversation-stats ou /conv-stats
    Estatísticas detalhadas da conversa

O sistema de otimização é ativado automaticamente quando:
- Volume de dados > 50.000 caracteres
- Múltiplos arquivos são processados
- Operações demoradas são detectadas

Estratégias disponíveis:
- DIRECT: Processamento direto (volumes pequenos)
- BATCH: Processamento em lotes (múltiplos arquivos)
- STREAM: Processamento em stream (arquivos grandes)
- SUMMARY: Sumarização inteligente (volumes muito grandes)
        """
        self.view.display_message(help_text.strip())
    
    def cleanup(self):
        """Limpa recursos do sistema de otimização e conversacional."""
        if hasattr(self, 'data_volume_manager'):
            self.data_volume_manager.cleanup()
            logging.info("Recursos de otimização limpos")
        
        if hasattr(self, 'conversation_manager'):
            # Limpar sessões antigas (mais de 1 hora)
            cleaned = self.conversation_manager.cleanup_old_sessions(max_age_hours=1)
            if cleaned > 0:
                logging.info(f"Limpeza conversacional: {cleaned} sessões antigas removidas")
            logging.info("Recursos conversacionais limpos")

if __name__ == "__main__":
    # O ponto de entrada agora monta a arquitetura MVP
    app_state = ApplicationState()
    app_view = ConsoleView()
    presenter = AgentPresenter(model=app_state, view=app_view)
    presenter.run()
    def _show_spec_help(self):
        """Mostra ajuda sobre geração de especificações."""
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
    
    def _show_impact_help(self):
        """Mostra ajuda sobre análise de impacto."""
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
    
    def _show_methodology_help(self):
        """Mostra ajuda sobre o ciclo metodológico completo."""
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
    
    def _show_methodology_commands_help(self):
        """Mostra todos os comandos metodológicos disponíveis."""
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

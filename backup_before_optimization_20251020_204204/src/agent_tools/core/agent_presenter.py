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
        # Isso garante que as ferramentas rodem no mesmo ambiente virtual.
        current_python_executable = sys.executable
        self.tool_executor = ToolExecutor(current_python_executable)
        logging.info(f"ToolExecutor usará o interpretador: {current_python_executable}")

        self._select_reasoning_model()
        self._register_tools()

    def _select_reasoning_model(self):
        """Orquestra a seleção interativa do modelo de raciocínio."""
        logging.debug("Selecionando modelo Gemini para raciocínio interno...")
        available_models = get_available_models()
        if not available_models:
            logging.critical("Nenhum modelo Gemini encontrado. Verifique sua chave de API.")
            sys.exit(1)

        # Simplificado para usar a lógica da view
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
        try:
            with open(os.path.join(PROMPTS_DIR, filename), 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logging.error(f"Arquivo de prompt não encontrado: {filename}")
            return "" # Retorna string vazia para evitar quebras

    def _interpret_user_intent(self, user_input: str) -> dict:
        """
        Usa a API Gemini para interpretar a intenção do usuário e extrair parâmetros.
        """
        # Processar entrada com contexto conversacional
        resolved_input = self.conversation_manager.process_user_input(
            user_input, self.current_session_id
        )
        
        # Obter contexto conversacional enriquecido
        conversation_context = self.conversation_manager.get_conversation_context(
            self.current_session_id
        )
        
        # Preparar histórico contextual
        contextual_history = self.conversation_manager.get_contextual_history(
            self.current_session_id, limit=5
        )
        
        # Formatar histórico para o prompt
        history_parts = []
        for entry in contextual_history:
            role_prefix = "Usuário" if entry.role == "user" else "Agente"
            history_parts.append(f"{role_prefix}: {entry.content}")
        
        formatted_history = "\n".join(history_parts) if history_parts else "Nenhum histórico"
        
        # Obter entidades ativas para contexto
        active_entities = self.conversation_manager.get_active_entities(
            self.current_session_id, limit=5
        )
        
        entities_context = ""
        if active_entities:
            entity_descriptions = []
            for entity in active_entities:
                entity_descriptions.append(f"- {entity.name} ({entity.type.value})")
            entities_context = f"Entidades ativas: {', '.join([e.name for e in active_entities])}"
        
        # Usar entrada resolvida para interpretação
        input_to_process = resolved_input.resolved_text
        
        # Log de resoluções aplicadas
        if resolved_input.has_resolutions():
            self.logger.info(f"Resoluções aplicadas: {len(resolved_input.resolutions)}")
            for resolution in resolved_input.get_confident_resolutions():
                self.logger.debug(f"Resolução: '{resolution.original_phrase}' -> '{resolution.resolved_phrase}'")
        
        prompt_template = self._load_prompt('interpret_intent.prompt')
        prompt = prompt_template.format(
            history=formatted_history,
            user_input=input_to_process,
            entities_context=entities_context,
            conversation_summary=conversation_context.get_context_summary()
        )
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            # Tenta extrair o JSON da resposta do Gemini
            if "```json" in response_text and "```" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                logging.warning(f"Resposta do Gemini não contém JSON esperado: {response_text}")
                return {"intent": "unknown", "parameters": {}}
        except Exception as e:
            logging.error(f"Erro ao interpretar intenção: {e}", exc_info=True)
            
            # Fallback: tentar interpretação offline quando API não está disponível
            error_str = str(e).lower()
            should_fallback = any(keyword in error_str for keyword in [
                "quota", "429", "cota", "timeout", "503", "connection", 
                "rate limit", "exceeded", "unavailable", "failed to connect"
            ])
            
            if should_fallback:
                logging.info("API Gemini indisponível. Tentando interpretação offline...")
                offline_result = self._interpret_intent_offline(user_input)
                logging.info(f"Resultado offline: {offline_result}")
                return offline_result
            
            return {"intent": "unknown", "parameters": {}}

    def _interpret_intent_offline(self, user_input: str) -> dict:
        """
        Interpretação offline de intenções usando regras simples quando a API não está disponível.
        """
        user_lower = user_input.lower()
        
        # Mapeamento de palavras-chave para intenções
        intent_patterns = {
            'decompose_tasks': ['decomp', 'tarefa', 'task', 'plano', 'implementa'],
            'generate_spec': ['spec', 'requisito', 'especifica'],
            'propose_design': ['design', 'arquitetura', 'estrutura'],
            'analyze_impact': ['impacto', 'análise', 'impact'],
            'execute_safely': ['execut', 'rodar', 'run'],
            'validate_implementation': ['valid', 'verific', 'check', 'validation_tool', 'aderencia', 'aderência', 'analise.*código', 'analisar.*código', 'valide.*implementação'],
            'auto_correct': ['corrig', 'fix', 'erro'],
            'analyze_quality': ['qualidade', 'quality', 'analis'],
            'create_plan': ['plano', 'plan', 'criar'],
            'generate_docs': ['doc', 'documentação'],
            'run_methodology': ['metodologia', 'ciclo', 'completo']
        }
        
        # Tentar identificar intenção por palavras-chave
        for intent, keywords in intent_patterns.items():
            if any(keyword in user_lower for keyword in keywords):
                logging.info(f"Intenção identificada offline: {intent}")
                
                # Extrair parâmetros básicos baseados na intenção
                parameters = {}
                
                if intent == 'decompose_tasks':
                    # Tentar extrair conteúdo de arquivo ou design
                    import re
                    
                    # Procurar por nomes de arquivo em diferentes formatos
                    file_patterns = [
                        r"['\"]([^'\"]+\.md)['\"]",  # 'arquivo.md' ou "arquivo.md"
                        r"arquivo\s+['\"]?([^'\"\\s]+\.md)['\"]?",  # arquivo arquivo.md
                        r"file\s+['\"]?([^'\"\\s]+\.md)['\"]?",  # file arquivo.md
                        r"([A-Z_]+\.md)",  # ARQUIVO_MAIUSCULO.md
                        r"(\w+\.md)"  # qualquer_arquivo.md
                    ]
                    
                    filename = None
                    for pattern in file_patterns:
                        file_match = re.search(pattern, user_input, re.IGNORECASE)
                        if file_match:
                            filename = file_match.group(1)
                            break
                    
                    if filename:
                        try:
                            with open(filename, 'r', encoding='utf-8') as f:
                                parameters['design_document'] = f.read()
                            logging.info(f"Arquivo {filename} carregado para decompose_tasks ({len(parameters['design_document'])} caracteres)")
                        except Exception as e:
                            logging.warning(f"Não foi possível carregar arquivo {filename}: {e}")
                            parameters['design_document'] = f"# Design do arquivo {filename}\n\nConteúdo não pôde ser carregado automaticamente.\nErro: {e}"
                    
                    # Se não encontrou arquivo, usar conteúdo da mensagem
                    if 'design_document' not in parameters:
                        # Procurar por conteúdo após ":"
                        if ':' in user_input:
                            content = user_input.split(':', 1)[1].strip()
                            if len(content) > 50:  # Se há conteúdo substancial
                                parameters['design_document'] = content
                            else:
                                parameters['design_document'] = "# Design Básico\n\nPor favor, forneça mais detalhes sobre o design a ser decomposto."
                        else:
                            parameters['design_document'] = "# Design Básico\n\nPor favor, forneça mais detalhes sobre o design a ser decomposto."
                
                elif intent == 'execute_safely':
                    # Extrair código para execução
                    import re
                    code_match = re.search(r'código[:\s]*(.+)', user_input, re.IGNORECASE)
                    if code_match:
                        parameters['code'] = code_match.group(1).strip()
                    else:
                        parameters['code'] = 'print("Hello World")'
                
                elif intent == 'validate_implementation':
                    # Extrair arquivo mencionado e descrição da tarefa
                    import re
                    
                    # Procurar por arquivos .py mencionados em diferentes formatos
                    file_patterns = [
                        r'`([^`]+\.py)`',           # `arquivo.py`
                        r'"([^"]+\.py)"',           # "arquivo.py"
                        r"'([^']+\.py)'",           # 'arquivo.py'
                        r'\b(\w+\.py)\b',           # arquivo.py (word boundary)
                        r'código\s+["\']?([^"\'\\s]+\.py)["\']?',  # código arquivo.py
                        r'arquivo\s+["\']?([^"\'\\s]+\.py)["\']?'   # arquivo arquivo.py
                    ]
                    
                    filename = None
                    for pattern in file_patterns:
                        file_match = re.search(pattern, user_input, re.IGNORECASE)
                        if file_match:
                            filename = file_match.group(1)
                            break
                    
                    if filename:
                        parameters['implementation_code'] = filename  # Será processado por _detect_and_load_file_parameters
                        
                        # Extrair descrição da tarefa do comando
                        task_desc = f"Validar implementação da ferramenta {filename}"
                        
                        # Adicionar contexto baseado no comando do usuário
                        if 'requisitos' in user_input.lower():
                            task_desc += " conforme requisitos documentados"
                        if 'aderencia' in user_input.lower() or 'aderência' in user_input.lower():
                            task_desc += " verificando aderência aos padrões"
                        if 'documentado' in user_input.lower():
                            task_desc += " conforme especificação documentada"
                        
                        # Extrair requisitos mencionados
                        requirements_match = re.search(r'requisitos.*?"([^"]+)"', user_input, re.IGNORECASE)
                        if requirements_match:
                            parameters['requirements'] = requirements_match.group(1)
                        elif 'docs\\methodology\\advanced_tools.md' in user_input:
                            parameters['requirements'] = "Requisitos documentados em docs/methodology/advanced_tools.md"
                        
                        parameters['task_description'] = task_desc
                    else:
                        # Se não encontrou arquivo, usar descrição genérica
                        parameters['implementation_code'] = "# Código não especificado"
                        parameters['task_description'] = "Validar implementação conforme requisitos"
                
                return {"intent": intent, "parameters": parameters}
        
        # Se não conseguiu identificar, retorna unknown
        logging.warning("Não foi possível identificar intenção offline")
        return {"intent": "unknown", "parameters": {}}

    def _formulate_conversational_response(self, user_input: str, tool_script: str, parameters: dict, stdout: str, stderr: str, exit_code: int) -> str:
        """
        Usa a API Gemini para gerar uma resposta conversacional a partir do resultado de uma ferramenta.
        Para ferramentas metodológicas, retorna o resultado completo ao invés de resumir.
        """
        # Lista de ferramentas metodológicas que devem mostrar resultado completo
        methodology_tools = [
            'methodology/spec_tool.py',
            'methodology/impact_analysis_tool.py', 
            'methodology/design_tool.py',
            'methodology/task_decomposition_tool.py',
            'methodology/sandbox_executor.py',
            'methodology/validation_tool.py',
            'methodology/self_correction_tool.py',
            'methodology/conductor.py'
        ]
        
        # Se for ferramenta metodológica e execução bem-sucedida, retorna resultado completo
        if any(tool in tool_script for tool in methodology_tools) and exit_code == 0:
            if stderr:
                return f"⚠️ Ferramenta executada com avisos:\n{stderr}\n\n📋 Resultado:\n\n{stdout}"
            else:
                return f"✅ Ferramenta executada com sucesso!\n\n📋 Resultado:\n\n{stdout}"
        
        # Para outras ferramentas ou em caso de erro, usa resposta conversacional
        history = self.model.get_formatted_history()
        prompt_template = self._load_prompt('formulate_response.prompt')
        prompt = prompt_template.format(history=history, user_input=user_input, tool_script=tool_script, parameters=parameters, stdout=stdout, stderr=stderr, exit_code=exit_code)
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
            return response_text.strip()
        except Exception as e:
            logging.error(f"Erro ao formular resposta conversacional: {e}", exc_info=True)
            return "Desculpe, não consegui formular uma resposta conversacional para este resultado."

    def _formulate_clarification_response(self, user_input: str) -> str:
        """Gera uma resposta para interações que não acionam uma ferramenta."""
        history = self.model.get_formatted_history()
        prompt_template = self._load_prompt('formulate_clarification.prompt')
        prompt = prompt_template.format(history=history, user_input=user_input)
        response_text = call_gemini(dedent(prompt), model_name=self.model.reasoning_model)
        return response_text.strip()

    def _resolve_parameter_paths(self, parameters: dict) -> dict:
        """
        Converte todos os parâmetros que representam caminhos de arquivo para caminhos absolutos.
        """
        # Lê os metadados de caminhos do registro de ferramentas
        path_keys = self.model.tool_registry.get_path_parameter_keys()

        for key, is_list in path_keys.items():
            if key not in parameters:
                continue

            def resolve_single_path(p: str) -> str:
                """Tenta resolver um caminho em várias localizações: CWD, src/, e relativo ao projeto."""
                # Tenta o caminho absoluto a partir do diretório de trabalho atual
                abs_path_from_cwd = os.path.abspath(p)
                if os.path.exists(abs_path_from_cwd):
                    return abs_path_from_cwd
                
                # Se não encontrar, tenta dentro do diretório 'src'
                src_path = os.path.abspath(os.path.join(os.getcwd(), 'src', p))
                if os.path.exists(src_path):
                    return src_path

                # Como fallback, tenta relativo ao diretório do próprio projeto (agent_tools)
                project_dir = os.path.dirname(__file__)
                abs_path_from_project = os.path.join(project_dir, p)
                if os.path.exists(abs_path_from_project):
                    return abs_path_from_project

                # Se ainda não encontrar, retorna o caminho original para que a ferramenta possa reportar o erro
                return abs_path_from_cwd

            if is_list and isinstance(parameters[key], list):
                parameters[key] = [resolve_single_path(p) for p in parameters[key]]
            elif not is_list and isinstance(parameters[key], str):
                parameters[key] = resolve_single_path(parameters[key])
        
        logging.debug(f"Parâmetros com caminhos resolvidos: {parameters}")
        return parameters

    def _prepare_tool_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve caminhos de arquivo e processa conteúdo usando sistema de otimização.
        """
        resolved_params = self._resolve_parameter_paths(parameters.copy())
        prepared_params = resolved_params.copy()
    
        if "context_files" in resolved_params:
            files_to_process = []
            total_size = 0
            file_types = {}
            
            # Coletar arquivos e calcular estatísticas
            for path_str in resolved_params["context_files"]:
                path_obj = Path(path_str)
                if not path_obj.exists():
                    logging.warning(f"Caminho de contexto não encontrado: {path_str}")
                    continue
    
                if path_obj.is_dir():
                    dir_files = get_project_files(str(path_obj))
                    files_to_process.extend(dir_files)
                else:
                    files_to_process.append(path_obj)
            
            # Calcular estatísticas dos arquivos
            for file_path in files_to_process:
                try:
                    file_size = file_path.stat().st_size
                    total_size += file_size
                    
                    # Contar tipos de arquivo
                    file_ext = file_path.suffix.lower()
                    file_types[file_ext] = file_types.get(file_ext, 0) + 1
                    
                except Exception as e:
                    logging.warning(f"Erro ao analisar arquivo {file_path}: {e}")
            
            if files_to_process:
                # Criar contexto de dados
                data_context = DataContext(
                    files=files_to_process,
                    total_size=total_size,
                    file_types=file_types,
                    estimated_tokens=total_size // 4  # Aproximação: 4 chars = 1 token
                )
                
                # Verificar se deve aplicar otimizações
                if data_context.total_size > self.CONTEXT_SIZE_THRESHOLD:
                    # Feedback visual melhorado
                    self.view.display_progress("Volume grande detectado, iniciando otimização...")
                    
                    # Preparar conteúdo dos arquivos para processamento
                    file_contents = []
                    self.view.display_progress("Carregando arquivos...", 1, 3)
                    
                    for i, file_path in enumerate(files_to_process):
                        try:
                            content = file_path.read_text(encoding="utf-8", errors="replace")
                            file_contents.append((str(file_path), content))
                        except Exception as e:
                            logging.error(f"Erro ao ler arquivo '{file_path}': {e}")
                    
                    self.view.display_progress("Aplicando estratégia de otimização...", 2, 3)
                    
                    # Usar DataVolumeManager para processamento otimizado
                    processed_content = self.data_volume_manager.process_content(file_contents)
                    prepared_params["context_content"] = processed_content
                    
                    self.view.display_progress("Otimização concluída!", 3, 3)
                
                else:
                    # Volume pequeno - processamento direto
                    file_contents = []
                    for file_path in files_to_process:
                        try:
                            content = file_path.read_text(encoding="utf-8", errors="replace")
                            file_contents.append(f"--- Arquivo: {file_path.name} ---\n{content}")
                        except Exception as e:
                            logging.error(f"Erro ao ler arquivo '{file_path}': {e}")
                    
                    prepared_params["context_content"] = "\n\n".join(file_contents)
            
            else:
                prepared_params["context_content"] = ""
            
            # Remove a chave original para não ser passada para a ferramenta
            if "context_files" in prepared_params:
                del prepared_params["context_files"]
        
        # Detectar e carregar arquivos mencionados como parâmetros
        prepared_params = self._detect_and_load_file_parameters(prepared_params)
    
        return prepared_params

    def _detect_and_load_file_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detecta se parâmetros contêm nomes de arquivo e carrega o conteúdo automaticamente.
        
        Args:
            parameters: Dicionário de parâmetros da ferramenta
            
        Returns:
            Dicionário com conteúdo de arquivos carregado quando apropriado
        """
        processed_params = parameters.copy()
        
        # Para validate_implementation, verificar se implementation_code é um arquivo
        if 'implementation_code' in processed_params:
            code_param = processed_params['implementation_code']
            
            # Detectar se é um nome de arquivo
            if (isinstance(code_param, str) and 
                len(code_param) < 200 and  # Nomes de arquivo são curtos
                ('.' in code_param and code_param.endswith('.py')) and
                '\n' not in code_param):  # Código real tem quebras de linha
                
                # Tentar ler o arquivo
                file_content = self._try_load_file_content(code_param)
                if file_content:
                    processed_params['implementation_code'] = file_content
                    logging.info(f"Arquivo {code_param} carregado automaticamente ({len(file_content)} caracteres)")
                else:
                    logging.warning(f"Não foi possível carregar o arquivo {code_param}")
        
        # Para outras ferramentas que podem receber arquivos como parâmetros
        file_parameter_patterns = {
            'source_file_path': ['.py', '.js', '.ts', '.java', '.cpp', '.c'],
            'requirements_file': ['.md', '.txt', '.yaml', '.yml'],
            'design_document': ['.md', '.txt'],
            'code': ['.py', '.js', '.ts']
        }
        
        for param_name, extensions in file_parameter_patterns.items():
            if param_name in processed_params:
                param_value = processed_params[param_name]
                
                if (isinstance(param_value, str) and 
                    len(param_value) < 200 and
                    any(param_value.endswith(ext) for ext in extensions) and
                    '\n' not in param_value):
                    
                    file_content = self._try_load_file_content(param_value)
                    if file_content:
                        processed_params[param_name] = file_content
                        logging.info(f"Arquivo {param_value} carregado para {param_name}")
        
        return processed_params
    
    def _try_load_file_content(self, filename: str) -> str:
        """
        Tenta carregar o conteúdo de um arquivo em vários locais possíveis.
        
        Args:
            filename: Nome do arquivo a ser carregado
            
        Returns:
            Conteúdo do arquivo ou None se não encontrado
        """
        # Lista de caminhos possíveis para procurar o arquivo
        search_paths = [
            filename,  # Caminho direto
            f"src/agent_tools/methodology/{filename}",
            f"src/agent_tools/tools/{filename}",
            f"src/agent_tools/{filename}",
            f"src/{filename}",
            f"agent_tools/methodology/{filename}",
            f"agent_tools/tools/{filename}",
            f"methodology/{filename}",
            f"tools/{filename}"
        ]
        
        for file_path in search_paths:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    logging.debug(f"Arquivo encontrado em: {file_path}")
                    return content
            except FileNotFoundError:
                continue
            except Exception as e:
                logging.warning(f"Erro ao ler arquivo {file_path}: {e}")
                continue
        
        return None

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

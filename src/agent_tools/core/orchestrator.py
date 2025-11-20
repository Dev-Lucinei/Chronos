"""
Agent Orchestrator - Núcleo de Lógica do Agente
------------------------------------------------
Este módulo encapsula a lógica de negócios central do agente, incluindo:
- Interpretação de intenção (Online + Offline)
- Preparação de parâmetros
- Resolução de caminhos
- Carregamento automático de conteúdo de arquivos

Extraído do AgentPresenter para permitir reutilização no Backend (API).
"""

import os
import json
import re
import logging
from textwrap import dedent
from typing import Dict, Any, Optional, List
from pathlib import Path

# Importações necessárias
from ..api.gemini_api import call_gemini, call_gemini_async
from ..utils.utils import get_project_files
from ..optimization.data_volume_manager import DataVolumeManager
from ..optimization.models import DataContext

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """
    Orquestrador central que contém a lógica de "inteligência" do agente.
    Pode ser usado tanto pelo CLI (AgentPresenter) quanto pelo Backend (AIService).
    """
    
    # Constantes
    INTENT_UNKNOWN = "unknown"
    CONTEXT_SIZE_THRESHOLD = 50000
    PROMPTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'config', 'prompts')

    def __init__(self, 
                 tool_registry: Any, 
                 conversation_manager: Any = None, 
                 data_volume_manager: Optional[DataVolumeManager] = None,
                 model_name: str = "gemini-1.5-flash"):
        """
        Inicializa o orquestrador.
        
        Args:
            tool_registry: Registro de ferramentas para consulta de metadados.
            conversation_manager: Gerenciador de conversação (opcional).
            data_volume_manager: Gerenciador de otimização de dados (opcional).
            model_name: Nome do modelo Gemini a ser usado.
        """
        self.tool_registry = tool_registry
        self.conversation_manager = conversation_manager
        self.data_volume_manager = data_volume_manager
        self.model_name = model_name

    def _load_prompt(self, filename: str) -> str:
        """Carrega um template de prompt de um arquivo."""
        try:
            with open(os.path.join(self.PROMPTS_DIR, filename), 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Arquivo de prompt não encontrado: {filename}")
            return ""

    async def interpret_intent_async(self, user_input: str, session_id: str = None) -> Dict[str, Any]:
        """
        Versão assíncrona da interpretação de intenção (para uso no Backend).
        """
        # Lógica simplificada para o backend por enquanto, focada em usar o prompt
        # Em uma implementação completa, replicaríamos a lógica de contexto do conversation_manager
        
        prompt_template = self._load_prompt('interpret_intent.prompt')
        if not prompt_template:
             # Fallback prompt se arquivo não existir
             prompt_template = """
             Analise a entrada do usuário e determine a intenção e parâmetros.
             Entrada: {user_input}
             Responda apenas com JSON: {{ "intent": "...", "parameters": {{...}} }}
             """
        
        prompt = prompt_template.format(
            history="Histórico não disponível no modo async simples",
            user_input=user_input,
            entities_context="",
            conversation_summary=""
        )
        
        try:
            response_text = await call_gemini_async(dedent(prompt))
            return self._parse_json_response(response_text, user_input)
        except Exception as e:
            logger.error(f"Erro ao interpretar intenção async: {e}")
            return self.interpret_intent_offline(user_input)

    def interpret_intent(self, user_input: str, session_id: str) -> Dict[str, Any]:
        """
        Interpreta a intenção do usuário usando a API Gemini (Síncrono).
        """
        if not self.conversation_manager:
            logger.warning("ConversationManager não configurado, usando interpretação básica.")
            return self.interpret_intent_offline(user_input)

        # Processar entrada com contexto conversacional
        resolved_input = self.conversation_manager.process_user_input(user_input, session_id)
        
        # Obter contexto
        conversation_context = self.conversation_manager.get_conversation_context(session_id)
        contextual_history = self.conversation_manager.get_contextual_history(session_id, limit=5)
        
        # Formatar histórico
        history_parts = []
        for entry in contextual_history:
            role_prefix = "Usuário" if entry.role == "user" else "Agente"
            history_parts.append(f"{role_prefix}: {entry.content}")
        formatted_history = "\n".join(history_parts) if history_parts else "Nenhum histórico"
        
        # Entidades
        active_entities = self.conversation_manager.get_active_entities(session_id, limit=5)
        entities_context = ""
        if active_entities:
            entities_context = f"Entidades ativas: {', '.join([e.name for e in active_entities])}"
        
        input_to_process = resolved_input.resolved_text
        
        prompt_template = self._load_prompt('interpret_intent.prompt')
        prompt = prompt_template.format(
            history=formatted_history,
            user_input=input_to_process,
            entities_context=entities_context,
            conversation_summary=conversation_context.get_context_summary()
        )
        
        try:
            response_text = call_gemini(dedent(prompt), model_name=self.model_name)
            return self._parse_json_response(response_text, user_input)
        except Exception as e:
            logger.error(f"Erro ao interpretar intenção: {e}", exc_info=True)
            return self._handle_api_error(e, user_input)

    def _parse_json_response(self, response_text: str, user_input: str) -> Dict[str, Any]:
        """Helper para extrair JSON da resposta."""
        if "```json" in response_text and "```" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0].strip()
            return json.loads(json_str)
        elif "{" in response_text:
             match = re.search(r'\{.*\}', response_text, re.DOTALL)
             if match:
                 return json.loads(match.group(0))
        
        logger.warning(f"Resposta não contém JSON esperado: {response_text}")
        return {"intent": "unknown", "parameters": {}}

    def _handle_api_error(self, error: Exception, user_input: str) -> Dict[str, Any]:
        """Verifica se deve fazer fallback offline."""
        error_str = str(error).lower()
        should_fallback = any(keyword in error_str for keyword in [
            "quota", "429", "cota", "timeout", "503", "connection", 
            "rate limit", "exceeded", "unavailable", "failed to connect"
        ])
        
        if should_fallback:
            logger.info("API Gemini indisponível. Tentando interpretação offline...")
            return self.interpret_intent_offline(user_input)
        
        return {"intent": "unknown", "parameters": {}}

    def interpret_intent_offline(self, user_input: str) -> Dict[str, Any]:
        """
        Interpretação offline de intenções usando regras simples.
        """
        user_lower = user_input.lower()
        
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
            'run_methodology': ['metodologia', 'ciclo', 'completo'],
            'explain_code': ['explica', 'entender', 'o que faz'],
            'refactor_code': ['refator', 'melhorar'],
            'find_bugs': ['bug', 'erro', 'problema'],
            'chat': ['chat', 'conversa', 'fale']
        }
        
        for intent, keywords in intent_patterns.items():
            if any(keyword in user_lower for keyword in keywords):
                logger.info(f"Intenção identificada offline: {intent}")
                parameters = self._extract_offline_parameters(intent, user_input)
                return {"intent": intent, "parameters": parameters}
        
        return {"intent": "chat", "parameters": {"message": user_input}}

    def _extract_offline_parameters(self, intent: str, user_input: str) -> Dict[str, Any]:
        """Extrai parâmetros básicos baseados na intenção (Offline)."""
        parameters = {}
        
        if intent == 'decompose_tasks':
            filename = self._find_filename(user_input, ['.md'])
            if filename:
                content = self.try_load_file_content(filename)
                if content:
                    parameters['design_document'] = content
                else:
                    parameters['design_document'] = f"# Design do arquivo {filename}\n\nConteúdo não pôde ser carregado."
            else:
                if ':' in user_input:
                    parameters['design_document'] = user_input.split(':', 1)[1].strip()
                else:
                    parameters['design_document'] = "# Design Básico\n\nDetalhes pendentes."

        elif intent == 'execute_safely':
            code_match = re.search(r'código[:\s]*(.+)', user_input, re.IGNORECASE)
            parameters['code'] = code_match.group(1).strip() if code_match else 'print("Hello World")'
            
        elif intent == 'validate_implementation':
            filename = self._find_filename(user_input, ['.py'])
            if filename:
                parameters['implementation_code'] = filename # Será carregado depois
                parameters['task_description'] = f"Validar implementação de {filename}"
            else:
                parameters['implementation_code'] = "# Código não especificado"
                parameters['task_description'] = "Validar implementação"

        elif intent == 'chat':
            parameters['message'] = user_input
            
        return parameters

    def _find_filename(self, text: str, extensions: List[str]) -> Optional[str]:
        """Helper para encontrar nomes de arquivo no texto."""
        # Regex genérico para capturar nomes de arquivo
        patterns = [
            r"['\"]([^'\"]+\.[a-zA-Z0-9]+)['\"]",
            r"\b([\w\-\.]+\.[a-zA-Z0-9]+)\b"
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if any(match.endswith(ext) for ext in extensions):
                    return match
        return None

    def prepare_tool_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Resolve caminhos de arquivo e processa conteúdo usando sistema de otimização.
        """
        resolved_params = self.resolve_parameter_paths(parameters.copy())
        prepared_params = resolved_params.copy()
    
        if "context_files" in resolved_params:
            self._process_context_files(resolved_params["context_files"], prepared_params)
        
        # Detectar e carregar arquivos mencionados como parâmetros
        prepared_params = self.detect_and_load_file_parameters(prepared_params)
    
        return prepared_params

    def _process_context_files(self, context_files: List[str], prepared_params: Dict[str, Any]):
        """Processa arquivos de contexto (otimização)."""
        files_to_process = []
        total_size = 0
        file_types = {}
        
        for path_str in context_files:
            path_obj = Path(path_str)
            if not path_obj.exists():
                continue

            if path_obj.is_dir():
                dir_files = get_project_files(str(path_obj))
                files_to_process.extend(dir_files)
            else:
                files_to_process.append(path_obj)
        
        # Calcular estatísticas
        for file_path in files_to_process:
            try:
                total_size += file_path.stat().st_size
                file_ext = file_path.suffix.lower()
                file_types[file_ext] = file_types.get(file_ext, 0) + 1
            except Exception:
                pass
        
        if files_to_process:
            # Se temos um DataVolumeManager, usamos ele
            if self.data_volume_manager and total_size > self.CONTEXT_SIZE_THRESHOLD:
                # Carregar conteúdo
                file_contents = []
                for file_path in files_to_process:
                    try:
                        content = file_path.read_text(encoding="utf-8", errors="replace")
                        file_contents.append((str(file_path), content))
                    except Exception:
                        pass
                
                processed_content = self.data_volume_manager.process_content(file_contents)
                prepared_params["context_content"] = processed_content
            else:
                # Processamento direto
                file_contents = []
                for file_path in files_to_process:
                    try:
                        content = file_path.read_text(encoding="utf-8", errors="replace")
                        file_contents.append(f"--- Arquivo: {file_path.name} ---\n{content}")
                    except Exception:
                        pass
                prepared_params["context_content"] = "\n\n".join(file_contents)
        else:
            prepared_params["context_content"] = ""
        
        if "context_files" in prepared_params:
            del prepared_params["context_files"]

    def resolve_parameter_paths(self, parameters: dict) -> dict:
        """
        Converte todos os parâmetros que representam caminhos de arquivo para caminhos absolutos.
        """
        if not self.tool_registry:
            return parameters

        path_keys = self.tool_registry.get_path_parameter_keys()

        for key, is_list in path_keys.items():
            if key not in parameters:
                continue

            if is_list and isinstance(parameters[key], list):
                parameters[key] = [self._resolve_single_path(p) for p in parameters[key]]
            elif not is_list and isinstance(parameters[key], str):
                parameters[key] = self._resolve_single_path(parameters[key])
        
        return parameters

    def _resolve_single_path(self, p: str) -> str:
        """Tenta resolver um caminho em várias localizações."""
        abs_path_from_cwd = os.path.abspath(p)
        if os.path.exists(abs_path_from_cwd):
            return abs_path_from_cwd
        
        src_path = os.path.abspath(os.path.join(os.getcwd(), 'src', p))
        if os.path.exists(src_path):
            return src_path

        project_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        abs_path_from_project = os.path.join(project_dir, p)
        if os.path.exists(abs_path_from_project):
            return abs_path_from_project

        return abs_path_from_cwd

    def detect_and_load_file_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detecta se parâmetros contêm nomes de arquivo e carrega o conteúdo automaticamente.
        """
        processed_params = parameters.copy()
        
        # Lógica específica para validate_implementation
        if 'implementation_code' in processed_params:
            code_param = processed_params['implementation_code']
            if (isinstance(code_param, str) and len(code_param) < 200 and 
                code_param.endswith('.py') and '\n' not in code_param):
                
                file_content = self.try_load_file_content(code_param)
                if file_content:
                    processed_params['implementation_code'] = file_content

        # Padrões genéricos
        file_parameter_patterns = {
            'source_file_path': ['.py', '.js', '.ts', '.java', '.cpp', '.c'],
            'requirements_file': ['.md', '.txt', '.yaml', '.yml'],
            'design_document': ['.md', '.txt'],
            'code': ['.py', '.js', '.ts']
        }
        
        for param_name, extensions in file_parameter_patterns.items():
            if param_name in processed_params:
                param_value = processed_params[param_name]
                if (isinstance(param_value, str) and len(param_value) < 200 and
                    any(param_value.endswith(ext) for ext in extensions) and
                    '\n' not in param_value):
                    
                    file_content = self.try_load_file_content(param_value)
                    if file_content:
                        processed_params[param_name] = file_content
        
        return processed_params

    def try_load_file_content(self, filename: str) -> Optional[str]:
        """
        Tenta carregar o conteúdo de um arquivo em vários locais possíveis.
        """
        search_paths = [
            filename,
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
                    return f.read()
            except (FileNotFoundError, OSError):
                continue
        
        return None

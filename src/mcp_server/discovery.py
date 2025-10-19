"""
discovery.py: Sistema de descoberta dinâmica de ferramentas.

Este módulo implementa a descoberta automática de ferramentas nos diretórios
do agent_tools, extraindo metadados das funções Python e detectando mudanças
no sistema de arquivos para refresh automático.

Funcionalidades principais:
- Escaneamento automático de diretórios de ferramentas
- Extração de metadados usando análise estática e dinâmica
- Monitoramento de mudanças no sistema de arquivos
- Fallback para análise estática quando imports falham
- Cache de ferramentas descobertas com refresh automático

Exemplo de uso:
    discovery = ToolDiscovery()
    tools = discovery.scan_directories()
    discovery.start_watching()  # Inicia monitoramento automático
"""

import os
import sys
import ast
import inspect
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Callable, Any
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    Observer = None
    FileSystemEventHandler = None
    WATCHDOG_AVAILABLE = False
import threading
import time
import logging

from .models import ToolDefinition, ToolParameter
from .tool_descriptions import enhance_tool_definition

logger = logging.getLogger(__name__)

class ToolDiscovery:
    """Sistema de descoberta dinâmica de ferramentas."""

    def __init__(self, scan_paths: List[str] = None):
        """
        Inicializa o sistema de descoberta.

        Args:
            scan_paths: Lista de caminhos para escanear. Se None, usa os padrões.
        """
        self.scan_paths = scan_paths or [
            "src/agent_tools/tools",
            "src/agent_tools/methodology"
        ]
        self._discovered_tools: Dict[str, ToolDefinition] = {}
        self._tool_functions: Dict[str, Callable[..., Any]] = {}
        self._observer: Optional[Observer] = None
        self._refresh_callbacks: List[Callable] = []
        self._lock = threading.Lock()
        
    def scan_directories(self) -> Dict[str, ToolDefinition]:
        """
        Escaneia os diretórios configurados em busca de ferramentas.

        Returns:
            Dicionário com nome da ferramenta -> ToolDefinition
        """
        with self._lock:
            self._discovered_tools.clear()
            self._tool_functions.clear()

            for scan_path in self.scan_paths:
                if not os.path.exists(scan_path):
                    logger.warning("Caminho de escaneamento não encontrado: %s", scan_path)
                    continue

                self._scan_directory(scan_path)

            logger.info("Descobertas %d ferramentas", len(self._discovered_tools))
            return self._discovered_tools.copy()
    
    def _scan_directory(self, directory_path: str) -> None:
        """
        Escaneia um diretório específico em busca de ferramentas.

        Args:
            directory_path: Caminho do diretório para escanear
        """
        path = Path(directory_path)

        for py_file in path.glob("*.py"):
            if py_file.name.startswith("__") or py_file.name.startswith("test_"):
                continue

            try:
                tool_definitions = self.extract_tool_metadata(str(py_file))
                for tool_def, tool_func in tool_definitions:
                    if tool_def.name not in self._discovered_tools:
                        self._discovered_tools[tool_def.name] = tool_def
                        self._tool_functions[tool_def.name] = tool_func
                        logger.debug("Ferramenta descoberta: %s", tool_def.name)
                    else:
                        logger.warning("Ferramenta duplicada ignorada: %s", tool_def.name)

            except ModuleNotFoundError as e:
                logger.error("Módulo não encontrado ao processar arquivo %s: %s", py_file, e)
            except ImportError as e:
                logger.error("Erro de importação ao processar arquivo %s: %s", py_file, e)
            except SyntaxError as e:
                logger.error("Erro de sintaxe ao processar arquivo %s: %s", py_file, e)
            except OSError as e:
                logger.error("Erro de sistema ao processar arquivo %s: %s", py_file, e)
    
    def extract_tool_metadata(self, module_path: str) -> List[tuple[ToolDefinition, Callable]]:
        """
        Extrai metadados de ferramentas de um módulo Python.

        Args:
            module_path: Caminho para o arquivo Python

        Returns:
            Lista de tuplas (ToolDefinition, função)
        """
        tools = []

        try:
            # Primeiro, tenta usar análise estática para extrair informações básicas
            static_info = self._extract_static_info(module_path)

            # Adiciona caminhos necessários ao sys.path
            original_path = sys.path.copy()
            self._setup_import_paths(module_path)

            # Determina o nome do módulo baseado no caminho
            relative_path = os.path.relpath(module_path, os.path.join(os.getcwd(), "src"))
            module_name = relative_path.replace(os.sep, ".").replace(".py", "")

            # Carrega o módulo dinamicamente
            spec = importlib.util.spec_from_file_location(module_name, module_path)
            if not spec or not spec.loader:
                return tools

            module = importlib.util.module_from_spec(spec)

            # Define o nome do módulo para resolver imports relativos
            sys.modules[module_name] = module

            try:
                spec.loader.exec_module(module)

                # Encontra funções que podem ser ferramentas
                for name, obj in inspect.getmembers(module, inspect.isfunction):
                    if self._is_tool_function(name, obj):
                        tool_def = self._create_tool_definition(name, obj)
                        if tool_def:
                            # Aplicar descrições aprimoradas se disponíveis
                            enhanced_def = enhance_tool_definition(tool_def)
                            tools.append((enhanced_def, obj))

            except ModuleNotFoundError as e:
                logger.error("Módulo não encontrado ao carregar %s: %s", module_path, e)
            except ImportError as e:
                logger.error("Erro de importação ao carregar módulo %s: %s", module_path, e)
                # Se falhar o carregamento dinâmico, usa apenas informações estáticas
                for func_name, func_info in static_info.items():
                    if func_info.get('is_public', False):
                        tool_def = self._create_static_tool_definition(func_name, func_info)
                        if tool_def:
                            # Aplicar descrições aprimoradas se disponíveis
                            enhanced_def = enhance_tool_definition(tool_def)
                            tools.append((enhanced_def, None))  # Função não disponível
            except AttributeError as e:
                logger.error("Erro de atributo ao carregar módulo %s: %s", module_path, e)
            except RuntimeError as e:
                logger.error("Erro de runtime ao carregar módulo %s: %s", module_path, e)
            finally:
                # Restaura o sys.path original
                sys.path[:] = original_path
                # Remove o módulo do sys.modules para evitar conflitos
                if module_name in sys.modules:
                    del sys.modules[module_name]

        except OSError as e:
            logger.error("Erro de sistema ao extrair metadados de %s: %s", module_path, e)
        except UnicodeDecodeError as e:
            logger.error("Erro de codificação ao extrair metadados de %s: %s", module_path, e)
        except ValueError as e:
            logger.error("Erro de valor ao extrair metadados de %s: %s", module_path, e)

        return tools
    
    def _extract_static_info(self, module_path: str) -> Dict[str, Dict]:
        """
        Extrai informações estáticas do módulo usando AST.

        Args:
            module_path: Caminho do módulo

        Returns:
            Dicionário com informações das funções
        """
        functions_info = {}

        try:
            with open(module_path, 'r', encoding='utf-8') as f:
                content = f.read()

            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_info = {
                        'name': node.name,
                        'docstring': ast.get_docstring(node),
                        'is_public': not node.name.startswith('_'),
                        'args': [arg.arg for arg in node.args.args],
                        'line_number': node.lineno
                    }
                    functions_info[node.name] = func_info

        except OSError as e:
            logger.debug("Erro de sistema na análise estática de %s: %s", module_path, e)
        except UnicodeDecodeError as e:
            logger.debug("Erro de codificação na análise estática de %s: %s", module_path, e)
        except SyntaxError as e:
            logger.debug("Erro de sintaxe na análise estática de %s: %s", module_path, e)

        return functions_info
    
    def _setup_import_paths(self, module_path: str) -> None:
        """
        Configura os caminhos de importação necessários para resolver imports relativos.

        Args:
            module_path: Caminho do módulo
        """
        # Adiciona o diretório raiz do projeto
        project_root = os.path.abspath(".")
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

        # Adiciona o diretório src
        src_dir = os.path.join(project_root, "src")
        if os.path.exists(src_dir) and src_dir not in sys.path:
            sys.path.insert(0, src_dir)

        # Adiciona o diretório agent_tools para resolver imports relativos
        agent_tools_dir = os.path.join(src_dir, "agent_tools")
        if os.path.exists(agent_tools_dir) and agent_tools_dir not in sys.path:
            sys.path.insert(0, agent_tools_dir)

        # Adiciona o diretório do módulo
        module_dir = os.path.dirname(module_path)
        if module_dir not in sys.path:
            sys.path.insert(0, module_dir)
    
    def _create_static_tool_definition(self, name: str, func_info: Dict) -> Optional[ToolDefinition]:
        """
        Cria uma ToolDefinition usando apenas informações estáticas.

        Args:
            name: Nome da função
            func_info: Informações estáticas da função

        Returns:
            ToolDefinition ou None
        """
        try:
            description = self._extract_description(func_info.get('docstring', ''))

            # Cria parâmetros básicos baseados nos argumentos
            parameters = []
            for arg_name in func_info.get('args', []):
                parameters.append(ToolParameter(
                    name=arg_name,
                    type='string',  # Tipo padrão
                    description=f"Parâmetro {arg_name}"
                ))

            return ToolDefinition(
                name=name,
                description=description,
                parameters=parameters
            )

        except KeyError as e:
            logger.error("Erro de chave ao criar definição estática para %s: %s", name, e)
            return None
        except TypeError as e:
            logger.error("Erro de tipo ao criar definição estática para %s: %s", name, e)
            return None
    
    def _is_tool_function(self, name: str, func: Callable) -> bool:
        """
        Determina se uma função deve ser considerada uma ferramenta.

        Args:
            name: Nome da função
            func: Objeto da função

        Returns:
            True se a função deve ser considerada uma ferramenta
        """
        # Ignora funções privadas e métodos especiais
        if name.startswith("_"):
            return False

        # Ignora funções sem docstring
        if not func.__doc__:
            return False

        # Verifica se a função tem uma assinatura válida
        try:
            inspect.signature(func)
            # Deve ter pelo menos um parâmetro ou ser uma função sem parâmetros
            return True
        except ValueError:
            return False
        except TypeError:
            return False
    
    def _create_tool_definition(self, name: str, func: Callable) -> Optional[ToolDefinition]:
        """
        Cria uma ToolDefinition a partir de uma função.

        Args:
            name: Nome da função
            func: Objeto da função

        Returns:
            ToolDefinition ou None se não foi possível criar
        """
        try:
            # Extrai descrição da docstring
            description = self._extract_description(func.__doc__ or "")

            # Extrai parâmetros da assinatura
            parameters = self._extract_parameters(func)

            return ToolDefinition(
                name=name,
                description=description,
                parameters=parameters
            )

        except AttributeError as e:
            logger.error("Erro de atributo ao criar definição para %s: %s", name, e)
            return None
        except TypeError as e:
            logger.error("Erro de tipo ao criar definição para %s: %s", name, e)
            return None
    
    def _extract_description(self, docstring: str) -> str:
        """
        Extrai a descrição da docstring.

        Args:
            docstring: Docstring da função

        Returns:
            Descrição extraída
        """
        if not docstring:
            return "Ferramenta sem descrição"

        # Pega a primeira linha não vazia da docstring
        lines = docstring.strip().split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith('"""') and not line.startswith("'''"):
                return line

        return "Ferramenta sem descrição"
    
    def _extract_parameters(self, func: Callable) -> List[ToolParameter]:
        """
        Extrai parâmetros da assinatura da função.

        Args:
            func: Função para analisar

        Returns:
            Lista de ToolParameter
        """
        parameters = []

        try:
            sig = inspect.signature(func)

            for param_name, param in sig.parameters.items():
                # Determina o tipo do parâmetro
                param_type = self._get_parameter_type(param)

                # Extrai descrição do parâmetro da docstring
                param_description = self._extract_parameter_description(func.__doc__, param_name)

                parameters.append(ToolParameter(
                    name=param_name,
                    type=param_type,
                    description=param_description
                ))

        except ValueError as e:
            logger.error("Erro de valor ao extrair parâmetros de %s: %s", func.__name__, e)
        except TypeError as e:
            logger.error("Erro de tipo ao extrair parâmetros de %s: %s", func.__name__, e)
        except AttributeError as e:
            logger.error("Erro de atributo ao extrair parâmetros de %s: %s", func.__name__, e)

        return parameters
    
    def _get_parameter_type(self, param: inspect.Parameter) -> str:
        """
        Determina o tipo de um parâmetro.

        Args:
            param: Parâmetro para analisar

        Returns:
            String representando o tipo
        """
        if param.annotation != inspect.Parameter.empty:
            if hasattr(param.annotation, '__name__'):
                type_name = param.annotation.__name__
            else:
                type_name = str(param.annotation)

            # Mapeia tipos Python para tipos MCP
            type_mapping = {
                'str': 'string',
                'int': 'integer',
                'float': 'number',
                'bool': 'boolean',
                'list': 'array',
                'dict': 'object'
            }

            return type_mapping.get(type_name, 'string')

        return 'string'  # Tipo padrão
    
    def _extract_parameter_description(self, docstring: str, param_name: str) -> str:
        """
        Extrai a descrição de um parâmetro da docstring.

        Args:
            docstring: Docstring da função
            param_name: Nome do parâmetro

        Returns:
            Descrição do parâmetro
        """
        if not docstring:
            return f"Parâmetro {param_name}"

        # Procura por seções Args: na docstring
        lines = docstring.split('\n')
        in_args_section = False

        for line in lines:
            line = line.strip()

            if line.lower().startswith('args:'):
                in_args_section = True
                continue

            if in_args_section:
                if line.lower().startswith('returns:') or line.lower().startswith('raises:'):
                    break

                if line.startswith(f"{param_name}:") or line.startswith(f"{param_name} "):
                    # Extrai a descrição após o nome do parâmetro
                    desc = line.split(':', 1)[-1].strip()
                    return desc if desc else f"Parâmetro {param_name}"

        return f"Parâmetro {param_name}"
    
    def _determine_category(self, module_path: str) -> str:
        """
        Determina a categoria da ferramenta baseada no caminho.

        Args:
            module_path: Caminho do módulo

        Returns:
            Categoria da ferramenta
        """
        if "methodology" in module_path:
            return "methodology"
        if "tools" in module_path:
            return "tools"
        return "general"
    
    def get_tool_function(self, tool_name: str) -> Optional[Callable[..., Any]]:
        """
        Obtém a função executável de uma ferramenta.

        Args:
            tool_name: Nome da ferramenta

        Returns:
            Função da ferramenta ou None se não encontrada
        """
        return self._tool_functions.get(tool_name)

    def get_all_definitions(self) -> List[ToolDefinition]:
        """
        Retorna todas as definições de ferramentas descobertas.

        Returns:
            Lista de ToolDefinition
        """
        return list(self._discovered_tools.values())
    
    def start_watching(self) -> None:
        """
        Inicia o monitoramento de mudanças no sistema de arquivos.
        """
        if not WATCHDOG_AVAILABLE:
            logger.warning("Watchdog não disponível, monitoramento de arquivos desabilitado")
            return

        if self._observer:
            return

        self._observer = Observer()
        handler = ToolChangeHandler(self._on_file_change)

        for scan_path in self.scan_paths:
            if os.path.exists(scan_path):
                self._observer.schedule(handler, scan_path, recursive=False)
                logger.info("Monitorando mudanças em: %s", scan_path)

        self._observer.start()
        logger.info("Sistema de monitoramento de arquivos iniciado")
    
    def stop_watching(self) -> None:
        """
        Para o monitoramento de mudanças no sistema de arquivos.
        """
        if not WATCHDOG_AVAILABLE:
            return

        if self._observer:
            self._observer.stop()
            self._observer.join()
            self._observer = None
            logger.info("Sistema de monitoramento de arquivos parado")

    def add_refresh_callback(self, callback: Callable) -> None:
        """
        Adiciona um callback para ser chamado quando as ferramentas são atualizadas.

        Args:
            callback: Função a ser chamada
        """
        self._refresh_callbacks.append(callback)
    
    def _on_file_change(self, file_path: str) -> None:
        """
        Callback chamado quando um arquivo é modificado.

        Args:
            file_path: Caminho do arquivo modificado
        """
        if file_path.endswith('.py') and not os.path.basename(file_path).startswith('__'):
            logger.info("Arquivo modificado detectado: %s", file_path)

            # Aguarda um pouco para evitar múltiplas atualizações
            time.sleep(1)

            # Re-escaneia as ferramentas
            self.scan_directories()

            # Chama os callbacks registrados
            for callback in self._refresh_callbacks:
                try:
                    callback()
                except TypeError as e:
                    logger.error("Erro de tipo ao executar callback de refresh: %s", e)
                except RuntimeError as e:
                    logger.error("Erro de runtime ao executar callback de refresh: %s", e)


if WATCHDOG_AVAILABLE:
    class ToolChangeHandler(FileSystemEventHandler):
        """Handler para eventos de mudança no sistema de arquivos."""

        def __init__(self, callback: Callable[[str], None]):
            """
            Inicializa o handler.

            Args:
                callback: Função a ser chamada quando um arquivo é modificado
            """
            super().__init__()
            self.callback = callback
            self._last_modified: Dict[str, float] = {}

        def on_modified(self, event):
            """
            Chamado quando um arquivo é modificado.

            Args:
                event: Evento de modificação
            """
            if not event.is_directory and event.src_path.endswith('.py'):
                # Evita múltiplas chamadas para o mesmo arquivo
                now = time.time()
                last_mod = self._last_modified.get(event.src_path, 0)

                if now - last_mod > 2:  # Aguarda 2 segundos entre modificações
                    self._last_modified[event.src_path] = now
                    self.callback(event.src_path)
else:
    class ToolChangeHandler:
        """Handler stub quando watchdog não está disponível."""
        def __init__(self, callback: Callable[[str], None]):
            self.callback = callback

        def on_modified(self, event):
            """Método stub para compatibilidade."""
            # Implementação vazia para compatibilidade quando watchdog não está disponível
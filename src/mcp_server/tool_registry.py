"""
tool_registry.py: Gerenciador para registro e descoberta dinâmica de ferramentas.

Este módulo centraliza a lógica para registrar, definir e acessar
as ferramentas que serão expostas pelo servidor MCP, usando descoberta
automática e cache inteligente.
"""

import time
import threading
import logging
from typing import Dict, Callable, Any, List, Optional
from .models import ToolDefinition, ToolParameter
from .tools.echo import echo
from .discovery import ToolDiscovery
from .validator import ToolValidator, ValidationResult

logger = logging.getLogger(__name__)

class ToolRegistry:
    """Gerencia o registro e a recuperação de ferramentas com descoberta dinâmica."""

    def __init__(self, cache_ttl: int = 300, auto_refresh: bool = True, enable_validation: bool = True):
        """
        Inicializa o registry com descoberta dinâmica.
        
        Args:
            cache_ttl: Tempo de vida do cache em segundos (padrão: 5 minutos)
            auto_refresh: Se deve fazer refresh automático via file watching
            enable_validation: Se deve validar ferramentas descobertas
        """
        self._tools: Dict[str, Callable[..., Any]] = {}
        self._definitions: Dict[str, ToolDefinition] = {}
        self._validation_results: Dict[str, ValidationResult] = {}
        self._cache_ttl = cache_ttl
        self._last_refresh = 0
        self._lock = threading.Lock()
        self._auto_refresh = auto_refresh
        self._enable_validation = enable_validation
        
        # Sistema de descoberta dinâmica
        self._discovery = ToolDiscovery()
        if auto_refresh:
            self._discovery.add_refresh_callback(self._on_discovery_refresh)
            self._discovery.start_watching()
        
        # Sistema de validação
        self._validator = ToolValidator() if enable_validation else None
        
        # Inicializa ferramentas
        self._initialize_tools()
        
        # Configura executor global
        self._setup_executor()

    def _initialize_tools(self):
        """Inicializa ferramentas estáticas e dinâmicas."""
        # Registra ferramenta de teste estática
        echo_tool_def = ToolDefinition(
            name="echo_tool",
            description="Uma ferramenta de teste simples que retorna o texto fornecido.",
            parameters=[
                ToolParameter(name="text", type="string", description="O texto a ser repetido.")
            ],
        )
        self.register_tool(echo_tool_def, echo)
        
        # Carrega ferramentas dinâmicas
        self.refresh_dynamic_tools()

    def register_tool(self, definition: ToolDefinition, func: Callable[..., Any]):
        """
        Registra uma nova ferramenta manualmente.
        
        Args:
            definition: Definição da ferramenta
            func: Função executável da ferramenta
        """
        with self._lock:
            self._tools[definition.name] = func
            self._definitions[definition.name] = definition
            logger.info(f"Ferramenta registrada manualmente: {definition.name}")

    def refresh_dynamic_tools(self) -> int:
        """
        Atualiza as ferramentas descobertas dinamicamente.
        
        Returns:
            Número de ferramentas descobertas
        """
        with self._lock:
            try:
                # Escaneia ferramentas usando o sistema de descoberta
                discovered_tools = self._discovery.scan_directories()
                
                # Remove ferramentas dinâmicas antigas (mantém as manuais como echo_tool)
                manual_tools = {"echo_tool"}  # Ferramentas registradas manualmente
                tools_to_remove = [
                    name for name in self._tools.keys() 
                    if name not in manual_tools
                ]
                
                for tool_name in tools_to_remove:
                    del self._tools[tool_name]
                    del self._definitions[tool_name]
                
                # Valida ferramentas descobertas se validação estiver habilitada
                validation_results = {}
                if self._validator:
                    tools_for_validation = {
                        name: (tool_def, self._discovery.get_tool_function(name))
                        for name, tool_def in discovered_tools.items()
                        if name not in manual_tools
                    }
                    validation_results = self._validator.validate_tools_batch(tools_for_validation)
                    self._validation_results.update(validation_results)
                    
                    # Log resultados de validação
                    valid_count = sum(1 for r in validation_results.values() if r.is_valid)
                    mcp_count = sum(1 for r in validation_results.values() if r.is_mcp_compatible)
                    logger.info(f"Validação concluída: {valid_count}/{len(validation_results)} válidas, {mcp_count}/{len(validation_results)} compatíveis MCP")
                
                # Adiciona ferramentas descobertas
                added_count = 0
                for tool_name, tool_def in discovered_tools.items():
                    if tool_name not in manual_tools:  # Não sobrescreve ferramentas manuais
                        # Verifica se a ferramenta passou na validação (se habilitada)
                        if self._validator and tool_name in validation_results:
                            validation_result = validation_results[tool_name]
                            if not validation_result.is_valid:
                                # Para um ambiente de produção, é mais seguro não registrar ferramentas inválidas.
                                # Isso garante que o cliente (Gemini) veja apenas ferramentas 100% funcionais.
                                # A sua abordagem atual de registrar uma função de erro é excelente para depuração.
                                logger.error(f"Ferramenta '{tool_name}' inválida e não será registrada. Score: {validation_result.score:.3f}. Problemas: {[i.message for i in validation_result.issues if i.severity.value in ['error', 'critical']]}")
                                continue
                        
                        self._definitions[tool_name] = tool_def
                        
                        # Obtém a função executável (pode ser None se houve erro de import)
                        tool_func = self._discovery.get_tool_function(tool_name)
                        if tool_func:
                            self._tools[tool_name] = tool_func
                            added_count += 1
                        else:
                            # Cria uma função placeholder que retorna erro
                            self._tools[tool_name] = self._create_error_function(tool_name)
                
                self._last_refresh = time.time()
                logger.info(f"Refresh dinâmico concluído: {added_count} ferramentas funcionais, {len(discovered_tools)} total")
                return len(discovered_tools)
                
            except Exception as e:
                logger.error(f"Erro durante refresh dinâmico: {e}")
                return 0

    def _create_error_function(self, tool_name: str) -> Callable:
        """
        Cria uma função que retorna erro para ferramentas que não puderam ser carregadas.
        
        Args:
            tool_name: Nome da ferramenta
            
        Returns:
            Função que retorna erro
        """
        def error_function(*args, **kwargs):
            return {
                "error": f"Ferramenta '{tool_name}' não está disponível devido a erro de importação",
                "status": "import_error",
                "tool_name": tool_name
            }
        return error_function

    def _create_validation_error_function(self, tool_name: str, validation_result: ValidationResult) -> Callable:
        """
        Cria uma função que retorna erro para ferramentas que falharam na validação.
        
        Args:
            tool_name: Nome da ferramenta
            validation_result: Resultado da validação
            
        Returns:
            Função que retorna erro de validação
        """
        def validation_error_function(*args, **kwargs):
            critical_issues = [
                issue.message for issue in validation_result.issues 
                if issue.severity.value in ['error', 'critical']
            ]
            
            return {
                "error": f"Ferramenta '{tool_name}' falhou na validação",
                "status": "validation_error",
                "tool_name": tool_name,
                "validation_score": validation_result.score,
                "is_mcp_compatible": validation_result.is_mcp_compatible,
                "critical_issues": critical_issues[:3]  # Limita a 3 problemas principais
            }
        return validation_error_function

    def _on_discovery_refresh(self):
        """Callback chamado quando o sistema de descoberta detecta mudanças."""
        logger.info("Mudanças detectadas no sistema de arquivos, atualizando ferramentas...")
        self.refresh_dynamic_tools()

    def _is_cache_valid(self) -> bool:
        """
        Verifica se o cache ainda é válido.
        
        Returns:
            True se o cache é válido
        """
        return (time.time() - self._last_refresh) < self._cache_ttl

    def get_tool_function(self, name: str) -> Optional[Callable[..., Any]]:
        """
        Recupera a função executável de uma ferramenta pelo nome.
        
        Args:
            name: Nome da ferramenta
            
        Returns:
            Função da ferramenta ou None se não encontrada
        """
        # Verifica se precisa fazer refresh do cache
        if not self._is_cache_valid():
            logger.debug("Cache expirado, fazendo refresh automático")
            self.refresh_dynamic_tools()
            
        return self._tools.get(name)

    def get_all_definitions(self) -> List[ToolDefinition]:
        """
        Retorna as definições de todas as ferramentas registradas.
        
        Returns:
            Lista de definições de ferramentas
        """
        # Verifica se precisa fazer refresh do cache
        if not self._is_cache_valid():
            logger.debug("Cache expirado, fazendo refresh automático")
            self.refresh_dynamic_tools()
            
        return list(self._definitions.values())

    def get_tool_definition(self, name: str) -> Optional[ToolDefinition]:
        """
        Obtém a definição de uma ferramenta específica.
        
        Args:
            name: Nome da ferramenta
            
        Returns:
            Definição da ferramenta ou None se não encontrada
        """
        if not self._is_cache_valid():
            self.refresh_dynamic_tools()
            
        return self._definitions.get(name)

    def list_tool_names(self) -> List[str]:
        """
        Lista os nomes de todas as ferramentas disponíveis.
        
        Returns:
            Lista de nomes de ferramentas
        """
        if not self._is_cache_valid():
            self.refresh_dynamic_tools()
            
        return list(self._tools.keys())

    def get_cache_info(self) -> Dict[str, Any]:
        """
        Obtém informações sobre o estado do cache.
        
        Returns:
            Dicionário com informações do cache
        """
        validation_info = {}
        if self._validation_results:
            valid_count = sum(1 for r in self._validation_results.values() if r.is_valid)
            mcp_count = sum(1 for r in self._validation_results.values() if r.is_mcp_compatible)
            avg_score = sum(r.score for r in self._validation_results.values()) / len(self._validation_results)
            
            validation_info = {
                "validation_enabled": self._enable_validation,
                "validated_tools": len(self._validation_results),
                "valid_tools": valid_count,
                "mcp_compatible_tools": mcp_count,
                "average_validation_score": round(avg_score, 3)
            }
        
        return {
            "total_tools": len(self._tools),
            "total_definitions": len(self._definitions),
            "last_refresh": self._last_refresh,
            "cache_ttl": self._cache_ttl,
            "cache_valid": self._is_cache_valid(),
            "auto_refresh_enabled": self._auto_refresh,
            "time_since_refresh": time.time() - self._last_refresh,
            **validation_info
        }

    def get_validation_results(self) -> Dict[str, ValidationResult]:
        """
        Obtém os resultados de validação das ferramentas.
        
        Returns:
            Dicionário com resultados de validação
        """
        return self._validation_results.copy()

    def get_validation_report(self) -> str:
        """
        Gera relatório de validação das ferramentas.
        
        Returns:
            Relatório formatado em texto
        """
        if not self._validator or not self._validation_results:
            return "Validação não habilitada ou nenhuma ferramenta validada."
        
        return self._validator.generate_validation_report(self._validation_results)

    def validate_tool_manually(self, tool_name: str) -> Optional[ValidationResult]:
        """
        Valida uma ferramenta específica manualmente.
        
        Args:
            tool_name: Nome da ferramenta para validar
            
        Returns:
            Resultado da validação ou None se ferramenta não encontrada
        """
        if not self._validator:
            logger.warning("Validação não está habilitada")
            return None
        
        tool_def = self._definitions.get(tool_name)
        if not tool_def:
            logger.warning(f"Ferramenta '{tool_name}' não encontrada")
            return None
        
        tool_func = self._tools.get(tool_name)
        result = self._validator.validate_tool(tool_def, tool_func)
        
        # Atualiza cache de validação
        self._validation_results[tool_name] = result
        
        return result
    
    def _setup_executor(self):
        """Configura o executor global de ferramentas."""
        try:
            from .tool_executor import ToolExecutor, set_tool_executor
            executor = ToolExecutor(tool_registry=self)
            set_tool_executor(executor)
            logger.info("Executor de ferramentas configurado")
        except ImportError as e:
            logger.warning(f"Não foi possível configurar executor: {e}")

    def force_refresh(self) -> int:
        """
        Força um refresh imediato das ferramentas.
        
        Returns:
            Número de ferramentas descobertas
        """
        logger.info("Refresh manual solicitado")
        return self.refresh_dynamic_tools()

    def stop_watching(self):
        """Para o monitoramento automático de arquivos."""
        if self._discovery:
            self._discovery.stop_watching()
            logger.info("Monitoramento de arquivos parado")

    def __del__(self):
        """Cleanup quando o registry é destruído."""
        try:
            self.stop_watching()
        except:
            pass

# Instância única do registro para ser usada em todo o servidor.
tool_registry = ToolRegistry()
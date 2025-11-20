"""Sistema de descoberta de ferramentas para MCP."""

import os
import sys
import inspect
import importlib.util
from pathlib import Path
from typing import Dict, Any, Callable, List
from .models import ToolDefinition, ToolParameter

class ToolDiscovery:
    """Descobre ferramentas automaticamente."""
    
    def __init__(self):
        self.tools: Dict[str, ToolDefinition] = {}
        self.functions: Dict[str, Callable] = {}
    
    def scan_directories(self) -> Dict[str, ToolDefinition]:
        """Escaneia diretórios em busca de ferramentas."""
        project_root = Path(__file__).parent.parent.parent
        
        # Diretórios para escanear
        scan_dirs = [
            project_root / "src" / "agent_tools" / "tools",
            project_root / "src" / "agent_tools" / "methodology", 
            project_root / "mcp_tools"
        ]
        
        for scan_dir in scan_dirs:
            if scan_dir.exists():
                self._scan_directory(scan_dir)
        
        # Adiciona ferramentas básicas
        self._add_basic_tools()
        
        return self.tools
    
    def _scan_directory(self, directory: Path):
        """Escaneia um diretório específico."""
        for py_file in directory.glob("*.py"):
            if py_file.name.startswith("__"):
                continue
            
            try:
                self._load_module(py_file)
            except Exception as e:
                print(f"Erro ao carregar {py_file}: {e}")
    
    def _load_module(self, file_path: Path):
        """Carrega um módulo Python."""
        module_name = file_path.stem
        spec = importlib.util.spec_from_file_location(module_name, file_path)
        
        if spec and spec.loader:
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            spec.loader.exec_module(module)
            
            # Procura por funções no módulo
            for name, obj in inspect.getmembers(module):
                if inspect.isfunction(obj) and not name.startswith("_"):
                    self._register_function(name, obj)
    
    def _register_function(self, name: str, func: Callable):
        """Registra uma função como ferramenta."""
        try:
            # Obtém docstring
            doc = inspect.getdoc(func) or f"Ferramenta {name}"
            
            # Obtém parâmetros
            sig = inspect.signature(func)
            parameters = []
            
            for param_name, param in sig.parameters.items():
                param_type = "string"
                if param.annotation != inspect.Parameter.empty:
                    param_type = getattr(param.annotation, "__name__", "string")
                
                required = param.default == inspect.Parameter.empty
                
                parameters.append(ToolParameter(
                    name=param_name,
                    type=param_type,
                    description=f"Parâmetro {param_name}",
                    required=required
                ))
            
            # Registra ferramenta
            tool_def = ToolDefinition(
                name=name,
                description=doc,
                parameters=parameters,
                function=func
            )
            
            self.tools[name] = tool_def
            self.functions[name] = func
            
        except Exception as e:
            print(f"Erro ao registrar função {name}: {e}")
    
    def _add_basic_tools(self):
        """Adiciona ferramentas básicas."""
        # Echo tool
        def echo_tool(message: str) -> str:
            """Retorna a mensagem recebida."""
            return f"Echo: {message}"
        
        self._register_function("echo_tool", echo_tool)
        
        # List tools
        def list_discovered_tools() -> List[str]:
            """Lista todas as ferramentas descobertas."""
            return list(self.tools.keys())
        
        self._register_function("list_discovered_tools", list_discovered_tools)
    
    def get_tool_function(self, tool_name: str) -> Callable:
        """Obtém a função de uma ferramenta."""
        return self.functions.get(tool_name)
    
    def add_refresh_callback(self, callback: Callable):
        """Adiciona callback para refresh (placeholder)."""
        pass
    
    def start_watching(self):
        """Inicia monitoramento de arquivos (placeholder)."""
        pass
    
    def stop_watching(self):
        """Para monitoramento de arquivos (placeholder)."""
        pass
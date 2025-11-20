"""
Registro do Smart Commit Tool no Agent Tools Toolkit.

Este módulo registra a ferramenta para uso via CLI e API.
"""

from pathlib import Path
from typing import Dict, Any, Optional

from .smart_commit_tool.__main__ import SmartCommitTool


class SmartCommitToolWrapper:
    """
    Wrapper para integração com Agent Tools Toolkit.
    """
    
    name = "smart_commit"
    description = "Ferramenta de commits inteligentes automatizados"
    version = "1.0.0"
    
    @staticmethod
    def execute(
        repo_path: Optional[str] = None,
        config_path: Optional[str] = None,
        dry_run: bool = False,
        auto_commit: bool = False,
        verbose: bool = True
    ) -> Dict[str, Any]:
        """
        Executa o Smart Commit Tool.
        
        Args:
            repo_path: Caminho do repositório
            config_path: Caminho da configuração
            dry_run: Modo simulação
            auto_commit: Sem confirmação
            verbose: Mensagens detalhadas
            
        Returns:
            Dict com resultados da execução
        """
        tool = SmartCommitTool(
            repo_path=repo_path,
            config_path=config_path,
            dry_run=dry_run,
            auto_commit=auto_commit,
            verbose=verbose
        )
        
        exit_code = tool.run()
        
        return {
            'success': exit_code == 0,
            'exit_code': exit_code,
            'tool': 'smart_commit',
            'version': SmartCommitToolWrapper.version
        }
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        """Retorna informações sobre a ferramenta."""
        return {
            'name': SmartCommitToolWrapper.name,
            'description': SmartCommitToolWrapper.description,
            'version': SmartCommitToolWrapper.version,
            'capabilities': [
                'Análise automática de repositórios Git',
                'Categorização inteligente de mudanças',
                'Geração de mensagens conventional commits',
                'Execução organizada de múltiplos commits',
                'Suporte a dry-run e configuração customizada'
            ],
            'usage': {
                'cli': 'python -m agent_tools.smart_commit_tool [options]',
                'api': 'SmartCommitToolWrapper.execute(repo_path=".")'
            }
        }


# Registrar ferramenta
def register_tool():
    """Registra ferramenta no toolkit."""
    return SmartCommitToolWrapper


# Auto-registro ao importar
__all__ = ['SmartCommitToolWrapper', 'register_tool']

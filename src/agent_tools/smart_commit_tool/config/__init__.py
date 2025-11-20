"""
Configuration management for Smart Commit Tool

Este módulo gerencia configurações do sistema, incluindo:
- SmartCommitConfig: Configuração principal
- CategorizationConfig: Regras de categorização
- Carregamento e salvamento de configurações
"""

from .smart_commit_config import SmartCommitConfig

__all__ = ['SmartCommitConfig']

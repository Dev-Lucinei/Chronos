"""
SmartCommitConfig - Configuração do Smart Commit Tool

Gerencia configurações persistentes do sistema incluindo regras de
categorização customizadas, preferências de idioma e comportamento.
"""

import json
from pathlib import Path
from typing import Dict, Optional

from ..models import CommitType, MessageStyle


class SmartCommitConfig:
    """
    Configuração do Smart Commit Tool.
    
    Gerencia carregamento, salvamento e acesso a configurações.
    """
    
    DEFAULT_CONFIG = {
        'language': 'pt-BR',
        'style': 'imperative',
        'use_ai': True,
        'auto_commit': False,
        'max_files_per_commit': 10,
        'custom_rules': {},
        'gemini_api_key': None,
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Inicializa configuração.
        
        Args:
            config_path: Caminho para arquivo de configuração (opcional)
        """
        self.config_path = Path(config_path) if config_path else self._get_default_path()
        self.config = self.DEFAULT_CONFIG.copy()
        
        # Carregar configuração se existir
        if self.config_path.exists():
            self.load()
    
    def _get_default_path(self) -> Path:
        """Retorna caminho padrão para arquivo de configuração."""
        # Usar diretório do usuário
        home = Path.home()
        config_dir = home / '.smart_commit'
        config_dir.mkdir(exist_ok=True)
        return config_dir / 'config.json'
    
    def load(self) -> None:
        """Carrega configuração do arquivo."""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                self.config.update(loaded_config)
        except (FileNotFoundError, json.JSONDecodeError):
            # Se falhar, usar configuração padrão
            pass
    
    def save(self) -> None:
        """Salva configuração no arquivo."""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def get(self, key: str, default=None):
        """Obtém valor de configuração."""
        return self.config.get(key, default)
    
    def set(self, key: str, value) -> None:
        """Define valor de configuração."""
        self.config[key] = value
    
    def get_language(self) -> str:
        """Retorna idioma configurado."""
        return self.config.get('language', 'pt-BR')
    
    def set_language(self, language: str) -> None:
        """Define idioma."""
        self.config['language'] = language
    
    def get_style(self) -> MessageStyle:
        """Retorna estilo de mensagem configurado."""
        style_str = self.config.get('style', 'imperative')
        return MessageStyle.IMPERATIVE if style_str == 'imperative' else MessageStyle.DESCRIPTIVE
    
    def set_style(self, style: MessageStyle) -> None:
        """Define estilo de mensagem."""
        self.config['style'] = style.value
    
    def is_ai_enabled(self) -> bool:
        """Verifica se IA está habilitada."""
        return self.config.get('use_ai', True)
    
    def enable_ai(self, enabled: bool = True) -> None:
        """Habilita/desabilita uso de IA."""
        self.config['use_ai'] = enabled
    
    def get_max_files_per_commit(self) -> int:
        """Retorna número máximo de arquivos por commit."""
        return self.config.get('max_files_per_commit', 10)
    
    def set_max_files_per_commit(self, max_files: int) -> None:
        """Define número máximo de arquivos por commit."""
        self.config['max_files_per_commit'] = max_files
    
    def add_custom_rule(self, pattern: str, commit_type: CommitType) -> None:
        """
        Adiciona regra de categorização customizada.
        
        Args:
            pattern: Padrão regex para matching de arquivos
            commit_type: Tipo de commit a aplicar
        """
        if 'custom_rules' not in self.config:
            self.config['custom_rules'] = {}
        
        self.config['custom_rules'][pattern] = commit_type.value
    
    def get_custom_rules(self) -> Dict[str, str]:
        """Retorna regras customizadas."""
        return self.config.get('custom_rules', {})
    
    def remove_custom_rule(self, pattern: str) -> None:
        """Remove regra customizada."""
        if 'custom_rules' in self.config:
            self.config['custom_rules'].pop(pattern, None)
    
    def get_gemini_api_key(self) -> Optional[str]:
        """Retorna chave API do Gemini."""
        return self.config.get('gemini_api_key')
    
    def set_gemini_api_key(self, api_key: str) -> None:
        """Define chave API do Gemini."""
        self.config['gemini_api_key'] = api_key
    
    def reset_to_defaults(self) -> None:
        """Reseta configuração para valores padrão."""
        self.config = self.DEFAULT_CONFIG.copy()
    
    def to_dict(self) -> dict:
        """Retorna configuração como dicionário."""
        return self.config.copy()
    
    def from_dict(self, config_dict: dict) -> None:
        """Carrega configuração de dicionário."""
        self.config.update(config_dict)

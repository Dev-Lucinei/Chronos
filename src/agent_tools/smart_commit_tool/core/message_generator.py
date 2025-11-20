"""
MessageGenerator - Geração de mensagens de commit

Este módulo gera mensagens de commit claras e descritivas baseadas em
mudanças de arquivos, padrões históricos e integração opcional com Gemini API.
"""

import os
from typing import List, Optional

from ..models import CommitGroup, CommitMessage, CommitPatterns, CommitType


class MessageGenerator:
    """
    Gerador de mensagens de commit.
    
    Gera mensagens descritivas baseadas em padrões de histórico e
    opcionalmente usa Gemini API para gerar mensagens mais inteligentes.
    """
    
    def __init__(self, gemini_api_key: Optional[str] = None, use_ai: bool = True):
        """
        Inicializa o gerador de mensagens.
        
        Args:
            gemini_api_key: Chave API do Gemini (opcional)
            use_ai: Se deve usar IA para geração (padrão: True)
        """
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        self.use_ai = use_ai and self.gemini_api_key is not None
        
        # Templates de mensagem por tipo
        self.templates = {
            CommitType.FEAT: {
                'pt-BR': 'implementar {description}',
                'en-US': 'implement {description}'
            },
            CommitType.FIX: {
                'pt-BR': 'corrigir {description}',
                'en-US': 'fix {description}'
            },
            CommitType.DOCS: {
                'pt-BR': 'atualizar {description}',
                'en-US': 'update {description}'
            },
            CommitType.TEST: {
                'pt-BR': 'adicionar {description}',
                'en-US': 'add {description}'
            },
            CommitType.REFACTOR: {
                'pt-BR': 'refatorar {description}',
                'en-US': 'refactor {description}'
            },
            CommitType.CHORE: {
                'pt-BR': 'atualizar {description}',
                'en-US': 'update {description}'
            },
            CommitType.CLEANUP: {
                'pt-BR': 'remover {description}',
                'en-US': 'remove {description}'
            },
            CommitType.PERF: {
                'pt-BR': 'otimizar performance de {description}',
                'en-US': 'optimize performance of {description}'
            },
            CommitType.STYLE: {
                'pt-BR': 'formatar {description}',
                'en-US': 'format {description}'
            },
        }
    
    def generate_message(
        self,
        group: CommitGroup,
        patterns: CommitPatterns
    ) -> CommitMessage:
        """
        Gera mensagem para um grupo de commits.
        
        Args:
            group: Grupo de mudanças relacionadas
            patterns: Padrões identificados do histórico
            
        Returns:
            CommitMessage: Mensagem gerada
        """
        if self.use_ai:
            try:
                return self._generate_with_ai(group, patterns)
            except Exception:
                # Fallback para geração baseada em templates
                pass
        
        return self._generate_with_template(group, patterns)
    
    def generate_batch(
        self,
        groups: List[CommitGroup],
        patterns: CommitPatterns
    ) -> List[CommitMessage]:
        """
        Gera mensagens para múltiplos grupos.
        
        Args:
            groups: Lista de grupos de commits
            patterns: Padrões identificados do histórico
            
        Returns:
            List[CommitMessage]: Lista de mensagens geradas
        """
        messages = []
        for group in groups:
            message = self.generate_message(group, patterns)
            messages.append(message)
        return messages
    
    def _generate_with_template(
        self,
        group: CommitGroup,
        patterns: CommitPatterns
    ) -> CommitMessage:
        """Gera mensagem usando templates baseados em regras."""
        commit_type = group.commit_type
        language = patterns.language
        
        # Obter template
        template = self.templates.get(commit_type, {}).get(
            language,
            self.templates[CommitType.FEAT]['en-US']
        )
        
        # Gerar descrição baseada nos arquivos
        description = self._generate_description(group, language)
        
        # Aplicar prefixo se usado no histórico
        subject = template.format(description=description)
        if commit_type.value in patterns.prefixes:
            subject = f"{commit_type.value}: {subject}"
        
        # Limitar tamanho do subject (72 caracteres é padrão Git)
        if len(subject) > 72:
            subject = subject[:69] + "..."
        
        # Gerar corpo se o padrão usar
        body = None
        if patterns.uses_body and len(group.files) > 3:
            body = self._generate_body(group, language)
        
        return CommitMessage(
            subject=subject,
            body=body,
            footer=None
        )
    
    def _generate_description(self, group: CommitGroup, language: str) -> str:
        """Gera descrição detalhada baseada nos arquivos do grupo."""
        files = group.files
        commit_type = group.commit_type
        
        if len(files) == 1:
            # Arquivo único: descrição mais específica
            file_path = files[0].path
            filename = file_path.split('/')[-1]
            directory = '/'.join(file_path.split('/')[:-1])
            
            # Criar descrição baseada no tipo
            if commit_type == CommitType.FEAT:
                base_name = filename.replace('_', ' ').replace('.py', '').replace('.js', '')
                return f"{base_name} ({directory})" if directory else base_name
            elif commit_type == CommitType.TEST:
                test_name = filename.replace('test_', '').replace('_test', '').replace('.py', '').replace('_', ' ')
                return f"testes para {test_name}"
            elif commit_type == CommitType.DOCS:
                return f"documentação em {filename}"
            else:
                return filename
        
        # Múltiplos arquivos: descrição baseada no contexto
        if 'directory:' in group.related_by:
            directory = group.related_by.split(':')[1]
            parts = directory.split('/')
            component = parts[-1] if parts[-1] else parts[-2] if len(parts) > 1 else 'componente'
            
            # Descrição específica por tipo
            if commit_type == CommitType.FEAT:
                return f"sistema completo de {component} ({len(files)} arquivos)"
            elif commit_type == CommitType.TEST:
                return f"suite de testes para {component} ({len(files)} arquivos)"
            elif commit_type == CommitType.DOCS:
                return f"documentação do {component} ({len(files)} arquivos)"
            elif commit_type == CommitType.REFACTOR:
                return f"refatoração do módulo {component} ({len(files)} arquivos)"
            else:
                return f"{component} ({len(files)} arquivos)"
        
        if group.related_by == 'feature_with_tests':
            if language == 'pt-BR':
                return f'implementação completa com {len(files)} arquivos (código + testes)'
            else:
                return f'complete implementation with {len(files)} files (code + tests)'
        
        # Padrão: descrever mudanças
        count = len(files)
        if language == 'pt-BR':
            return f'{count} componentes do sistema'
        else:
            return f'{count} system components'
    
    def _generate_body(self, group: CommitGroup, language: str) -> str:
        """Gera corpo da mensagem listando arquivos modificados."""
        lines = []
        
        if language == 'pt-BR':
            lines.append("Arquivos modificados:")
        else:
            lines.append("Modified files:")
        
        for file_change in group.files[:10]:  # Limitar a 10 arquivos
            change_symbol = {
                'ADDED': '+',
                'MODIFIED': 'M',
                'DELETED': '-',
                'RENAMED': 'R'
            }.get(file_change.change_type.name, '?')
            
            lines.append(f"  {change_symbol} {file_change.path}")
        
        if len(group.files) > 10:
            remaining = len(group.files) - 10
            if language == 'pt-BR':
                lines.append(f"  ... e mais {remaining} arquivos")
            else:
                lines.append(f"  ... and {remaining} more files")
        
        return '\n'.join(lines)
    
    def _generate_with_ai(
        self,
        group: CommitGroup,
        patterns: CommitPatterns
    ) -> CommitMessage:
        """
        Gera mensagem usando Gemini API.
        
        NOTA: Implementação simplificada. Integração completa com Gemini
        será feita na fase de integração.
        """
        # TODO: Integrar com GeminiAPI real
        # Por enquanto, usar fallback
        return self._generate_with_template(group, patterns)

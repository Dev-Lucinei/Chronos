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
                'pt-BR': 'Adicionar {description}',
                'en-US': 'Add {description}'
            },
            CommitType.FIX: {
                'pt-BR': 'Corrigir {description}',
                'en-US': 'Fix {description}'
            },
            CommitType.DOCS: {
                'pt-BR': 'Atualizar documentação: {description}',
                'en-US': 'Update documentation: {description}'
            },
            CommitType.TEST: {
                'pt-BR': 'Adicionar testes para {description}',
                'en-US': 'Add tests for {description}'
            },
            CommitType.REFACTOR: {
                'pt-BR': 'Refatorar {description}',
                'en-US': 'Refactor {description}'
            },
            CommitType.CHORE: {
                'pt-BR': 'Atualizar {description}',
                'en-US': 'Update {description}'
            },
            CommitType.CLEANUP: {
                'pt-BR': 'Remover {description}',
                'en-US': 'Remove {description}'
            },
            CommitType.PERF: {
                'pt-BR': 'Melhorar performance de {description}',
                'en-US': 'Improve performance of {description}'
            },
            CommitType.STYLE: {
                'pt-BR': 'Formatar {description}',
                'en-US': 'Format {description}'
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
        """Gera descrição baseada nos arquivos do grupo."""
        files = group.files
        
        if len(files) == 1:
            # Arquivo único: usar nome do arquivo
            filename = files[0].path.split('/')[-1]
            return filename.replace('_', ' ').replace('.py', '').replace('.js', '')
        
        # Múltiplos arquivos: usar diretório ou funcionalidade
        if 'directory:' in group.related_by:
            directory = group.related_by.split(':')[1]
            parts = directory.split('/')
            return parts[-1] if parts[-1] else parts[-2] if len(parts) > 1 else 'arquivos'
        
        if group.related_by == 'feature_with_tests':
            return 'nova funcionalidade com testes' if language == 'pt-BR' else 'new feature with tests'
        
        # Padrão: contar arquivos
        count = len(files)
        if language == 'pt-BR':
            return f'{count} arquivos'
        else:
            return f'{count} files'
    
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

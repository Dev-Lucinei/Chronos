"""
Sistema de resolução de contexto e referências conversacionais.
"""

import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Tuple
from pathlib import Path

from .models import (
    Entity, EntityType, Resolution, ResolvedText, ResolutionType,
    ConversationContext, HistoryEntry
)


class ReferenceTracker:
    """
    Rastreia entidades mencionadas na conversa e suas referências.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Padrões para detecção de entidades
        self.file_patterns = [
            r'\b[\w\-_]+\.(?:py|js|ts|java|cpp|c|h|md|txt|json|yaml|yml|xml|html|css)\b',
            r'["\']([^"\']+\.(?:py|js|ts|java|cpp|c|h|md|txt|json|yaml|yml|xml|html|css))["\']',
            r'\b(?:arquivo|file)\s+["\']?([^"\'\\s]+)["\']?'
        ]
        
        self.project_patterns = [
            r'\b(?:projeto|project)\s+["\']?([^"\'\\s]+)["\']?',
            r'\b([A-Z][a-z]+(?:[A-Z][a-z]+)*)\s+(?:project|projeto)\b',
            r'\bdiretório\s+["\']?([^"\'\\s]+)["\']?'
        ]
        
        self.tool_patterns = [
            r'executando\s+(?:a\s+)?ferramenta\s+["\']([^"\']+)["\']',
            r'usando\s+(?:a\s+)?ferramenta\s+["\']?([^"\'\\s]+)["\']?',
            r'comando\s+["\']?([^"\'\\s]+)["\']?'
        ]
    
    def extract_entities_from_text(self, text: str) -> List[Entity]:
        """
        Extrai entidades de um texto.
        
        Args:
            text: Texto para análise
            
        Returns:
            Lista de entidades encontradas
        """
        entities = []
        now = datetime.now()
        
        # Extrair arquivos
        for pattern in self.file_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                filename = match.group(1) if match.groups() else match.group(0)
                filename = filename.strip('\'"')
                
                if self._is_valid_filename(filename):
                    entity = Entity(
                        name=filename,
                        type=EntityType.FILE,
                        first_mentioned=now,
                        last_mentioned=now,
                        context_info={'source_text': match.group(0)}
                    )
                    entities.append(entity)
        
        # Extrair projetos
        for pattern in self.project_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                project_name = match.group(1).strip('\'"')
                
                entity = Entity(
                    name=project_name,
                    type=EntityType.PROJECT,
                    first_mentioned=now,
                    last_mentioned=now,
                    context_info={'source_text': match.group(0)}
                )
                entities.append(entity)
        
        # Extrair ferramentas
        for pattern in self.tool_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                tool_name = match.group(1).strip('\'"')
                
                entity = Entity(
                    name=tool_name,
                    type=EntityType.TOOL,
                    first_mentioned=now,
                    last_mentioned=now,
                    context_info={'source_text': match.group(0)}
                )
                entities.append(entity)
        
        # Extrair conceitos técnicos
        concept_patterns = [
            r'\b(?:API|REST|GraphQL|database|banco\s+de\s+dados)\b',
            r'\b(?:authentication|autenticação|login|OAuth)\b',
            r'\b(?:framework|biblioteca|library)\s+([A-Za-z]+)\b'
        ]
        
        for pattern in concept_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                concept_name = match.group(1) if match.groups() else match.group(0)
                
                entity = Entity(
                    name=concept_name.lower(),
                    type=EntityType.CONCEPT,
                    first_mentioned=now,
                    last_mentioned=now,
                    context_info={'source_text': match.group(0)}
                )
                entities.append(entity)
        
        return entities
    
    def update_entity_tracking(self, entities: List[Entity], context: ConversationContext) -> None:
        """
        Atualiza o tracking de entidades no contexto.
        
        Args:
            entities: Entidades encontradas
            context: Contexto da conversa
        """
        for entity in entities:
            existing = context.find_entity(entity.name, entity.type)
            if existing:
                existing.update_mention()
                # Adicionar aliases se diferentes
                if entity.context_info.get('source_text') != existing.name:
                    source_text = entity.context_info.get('source_text', '')
                    if source_text and source_text not in existing.aliases:
                        existing.aliases.append(source_text)
            else:
                context.current_entities.append(entity)
        
        # Atualizar scores de relevância
        for entity in context.current_entities:
            entity.calculate_relevance()
    
    def get_most_relevant_entities(self, context: ConversationContext, 
                                 entity_type: Optional[EntityType] = None,
                                 limit: int = 5) -> List[Entity]:
        """
        Retorna entidades mais relevantes do contexto.
        
        Args:
            context: Contexto da conversa
            entity_type: Filtrar por tipo (opcional)
            limit: Número máximo de entidades
            
        Returns:
            Lista de entidades ordenadas por relevância
        """
        entities = context.current_entities
        
        if entity_type:
            entities = [e for e in entities if e.type == entity_type]
        
        # Ordenar por relevância
        entities.sort(key=lambda e: e.relevance_score, reverse=True)
        
        return entities[:limit]
    
    def _is_valid_filename(self, filename: str) -> bool:
        """Verifica se uma string é um nome de arquivo válido."""
        if len(filename) < 3 or len(filename) > 100:
            return False
        
        # Verificar extensão válida
        valid_extensions = {
            '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h',
            '.md', '.txt', '.json', '.yaml', '.yml', '.xml',
            '.html', '.css', '.php', '.rb', '.go', '.rs'
        }
        
        path = Path(filename)
        return path.suffix.lower() in valid_extensions


class EntityExtractor:
    """
    Extrator avançado de entidades com análise contextual.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.reference_tracker = ReferenceTracker()
    
    def extract_from_entry(self, entry: HistoryEntry) -> List[Entity]:
        """
        Extrai entidades de uma entrada do histórico.
        
        Args:
            entry: Entrada do histórico
            
        Returns:
            Lista de entidades extraídas
        """
        entities = self.reference_tracker.extract_entities_from_text(entry.content)
        
        # Adicionar contexto específico baseado no role
        for entity in entities:
            entity.context_info.update({
                'entry_id': entry.id,
                'entry_role': entry.role,
                'entry_timestamp': entry.timestamp.isoformat(),
                'importance_score': entry.importance_score
            })
        
        return entities
    
    def extract_from_command_result(self, command: str, result: str) -> List[Entity]:
        """
        Extrai entidades de um comando e seu resultado.
        
        Args:
            command: Comando executado
            result: Resultado do comando
            
        Returns:
            Lista de entidades extraídas
        """
        entities = []
        now = datetime.now()
        
        # Extrair do comando
        command_entities = self.reference_tracker.extract_entities_from_text(command)
        entities.extend(command_entities)
        
        # Extrair do resultado
        result_entities = self.reference_tracker.extract_entities_from_text(result)
        entities.extend(result_entities)
        
        # Criar entidade para o resultado se significativo
        if len(result) > 100:
            result_entity = Entity(
                name=f"resultado_{command[:20]}",
                type=EntityType.RESULT,
                first_mentioned=now,
                last_mentioned=now,
                context_info={
                    'command': command,
                    'result_length': len(result),
                    'result_preview': result[:200]
                }
            )
            entities.append(result_entity)
        
        return entities


class ContextResolver:
    """
    Resolve referências implícitas e pronomes baseado no contexto da conversa.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.reference_tracker = ReferenceTracker()
        self.entity_extractor = EntityExtractor()
        
        # Padrões de referência
        self.reference_patterns = {
            # Pronomes demonstrativos
            r'\b(?:esse|esta|este)\s+arquivo\b': ('FILE', 'demonstrative'),
            r'\b(?:essa|esta)\s+ferramenta\b': ('TOOL', 'demonstrative'),
            r'\b(?:aquele|aquela)\s+projeto\b': ('PROJECT', 'demonstrative'),
            
            # Referências temporais
            r'\bo\s+arquivo\s+anterior\b': ('FILE', 'temporal'),
            r'\ba\s+análise\s+anterior\b': ('RESULT', 'temporal'),
            r'\bo\s+último\s+comando\b': ('COMMAND', 'temporal'),
            
            # Referências implícitas
            r'\btambém\b': ('CONTEXT', 'implicit'),
            r'\balém\s+disso\b': ('CONTEXT', 'implicit'),
            r'\be\s+(?:sobre\s+)?(?:a\s+)?qualidade\?': ('QUALITY_ANALYSIS', 'implicit'),
            
            # Referências diretas
            r'\besse\s+(?:código|script)\b': ('FILE', 'direct'),
            r'\besta\s+implementação\b': ('CODE', 'direct'),
        }
    
    def resolve_references(self, text: str, context: ConversationContext) -> ResolvedText:
        """
        Resolve referências implícitas no texto baseado no contexto.
        
        Args:
            text: Texto com possíveis referências
            context: Contexto da conversa
            
        Returns:
            Texto com referências resolvidas
        """
        resolved_text = text
        resolutions = []
        
        # Aplicar padrões de resolução
        for pattern, (entity_type, resolution_type) in self.reference_patterns.items():
            matches = list(re.finditer(pattern, resolved_text, re.IGNORECASE))
            
            for match in reversed(matches):  # Reverso para não afetar índices
                original_phrase = match.group(0)
                
                # Encontrar entidade apropriada
                resolved_phrase, entity, confidence = self._resolve_reference(
                    original_phrase, entity_type, resolution_type, context
                )
                
                if resolved_phrase and confidence >= 0.5:
                    # Aplicar resolução
                    start, end = match.span()
                    resolved_text = resolved_text[:start] + resolved_phrase + resolved_text[end:]
                    
                    # Registrar resolução
                    resolution = Resolution(
                        original_phrase=original_phrase,
                        resolved_phrase=resolved_phrase,
                        entity=entity,
                        confidence=confidence,
                        resolution_type=ResolutionType(resolution_type.lower()),
                        context_used=f"Baseado em {entity_type} no contexto"
                    )
                    resolutions.append(resolution)
        
        return ResolvedText(
            original_text=text,
            resolved_text=resolved_text,
            resolutions=resolutions
        )
    
    def extract_entities(self, text: str) -> List[Entity]:
        """
        Extrai entidades de um texto.
        
        Args:
            text: Texto para análise
            
        Returns:
            Lista de entidades encontradas
        """
        return self.reference_tracker.extract_entities_from_text(text)
    
    def track_entity_mentions(self, entities: List[Entity], context: ConversationContext) -> None:
        """
        Atualiza tracking de entidades no contexto.
        
        Args:
            entities: Entidades para rastrear
            context: Contexto da conversa
        """
        self.reference_tracker.update_entity_tracking(entities, context)
    
    def get_current_focus(self, context: ConversationContext) -> Optional[Entity]:
        """
        Determina a entidade em foco atual da conversa.
        
        Args:
            context: Contexto da conversa
            
        Returns:
            Entidade em foco ou None
        """
        if not context.current_entities:
            return None
        
        # Encontrar entidade mais recentemente mencionada com alta relevância
        recent_entities = [
            e for e in context.current_entities
            if e.relevance_score >= 0.7 and
            (datetime.now() - e.last_mentioned).total_seconds() < 300  # 5 minutos
        ]
        
        if recent_entities:
            return max(recent_entities, key=lambda e: e.last_mentioned)
        
        # Fallback: entidade com maior relevância geral
        return max(context.current_entities, key=lambda e: e.relevance_score)
    
    def _resolve_reference(self, phrase: str, entity_type: str, resolution_type: str,
                          context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """
        Resolve uma referência específica.
        
        Returns:
            Tupla com (frase_resolvida, entidade, confiança)
        """
        if resolution_type == 'demonstrative':
            return self._resolve_demonstrative(phrase, entity_type, context)
        elif resolution_type == 'temporal':
            return self._resolve_temporal(phrase, entity_type, context)
        elif resolution_type == 'implicit':
            return self._resolve_implicit(phrase, entity_type, context)
        elif resolution_type == 'direct':
            return self._resolve_direct(phrase, entity_type, context)
        
        return None, None, 0.0
    
    def _resolve_demonstrative(self, phrase: str, entity_type: str,
                             context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """Resolve referências demonstrativas (esse, aquele, etc.)."""
        try:
            target_type = EntityType(entity_type.lower())
        except ValueError:
            return None, None, 0.0
        
        # Encontrar entidade mais recente do tipo
        relevant_entities = [
            e for e in context.current_entities
            if e.type == target_type
        ]
        
        if not relevant_entities:
            return None, None, 0.0
        
        # Ordenar por última menção
        relevant_entities.sort(key=lambda e: e.last_mentioned, reverse=True)
        most_recent = relevant_entities[0]
        
        # Calcular confiança baseada em recência
        time_diff = (datetime.now() - most_recent.last_mentioned).total_seconds()
        confidence = max(0.3, 1.0 - (time_diff / 3600))  # Decai em 1 hora
        
        return most_recent.name, most_recent, confidence
    
    def _resolve_temporal(self, phrase: str, entity_type: str,
                         context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """Resolve referências temporais (anterior, último, etc.)."""
        if not context.recent_history:
            return None, None, 0.0
        
        # Procurar na ordem reversa (mais recente primeiro)
        for entry in reversed(context.recent_history[-10:]):  # Últimas 10 entradas
            if entity_type == 'FILE':
                # Procurar menção de arquivo
                entities = [e for e in entry.entities if e.type == EntityType.FILE]
                if entities:
                    most_recent = max(entities, key=lambda e: e.last_mentioned)
                    return most_recent.name, most_recent, 0.8
            
            elif entity_type == 'COMMAND':
                # Procurar comando executado
                if 'executando' in entry.content.lower():
                    # Extrair nome do comando
                    match = re.search(r"executando.*?ferramenta\s+['\"]([^'\"]+)['\"]", 
                                    entry.content, re.IGNORECASE)
                    if match:
                        command_name = match.group(1)
                        return command_name, None, 0.9
            
            elif entity_type == 'RESULT':
                # Procurar resultado de análise
                if any(word in entry.content.lower() for word in ['análise', 'resultado', 'relatório']):
                    return "análise anterior", None, 0.7
        
        return None, None, 0.0
    
    def _resolve_implicit(self, phrase: str, entity_type: str,
                         context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """Resolve referências implícitas (também, além disso, etc.)."""
        current_focus = self.get_current_focus(context)
        
        if phrase.lower() in ['também', 'além disso']:
            if current_focus:
                return f"também {current_focus.name}", current_focus, 0.6
        
        elif 'qualidade' in phrase.lower():
            # Inferir que se refere ao projeto/arquivo em foco
            if current_focus and current_focus.type in [EntityType.FILE, EntityType.PROJECT]:
                return f"qualidade do {current_focus.name}", current_focus, 0.8
        
        return None, None, 0.0
    
    def _resolve_direct(self, phrase: str, entity_type: str,
                       context: ConversationContext) -> Tuple[Optional[str], Optional[Entity], float]:
        """Resolve referências diretas (esse código, esta implementação, etc.)."""
        current_focus = self.get_current_focus(context)
        
        if current_focus:
            if entity_type == 'FILE' and current_focus.type == EntityType.FILE:
                return current_focus.name, current_focus, 0.9
            elif entity_type == 'CODE' and current_focus.type in [EntityType.FILE, EntityType.PROJECT]:
                return f"código do {current_focus.name}", current_focus, 0.8
        
        return None, None, 0.0
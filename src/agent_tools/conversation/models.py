"""Data models for the conversation system.

This module defines the core dataclasses used throughout the conversation
framework. Business logic for calculating importance and relevance has been
extracted to strategy classes in `agent_tools.conversation.strategies`.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any

# Strategy imports
from .strategies.importance import ImportanceCalculationStrategy
from .strategies.relevance import EntityRelevanceStrategy

import uuid


class EntityType(Enum):
    """Tipos de entidades que podem ser rastreadas na conversa."""

    FILE = "file"
    PROJECT = "project"
    TOOL = "tool"
    CONCEPT = "concept"
    COMMAND = "command"
    RESULT = "result"


class ResolutionType(Enum):
    """Tipos de resolução de referências."""

    PRONOUN = "pronoun"  # "ele", "isso", "aquilo"
    REFERENCE = "reference"  # "o arquivo anterior", "aquele projeto"
    IMPLICIT = "implicit"  # "também", "além disso"
    DEMONSTRATIVE = "demonstrative"  # "esse", "aquele"


@dataclass
class Entity:
    """Representa uma entidade mencionada na conversa."""

    name: str
    type: EntityType
    first_mentioned: datetime
    last_mentioned: datetime
    mention_count: int = 1
    aliases: List[str] = field(default_factory=list)
    context_info: Dict[str, Any] = field(default_factory=dict)
    relevance_score: float = 1.0

    def update_mention(self, alias: Optional[str] = None) -> None:
        """Atualiza informações de menção da entidade."""
        self.last_mentioned = datetime.now()
        self.mention_count += 1
        if alias and alias not in self.aliases:
            self.aliases.append(alias)

    def calculate_relevance(self) -> float:
        """Delegate relevance calculation to strategy."""
        return EntityRelevanceStrategy.calculate(self)

    def to_dict(self) -> Dict[str, Any]:
        """Converte entidade para dicionário."""
        return {
            "name": self.name,
            "type": self.type.value,
            "first_mentioned": self.first_mentioned.isoformat(),
            "last_mentioned": self.last_mentioned.isoformat(),
            "mention_count": self.mention_count,
            "aliases": self.aliases,
            "context_info": self.context_info,
            "relevance_score": self.relevance_score,
        }


@dataclass
class HistoryEntry:
    """Entrada individual no histórico de conversa."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    role: str = "user"  # 'user' | 'agent'
    content: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    entities: List[Entity] = field(default_factory=list)
    importance_score: float = 0.5
    session_id: str = ""
    tokens_estimated: int = 0

    def __post_init__(self) -> None:
        """Calcula estimativa de tokens após inicialização."""
        if not self.tokens_estimated:
            self.tokens_estimated = len(self.content) // 4  # Aproximação: 4 chars = 1 token

    def add_entity(self, entity: Entity) -> None:
        """Adiciona uma entidade à entrada."""
        if entity not in self.entities:
            self.entities.append(entity)

    def calculate_importance(self, context: Optional["ConversationContext"] = None) -> float:
        """Delegate importance calculation to strategy."""
        return ImportanceCalculationStrategy.calculate(self, context)

    def to_dict(self) -> Dict[str, Any]:
        """Converte entrada para dicionário."""
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "role": self.role,
            "content": self.content,
            "metadata": self.metadata,
            "entities": [entity.to_dict() for entity in self.entities],
            "importance_score": self.importance_score,
            "session_id": self.session_id,
            "tokens_estimated": self.tokens_estimated,
        }


@dataclass
class Resolution:
    """Representa uma resolução de referência."""

    original_phrase: str
    resolved_phrase: str
    entity: Optional[Entity]
    confidence: float
    resolution_type: ResolutionType
    context_used: str = ""

    def is_confident(self) -> bool:
        """Verifica se a resolução tem confiança suficiente."""
        return self.confidence >= 0.7


@dataclass
class ResolvedText:
    """Texto com referências resolvidas."""

    original_text: str
    resolved_text: str
    resolutions: List[Resolution] = field(default_factory=list)
    confidence_score: float = 1.0

    def __post_init__(self) -> None:
        """Calcula score de confiança geral."""
        if self.resolutions:
            total_confidence = sum(r.confidence for r in self.resolutions)
            self.confidence_score = total_confidence / len(self.resolutions)

    def has_resolutions(self) -> bool:
        """Verifica se há resoluções aplicadas."""
        return len(self.resolutions) > 0

    def get_confident_resolutions(self) -> List[Resolution]:
        """Retorna apenas resoluções com alta confiança."""
        return [r for r in self.resolutions if r.is_confident()]


@dataclass
class ConversationContext:
    """Contexto completo de uma conversa."""

    session_id: str
    recent_history: List[HistoryEntry] = field(default_factory=list)
    current_entities: List[Entity] = field(default_factory=list)
    active_files: List[str] = field(default_factory=list)
    conversation_summary: Optional[str] = None
    total_interactions: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    last_activity: datetime = field(default_factory=datetime.now)

    def update_activity(self) -> None:
        """Atualiza timestamp da última atividade."""
        self.last_activity = datetime.now()

    def add_entry(self, entry: HistoryEntry) -> None:
        """Adiciona entrada ao histórico recente."""
        entry.session_id = self.session_id
        self.recent_history.append(entry)
        self.total_interactions += 1
        self.update_activity()
        for entity in entry.entities:
            self.update_entity(entity)

    def update_entity(self, entity: Entity) -> None:
        """Atualiza ou adiciona entidade ao contexto."""
        existing = self.find_entity(entity.name, entity.type)
        if existing:
            existing.update_mention()
        else:
            self.current_entities.append(entity)

    def find_entity(self, name: str, entity_type: EntityType) -> Optional[Entity]:
        """Encontra entidade por nome e tipo."""
        for entity in self.current_entities:
            if entity.name == name and entity.type == entity_type:
                return entity
            if name in entity.aliases:
                return entity
        return None

    def get_recent_entities(self, limit: int = 5) -> List[Entity]:
        """Retorna entidades mais recentemente mencionadas."""
        sorted_entities = sorted(
            self.current_entities,
            key=lambda e: e.last_mentioned,
            reverse=True,
        )
        return sorted_entities[:limit]

    def get_relevant_entities(self, threshold: float = 0.5) -> List[Entity]:
        """Retorna entidades com relevância acima do threshold."""
        relevant = []
        for entity in self.current_entities:
            if entity.calculate_relevance() >= threshold:
                relevant.append(entity)
        return sorted(relevant, key=lambda e: e.relevance_score, reverse=True)

    def estimate_total_tokens(self) -> int:
        """Estima total de tokens no histórico."""
        return sum(entry.tokens_estimated for entry in self.recent_history)

    def get_context_summary(self) -> str:
        """Gera resumo do contexto atual."""
        if not self.recent_history:
            return "Nenhuma conversa iniciada."
        summary_parts = []
        summary_parts.append(f"Sessão com {self.total_interactions} interações")
        relevant_entities = self.get_relevant_entities()
        if relevant_entities:
            entity_names = [e.name for e in relevant_entities[:3]]
            summary_parts.append(f"Contexto atual: {', '.join(entity_names)}")
        if self.active_files:
            files_str = ", ".join(self.active_files[:3])
            if len(self.active_files) > 3:
                files_str += f" (e mais {len(self.active_files) - 3})"
            summary_parts.append(f"Arquivos: {files_str}")
        if self.conversation_summary:
            summary_parts.append(f"Resumo: {self.conversation_summary[:100]}...")
        return " | ".join(summary_parts)

    def to_dict(self) -> Dict[str, Any]:
        """Converte contexto para dicionário."""
        return {
            "session_id": self.session_id,
            "recent_history": [entry.to_dict() for entry in self.recent_history],
            "current_entities": [entity.to_dict() for entity in self.current_entities],
            "active_files": self.active_files,
            "conversation_summary": self.conversation_summary,
            "total_interactions": self.total_interactions,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
        }


@dataclass
class HistorySummary:
    """Resumo de um segmento do histórico."""

    original_entries: List[HistoryEntry]
    summary_text: str
    preserved_entities: List[Entity]
    compression_ratio: float
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Calcula ratio de compressão."""
        if self.original_entries:
            original_length = sum(len(entry.content) for entry in self.original_entries)
            if original_length > 0:
                self.compression_ratio = len(self.summary_text) / original_length
            else:
                self.compression_ratio = 1.0


@dataclass
class OptimizationPlan:
    """Plano para otimização do histórico."""

    keep_recent: int
    summarize_older: bool
    preserve_entities: bool
    target_token_count: int
    compression_strategy: str = "intelligent"  # 'intelligent' | 'aggressive' | 'conservative'

    def should_preserve_entry(self, entry: HistoryEntry) -> bool:
        """Determina se uma entrada deve ser preservada."""
        if entry.importance_score >= 0.8:
            return True
        if any(
            keyword in entry.content.lower()
            for keyword in ["executando ferramenta", "resultado:", "erro:"]
        ):
            return True
        return False


@dataclass
class ConversationConfig:
    """Configuração do sistema conversacional."""

    max_history_entries: int = 50
    token_limit: int = 8000
    summarize_after_interactions: int = 20
    summary_compression_ratio: float = 0.4
    enable_reference_resolution: bool = True
    entity_tracking_enabled: bool = True
    auto_optimize_history: bool = True
    preserve_recent_count: int = 10
    min_entity_relevance: float = 0.3
    min_resolution_confidence: float = 0.7
    importance_decay_hours: float = 24.0

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> "ConversationConfig":
        """Cria configuração a partir de dicionário."""
        return cls(**{k: v for k, v in config_dict.items() if hasattr(cls, k)})

    def to_dict(self) -> Dict[str, Any]:
        """Converte configuração para dicionário."""
        return {
            "max_history_entries": self.max_history_entries,
            "token_limit": self.token_limit,
            "summarize_after_interactions": self.summarize_after_interactions,
            "summary_compression_ratio": self.summary_compression_ratio,
            "enable_reference_resolution": self.enable_reference_resolution,
            "entity_tracking_enabled": self.entity_tracking_enabled,
            "auto_optimize_history": self.auto_optimize_history,
            "preserve_recent_count": self.preserve_recent_count,
            "min_entity_relevance": self.min_entity_relevance,
            "min_resolution_confidence": self.min_resolution_confidence,
            "importance_decay_hours": self.importance_decay_hours,
        }


@dataclass
class OptimizationResult:
    """Resultado de uma otimização do histórico."""

    entries_before: int
    entries_after: int
    tokens_before: int
    tokens_after: int
    summaries_created: int
    entities_preserved: int
    optimization_time: float
    strategy_used: str

    @property
    def compression_ratio(self) -> float:
        """Calcula ratio de compressão de tokens."""
        if self.tokens_before == 0:
            return 1.0
        return self.tokens_after / self.tokens_before

    @property
    def space_saved_percent(self) -> float:
        """Calcula percentual de espaço economizado."""
        if self.tokens_before == 0:
            return 0.0
        return (1 - self.compression_ratio) * 100

    def get_summary(self) -> str:
        """Gera resumo da otimização."""
        return (
            f"Otimização concluída: {self.entries_before} → {self.entries_after} entradas, "
            f"{self.tokens_before} → {self.tokens_after} tokens "
            f"({self.space_saved_percent:.1f}% redução) em {self.optimization_time:.2f}s"
        )


# Type aliases
ConversationSession = Dict[str, ConversationContext]
EntityMap = Dict[str, Entity]
HistorySegment = List[HistoryEntry]

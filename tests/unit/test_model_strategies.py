import pytest
from datetime import datetime, timedelta
from agent_tools.conversation.models import HistoryEntry, Entity, EntityType
from agent_tools.conversation.strategies.importance import ImportanceCalculationStrategy
from agent_tools.conversation.strategies.relevance import EntityRelevanceStrategy


class TestImportanceStrategy:
    def test_calculate_importance_default(self):
        entry = HistoryEntry(content="Simple content")
        score = ImportanceCalculationStrategy.calculate(entry)
        # Base 0.5 - 0.1 (short) = 0.4
        assert score == 0.4

    def test_calculate_importance_with_keywords(self):
        entry = HistoryEntry(content="Executando comando importante para teste")
        score = ImportanceCalculationStrategy.calculate(entry)
        # Base 0.5 + 0.3 (keyword) = 0.8
        assert score >= 0.8

    def test_calculate_importance_with_entities(self):
        entity = Entity(
            name="Test",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )
        entry = HistoryEntry(content="Content with entity that is long enough", entities=[entity])
        score = ImportanceCalculationStrategy.calculate(entry)
        # Base 0.5 + 0.05 (1 entity) = 0.55
        assert score == 0.55


class TestRelevanceStrategy:
    def test_calculate_relevance_fresh(self):
        entity = Entity(
            name="Fresh",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )
        score = EntityRelevanceStrategy.calculate(entity)
        # Recency near 1.0, Frequency 1.0 -> ~1.0
        assert score > 0.9

    def test_calculate_relevance_decay(self):
        past = datetime.now() - timedelta(hours=1)
        entity = Entity(name="Old", type=EntityType.FILE, first_mentioned=past, last_mentioned=past)
        score = EntityRelevanceStrategy.calculate(entity)
        # Recency: 1 / (1 + 3600/3600) = 0.5
        # Frequency: 1.0
        # Total ~ 0.5
        assert 0.4 < score < 0.6

    def test_calculate_relevance_frequency(self):
        entity = Entity(
            name="Frequent",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )
        entity.mention_count = 11  # +1.0 boost
        score = EntityRelevanceStrategy.calculate(entity)
        # Recency ~1.0 * Frequency (1.0 + 1.0) = ~2.0
        assert score > 1.9

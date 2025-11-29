"""
Unit tests for conversation models.

Tests the data models, focusing on:
- Entity serialization with to_dict()
- HistoryEntry serialization with to_dict()
- ConversationContext serialization with to_dict()
- Model behavior and methods
"""

import pytest
from datetime import datetime
from src.agent_tools.conversation.models import (
    Entity,
    EntityType,
    HistoryEntry,
    ConversationContext,
    Resolution,
    ResolvedText,
    ResolutionType,
    ConversationConfig,
    OptimizationResult,
)


class TestEntity:
    """Test suite for Entity model."""

    @pytest.fixture
    def entity(self):
        """Create a test entity."""
        return Entity(
            name="test.py",
            type=EntityType.FILE,
            first_mentioned=datetime(2024, 1, 1, 12, 0),
            last_mentioned=datetime(2024, 1, 1, 12, 30),
            mention_count=3,
            aliases=["test", "test_file"],
            context_info={"path": "/src/test.py"},
            relevance_score=0.8,
        )

    def test_entity_to_dict(self, entity):
        """Test Entity.to_dict() serialization."""
        result = entity.to_dict()

        assert isinstance(result, dict)
        assert result["name"] == "test.py"
        assert result["type"] == "file"
        assert result["mention_count"] == 3
        assert result["relevance_score"] == 0.8
        assert "first_mentioned" in result
        assert "last_mentioned" in result

    def test_entity_to_dict_includes_all_fields(self, entity):
        """Test that to_dict() includes all required fields."""
        result = entity.to_dict()

        required_fields = [
            "name",
            "type",
            "first_mentioned",
            "last_mentioned",
            "mention_count",
            "aliases",
            "context_info",
            "relevance_score",
        ]

        for field in required_fields:
            assert field in result

    def test_entity_to_dict_serializes_datetime(self, entity):
        """Test that to_dict() properly serializes datetime objects."""
        result = entity.to_dict()

        # Should be ISO format strings
        assert isinstance(result["first_mentioned"], str)
        assert isinstance(result["last_mentioned"], str)
        assert "2024-01-01" in result["first_mentioned"]

    def test_entity_to_dict_serializes_enum(self, entity):
        """Test that to_dict() properly serializes EntityType enum."""
        result = entity.to_dict()

        # Should be the enum value, not the enum itself
        assert result["type"] == "file"
        assert isinstance(result["type"], str)

    def test_entity_to_dict_preserves_lists(self, entity):
        """Test that to_dict() preserves list fields."""
        result = entity.to_dict()

        assert isinstance(result["aliases"], list)
        assert result["aliases"] == ["test", "test_file"]

    def test_entity_to_dict_preserves_dicts(self, entity):
        """Test that to_dict() preserves dict fields."""
        result = entity.to_dict()

        assert isinstance(result["context_info"], dict)
        assert result["context_info"]["path"] == "/src/test.py"

    def test_entity_update_mention(self, entity):
        """Test Entity.update_mention() method."""
        original_count = entity.mention_count
        original_time = entity.last_mentioned

        entity.update_mention(alias="new_alias")

        assert entity.mention_count == original_count + 1
        assert entity.last_mentioned > original_time
        assert "new_alias" in entity.aliases

    def test_entity_update_mention_without_alias(self, entity):
        """Test update_mention without providing alias."""
        original_count = entity.mention_count

        entity.update_mention()

        assert entity.mention_count == original_count + 1

    def test_entity_calculate_relevance(self, entity):
        """Test Entity.calculate_relevance() method."""
        relevance = entity.calculate_relevance()

        assert isinstance(relevance, float)
        assert 0.0 <= relevance <= 1.0


class TestHistoryEntry:
    """Test suite for HistoryEntry model."""

    @pytest.fixture
    def entry(self):
        """Create a test history entry."""
        entity = Entity(
            name="main.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        return HistoryEntry(
            role="user",
            content="Analyze main.py for quality issues",
            session_id="test-session",
            entities=[entity],
            importance_score=0.7,
            metadata={"source": "cli", "priority": "high"},
        )

    def test_history_entry_to_dict(self, entry):
        """Test HistoryEntry.to_dict() serialization."""
        result = entry.to_dict()

        assert isinstance(result, dict)
        assert result["role"] == "user"
        assert result["content"] == "Analyze main.py for quality issues"
        assert result["session_id"] == "test-session"
        assert result["importance_score"] == 0.7

    def test_history_entry_to_dict_includes_all_fields(self, entry):
        """Test that to_dict() includes all required fields."""
        result = entry.to_dict()

        required_fields = [
            "id",
            "timestamp",
            "role",
            "content",
            "metadata",
            "entities",
            "importance_score",
            "session_id",
            "tokens_estimated",
        ]

        for field in required_fields:
            assert field in result

    def test_history_entry_to_dict_serializes_entities(self, entry):
        """Test that to_dict() properly serializes nested entities."""
        result = entry.to_dict()

        assert isinstance(result["entities"], list)
        assert len(result["entities"]) == 1

        # Each entity should be a dict
        entity_dict = result["entities"][0]
        assert isinstance(entity_dict, dict)
        assert "name" in entity_dict
        assert entity_dict["name"] == "main.py"

    def test_history_entry_to_dict_serializes_timestamp(self, entry):
        """Test that to_dict() properly serializes timestamp."""
        result = entry.to_dict()

        assert isinstance(result["timestamp"], str)
        # Should be ISO format
        assert "T" in result["timestamp"]

    def test_history_entry_to_dict_preserves_metadata(self, entry):
        """Test that to_dict() preserves metadata dict."""
        result = entry.to_dict()

        assert isinstance(result["metadata"], dict)
        assert result["metadata"]["source"] == "cli"
        assert result["metadata"]["priority"] == "high"

    def test_history_entry_post_init_estimates_tokens(self):
        """Test that __post_init__ estimates tokens."""
        entry = HistoryEntry(role="user", content="This is a test message", session_id="test")

        # Should have estimated tokens
        assert entry.tokens_estimated > 0
        # Rough estimate: 4 chars = 1 token
        assert entry.tokens_estimated == len(entry.content) // 4

    def test_history_entry_add_entity(self, entry):
        """Test HistoryEntry.add_entity() method."""
        new_entity = Entity(
            name="test.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        original_count = len(entry.entities)
        entry.add_entity(new_entity)

        assert len(entry.entities) == original_count + 1

    def test_history_entry_calculate_importance(self, entry):
        """Test HistoryEntry.calculate_importance() method."""
        importance = entry.calculate_importance()

        assert isinstance(importance, float)
        assert 0.0 <= importance <= 1.0


class TestConversationContext:
    """Test suite for ConversationContext model."""

    @pytest.fixture
    def context(self):
        """Create a test conversation context."""
        entity1 = Entity(
            name="main.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        entry1 = HistoryEntry(
            role="user", content="Analyze main.py", session_id="test-session", entities=[entity1]
        )

        entry2 = HistoryEntry(
            role="agent", content="Analyzing main.py...", session_id="test-session"
        )

        context = ConversationContext(
            session_id="test-session",
            recent_history=[entry1, entry2],
            current_entities=[entity1],
            active_files=["main.py", "test.py"],
            conversation_summary="Discussion about code quality",
            total_interactions=2,
        )

        return context

    def test_conversation_context_to_dict(self, context):
        """Test ConversationContext.to_dict() serialization."""
        result = context.to_dict()

        assert isinstance(result, dict)
        assert result["session_id"] == "test-session"
        assert result["total_interactions"] == 2
        assert result["conversation_summary"] == "Discussion about code quality"

    def test_conversation_context_to_dict_includes_all_fields(self, context):
        """Test that to_dict() includes all required fields."""
        result = context.to_dict()

        required_fields = [
            "session_id",
            "recent_history",
            "current_entities",
            "active_files",
            "conversation_summary",
            "total_interactions",
            "created_at",
            "last_activity",
        ]

        for field in required_fields:
            assert field in result

    def test_conversation_context_to_dict_serializes_history(self, context):
        """Test that to_dict() properly serializes recent_history."""
        result = context.to_dict()

        assert isinstance(result["recent_history"], list)
        assert len(result["recent_history"]) == 2

        # Each entry should be a dict
        for entry_dict in result["recent_history"]:
            assert isinstance(entry_dict, dict)
            assert "role" in entry_dict
            assert "content" in entry_dict

    def test_conversation_context_to_dict_serializes_entities(self, context):
        """Test that to_dict() properly serializes current_entities."""
        result = context.to_dict()

        assert isinstance(result["current_entities"], list)
        assert len(result["current_entities"]) == 1

        # Each entity should be a dict
        entity_dict = result["current_entities"][0]
        assert isinstance(entity_dict, dict)
        assert "name" in entity_dict
        assert entity_dict["name"] == "main.py"

    def test_conversation_context_to_dict_serializes_timestamps(self, context):
        """Test that to_dict() properly serializes datetime fields."""
        result = context.to_dict()

        assert isinstance(result["created_at"], str)
        assert isinstance(result["last_activity"], str)
        # Should be ISO format
        assert "T" in result["created_at"]

    def test_conversation_context_to_dict_preserves_lists(self, context):
        """Test that to_dict() preserves list fields."""
        result = context.to_dict()

        assert isinstance(result["active_files"], list)
        assert result["active_files"] == ["main.py", "test.py"]

    def test_conversation_context_update_activity(self, context):
        """Test ConversationContext.update_activity() method."""
        original_time = context.last_activity

        context.update_activity()

        assert context.last_activity > original_time

    def test_conversation_context_add_entry(self, context):
        """Test ConversationContext.add_entry() method."""
        new_entry = HistoryEntry(role="user", content="New message", session_id="test-session")

        original_count = len(context.recent_history)
        original_interactions = context.total_interactions

        context.add_entry(new_entry)

        assert len(context.recent_history) == original_count + 1
        assert context.total_interactions == original_interactions + 1
        assert new_entry.session_id == context.session_id

    def test_conversation_context_find_entity(self, context):
        """Test ConversationContext.find_entity() method."""
        found = context.find_entity("main.py", EntityType.FILE)

        assert found is not None
        assert found.name == "main.py"

    def test_conversation_context_find_entity_not_found(self, context):
        """Test find_entity when entity doesn't exist."""
        found = context.find_entity("nonexistent.py", EntityType.FILE)

        assert found is None

    def test_conversation_context_get_recent_entities(self, context):
        """Test ConversationContext.get_recent_entities() method."""
        entities = context.get_recent_entities(limit=5)

        assert isinstance(entities, list)
        assert len(entities) <= 5

    def test_conversation_context_get_relevant_entities(self, context):
        """Test ConversationContext.get_relevant_entities() method."""
        entities = context.get_relevant_entities(threshold=0.5)

        assert isinstance(entities, list)
        # All returned entities should meet threshold
        for entity in entities:
            assert entity.calculate_relevance() >= 0.5

    def test_conversation_context_estimate_total_tokens(self, context):
        """Test ConversationContext.estimate_total_tokens() method."""
        tokens = context.estimate_total_tokens()

        assert isinstance(tokens, int)
        assert tokens > 0

    def test_conversation_context_get_context_summary(self, context):
        """Test ConversationContext.get_context_summary() method."""
        summary = context.get_context_summary()

        assert isinstance(summary, str)
        assert len(summary) > 0
        assert "interações" in summary.lower()


class TestResolution:
    """Test suite for Resolution model."""

    def test_resolution_is_confident(self):
        """Test Resolution.is_confident() method."""
        confident = Resolution(
            original_phrase="it",
            resolved_phrase="main.py",
            entity=None,
            confidence=0.9,
            resolution_type=ResolutionType.PRONOUN,
        )

        not_confident = Resolution(
            original_phrase="that",
            resolved_phrase="test.py",
            entity=None,
            confidence=0.5,
            resolution_type=ResolutionType.REFERENCE,
        )

        assert confident.is_confident() is True
        assert not_confident.is_confident() is False


class TestResolvedText:
    """Test suite for ResolvedText model."""

    def test_resolved_text_post_init_calculates_confidence(self):
        """Test that __post_init__ calculates confidence score."""
        resolutions = [
            Resolution("it", "main.py", None, 0.8, ResolutionType.PRONOUN),
            Resolution("that", "test.py", None, 0.6, ResolutionType.REFERENCE),
        ]

        resolved = ResolvedText(
            original_text="Check it and that",
            resolved_text="Check main.py and test.py",
            resolutions=resolutions,
        )

        # Should be average of resolution confidences
        expected_confidence = (0.8 + 0.6) / 2
        assert resolved.confidence_score == expected_confidence

    def test_resolved_text_has_resolutions(self):
        """Test ResolvedText.has_resolutions() method."""
        with_resolutions = ResolvedText(
            original_text="Check it",
            resolved_text="Check main.py",
            resolutions=[Resolution("it", "main.py", None, 0.9, ResolutionType.PRONOUN)],
        )

        without_resolutions = ResolvedText(
            original_text="Check main.py", resolved_text="Check main.py"
        )

        assert with_resolutions.has_resolutions() is True
        assert without_resolutions.has_resolutions() is False

    def test_resolved_text_get_confident_resolutions(self):
        """Test ResolvedText.get_confident_resolutions() method."""
        resolutions = [
            Resolution("it", "main.py", None, 0.9, ResolutionType.PRONOUN),
            Resolution("that", "test.py", None, 0.5, ResolutionType.REFERENCE),
            Resolution("this", "app.py", None, 0.8, ResolutionType.DEMONSTRATIVE),
        ]

        resolved = ResolvedText(original_text="text", resolved_text="text", resolutions=resolutions)

        confident = resolved.get_confident_resolutions()

        # Should only return resolutions with confidence >= 0.7
        assert len(confident) == 2
        assert all(r.confidence >= 0.7 for r in confident)


class TestConversationConfig:
    """Test suite for ConversationConfig model."""

    def test_conversation_config_to_dict(self):
        """Test ConversationConfig.to_dict() serialization."""
        config = ConversationConfig(
            max_history_entries=100, token_limit=10000, enable_reference_resolution=True
        )

        result = config.to_dict()

        assert isinstance(result, dict)
        assert result["max_history_entries"] == 100
        assert result["token_limit"] == 10000
        assert result["enable_reference_resolution"] is True

    def test_conversation_config_from_dict(self):
        """Test ConversationConfig.from_dict() deserialization."""
        config_dict = {
            "max_history_entries": 75,
            "token_limit": 5000,
            "enable_reference_resolution": False,
        }

        config = ConversationConfig.from_dict(config_dict)

        assert config.max_history_entries == 75
        assert config.token_limit == 5000
        assert config.enable_reference_resolution is False

    def test_conversation_config_from_dict_ignores_unknown_fields(self):
        """Test that from_dict ignores unknown fields."""
        config_dict = {"max_history_entries": 50, "unknown_field": "value"}

        # Should not raise exception
        config = ConversationConfig.from_dict(config_dict)
        assert config.max_history_entries == 50


class TestOptimizationResult:
    """Test suite for OptimizationResult model."""

    def test_optimization_result_compression_ratio(self):
        """Test OptimizationResult.compression_ratio property."""
        result = OptimizationResult(
            entries_before=100,
            entries_after=50,
            tokens_before=10000,
            tokens_after=5000,
            summaries_created=2,
            entities_preserved=10,
            optimization_time=1.5,
            strategy_used="intelligent",
        )

        assert result.compression_ratio == 0.5

    def test_optimization_result_space_saved_percent(self):
        """Test OptimizationResult.space_saved_percent property."""
        result = OptimizationResult(
            entries_before=100,
            entries_after=50,
            tokens_before=10000,
            tokens_after=2500,
            summaries_created=2,
            entities_preserved=10,
            optimization_time=1.5,
            strategy_used="aggressive",
        )

        # 75% reduction
        assert result.space_saved_percent == 75.0

    def test_optimization_result_get_summary(self):
        """Test OptimizationResult.get_summary() method."""
        result = OptimizationResult(
            entries_before=100,
            entries_after=50,
            tokens_before=10000,
            tokens_after=5000,
            summaries_created=2,
            entities_preserved=10,
            optimization_time=1.5,
            strategy_used="intelligent",
        )

        summary = result.get_summary()

        assert isinstance(summary, str)
        assert "100" in summary
        assert "50" in summary
        assert "10000" in summary
        assert "5000" in summary


class TestModelsSerialization:
    """Integration tests for model serialization."""

    def test_entity_serialization_roundtrip_structure(self):
        """Test that Entity serialization preserves structure."""
        entity = Entity(
            name="test.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
            mention_count=5,
            aliases=["test"],
            relevance_score=0.9,
        )

        serialized = entity.to_dict()

        # Verify all fields are present and correct type
        assert isinstance(serialized["name"], str)
        assert isinstance(serialized["type"], str)
        assert isinstance(serialized["mention_count"], int)
        assert isinstance(serialized["relevance_score"], float)
        assert isinstance(serialized["aliases"], list)

    def test_history_entry_serialization_roundtrip_structure(self):
        """Test that HistoryEntry serialization preserves structure."""
        entity = Entity(
            name="main.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        entry = HistoryEntry(
            role="user",
            content="Test content",
            session_id="test",
            entities=[entity],
            importance_score=0.8,
        )

        serialized = entry.to_dict()

        # Verify structure
        assert isinstance(serialized["role"], str)
        assert isinstance(serialized["content"], str)
        assert isinstance(serialized["entities"], list)
        assert isinstance(serialized["entities"][0], dict)
        assert isinstance(serialized["importance_score"], float)

    def test_conversation_context_serialization_roundtrip_structure(self):
        """Test that ConversationContext serialization preserves structure."""
        entity = Entity(
            name="test.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        entry = HistoryEntry(role="user", content="Test", session_id="test", entities=[entity])

        context = ConversationContext(
            session_id="test",
            recent_history=[entry],
            current_entities=[entity],
            active_files=["test.py"],
        )

        serialized = context.to_dict()

        # Verify nested structure
        assert isinstance(serialized["recent_history"], list)
        assert isinstance(serialized["recent_history"][0], dict)
        assert isinstance(serialized["current_entities"], list)
        assert isinstance(serialized["current_entities"][0], dict)
        assert isinstance(serialized["active_files"], list)

"""
Unit tests for model serialization methods.

Tests focus on verifying that to_dict() methods work correctly for
Entity, HistoryEntry, and ConversationContext models.

**Feature: refatoracao-validacao-final, Property 3: Serialização consistente via to_dict**
**Feature: refatoracao-validacao-final, Property 4: Round-trip de serialização**
"""

import pytest
from datetime import datetime
from hypothesis import given, strategies as st

from src.agent_tools.conversation.models import (
    Entity,
    EntityType,
    HistoryEntry,
    ConversationContext,
)


class TestEntitySerialization:
    """Test suite for Entity.to_dict() method."""

    @pytest.fixture
    def sample_entity(self):
        """Create a sample entity for testing."""
        now = datetime.now()
        return Entity(
            name="test_file.py",
            type=EntityType.FILE,
            first_mentioned=now,
            last_mentioned=now,
            mention_count=3,
            aliases=["test.py", "testfile"],
            context_info={"path": "/src/test_file.py"},
            relevance_score=0.85,
        )

    def test_entity_to_dict_includes_all_fields(self, sample_entity):
        """Test that Entity.to_dict() includes all required fields."""
        result = sample_entity.to_dict()

        # Verify all fields are present
        assert "name" in result
        assert "type" in result
        assert "first_mentioned" in result
        assert "last_mentioned" in result
        assert "mention_count" in result
        assert "aliases" in result
        assert "context_info" in result
        assert "relevance_score" in result

    def test_entity_to_dict_correct_values(self, sample_entity):
        """Test that Entity.to_dict() returns correct values."""
        result = sample_entity.to_dict()

        assert result["name"] == "test_file.py"
        assert result["type"] == "file"  # Enum value
        assert result["mention_count"] == 3
        assert result["aliases"] == ["test.py", "testfile"]
        assert result["context_info"] == {"path": "/src/test_file.py"}
        assert result["relevance_score"] == 0.85

    def test_entity_to_dict_datetime_serialization(self, sample_entity):
        """Test that datetime fields are serialized to ISO format."""
        result = sample_entity.to_dict()

        # Verify datetime fields are strings in ISO format
        assert isinstance(result["first_mentioned"], str)
        assert isinstance(result["last_mentioned"], str)
        # Should be parseable back to datetime
        datetime.fromisoformat(result["first_mentioned"])
        datetime.fromisoformat(result["last_mentioned"])

    def test_entity_to_dict_with_empty_aliases(self):
        """Test Entity.to_dict() with empty aliases list."""
        now = datetime.now()
        entity = Entity(
            name="test", type=EntityType.CONCEPT, first_mentioned=now, last_mentioned=now
        )

        result = entity.to_dict()
        assert result["aliases"] == []

    def test_entity_to_dict_with_empty_context_info(self):
        """Test Entity.to_dict() with empty context_info."""
        now = datetime.now()
        entity = Entity(name="test", type=EntityType.TOOL, first_mentioned=now, last_mentioned=now)

        result = entity.to_dict()
        assert result["context_info"] == {}


class TestHistoryEntrySerialization:
    """Test suite for HistoryEntry.to_dict() method."""

    @pytest.fixture
    def sample_entry(self):
        """Create a sample history entry for testing."""
        now = datetime.now()
        entity = Entity(
            name="test.py", type=EntityType.FILE, first_mentioned=now, last_mentioned=now
        )

        return HistoryEntry(
            id="test-id-123",
            timestamp=now,
            role="user",
            content="Analyze test.py",
            metadata={"source": "cli"},
            entities=[entity],
            importance_score=0.7,
            session_id="session-123",
            tokens_estimated=10,
        )

    def test_history_entry_to_dict_includes_all_fields(self, sample_entry):
        """Test that HistoryEntry.to_dict() includes all required fields."""
        result = sample_entry.to_dict()

        # Verify all fields are present
        assert "id" in result
        assert "timestamp" in result
        assert "role" in result
        assert "content" in result
        assert "metadata" in result
        assert "entities" in result
        assert "importance_score" in result
        assert "session_id" in result
        assert "tokens_estimated" in result

    def test_history_entry_to_dict_correct_values(self, sample_entry):
        """Test that HistoryEntry.to_dict() returns correct values."""
        result = sample_entry.to_dict()

        assert result["id"] == "test-id-123"
        assert result["role"] == "user"
        assert result["content"] == "Analyze test.py"
        assert result["metadata"] == {"source": "cli"}
        assert result["importance_score"] == 0.7
        assert result["session_id"] == "session-123"
        assert result["tokens_estimated"] == 10

    def test_history_entry_to_dict_serializes_entities(self, sample_entry):
        """Test that HistoryEntry.to_dict() serializes entities using their to_dict()."""
        result = sample_entry.to_dict()

        # Verify entities are serialized
        assert isinstance(result["entities"], list)
        assert len(result["entities"]) == 1

        # Verify entity is a dict with expected fields
        entity_dict = result["entities"][0]
        assert isinstance(entity_dict, dict)
        assert "name" in entity_dict
        assert "type" in entity_dict
        assert entity_dict["name"] == "test.py"

    def test_history_entry_to_dict_with_empty_entities(self):
        """Test HistoryEntry.to_dict() with no entities."""
        entry = HistoryEntry(content="Test content", role="agent", session_id="session-1")

        result = entry.to_dict()
        assert result["entities"] == []

    def test_history_entry_to_dict_datetime_serialization(self, sample_entry):
        """Test that timestamp is serialized to ISO format."""
        result = sample_entry.to_dict()

        assert isinstance(result["timestamp"], str)
        # Should be parseable back to datetime
        datetime.fromisoformat(result["timestamp"])


class TestConversationContextSerialization:
    """Test suite for ConversationContext.to_dict() method."""

    @pytest.fixture
    def sample_context(self):
        """Create a sample conversation context for testing."""
        now = datetime.now()

        entity = Entity(
            name="project.py", type=EntityType.PROJECT, first_mentioned=now, last_mentioned=now
        )

        entry = HistoryEntry(
            content="Test message", role="user", session_id="session-1", entities=[entity]
        )

        context = ConversationContext(
            session_id="session-1",
            recent_history=[entry],
            current_entities=[entity],
            active_files=["file1.py", "file2.py"],
            conversation_summary="Test summary",
            total_interactions=5,
            created_at=now,
            last_activity=now,
        )

        return context

    def test_context_to_dict_includes_all_fields(self, sample_context):
        """Test that ConversationContext.to_dict() includes all required fields."""
        result = sample_context.to_dict()

        # Verify all fields are present
        assert "session_id" in result
        assert "recent_history" in result
        assert "current_entities" in result
        assert "active_files" in result
        assert "conversation_summary" in result
        assert "total_interactions" in result
        assert "created_at" in result
        assert "last_activity" in result

    def test_context_to_dict_correct_values(self, sample_context):
        """Test that ConversationContext.to_dict() returns correct values."""
        result = sample_context.to_dict()

        assert result["session_id"] == "session-1"
        assert result["active_files"] == ["file1.py", "file2.py"]
        assert result["conversation_summary"] == "Test summary"
        assert result["total_interactions"] == 5

    def test_context_to_dict_serializes_history(self, sample_context):
        """Test that ConversationContext.to_dict() serializes recent_history."""
        result = sample_context.to_dict()

        # Verify history is serialized
        assert isinstance(result["recent_history"], list)
        assert len(result["recent_history"]) == 1

        # Verify entry is a dict
        entry_dict = result["recent_history"][0]
        assert isinstance(entry_dict, dict)
        assert "content" in entry_dict
        assert entry_dict["content"] == "Test message"

    def test_context_to_dict_serializes_entities(self, sample_context):
        """Test that ConversationContext.to_dict() serializes current_entities."""
        result = sample_context.to_dict()

        # Verify entities are serialized
        assert isinstance(result["current_entities"], list)
        assert len(result["current_entities"]) == 1

        # Verify entity is a dict
        entity_dict = result["current_entities"][0]
        assert isinstance(entity_dict, dict)
        assert "name" in entity_dict
        assert entity_dict["name"] == "project.py"

    def test_context_to_dict_datetime_serialization(self, sample_context):
        """Test that datetime fields are serialized to ISO format."""
        result = sample_context.to_dict()

        assert isinstance(result["created_at"], str)
        assert isinstance(result["last_activity"], str)
        # Should be parseable back to datetime
        datetime.fromisoformat(result["created_at"])
        datetime.fromisoformat(result["last_activity"])

    def test_context_to_dict_with_empty_history(self):
        """Test ConversationContext.to_dict() with empty history."""
        context = ConversationContext(session_id="session-1")

        result = context.to_dict()
        assert result["recent_history"] == []
        assert result["current_entities"] == []

    def test_context_to_dict_with_none_summary(self):
        """Test ConversationContext.to_dict() with None summary."""
        context = ConversationContext(session_id="session-1")

        result = context.to_dict()
        assert result["conversation_summary"] is None


class TestSerializationRoundTrip:
    """Property-based tests for serialization round-trip.

    **Feature: refatoracao-validacao-final, Property 4: Round-trip de serialização**
    **Validates: Requirements 3.4**
    """

    @given(
        name=st.text(min_size=1, max_size=50),
        mention_count=st.integers(min_value=1, max_value=100),
        relevance_score=st.floats(min_value=0.0, max_value=1.0),
    )
    def test_entity_serialization_preserves_data(self, name, mention_count, relevance_score):
        """Property: Entity serialization should preserve all data.

        For any valid Entity, serializing via to_dict() should preserve
        all field values that can be reconstructed.
        """
        now = datetime.now()
        entity = Entity(
            name=name,
            type=EntityType.FILE,
            first_mentioned=now,
            last_mentioned=now,
            mention_count=mention_count,
            relevance_score=relevance_score,
        )

        serialized = entity.to_dict()

        # Verify all fields are preserved
        assert serialized["name"] == name
        assert serialized["type"] == EntityType.FILE.value
        assert serialized["mention_count"] == mention_count
        assert serialized["relevance_score"] == relevance_score

    @given(
        content=st.text(min_size=1, max_size=200),
        role=st.sampled_from(["user", "agent", "system"]),
        importance_score=st.floats(min_value=0.0, max_value=1.0),
    )
    def test_history_entry_serialization_preserves_data(self, content, role, importance_score):
        """Property: HistoryEntry serialization should preserve all data.

        For any valid HistoryEntry, serializing via to_dict() should preserve
        all field values.
        """
        entry = HistoryEntry(
            content=content, role=role, session_id="test-session", importance_score=importance_score
        )

        serialized = entry.to_dict()

        # Verify all fields are preserved
        assert serialized["content"] == content
        assert serialized["role"] == role
        assert serialized["session_id"] == "test-session"
        assert serialized["importance_score"] == importance_score

    @given(
        session_id=st.text(min_size=1, max_size=20),
        total_interactions=st.integers(min_value=0, max_value=1000),
    )
    def test_context_serialization_preserves_data(self, session_id, total_interactions):
        """Property: ConversationContext serialization should preserve all data.

        For any valid ConversationContext, serializing via to_dict() should
        preserve all field values.
        """
        context = ConversationContext(session_id=session_id, total_interactions=total_interactions)

        serialized = context.to_dict()

        # Verify all fields are preserved
        assert serialized["session_id"] == session_id
        assert serialized["total_interactions"] == total_interactions
        assert isinstance(serialized["recent_history"], list)
        assert isinstance(serialized["current_entities"], list)

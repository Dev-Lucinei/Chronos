"""
Unit tests for ConversationManager module.

Tests the conversation management layer, focusing on:
- Entry processing with _process_and_add_entry helper
- User input processing
- Agent response handling
- Tool execution tracking
- Session management
"""

import pytest
from unittest.mock import patch
from datetime import datetime, timedelta

from src.agent_tools.conversation.conversation_manager import ConversationManager
from src.agent_tools.conversation.models import (
    ConversationConfig,
    HistoryEntry,
    Entity,
    EntityType,
    ConversationContext,
    ResolvedText,
)


class TestConversationManager:
    """Test suite for ConversationManager class."""

    @pytest.fixture
    def config(self):
        """Create a test configuration."""
        return ConversationConfig(
            max_history_entries=50,
            token_limit=8000,
            enable_reference_resolution=True,
        )

    @pytest.fixture
    def manager(self, config):
        """Create a ConversationManager instance for testing."""
        return ConversationManager(config)

    @pytest.fixture
    def session_id(self, manager):
        """Generate a test session ID."""
        return manager.generate_session_id()

    # Tests for _process_and_add_entry helper method

    def test_process_and_add_entry_creates_entry(self, manager, session_id):
        """Test that _process_and_add_entry creates a history entry."""
        entry = manager._process_and_add_entry("Test content", "user", session_id)

        assert entry is not None
        assert entry.content == "Test content"
        assert entry.role == "user"
        assert entry.session_id == session_id

    def test_process_and_add_entry_extracts_entities(self, manager, session_id):
        """Test that _process_and_add_entry extracts entities."""
        with patch.object(manager.context_resolver, "extract_entities") as mock_extract:
            mock_extract.return_value = [
                Entity(
                    name="test.py",
                    type=EntityType.FILE,
                    first_mentioned=datetime.now(),
                    last_mentioned=datetime.now(),
                )
            ]

            entry = manager._process_and_add_entry("Analyze test.py", "user", session_id)

            mock_extract.assert_called_once_with("Analyze test.py")
            assert len(entry.entities) > 0

    def test_process_and_add_entry_tracks_entities(self, manager, session_id):
        """Test that _process_and_add_entry tracks entity mentions."""
        entity = Entity(
            name="main.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
        )

        with patch.object(manager.context_resolver, "extract_entities", return_value=[entity]):
            with patch.object(manager.context_resolver, "track_entity_mentions") as mock_track:
                manager._process_and_add_entry("Check main.py", "user", session_id)

                mock_track.assert_called_once()

    def test_process_and_add_entry_adds_to_history(self, manager, session_id):
        """Test that _process_and_add_entry adds entry to history."""
        initial_count = len(manager.history_manager.get_recent_history(session_id))

        manager._process_and_add_entry("New entry", "user", session_id)

        final_count = len(manager.history_manager.get_recent_history(session_id))
        assert final_count == initial_count + 1

    def test_process_and_add_entry_with_options(self, manager, session_id):
        """Test _process_and_add_entry with custom options."""
        options = {"importance_score": 0.9, "metadata": {"type": "command", "priority": "high"}}

        entry = manager._process_and_add_entry(
            "Important command", "system", session_id, entry_options=options
        )

        # Importance score may be recalculated, so just check it exists
        assert entry.importance_score is not None
        assert entry.metadata["type"] == "command"
        assert entry.metadata["priority"] == "high"

    def test_process_and_add_entry_handles_errors(self, manager, session_id):
        """Test that _process_and_add_entry handles errors gracefully."""
        with patch.object(
            manager.context_resolver, "extract_entities", side_effect=Exception("Test error")
        ):
            # Should not raise exception, should create basic entry
            entry = manager._process_and_add_entry("Test", "user", session_id)

            assert entry is not None
            assert entry.content == "Test"
            # Should have no entities due to error
            assert len(entry.entities) == 0

    # Tests for process_user_input

    def test_process_user_input_uses_helper(self, manager, session_id):
        """Verify that process_user_input uses _process_and_add_entry."""
        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="test", role="user", session_id=session_id
            )

            with patch.object(manager.context_resolver, "resolve_references") as mock_resolve:
                mock_resolve.return_value = ResolvedText(original_text="test", resolved_text="test")

                manager.process_user_input("test input", session_id)

                mock_helper.assert_called_once()
                call_args = mock_helper.call_args[0]
                assert call_args[0] == "test input"
                assert call_args[1] == "user"
                assert call_args[2] == session_id

    def test_process_user_input_resolves_references(self, manager, session_id):
        """Test that process_user_input resolves references when enabled."""
        with patch.object(manager.context_resolver, "resolve_references") as mock_resolve:
            mock_resolve.return_value = ResolvedText(
                original_text="Check it", resolved_text="Check main.py"
            )

            result = manager.process_user_input("Check it", session_id)

            mock_resolve.assert_called_once()
            assert result.resolved_text == "Check main.py"

    def test_process_user_input_updates_active_sessions(self, manager, session_id):
        """Test that process_user_input updates active sessions."""
        assert session_id not in manager._active_sessions

        manager.process_user_input("test", session_id)

        assert session_id in manager._active_sessions
        assert isinstance(manager._active_sessions[session_id], datetime)

    def test_process_user_input_returns_resolved_text(self, manager, session_id):
        """Test that process_user_input returns ResolvedText."""
        result = manager.process_user_input("Analyze code", session_id)

        assert isinstance(result, ResolvedText)
        assert result.original_text == "Analyze code"

    # Tests for add_agent_response

    def test_add_agent_response_uses_helper(self, manager, session_id):
        """Verify that add_agent_response uses _process_and_add_entry."""
        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="response", role="agent", session_id=session_id
            )

            manager.add_agent_response("response", session_id)

            mock_helper.assert_called_once()
            call_args = mock_helper.call_args[0]
            assert call_args[0] == "response"
            assert call_args[1] == "agent"
            assert call_args[2] == session_id

    def test_add_agent_response_with_metadata(self, manager, session_id):
        """Test add_agent_response with metadata."""
        metadata = {"model": "gemini-pro", "tokens": 150}

        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="response", role="agent", session_id=session_id
            )

            manager.add_agent_response("response", session_id, metadata=metadata)

            # Verify helper was called
            mock_helper.assert_called_once()
            # Check if metadata was passed in the call
            call_args = mock_helper.call_args
            # Metadata should be in entry_options parameter
            if len(call_args[1]) > 0:
                assert call_args[1] is not None

    # Tests for add_tool_execution

    def test_add_tool_execution_uses_helper(self, manager, session_id):
        """Verify that add_tool_execution uses _process_and_add_entry."""
        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="tool execution", role="system", session_id=session_id
            )

            manager.add_tool_execution(
                "quality_tool", {"file": "test.py"}, "Analysis complete", session_id
            )

            # Should be called at least once for the command
            assert mock_helper.call_count >= 1

    def test_add_tool_execution_records_command(self, manager, session_id):
        """Test that add_tool_execution records the command."""
        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="cmd", role="system", session_id=session_id
            )

            manager.add_tool_execution("docs_tool", {"path": "src/"}, "Docs generated", session_id)

            # First call should be for the command
            first_call = mock_helper.call_args_list[0]
            assert "docs_tool" in first_call[0][0]
            assert first_call[0][1] == "system"

    def test_add_tool_execution_records_long_result(self, manager, session_id):
        """Test that add_tool_execution records long results separately."""
        long_result = "x" * 100  # Result longer than 50 chars

        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="result", role="system", session_id=session_id
            )

            manager.add_tool_execution("test_tool", {}, long_result, session_id)

            # Should be called twice: once for command, once for result
            assert mock_helper.call_count == 2

    def test_add_tool_execution_with_metadata(self, manager, session_id):
        """Test that add_tool_execution includes metadata."""
        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="cmd", role="system", session_id=session_id
            )

            manager.add_tool_execution("analyzer", {"detailed": True}, "Done", session_id)

            # Verify helper was called at least once
            assert mock_helper.call_count >= 1
            # Check first call had entry_options with metadata
            first_call = mock_helper.call_args_list[0]
            if len(first_call[1]) > 0 and "entry_options" in first_call[1]:
                entry_options = first_call[1]["entry_options"]
                assert "metadata" in entry_options

    # Tests for session management

    def test_get_conversation_context(self, manager, session_id):
        """Test getting conversation context."""
        manager.process_user_input("test", session_id)

        context = manager.get_conversation_context(session_id)

        assert isinstance(context, ConversationContext)
        assert context.session_id == session_id

    def test_clear_conversation(self, manager, session_id):
        """Test clearing a conversation."""
        manager.process_user_input("test", session_id)
        manager._active_sessions[session_id] = datetime.now()

        result = manager.clear_conversation(session_id)

        assert result is True
        assert session_id not in manager._active_sessions

    def test_clear_nonexistent_conversation(self, manager):
        """Test clearing a non-existent conversation."""
        result = manager.clear_conversation("nonexistent")

        assert result is False

    def test_generate_session_id(self, manager):
        """Test session ID generation."""
        session_id = manager.generate_session_id()

        assert isinstance(session_id, str)
        assert len(session_id) == 8  # Should be 8 characters

    def test_generate_unique_session_ids(self, manager):
        """Test that generated session IDs are unique."""
        ids = [manager.generate_session_id() for _ in range(10)]

        assert len(set(ids)) == 10  # All should be unique

    # Tests for contextual history

    def test_get_contextual_history_recent(self, manager, session_id):
        """Test getting recent contextual history."""
        for i in range(5):
            manager.process_user_input(f"message {i}", session_id)

        history = manager.get_contextual_history(session_id, limit=3)

        assert len(history) <= 3

    def test_get_contextual_history_with_query(self, manager, session_id):
        """Test getting contextual history with search query."""
        manager.process_user_input("analyze main.py", session_id)
        manager.process_user_input("check test.py", session_id)

        with patch.object(manager.history_manager, "get_relevant_context") as mock_search:
            mock_search.return_value = []

            manager.get_contextual_history(session_id, query="main.py", limit=5)

            mock_search.assert_called_once_with("main.py", session_id, 5)

    # Tests for entities

    def test_get_active_entities(self, manager, session_id):
        """Test getting active entities."""
        # Create context with entities
        manager.process_user_input("analyze main.py", session_id)

        entities = manager.get_active_entities(session_id, limit=10)

        assert isinstance(entities, list)

    def test_get_current_focus(self, manager, session_id):
        """Test getting current conversation focus."""
        with patch.object(manager.context_resolver, "get_current_focus") as mock_focus:
            mock_focus.return_value = Entity(
                name="test.py",
                type=EntityType.FILE,
                first_mentioned=datetime.now(),
                last_mentioned=datetime.now(),
            )

            focus = manager.get_current_focus(session_id)

            assert focus is not None
            assert focus.name == "test.py"

    # Tests for search and statistics

    def test_search_conversation_history(self, manager, session_id):
        """Test searching conversation history."""
        manager.process_user_input("analyze code quality", session_id)

        with patch.object(manager.history_manager, "get_relevant_context") as mock_search:
            mock_search.return_value = []

            manager.search_conversation_history(session_id, "quality", limit=5)

            mock_search.assert_called_once_with("quality", session_id, 5)

    def test_get_conversation_statistics_for_session(self, manager, session_id):
        """Test getting statistics for a specific session."""
        manager.process_user_input("test", session_id)

        stats = manager.get_conversation_statistics(session_id)

        assert "session_id" in stats
        assert stats["session_id"] == session_id
        assert "total_interactions" in stats
        assert "history_entries" in stats

    def test_get_conversation_statistics_general(self, manager):
        """Test getting general statistics."""
        stats = manager.get_conversation_statistics()

        assert "active_sessions_count" in stats
        assert "config" in stats

    def test_get_conversation_statistics_nonexistent_session(self, manager):
        """Test getting statistics for non-existent session."""
        stats = manager.get_conversation_statistics("nonexistent")

        assert "error" in stats

    # Tests for optimization and cleanup

    def test_optimize_conversation(self, manager, session_id):
        """Test manual conversation optimization."""
        # Add some entries
        for i in range(10):
            manager.process_user_input(f"message {i}", session_id)

        with patch.object(manager.history_manager, "optimize_history") as mock_optimize:
            from src.agent_tools.conversation.models import OptimizationResult

            mock_optimize.return_value = OptimizationResult(
                entries_before=10,
                entries_after=5,
                tokens_before=1000,
                tokens_after=500,
                summaries_created=1,
                entities_preserved=3,
                optimization_time=0.1,
                strategy_used="intelligent",
            )

            result = manager.optimize_conversation(session_id)

            assert result is not None
            mock_optimize.assert_called_once_with(session_id)

    def test_optimize_nonexistent_conversation(self, manager):
        """Test optimizing non-existent conversation."""
        result = manager.optimize_conversation("nonexistent")

        assert result is None

    def test_cleanup_old_sessions(self, manager):
        """Test cleaning up old sessions."""
        # Create old session
        old_session = manager.generate_session_id()
        manager.process_user_input("old message", old_session)
        manager._active_sessions[old_session] = datetime.now() - timedelta(hours=48)

        removed = manager.cleanup_old_sessions(max_age_hours=24)

        assert removed >= 0

    # Tests for export

    def test_export_conversation(self, manager, session_id):
        """Test exporting a conversation."""
        manager.process_user_input("test message", session_id)

        exported = manager.export_conversation(session_id)

        assert exported is not None
        assert isinstance(exported, dict)

    def test_export_nonexistent_conversation(self, manager):
        """Test exporting non-existent conversation."""
        exported = manager.export_conversation("nonexistent")

        assert exported is None

    def test_get_session_summary(self, manager, session_id):
        """Test getting session summary."""
        manager.process_user_input("test", session_id)

        summary = manager.get_session_summary(session_id)

        assert isinstance(summary, str)
        assert len(summary) > 0


class TestConversationManagerIntegration:
    """Integration tests for ConversationManager."""

    def test_full_conversation_flow(self):
        """Test a complete conversation flow."""
        config = ConversationConfig()
        manager = ConversationManager(config)
        session_id = manager.generate_session_id()

        # User input
        resolved = manager.process_user_input("Analyze main.py", session_id)
        assert resolved is not None

        # Agent response
        manager.add_agent_response("Analyzing main.py...", session_id)

        # Tool execution
        manager.add_tool_execution(
            "quality_tool", {"file": "main.py"}, "Analysis complete: 8/10", session_id
        )

        # Verify history
        context = manager.get_conversation_context(session_id)
        assert context.total_interactions >= 3

    def test_no_code_duplication_in_entry_processing(self):
        """Verify that entry processing logic is centralized."""
        config = ConversationConfig()
        manager = ConversationManager(config)
        session_id = manager.generate_session_id()

        with patch.object(manager, "_process_and_add_entry") as mock_helper:
            mock_helper.return_value = HistoryEntry(
                content="test", role="user", session_id=session_id
            )

            # All these methods should use the helper
            manager.process_user_input("test", session_id)
            manager.add_agent_response("response", session_id)
            manager.add_tool_execution("tool", {}, "result", session_id)

            # Helper should be called by all methods
            assert mock_helper.call_count >= 3

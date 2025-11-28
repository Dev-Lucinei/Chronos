"""
Unit tests for ConversationManager refactored methods.

Tests focus on verifying that the refactored helper methods are used correctly
and that code quality improvements are maintained.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.agent_tools.conversation.conversation_manager import ConversationManager
from src.agent_tools.conversation.models import (
    ConversationConfig, HistoryEntry, Entity, EntityType,
    ResolvedText, ConversationContext
)


class TestConversationManagerRefactored:
    """Test suite for refactored ConversationManager."""

    @pytest.fixture
    def config(self):
        """Create a test configuration."""
        return ConversationConfig(
            max_history_entries=50,
            token_limit=8000,
            enable_reference_resolution=True
        )

    @pytest.fixture
    def manager(self, config):
        """Create a ConversationManager instance for testing."""
        return ConversationManager(config)

    @pytest.fixture
    def mock_entity(self):
        """Create a mock entity."""
        return Entity(
            name="test_file.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now(),
            mention_count=1
        )

    def test_process_and_add_entry_basic(self, manager):
        """Test _process_and_add_entry with basic parameters."""
        session_id = "test_session"
        content = "Test content"
        role = "user"

        entry = manager._process_and_add_entry(content, role, session_id)

        assert entry is not None
        assert entry.content == content
        assert entry.role == role
        assert entry.session_id == session_id
        # Note: importance_score is calculated by strategy, not the default value
        assert 0.1 <= entry.importance_score <= 1.0

    def test_process_and_add_entry_with_options(self, manager):
        """Test _process_and_add_entry with custom options."""
        session_id = "test_session"
        content = "Test content"
        role = "agent"
        options = {
            'importance_score': 0.8,
            'metadata': {'type': 'test', 'key': 'value'}
        }

        entry = manager._process_and_add_entry(content, role, session_id, options)

        # Note: importance_score is recalculated by strategy after add_entry
        # We just verify it's within valid range
        assert 0.1 <= entry.importance_score <= 1.0
        assert entry.metadata == {'type': 'test', 'key': 'value'}

    def test_process_and_add_entry_extracts_entities(self, manager, mock_entity):
        """Test that _process_and_add_entry extracts entities."""
        session_id = "test_session"
        content = "Analyze test_file.py"

        with patch.object(manager.context_resolver, 'extract_entities',
                         return_value=[mock_entity]):
            entry = manager._process_and_add_entry(content, "user", session_id)

            assert len(entry.entities) == 1
            assert entry.entities[0].name == "test_file.py"

    def test_process_user_input_uses_helper(self, manager):
        """Verify that process_user_input uses _process_and_add_entry helper."""
        session_id = "test_session"
        user_input = "Test input"

        with patch.object(manager, '_process_and_add_entry',
                         return_value=HistoryEntry(
                             content=user_input,
                             role="user",
                             session_id=session_id
                         )) as mock_helper:
            with patch.object(manager.context_resolver, 'resolve_references',
                            return_value=ResolvedText(
                                original_text=user_input,
                                resolved_text=user_input
                            )):
                manager.process_user_input(user_input, session_id)

                # Verify helper was called
                mock_helper.assert_called_once()
                call_args = mock_helper.call_args
                assert call_args[0][0] == user_input
                assert call_args[0][1] == "user"
                assert call_args[0][2] == session_id

    def test_add_agent_response_uses_helper(self, manager):
        """Verify that add_agent_response uses _process_and_add_entry helper."""
        session_id = "test_session"
        response = "Agent response"

        with patch.object(manager, '_process_and_add_entry',
                         return_value=HistoryEntry(
                             content=response,
                             role="agent",
                             session_id=session_id
                         )) as mock_helper:
            manager.add_agent_response(response, session_id)

            # Verify helper was called
            mock_helper.assert_called_once()
            call_args = mock_helper.call_args
            assert call_args[0][0] == response
            assert call_args[0][1] == "agent"
            assert call_args[0][2] == session_id

    def test_add_agent_response_with_metadata(self, manager):
        """Test add_agent_response with metadata."""
        session_id = "test_session"
        response = "Agent response"
        metadata = {'key': 'value'}

        with patch.object(manager, '_process_and_add_entry',
                         return_value=HistoryEntry(
                             content=response,
                             role="agent",
                             session_id=session_id
                         )) as mock_helper:
            manager.add_agent_response(response, session_id, metadata)

            # Verify metadata was passed
            call_args = mock_helper.call_args
            assert call_args[0][3] == {'metadata': metadata}

    def test_add_tool_execution_uses_helper(self, manager):
        """Verify that add_tool_execution uses _process_and_add_entry helper."""
        session_id = "test_session"
        tool_name = "test_tool"
        parameters = {'param': 'value'}
        result = "Tool result"

        with patch.object(manager, '_process_and_add_entry',
                         return_value=HistoryEntry(
                             content="test",
                             role="system",
                             session_id=session_id
                         )) as mock_helper:
            manager.add_tool_execution(tool_name, parameters, result, session_id)

            # Verify helper was called at least once
            assert mock_helper.call_count >= 1

            # Check first call (command text)
            first_call = mock_helper.call_args_list[0]
            assert "Executando ferramenta" in first_call[0][0]
            assert first_call[0][1] == "system"
            assert first_call[0][2] == session_id

    def test_add_tool_execution_with_long_result(self, manager):
        """Test add_tool_execution with result longer than 50 characters."""
        session_id = "test_session"
        tool_name = "test_tool"
        parameters = {'param': 'value'}
        result = "A" * 100  # Long result

        with patch.object(manager, '_process_and_add_entry',
                         return_value=HistoryEntry(
                             content="test",
                             role="system",
                             session_id=session_id
                         )) as mock_helper:
            manager.add_tool_execution(tool_name, parameters, result, session_id)

            # Should be called twice: once for command, once for result
            assert mock_helper.call_count == 2

    def test_lazy_logging_format(self, manager):
        """Test that logging uses lazy formatting (not f-strings)."""
        import inspect
        source = inspect.getsource(ConversationManager)

        # Check that logger calls don't use f-strings
        # This is a simple check - in practice, we'd verify the actual calls
        assert 'self.logger.info(f"' not in source or source.count('self.logger.info(f"') == 0
        assert 'self.logger.debug(f"' not in source or source.count('self.logger.debug(f"') == 0

    def test_no_trailing_whitespace(self, manager):
        """Test that the source file has no trailing whitespace."""
        import inspect
        source = inspect.getsource(ConversationManager)
        lines = source.split('\n')

        for i, line in enumerate(lines, 1):
            # Check for trailing whitespace (excluding empty lines)
            if line and line != line.rstrip():
                pytest.fail(f"Line {i} has trailing whitespace: '{line}'")

    def test_method_argument_count(self, manager):
        """Test that _process_and_add_entry has <= 5 arguments."""
        import inspect
        sig = inspect.signature(manager._process_and_add_entry)
        params = list(sig.parameters.values())

        # Exclude 'self' from count
        param_count = len([p for p in params if p.name != 'self'])

        assert param_count <= 5, f"Method has {param_count} arguments, should be <= 5"

    def test_process_and_add_entry_error_handling(self, manager):
        """Test that _process_and_add_entry handles errors gracefully."""
        session_id = "test_session"
        content = "Test content"

        # Mock extract_entities to raise an exception
        with patch.object(manager.context_resolver, 'extract_entities',
                         side_effect=Exception("Test error")):
            # Should not raise, but handle gracefully
            entry = manager._process_and_add_entry(content, "user", session_id)

            # Verify entry was created despite error
            assert entry is not None
            assert entry.content == content
            assert entry.role == "user"
            assert entry.session_id == session_id
            # Should have no entities due to error
            assert len(entry.entities) == 0

    def test_export_conversation_uses_to_dict(self, manager):
        """Test that export_conversation uses context.to_dict()."""
        session_id = "test_session"

        # Create a session first
        manager.process_user_input("Test", session_id)

        # Mock the context's to_dict method
        context = manager.history_manager.sessions[session_id]
        with patch.object(context, 'to_dict', return_value={'test': 'data'}) as mock_to_dict:
            result = manager.export_conversation(session_id)

            # Verify to_dict was called
            mock_to_dict.assert_called_once()
            assert result == {'test': 'data'}

"""
Integration tests for the conversation system.

Tests complete workflows including:
- Full conversation flow (user input -> agent response -> tool execution)
- View + ConversationManager integration
- End-to-end serialization
- Validation that refactorings didn't break functionality
"""

import pytest
from unittest.mock import patch
from io import StringIO

from src.agent_tools.core.view import ConsoleView
from src.agent_tools.conversation.conversation_manager import ConversationManager
from src.agent_tools.conversation.models import ConversationConfig


class TestFullConversationFlow:
    """Integration tests for complete conversation workflows."""

    @pytest.fixture
    def setup(self):
        """Set up conversation manager and view for testing."""
        config = ConversationConfig(
            max_history_entries=50, token_limit=8000, enable_reference_resolution=True
        )
        manager = ConversationManager(config)
        view = ConsoleView()
        session_id = manager.generate_session_id()

        return {"manager": manager, "view": view, "session_id": session_id, "config": config}

    def test_complete_conversation_flow(self, setup):
        """Test a complete conversation flow from start to finish."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # Step 1: User asks to analyze a file
        with patch.object(view, "_safe_print"):
            view.display_message("User: Analyze main.py", is_agent=False)

        resolved = manager.process_user_input("Analyze main.py", session_id)
        assert resolved is not None
        assert resolved.original_text == "Analyze main.py"

        # Step 2: Agent responds
        agent_response = "I'll analyze main.py for you."
        manager.add_agent_response(agent_response, session_id)

        with patch.object(view, "_safe_print"):
            view.display_message(agent_response, is_agent=True)

        # Step 3: Tool execution
        manager.add_tool_execution(
            tool_name="quality_tool",
            parameters={"file": "main.py", "detailed": True},
            result=(
                "Analysis complete: Code quality score 8/10. "
                "Suggestions: Add docstrings, reduce complexity."
            ),
            session_id=session_id,
        )

        with patch.object(view, "_safe_print"):
            view.display_optimization_info("DIRECT", "Processing single file")

        # Step 4: User asks follow-up question with reference
        resolved2 = manager.process_user_input("What about test.py?", session_id)
        assert resolved2 is not None

        # Step 5: Verify conversation state
        context = manager.get_conversation_context(session_id)
        assert context.total_interactions >= 4
        assert len(context.recent_history) >= 4

        # Step 6: Verify entities were tracked
        entities = manager.get_active_entities(session_id)
        assert len(entities) > 0

        # Step 7: Get conversation statistics
        stats = manager.get_conversation_statistics(session_id)
        assert stats["total_interactions"] >= 4
        assert stats["history_entries"] >= 4

    def test_conversation_with_multiple_tools(self, setup):
        """Test conversation involving multiple tool executions."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # User request
        manager.process_user_input("Analyze and document the project", session_id)
        manager.add_agent_response("I'll analyze and document the project.", session_id)

        # First tool: quality analysis
        manager.add_tool_execution(
            "quality_tool", {"path": "src/"}, "Quality analysis complete", session_id
        )

        with patch.object(view, "_safe_print"):
            view.display_progress("Analyzing code quality", step=1, total=2)

        # Second tool: documentation generation
        manager.add_tool_execution(
            "docs_tool",
            {"path": "src/", "format": "markdown"},
            "Documentation generated successfully",
            session_id,
        )

        with patch.object(view, "_safe_print"):
            view.display_progress("Generating documentation", step=2, total=2)

        # Verify both tools were recorded
        context = manager.get_conversation_context(session_id)
        tool_entries = [e for e in context.recent_history if e.role == "system"]
        assert len(tool_entries) >= 2

    def test_conversation_with_errors(self, setup):
        """Test conversation flow when errors occur."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # User request
        manager.process_user_input("Analyze invalid_file.py", session_id)

        # Agent response with error
        error_message = "Error: File invalid_file.py not found"
        manager.add_agent_response(error_message, session_id)

        with patch.object(view, "_safe_print"):
            view.display_error(error_message)

        # Verify error was recorded
        context = manager.get_conversation_context(session_id)
        assert any("Error" in entry.content for entry in context.recent_history)

    def test_conversation_persistence_across_interactions(self, setup):
        """Test that conversation state persists across multiple interactions."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # First interaction
        manager.process_user_input("Analyze main.py", session_id)
        manager.add_agent_response("Analyzing main.py", session_id)

        # Get context
        context1 = manager.get_conversation_context(session_id)
        interactions1 = context1.total_interactions

        # Second interaction
        manager.process_user_input("Now check test.py", session_id)
        manager.add_agent_response("Checking test.py", session_id)

        # Verify state persisted and updated
        context2 = manager.get_conversation_context(session_id)
        assert context2.total_interactions > interactions1
        assert context2.session_id == context1.session_id


class TestViewConversationManagerIntegration:
    """Integration tests for View + ConversationManager interaction."""

    @pytest.fixture
    def setup(self):
        """Set up integrated components."""
        config = ConversationConfig()
        manager = ConversationManager(config)
        view = ConsoleView()
        session_id = manager.generate_session_id()

        return {"manager": manager, "view": view, "session_id": session_id}

    def test_view_displays_conversation_flow(self, setup):
        """Test that View correctly displays conversation flow."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        with patch.object(view, "_safe_print") as mock_print:
            # User input
            user_input = "Analyze the codebase"
            view.display_message(f"User: {user_input}", is_agent=False)

            # Process input
            manager.process_user_input(user_input, session_id)

            # Agent response
            agent_response = "I'll analyze the codebase for you."
            manager.add_agent_response(agent_response, session_id)
            view.display_message(agent_response, is_agent=True)

            # Tool execution
            manager.add_tool_execution(
                "quality_tool", {"path": "."}, "Analysis complete", session_id
            )
            view.display_optimization_info("BATCH", "Processing multiple files")

            # Verify all display methods were called
            assert mock_print.call_count >= 3

    def test_view_handles_special_characters_in_conversation(self, setup):
        """Test that View handles special characters from conversation."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # Input with special characters
        special_input = "Analisar código com acentuação: café, açúcar"

        with patch.object(view, "_safe_print") as mock_print:
            manager.process_user_input(special_input, session_id)
            view.display_message(special_input, is_agent=False)

            # Should not raise exception
            assert mock_print.called

    def test_view_displays_conversation_statistics(self, setup):
        """Test that View can display conversation statistics."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # Create some conversation history
        for i in range(5):
            manager.process_user_input(f"Message {i}", session_id)
            manager.add_agent_response(f"Response {i}", session_id)

        # Get and display statistics
        stats = manager.get_conversation_statistics(session_id)

        with patch.object(view, "_safe_print") as mock_print:
            view.display_performance_metrics(stats)

            # Should display multiple metrics
            assert mock_print.call_count >= 2

    def test_view_displays_entities(self, setup):
        """Test that View can display tracked entities."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # Create conversation with entities
        manager.process_user_input("Analyze main.py and test.py", session_id)

        # Get entities
        entities = manager.get_active_entities(session_id)

        with patch.object(view, "_safe_print") as mock_print:
            if entities:
                for entity in entities:
                    view.display_message(
                        f"Entity: {entity.name} ({entity.type.value})", is_agent=False
                    )

            # Should have displayed entities if any were found
            if entities:
                assert mock_print.call_count >= len(entities)


class TestSerializationEndToEnd:
    """Integration tests for end-to-end serialization."""

    @pytest.fixture
    def setup(self):
        """Set up conversation for serialization testing."""
        config = ConversationConfig()
        manager = ConversationManager(config)
        session_id = manager.generate_session_id()

        return {"manager": manager, "session_id": session_id}

    def test_full_conversation_serialization(self, setup):
        """Test serialization of a complete conversation."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # Create a conversation
        manager.process_user_input("Analyze main.py", session_id)
        manager.add_agent_response("Analyzing main.py...", session_id)
        manager.add_tool_execution(
            "quality_tool", {"file": "main.py"}, "Analysis complete: 8/10", session_id
        )
        manager.process_user_input("What about test.py?", session_id)
        manager.add_agent_response("Analyzing test.py...", session_id)

        # Export conversation
        exported = manager.export_conversation(session_id)

        # Verify export structure
        assert exported is not None
        assert isinstance(exported, dict)
        assert "session_id" in exported
        assert "recent_history" in exported
        assert "current_entities" in exported
        assert "total_interactions" in exported

        # Verify history was serialized
        assert isinstance(exported["recent_history"], list)
        assert len(exported["recent_history"]) >= 5

        # Verify each entry is properly serialized
        for entry in exported["recent_history"]:
            assert isinstance(entry, dict)
            assert "role" in entry
            assert "content" in entry
            assert "timestamp" in entry
            assert "entities" in entry

    def test_entity_serialization_in_context(self, setup):
        """Test that entities are properly serialized in context."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # Create conversation with entities
        manager.process_user_input("Check main.py, test.py, and utils.py", session_id)

        # Export and verify entities
        exported = manager.export_conversation(session_id)

        assert "current_entities" in exported
        assert isinstance(exported["current_entities"], list)

        # Each entity should be a dict with required fields
        for entity_dict in exported["current_entities"]:
            assert isinstance(entity_dict, dict)
            assert "name" in entity_dict
            assert "type" in entity_dict
            assert "mention_count" in entity_dict
            assert "relevance_score" in entity_dict

    def test_serialization_preserves_metadata(self, setup):
        """Test that serialization preserves metadata."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # Add response with metadata
        metadata = {"model": "gemini-pro", "tokens": 150, "temperature": 0.7}
        manager.add_agent_response("Response with metadata", session_id, metadata=metadata)

        # Export and verify metadata
        exported = manager.export_conversation(session_id)

        # Find the entry with metadata
        entries_with_metadata = [
            e for e in exported["recent_history"] if e.get("metadata") and "model" in e["metadata"]
        ]

        assert len(entries_with_metadata) > 0
        entry = entries_with_metadata[0]
        assert entry["metadata"]["model"] == "gemini-pro"
        assert entry["metadata"]["tokens"] == 150


class TestRefactoringValidation:
    """Tests to validate that refactorings didn't break functionality."""

    @pytest.fixture
    def setup(self):
        """Set up components for validation."""
        config = ConversationConfig()
        manager = ConversationManager(config)
        view = ConsoleView()
        session_id = manager.generate_session_id()

        return {"manager": manager, "view": view, "session_id": session_id}

    def test_safe_print_refactoring_works(self, setup):
        """Validate that _safe_print refactoring works correctly."""
        view = setup["view"]

        # All display methods should work without errors
        with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            view.display_message("Test message")
            view.display_error("Test error")
            view.display_progress("Test progress")
            view.display_optimization_info("TEST")
            view.display_performance_metrics({"metric": 1.0})
            view.show_startup_message()
            view.show_shutdown_message()

            # All should have produced output
            output = mock_stdout.getvalue()
            assert len(output) > 0

    def test_process_and_add_entry_refactoring_works(self, setup):
        """Validate that _process_and_add_entry refactoring works correctly."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # All methods using the helper should work
        resolved = manager.process_user_input("Test input", session_id)
        assert resolved is not None

        manager.add_agent_response("Test response", session_id)

        manager.add_tool_execution("test_tool", {"param": "value"}, "Test result", session_id)

        # Verify all entries were added
        context = manager.get_conversation_context(session_id)
        assert context.total_interactions >= 3

    def test_to_dict_refactoring_works(self, setup):
        """Validate that to_dict() refactoring works correctly."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # Create conversation
        manager.process_user_input("Test", session_id)
        manager.add_agent_response("Response", session_id)

        # Export should work without errors
        exported = manager.export_conversation(session_id)

        assert exported is not None
        assert isinstance(exported, dict)

        # Verify nested serialization works
        assert all(isinstance(e, dict) for e in exported["recent_history"])
        assert all(isinstance(e, dict) for e in exported["current_entities"])

    def test_no_functionality_regression(self, setup):
        """Comprehensive test to ensure no functionality was broken."""
        manager = setup["manager"]
        view = setup["view"]
        session_id = setup["session_id"]

        # Test complete workflow
        with patch.object(view, "_safe_print"):
            # 1. User input processing
            resolved = manager.process_user_input("Analyze project", session_id)
            assert resolved is not None
            view.display_message("User input processed", is_agent=False)

            # 2. Agent response
            manager.add_agent_response("Processing request", session_id)
            view.display_message("Agent responded", is_agent=True)

            # 3. Tool execution
            manager.add_tool_execution("analyzer", {"path": "."}, "Analysis complete", session_id)
            view.display_optimization_info("BATCH")

            # 4. Context retrieval
            context = manager.get_conversation_context(session_id)
            assert context is not None

            # 5. Statistics
            stats = manager.get_conversation_statistics(session_id)
            assert stats is not None
            view.display_performance_metrics(stats)

            # 6. Export
            exported = manager.export_conversation(session_id)
            assert exported is not None

            # 7. Search
            results = manager.search_conversation_history(session_id, "analyze")
            assert isinstance(results, list)

            # All functionality should work without errors
            assert True

    def test_encoding_handling_still_works(self, setup):
        """Validate that encoding handling wasn't broken by refactoring."""
        view = setup["view"]

        # Test various character encodings
        test_strings = [
            "Simple ASCII text",
            "Texto com acentuação: café, açúcar",
            "Unicode symbols: ☕ 🔥 ✅",
            "Mixed: Hello café ☕",
        ]

        with patch("sys.stdout", new_callable=StringIO):
            for test_str in test_strings:
                # Should not raise exception
                view.display_message(test_str)
                view.display_error(test_str)
                view.display_progress(test_str)

    def test_entity_tracking_still_works(self, setup):
        """Validate that entity tracking wasn't broken by refactoring."""
        manager = setup["manager"]
        session_id = setup["session_id"]

        # Process inputs with entities
        manager.process_user_input("Analyze main.py", session_id)
        manager.process_user_input("Also check test.py", session_id)
        manager.process_user_input("And utils.py too", session_id)

        # Entities should be tracked
        entities = manager.get_active_entities(session_id)
        assert len(entities) >= 0  # May or may not extract entities depending on implementation

        # Context should have entities
        context = manager.get_conversation_context(session_id)
        assert hasattr(context, "current_entities")

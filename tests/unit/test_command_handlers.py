"""
Unit Tests for Command Pattern Implementation.

Testes para validar o funcionamento correto dos command handlers
e do CommandRegistry.
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
import sys
import os

# Adicionar src ao path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.agent_tools.core.commands import CommandHandler, CommandRegistry
from src.agent_tools.core.commands.optimization_commands import (
    OptimizationStatsHandler,
    CacheStatsHandler
)
from src.agent_tools.core.commands.conversation_commands import (
    ConversationHistoryHandler,
    ClearConversationHandler
)
from src.agent_tools.core.commands.methodology_commands import (
    SpecHelpHandler
)


class TestCommandHandler(unittest.TestCase):
    """Tests for CommandHandler base class."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.mock_view = Mock()
        
    def test_command_handler_initialization(self):
        """Test that handler initializes with view and dependencies."""
        deps = {'test_dep': 'value'}
        
        # Create concrete handler for testing
        handler = OptimizationStatsHandler(self.mock_view, **deps)
        
        self.assertEqual(handler.view, self.mock_view)
        self.assertEqual(handler.dependencies, deps)
    
    def test_command_handler_has_required_properties(self):
        """Test that handler implements required abstract properties."""
        handler = SpecHelpHandler(self.mock_view)
        
        # Should have command_names
        self.assertIsInstance(handler.command_names, list)
        self.assertGreater(len(handler.command_names), 0)
        
        # Should have category
        self.assertIsInstance(handler.category, str)
        
    def test_safe_execute_handles_exceptions(self):
        """Test that _safe_execute catches and logs exceptions."""
        handler = SpecHelpHandler(self.mock_view)
        
        def failing_func():
            raise ValueError("Test error")
        
        result = handler._safe_execute(failing_func, "Test operation")
        
        # Should return None and call view.display_message
        self.assertIsNone(result)
        self.mock_view.display_message.assert_called_once()


class TestCommandRegistry(unittest.TestCase):
    """Tests for CommandRegistry."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.mock_view = Mock()
        self.registry = CommandRegistry()
    
    def test_registry_initialization(self):
        """Test that registry initializes empty."""
        self.assertEqual(self.registry.get_handler_count(), 0)
        self.assertEqual(self.registry.get_command_count(), 0)
    
    def test_register_handler(self):
        """Test registering a handler."""
        handler = SpecHelpHandler(self.mock_view)
        self.registry.register(handler)
        
        # Should have 1 handler
        self.assertEqual(self.registry.get_handler_count(), 1)
        
        # Should have command mapped
        self.assertGreater(self.registry.get_command_count(), 0)
    
    def test_execute_known_command(self):
        """Test executing a registered command."""
        handler = SpecHelpHandler(self.mock_view)
        self.registry.register(handler)
        
        # Execute should return True for known command
        result = self.registry.execute("/spec")
        self.assertTrue(result)
        
        # View should have been called
        self.mock_view.display_message.assert_called()
    
    def test_execute_unknown_command(self):
        """Test executing an unregistered command."""
        handler = SpecHelpHandler(self.mock_view)
        self.registry.register(handler)
        
        # Execute should return False for unknown command
        result = self.registry.execute("/unknown-command")
        self.assertFalse(result)
    
    def test_command_aliases(self):
        """Test that command aliases work correctly."""
        # Create proper mock with stats
        mock_manager = Mock()
        mock_manager.get_optimization_stats.return_value = {
            'performance': {
                'total_operations': 0,
                'average_processing_time': 0.0,
                'average_compression_ratio': 0.0,
                'cache_hit_rate': 0.0,
                'throughput_bytes_per_second': 0,
                'error_rate': 0.0,
                'active_operations': 0,
                'strategy_usage': {}
            },
            'configuration': {
                'small_threshold': 1000,
                'medium_threshold': 10000,
                'large_threshold': 100000,
                'cache_enabled': False
            }
        }
        
        handler = OptimizationStatsHandler(
            self.mock_view,
            data_volume_manager=mock_manager
        )
        self.registry.register(handler)
        
        # Both aliases should work
        result1 = self.registry.execute("/optimization-stats")
        result2 = self.registry.execute("/opt-stats")
        
        self.assertTrue(result1)
        self.assertTrue(result2)
    
    def test_get_all_commands_by_category(self):
        """Test getting commands grouped by category."""
        self.registry.register(SpecHelpHandler(self.mock_view))
        self.registry.register(OptimizationStatsHandler(
            self.mock_view,
            data_volume_manager=Mock()
        ))
        
        commands_by_category = self.registry.get_all_commands()
        
        # Should have at least 2 categories
        self.assertIn('methodology', commands_by_category)
        self.assertIn('optimization', commands_by_category)


class TestOptimizationHandlers(unittest.TestCase):
    """Tests for optimization command handlers."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.mock_view = Mock()
        self.mock_data_volume_manager = Mock()
        
    def test_optimization_stats_handler_with_manager(self):
        """Test OptimizationStatsHandler with valid manager."""
        # Setup mock stats
        self.mock_data_volume_manager.get_optimization_stats.return_value = {
            'performance': {
                'total_operations': 100,
                'average_processing_time': 1.5,
                'average_compression_ratio': 0.75,
                'cache_hit_rate': 80.0,
                'throughput_bytes_per_second': 1024,
                'error_rate': 0.5,
                'active_operations': 2,
                'strategy_usage': {'summary': 50, 'full': 50}
            },
            'configuration': {
                'small_threshold': 1000,
                'medium_threshold': 10000,
                'large_threshold': 100000,
                'cache_enabled': True
            }
        }
        
        handler = OptimizationStatsHandler(
            self.mock_view,
            data_volume_manager=self.mock_data_volume_manager
        )
        
        result = handler.execute()
        
        # Should return True
        self.assertTrue(result)
        
        # Should call display_message multiple times
        self.assertGreater(self.mock_view.display_message.call_count, 5)
    
    def test_cache_stats_handler_without_manager(self):
        """Test CacheStatsHandler when manager not available."""
        handler = CacheStatsHandler(self.mock_view)
        
        result = handler.execute()
        
        # Should still return True
        self.assertTrue(result)
        
        # Should show warning
        self.mock_view.display_message.assert_called_with(
            "⚠️ Sistema de otimização não disponível"
        )


class TestConversationHandlers(unittest.TestCase):
    """Tests for conversation command handlers."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.mock_view = Mock()
        self.mock_conversation_manager = Mock()
        self.session_id = "test-session-123"
    
    def test_history_handler_with_history(self):
        """Test ConversationHistoryHandler with existing history."""
        # Create mock history entries
        mock_entry = Mock()
        mock_entry.role = "user"
        mock_entry.content = "Test message"
        mock_entry.timestamp = Mock()
        mock_entry.timestamp.strftime.return_value = "10:00:00"
        mock_entry.entities = []
        
        self.mock_conversation_manager.get_contextual_history.return_value = [
            mock_entry
        ]
        
        handler = ConversationHistoryHandler(
            self.mock_view,
            conversation_manager=self.mock_conversation_manager,
            session_id=self.session_id
        )
        
        result = handler.execute()
        
        # Should return True
        self.assertTrue(result)
        
        # Should have called get_contextual_history
        self.mock_conversation_manager.get_contextual_history.assert_called_with(
            self.session_id,
            limit=10
        )
    
    def test_clear_conversation_handler(self):
        """Test ClearConversationHandler."""
        self.mock_conversation_manager.clear_conversation.return_value = True
        
        handler = ClearConversationHandler(
            self.mock_view,
            conversation_manager=self.mock_conversation_manager,
            session_id=self.session_id
        )
        
        result = handler.execute()
        
        # Should return True
        self.assertTrue(result)
        
        # Should call clear_conversation
        self.mock_conversation_manager.clear_conversation.assert_called_with(
            self.session_id
        )


if __name__ == '__main__':
    unittest.main()

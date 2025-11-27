"""
Integration Tests for Intent Resolution.

Testes para validar a integração do IntentResolutionService com o Orchestrator.
"""

import unittest
from unittest.mock import Mock, MagicMock
import sys
import os

# Adicionar src ao path para imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.agent_tools.core.orchestrator import AgentOrchestrator
from src.agent_tools.core.intent.resolver import IntentResolutionService
from src.agent_tools.core.intent.strategies import DecomposeTasksStrategy

class TestIntentResolutionIntegration(unittest.TestCase):
    """Tests for Intent Resolution integration."""
    
    def setUp(self):
        """Setup test fixtures."""
        self.mock_tool_registry = Mock()
        self.orchestrator = AgentOrchestrator(tool_registry=self.mock_tool_registry)
        
        # Mock file loader
        self.orchestrator.try_load_file_content = Mock(return_value="File Content")

    def test_orchestrator_uses_intent_service(self):
        """Test that orchestrator delegates to intent service."""
        # First call initializes the service
        result = self.orchestrator.interpret_intent_offline("chat hello")
        
        self.assertEqual(result['intent'], 'chat')
        self.assertEqual(result['parameters']['message'], 'chat hello')
        
        # Verify service was initialized
        self.assertTrue(hasattr(self.orchestrator, '_intent_resolver'))
        self.IsInstance(self.orchestrator._intent_resolver, IntentResolutionService)

    def test_decompose_tasks_strategy_integration(self):
        """Test decompose tasks strategy via orchestrator."""
        user_input = "decompose tasks for 'design.md'"
        
        result = self.orchestrator.interpret_intent_offline(user_input)
        
        self.assertEqual(result['intent'], 'decompose_tasks')
        self.assertEqual(result['parameters']['design_document'], 'File Content')
        
        # Verify file loader was called
        self.orchestrator.try_load_file_content.assert_called_with('design.md')

    def test_simple_strategy_integration(self):
        """Test simple strategy (e.g. spec) via orchestrator."""
        user_input = "gerar spec para login"
        
        result = self.orchestrator.interpret_intent_offline(user_input)
        
        self.assertEqual(result['intent'], 'generate_spec')
        self.assertEqual(result['parameters'], {})

    def test_validate_implementation_strategy(self):
        """Test validate implementation strategy."""
        user_input = "validar implementação de 'main.py'"
        
        result = self.orchestrator.interpret_intent_offline(user_input)
        
        self.assertEqual(result['intent'], 'validate_implementation')
        self.assertEqual(result['parameters']['implementation_code'], 'main.py')
        self.assertIn('Validar implementação de main.py', result['parameters']['task_description'])

    def IsInstance(self, obj, cls):
        """Helper for python < 3.2 compatibility if needed, mostly alias."""
        self.assertTrue(isinstance(obj, cls))

if __name__ == '__main__':
    unittest.main()

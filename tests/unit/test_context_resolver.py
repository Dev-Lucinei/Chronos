"""
Unit tests for Context Resolver and Strategies.
"""

import unittest
from unittest.mock import Mock, MagicMock
from datetime import datetime, timedelta
import sys
import os

# Adicionar src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from src.agent_tools.conversation.context_resolver import ContextResolver
from src.agent_tools.conversation.models import (
    ConversationContext, Entity, EntityType, HistoryEntry
)
from src.agent_tools.conversation.context_strategies import (
    DemonstrativeResolutionStrategy,
    TemporalResolutionStrategy
)

class TestContextResolverStrategies(unittest.TestCase):
    
    def setUp(self):
        self.resolver = ContextResolver()
        self.context = ConversationContext(session_id="test_session")
        
    def test_demonstrative_strategy(self):
        """Testa resolução demonstrativa (esse arquivo)."""
        # Setup context with a file entity
        entity = Entity(
            name="test.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now()
        )
        self.context.current_entities.append(entity)
        
        # Test resolution
        strategy = DemonstrativeResolutionStrategy()
        resolved, resolved_entity, confidence = strategy.resolve(
            "esse arquivo", "FILE", self.context
        )
        
        self.assertEqual(resolved, "test.py")
        self.assertEqual(resolved_entity, entity)
        self.assertGreater(confidence, 0.0)

    def test_temporal_strategy(self):
        """Testa resolução temporal (arquivo anterior)."""
        # Setup history with a file mention
        entity = Entity(
            name="old.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now()
        )
        entry = HistoryEntry(
            content="analisando old.py",
            role="user",
            session_id="test",
            entities=[entity]
        )
        self.context.recent_history.append(entry)
        
        # Test resolution
        strategy = TemporalResolutionStrategy()
        resolved, resolved_entity, confidence = strategy.resolve(
            "arquivo anterior", "FILE", self.context
        )
        
        self.assertEqual(resolved, "old.py")
        self.assertEqual(resolved_entity, entity)
        self.assertGreater(confidence, 0.0)

    def test_resolver_delegation(self):
        """Testa se o ContextResolver delega corretamente."""
        # Setup context
        entity = Entity(
            name="delegate.py",
            type=EntityType.FILE,
            first_mentioned=datetime.now(),
            last_mentioned=datetime.now()
        )
        self.context.current_entities.append(entity)
        
        # Call resolve_references which calls _resolve_reference
        # "esse arquivo" triggers demonstrative resolution
        result = self.resolver.resolve_references("ver esse arquivo", self.context)
        
        self.assertIn("delegate.py", result.resolved_text)
        self.assertTrue(len(result.resolutions) > 0)
        self.assertEqual(result.resolutions[0].entity.name, "delegate.py")

if __name__ == '__main__':
    unittest.main()

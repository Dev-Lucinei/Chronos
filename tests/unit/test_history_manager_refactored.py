import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, MagicMock

from src.agent_tools.conversation.models import (
    HistoryEntry, ConversationContext, ConversationConfig,
    Entity, EntityType, OptimizationPlan
)
from src.agent_tools.conversation.summary_factory import SummaryEntryFactory
from src.agent_tools.conversation.relevance_strategy import DefaultRelevanceStrategy
from src.agent_tools.conversation.history_optimizer import HistoryOptimizationService
from src.agent_tools.conversation.history_manager import HistoryManager

@pytest.fixture
def mock_config():
    return ConversationConfig(
        max_history_entries=10,
        token_limit=1000,
        preserve_recent_count=2,
        auto_optimize_history=True
    )

@pytest.fixture
def mock_context():
    context = ConversationContext(session_id="test_session", created_at=datetime.now())
    # Adicionar algumas entradas
    for i in range(5):
        entry = HistoryEntry(
            content=f"Message {i}",
            role="user" if i % 2 == 0 else "assistant",
            session_id="test_session",
            timestamp=datetime.now() - timedelta(minutes=10-i)
        )
        entry.tokens_estimated = 100
        context.add_entry(entry)
    return context

class TestSummaryEntryFactory:
    def test_create_summary_entry(self):
        factory = SummaryEntryFactory()
        entries = [
            HistoryEntry(content="Hello world", role="user", session_id="s1"),
            HistoryEntry(content="executando ferramenta 'search'", role="assistant", session_id="s1")
        ]
        
        summary = factory.create_summary_entry(entries, "s1")
        
        assert summary.role == "system"
        assert summary.metadata["type"] == "summary"
        assert "search" in summary.content
        assert "RESUMO" in summary.content

class TestRelevanceStrategy:
    def test_calculate_relevance_exact_match(self):
        strategy = DefaultRelevanceStrategy()
        entry = HistoryEntry(content="This is a test message", role="user", session_id="s1")
        
        score = strategy.calculate_relevance(entry, "test message")
        assert score >= 0.5

    def test_calculate_relevance_partial_match(self):
        strategy = DefaultRelevanceStrategy()
        entry = HistoryEntry(content="Python programming", role="user", session_id="s1")
        
        score = strategy.calculate_relevance(entry, "java programming")
        assert score > 0.0
        assert score < 0.5

class TestHistoryOptimizationService:
    def test_should_optimize(self, mock_config, mock_context):
        service = HistoryOptimizationService(mock_config)
        
        # Não deve otimizar ainda (5 entradas < 10 max)
        assert not service.should_optimize(mock_context)
        
        # Adicionar mais entradas para estourar limite
        for i in range(10):
            entry = HistoryEntry(content=f"Extra {i}", role="user", session_id="s1")
            entry.tokens_estimated = 100
            mock_context.add_entry(entry)
            
        assert service.should_optimize(mock_context)

    def test_optimize_history(self, mock_config, mock_context):
        service = HistoryOptimizationService(mock_config)
        
        # Forçar contexto grande
        for i in range(20):
            entry = HistoryEntry(content=f"Msg {i}", role="user", session_id="s1")
            entry.tokens_estimated = 50
            mock_context.add_entry(entry)
            
        result = service.optimize_history(mock_context)
        
        assert result.entries_after < result.entries_before
        assert result.summaries_created > 0
        assert len(mock_context.recent_history) == result.entries_after

class TestHistoryManagerRefactored:
    def test_initialization(self, mock_config):
        manager = HistoryManager(mock_config)
        assert isinstance(manager.summary_factory, SummaryEntryFactory)
        assert isinstance(manager.relevance_strategy, DefaultRelevanceStrategy)
        assert isinstance(manager.optimization_service, HistoryOptimizationService)

    def test_add_entry_delegates_optimization(self, mock_config):
        manager = HistoryManager(mock_config)
        manager.optimization_service = Mock(wraps=manager.optimization_service)
        
        # Adicionar entrada que não dispara otimização
        entry = HistoryEntry(content="Test", role="user", session_id="s1")
        manager.add_entry(entry, "s1")
        
        manager.optimization_service.should_optimize.assert_called()
        
    def test_get_relevant_context_delegates_strategy(self, mock_config):
        manager = HistoryManager(mock_config)
        manager.relevance_strategy = Mock(wraps=manager.relevance_strategy)
        
        entry = HistoryEntry(content="Important context about Python", role="user", session_id="s1")
        manager.add_entry(entry, "s1")
        
        results = manager.get_relevant_context("Python", "s1")
        
        assert len(results) > 0
        manager.relevance_strategy.calculate_relevance.assert_called()

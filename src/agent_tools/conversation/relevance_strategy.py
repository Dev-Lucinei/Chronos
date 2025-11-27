from abc import ABC, abstractmethod
from datetime import datetime
from typing import List
from .models import HistoryEntry

class RelevanceStrategy(ABC):
    """
    Estratégia para calcular a relevância de entradas de histórico.
    """
    
    @abstractmethod
    def calculate_relevance(self, entry: HistoryEntry, query: str) -> float:
        """
        Calcula a relevância de uma entrada para uma consulta.
        
        Args:
            entry: Entrada do histórico
            query: Consulta de busca
            
        Returns:
            Score de relevância (0.0 a 1.0)
        """
        pass

class DefaultRelevanceStrategy(RelevanceStrategy):
    """
    Implementação padrão de cálculo de relevância.
    Considera correspondência de texto, importância da entrada e recência.
    """
    
    def calculate_relevance(self, entry: HistoryEntry, query: str) -> float:
        content_lower = entry.content.lower() if entry.content else ""
        query_lower = query.lower()
        relevance = 0.0
        
        # Correspondência direta de texto
        if query_lower in content_lower:
            relevance += 0.5
        
        # Correspondência de palavras individuais
        query_words = query_lower.split()
        content_words = content_lower.split()
        
        if query_words:
            matching_words = sum(1 for word in query_words if word in content_words)
            word_match_ratio = matching_words / len(query_words)
            relevance += word_match_ratio * 0.3
        
        # Boost para entradas importantes
        relevance += entry.importance_score * 0.2
        
        # Boost para entradas recentes
        age_hours = (datetime.now() - entry.timestamp).total_seconds() / 3600
        if age_hours < 1:
            relevance += 0.2
        elif age_hours < 6:
            relevance += 0.1
        
        # Boost para entradas com entidades relevantes
        if entry.entities:
            for entity in entry.entities:
                if query_lower in entity.name.lower() or any(query_lower in alias.lower() for alias in entity.aliases):
                    relevance += 0.3
                    break
        
        return min(1.0, relevance)

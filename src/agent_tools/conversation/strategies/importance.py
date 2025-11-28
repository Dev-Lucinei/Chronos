# Importance Calculation Strategy

"""Strategy for calculating importance of a HistoryEntry.

Extracted from HistoryEntry.calculate_importance in models.py.
"""

from datetime import datetime
from typing import Optional


class ImportanceCalculationStrategy:
    """Calculate importance score for a HistoryEntry based on content, entities, and recency."""

    @staticmethod
    def calculate(entry, context: Optional[object] = None) -> float:
        """Return importance score.

        Mirrors the original calculate_importance logic.
        """
        score = 0.5  # base score
        # Boost for commands and tool executions
        if any(
            keyword in entry.content.lower()
            for keyword in ["executando", "ferramenta", "comando", "resultado"]
        ):
            score += 0.3
        # Boost for important entities
        if entry.entities:
            entity_boost = min(0.2, len(entry.entities) * 0.05)
            score += entity_boost
        # Boost for recent interactions
        if context:
            time_diff = (datetime.now() - entry.timestamp).total_seconds()
            if time_diff < 300:  # last 5 minutes
                score += 0.2
        # Penalty for very short content
        if len(entry.content) < 20:
            score -= 0.1
        # Clamp between 0.1 and 1.0
        entry.importance_score = max(0.1, min(1.0, score))
        return entry.importance_score

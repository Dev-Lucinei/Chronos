# Entity Relevance Strategy

"""Strategy for calculating relevance of an Entity.

Extracted from Entity.calculate_relevance in models.py.
"""

from datetime import datetime
from typing import Optional


class EntityRelevanceStrategy:
    """Calculate relevance score for an Entity based on recency and frequency."""

    @staticmethod
    def calculate(entity) -> float:
        """Return relevance score.

        The logic mirrors the original calculate_relevance method.
        """
        now = datetime.now()
        time_diff = (now - entity.last_mentioned).total_seconds()
        # Recency score (exponential decay, minimum 0.1)
        recency_score = max(0.1, 1.0 / (1 + time_diff / 3600))
        # Frequency score (logarithmic, capped at 2.0)
        frequency_score = min(2.0, 1.0 + (entity.mention_count - 1) * 0.1)
        relevance = recency_score * frequency_score
        entity.relevance_score = relevance
        return relevance

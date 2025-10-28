"""Base collector interface."""

from abc import ABC, abstractmethod
from typing import List

from ..models import QueryIntent


class BaseCollector(ABC):
    """Base interface for data collectors."""

    @abstractmethod
    def collect(self, query_intent: QueryIntent) -> List:
        """Collect data based on query intent.

        Args:
            query_intent: Parsed query intent

        Returns:
            List of collected data objects
        """
        pass

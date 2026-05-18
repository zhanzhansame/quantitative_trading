from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Strategy(ABC):
    """Base class for strategies.

    A strategy receives a panel indexed by (date, symbol) and returns target
    portfolio weights with dates as index and symbols as columns.
    """

    @abstractmethod
    def generate_targets(self, data: pd.DataFrame) -> pd.DataFrame:
        """Return target weights in the range [0, 1] for long-only A-share tests."""

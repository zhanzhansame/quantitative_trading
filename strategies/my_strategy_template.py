from __future__ import annotations

import pandas as pd

from aqt.strategies.base import Strategy


class MyStrategy(Strategy):
    """Copy this file and change generate_targets to define your own strategy."""

    def __init__(self, lookback: int = 20) -> None:
        self.lookback = lookback

    def generate_targets(self, data: pd.DataFrame) -> pd.DataFrame:
        close = data["close"].unstack("symbol").sort_index()

        momentum = close / close.shift(self.lookback) - 1.0
        signal = (momentum > 0).astype(float)

        selected_count = signal.sum(axis=1).replace(0, pd.NA)
        weights = signal.div(selected_count, axis=0).fillna(0.0)
        return weights

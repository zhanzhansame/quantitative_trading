from __future__ import annotations

import pandas as pd

from aqt.strategies.base import Strategy


class DualMovingAverageStrategy(Strategy):
    """Go long when short moving average is above long moving average."""

    def __init__(self, short_window: int = 5, long_window: int = 20) -> None:
        if short_window <= 0 or long_window <= 0:
            raise ValueError("Moving average windows must be positive.")
        if short_window >= long_window:
            raise ValueError("short_window must be smaller than long_window.")
        self.short_window = short_window
        self.long_window = long_window

    def generate_targets(self, data: pd.DataFrame) -> pd.DataFrame:
        close = data["close"].unstack("symbol").sort_index()
        short_ma = close.rolling(self.short_window, min_periods=self.short_window).mean()
        long_ma = close.rolling(self.long_window, min_periods=self.long_window).mean()
        signal = (short_ma > long_ma).astype(float)

        selected_count = signal.sum(axis=1).replace(0, pd.NA)
        weights = signal.div(selected_count, axis=0).fillna(0.0)
        return weights

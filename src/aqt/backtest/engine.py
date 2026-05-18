from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from aqt.backtest.metrics import annual_return, annual_volatility, max_drawdown, sharpe_ratio
from aqt.strategies.base import Strategy


@dataclass(frozen=True)
class BacktestResult:
    equity: pd.Series
    daily_returns: pd.Series
    weights: pd.DataFrame
    target_weights: pd.DataFrame
    trades: pd.DataFrame
    metrics: dict[str, float]


class BacktestEngine:
    """Vectorized daily backtest engine.

    The engine shifts strategy targets by one trading day to avoid look-ahead
    bias: signals computed after today's close become tomorrow's holdings.
    """

    def __init__(
        self,
        initial_cash: float = 1_000_000,
        commission_rate: float = 0.0003,
        stamp_tax_rate: float = 0.001,
        slippage_rate: float = 0.0002,
        max_position_weight: float = 0.2,
    ) -> None:
        self.initial_cash = initial_cash
        self.commission_rate = commission_rate
        self.stamp_tax_rate = stamp_tax_rate
        self.slippage_rate = slippage_rate
        self.max_position_weight = max_position_weight

    def run(self, data: pd.DataFrame, strategy: Strategy) -> BacktestResult:
        close = data["close"].unstack("symbol").sort_index()
        asset_returns = close.pct_change().fillna(0.0)

        target_weights = strategy.generate_targets(data).reindex(close.index).fillna(0.0)
        target_weights = target_weights.reindex(columns=close.columns, fill_value=0.0)
        target_weights = target_weights.clip(lower=0.0, upper=self.max_position_weight)

        gross_exposure = target_weights.sum(axis=1)
        target_weights = target_weights.div(gross_exposure.where(gross_exposure > 1.0, 1.0), axis=0)

        weights = target_weights.shift(1).fillna(0.0)
        gross_returns = (weights * asset_returns).sum(axis=1)

        turnover = weights.diff().abs().sum(axis=1).fillna(weights.abs().sum(axis=1))
        sells = weights.diff().clip(upper=0.0).abs().sum(axis=1).fillna(0.0)
        trading_cost = turnover * (self.commission_rate + self.slippage_rate) + sells * self.stamp_tax_rate

        net_returns = gross_returns - trading_cost
        equity = (1.0 + net_returns).cumprod() * self.initial_cash

        trades = pd.DataFrame(
            {
                "turnover": turnover,
                "sell_weight": sells,
                "trading_cost": trading_cost,
            }
        )
        metrics = {
            "total_return": float(equity.iloc[-1] / self.initial_cash - 1.0),
            "annual_return": annual_return(equity),
            "annual_volatility": annual_volatility(net_returns),
            "sharpe": sharpe_ratio(net_returns),
            "max_drawdown": max_drawdown(equity),
        }

        return BacktestResult(
            equity=equity,
            daily_returns=net_returns,
            weights=weights,
            target_weights=target_weights,
            trades=trades,
            metrics=metrics,
        )

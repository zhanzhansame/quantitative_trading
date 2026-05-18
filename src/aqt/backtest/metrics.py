from __future__ import annotations

import numpy as np
import pandas as pd


def max_drawdown(equity: pd.Series) -> float:
    running_max = equity.cummax()
    drawdown = equity / running_max - 1.0
    return float(drawdown.min())


def annual_return(equity: pd.Series, trading_days: int = 252) -> float:
    if len(equity) < 2:
        return 0.0
    total_return = equity.iloc[-1] / equity.iloc[0] - 1.0
    years = max((len(equity) - 1) / trading_days, 1 / trading_days)
    return float((1.0 + total_return) ** (1.0 / years) - 1.0)


def annual_volatility(returns: pd.Series, trading_days: int = 252) -> float:
    if returns.std(ddof=0) == 0 or returns.empty:
        return 0.0
    return float(returns.std(ddof=0) * np.sqrt(trading_days))


def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, trading_days: int = 252) -> float:
    vol = annual_volatility(returns, trading_days)
    if vol == 0:
        return 0.0
    excess = returns.mean() * trading_days - risk_free_rate
    return float(excess / vol)

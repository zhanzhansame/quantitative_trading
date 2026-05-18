# A 股量化交易项目骨架

这是一个面向 A 股的 Python 量化研究项目骨架。当前版本重点覆盖“数据读取 -> 策略生成仓位 -> 回测撮合近似 -> 绩效评估”这条闭环，后续可以继续扩展到实时行情、券商接口、风控和自动交易。

> 重要提醒：量化系统只能帮助你更系统地验证交易假设，不能保证收益。A 股有 T+1、涨跌停、停牌、印花税、最小交易单位、复权、幸存者偏差等细节，实盘前必须逐项处理。

## 参考的成熟框架思想

- Backtrader：强调可复用策略、指标、分析器，把交易基础设施和策略逻辑分开。官方文档称其目标是让用户专注于策略、指标和分析器，而不是基础设施。
- vn.py：国内生态更贴近实盘交易，核心是事件驱动引擎和网关分层，便于连接不同交易接口。
- Microsoft Qlib：适合中高阶研究，强调数据、特征、模型、回测、执行的完整研究链路，并支持机器学习量化流程。
- Zipline/Zipline Reloaded：事件驱动回测思路经典，适合学习“策略函数 + 历史数据 + 组合绩效”的工程组织方式。

本项目没有直接复制这些框架，而是先实现一个更轻量、便于你理解和改造的版本。

## 目录结构

```text
.
├── config/example.yml                 # 回测配置
├── data/sample_ashare_daily.csv        # 示例日线数据
├── src/aqt/
│   ├── data/csv_loader.py              # 数据读取层
│   ├── strategies/base.py              # 策略抽象接口
│   ├── strategies/dual_ma.py           # 双均线示例策略
│   ├── backtest/engine.py              # 回测引擎
│   ├── backtest/metrics.py             # 绩效指标
│   └── cli.py                          # 命令行入口
└── strategies/my_strategy_template.py  # 你自定义策略的模板
```

## 量化程序的核心原理

1. 数据层读取行情  
   `load_ohlcv_csv` 把 CSV 转成 `(date, symbol)` 索引的面板数据，至少包含 `open/high/low/close/volume`。真实项目里可以替换成 AkShare、Tushare、聚宽导出数据或你自己的数据库。

2. 策略层只输出目标仓位  
   策略不直接下单，而是返回一个 DataFrame：行是日期，列是股票代码，值是目标权重。例如 `000001.SZ = 0.2` 表示希望组合 20% 仓位买入平安银行。

3. 回测层统一处理交易规则  
   引擎会把今天收盘后算出的目标仓位延迟到下一个交易日生效，避免未来函数。它还会计算换手率、手续费、滑点、卖出印花税、每日收益和净值曲线。

4. 绩效层输出评价指标  
   当前包含总收益、年化收益、年化波动、夏普比率和最大回撤。后续可以加入 Alpha/Beta、信息比率、胜率、月度收益、行业暴露等。

## 快速运行

```bash
pip install -r requirements.txt
pip install -e .
python -m aqt.cli --config config/example.yml
```

你会看到类似下面的输出：

```text
Backtest metrics
total_return: ...
annual_return: ...
annual_volatility: ...
sharpe: ...
max_drawdown: ...
```

## 如何自定义策略

策略只需要继承 `Strategy` 并实现 `generate_targets`：

```python
from __future__ import annotations

import pandas as pd

from aqt.strategies.base import Strategy


class MyStrategy(Strategy):
    def __init__(self, lookback: int = 20) -> None:
        self.lookback = lookback

    def generate_targets(self, data: pd.DataFrame) -> pd.DataFrame:
        close = data["close"].unstack("symbol").sort_index()
        momentum = close / close.shift(self.lookback) - 1.0
        signal = (momentum > 0).astype(float)
        count = signal.sum(axis=1).replace(0, pd.NA)
        return signal.div(count, axis=0).fillna(0.0)
```

然后在 `config/example.yml` 中改成：

```yaml
strategy:
  class: strategies.my_strategy_template:MyStrategy
  params:
    lookback: 20
```

## 建议的下一步扩展

- 数据：接入 AkShare/Tushare，保存成本地 Parquet，统一复权和交易日历。
- A 股交易规则：加入 T+1 卖出限制、涨跌停不可成交、停牌不可成交、100 股整数手。
- 股票池：沪深 300、中证 500、自定义行业池、剔除 ST/退市/上市未满 N 天股票。
- 风控：单票上限、行业上限、最大回撤降仓、波动率目标、黑名单。
- 研究：因子 IC、分层回测、参数网格搜索、样本内/样本外切分。
- 实盘：把 `target_weights` 转为订单，再接 vn.py、券商 QMT/PTA/Ptrade 等交易接口。

## 当前设计边界

这个骨架适合先做日频中低频策略研究。高频、盘口、融资融券、期权和复杂组合优化不建议直接在这个最小骨架上硬堆，应先升级事件引擎、撮合模型和数据存储。

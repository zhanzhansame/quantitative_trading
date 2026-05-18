from __future__ import annotations

import argparse
from pathlib import Path

from aqt.backtest import BacktestEngine
from aqt.data import load_ohlcv_csv
from aqt.utils import load_object


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run an A-share strategy backtest.")
    parser.add_argument("--config", default="config/example.yml", help="Path to a YAML config file.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        import yaml
    except ModuleNotFoundError as exc:
        raise SystemExit("Missing dependency: pyyaml. Run `pip install -e .` first.") from exc

    config = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))

    data_config = config["data"]
    data = load_ohlcv_csv(
        data_config["csv_path"],
        start=data_config.get("start"),
        end=data_config.get("end"),
        symbols=data_config.get("symbols"),
    )

    strategy_config = config["strategy"]
    strategy_cls = load_object(strategy_config["class"])
    strategy = strategy_cls(**strategy_config.get("params", {}))

    engine = BacktestEngine(**config.get("backtest", {}))
    result = engine.run(data, strategy)

    print("Backtest metrics")
    for key, value in result.metrics.items():
        print(f"{key}: {value:.4f}")
    print("\nEquity tail")
    print(result.equity.tail().to_string())


if __name__ == "__main__":
    main()

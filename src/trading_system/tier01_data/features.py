from __future__ import annotations

import numpy as np

from trading_system.tier01_data.aggregation import CandleAggregator
from trading_system.tier01_data.connectors import Tick


class FeatureEngineer:
    def __init__(self, window: int = 120):
        self.window = window
        self.prices: list[float] = []
        self.spreads: list[float] = []
        self.volumes: list[float] = []

    def update(self, tick: Tick, candles: CandleAggregator) -> dict[str, float]:
        spread = tick.ask - tick.bid
        self.prices.append(tick.last)
        self.spreads.append(spread)
        self.volumes.append(tick.volume)
        self.prices = self.prices[-self.window :]
        self.spreads = self.spreads[-self.window :]
        self.volumes = self.volumes[-self.window :]

        returns = np.diff(np.array(self.prices)) if len(self.prices) > 1 else np.array([0.0])
        atr = np.mean([abs(c.high - c.low) for c in list(candles.history)[-14:]]) if candles.history else 0.0
        slope = float(np.polyfit(np.arange(len(self.prices)), self.prices, 1)[0]) if len(self.prices) > 3 else 0.0
        accel = float(np.diff(returns)[-1]) if len(returns) > 2 else 0.0

        return {
            "realized_vol": float(np.std(returns)) if len(returns) > 1 else 0.0,
            "atr": float(atr),
            "momentum_return": float(returns[-1]) if len(returns) else 0.0,
            "slope": slope,
            "acceleration": accel,
            "spread_mean": float(np.mean(self.spreads)),
            "spread_std": float(np.std(self.spreads)),
            "volume_flow": float(np.mean(self.volumes)),
        }

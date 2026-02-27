from __future__ import annotations

import numpy as np


class RelationalFeatureBuilder:
    def __init__(self, symbols: list[str], window: int = 60):
        self.symbols = symbols
        self.window = window
        self.series: dict[str, list[float]] = {s: [] for s in symbols}

    def update(self, prices: dict[str, float]) -> dict[str, float]:
        for sym, px in prices.items():
            self.series[sym].append(px)
            self.series[sym] = self.series[sym][-self.window :]
        values = [self.series[s] for s in self.symbols if len(self.series[s]) > 5]
        if len(values) < 2:
            return {"cross_corr": 0.0, "spread_ref": 0.0, "co_move": 0.0}
        a = np.array(values[0])
        b = np.array(values[1])
        n = min(len(a), len(b))
        a, b = a[-n:], b[-n:]
        return {
            "cross_corr": float(np.corrcoef(a, b)[0, 1]) if n > 2 else 0.0,
            "spread_ref": float(a[-1] - b[-1]),
            "co_move": float(np.mean(np.sign(np.diff(a)) == np.sign(np.diff(b)))) if n > 3 else 0.0,
        }

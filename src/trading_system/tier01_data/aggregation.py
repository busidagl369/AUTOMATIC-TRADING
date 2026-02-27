from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from trading_system.tier01_data.connectors import Tick


@dataclass
class Candle:
    open: float
    high: float
    low: float
    close: float
    volume: float


class CandleAggregator:
    def __init__(self, maxlen: int = 500):
        self._ticks: list[Tick] = []
        self.history: deque[Candle] = deque(maxlen=maxlen)

    def update(self, tick: Tick) -> Candle:
        self._ticks.append(tick)
        prices = [t.last for t in self._ticks]
        candle = Candle(
            open=prices[0],
            high=max(prices),
            low=min(prices),
            close=prices[-1],
            volume=sum(t.volume for t in self._ticks),
        )
        self.history.append(candle)
        if len(self._ticks) >= 60:
            self._ticks = []
        return candle

from __future__ import annotations

import asyncio
import random
from dataclasses import dataclass


@dataclass
class Tick:
    timestamp: float
    bid: float
    ask: float
    last: float
    volume: float


@dataclass
class OrderBookSnapshot:
    timestamp: float
    bids: list[tuple[float, float]]
    asks: list[tuple[float, float]]


class ResilientMarketConnector:
    """Generic resilient connector with auto-reconnect semantics."""

    def __init__(self, symbol: str, seed_price: float = 1.1):
        self.symbol = symbol
        self.connected = False
        self._price = seed_price

    async def connect(self) -> None:
        self.connected = True

    async def reconnect(self) -> None:
        await asyncio.sleep(0.05)
        self.connected = True

    async def read_tick(self) -> Tick:
        if not self.connected:
            await self.reconnect()
        move = random.uniform(-0.00025, 0.00025)
        self._price += move
        spread = max(0.00005, abs(random.gauss(0.00012, 0.00002)))
        return Tick(
            timestamp=asyncio.get_event_loop().time(),
            bid=self._price - spread / 2,
            ask=self._price + spread / 2,
            last=self._price,
            volume=random.uniform(0.2, 3.0),
        )

    async def read_order_book(self, levels: int = 10) -> OrderBookSnapshot:
        if not self.connected:
            await self.reconnect()
        step = 0.00005
        bids = [(self._price - (i + 1) * step, random.uniform(1, 15)) for i in range(levels)]
        asks = [(self._price + (i + 1) * step, random.uniform(1, 15)) for i in range(levels)]
        return OrderBookSnapshot(timestamp=asyncio.get_event_loop().time(), bids=bids, asks=asks)

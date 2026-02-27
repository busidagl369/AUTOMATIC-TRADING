from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from trading_system.common.config import SystemConfig
from trading_system.common.logging_utils import get_logger
from trading_system.common.schemas import CandleState, MarketFeaturePacket, TickState
from trading_system.tier01_data.aggregation import CandleAggregator
from trading_system.tier01_data.connectors import ResilientMarketConnector
from trading_system.tier01_data.events import EventAligner
from trading_system.tier01_data.features import FeatureEngineer
from trading_system.tier01_data.microstructure import MicrostructureProcessor
from trading_system.tier01_data.relational import RelationalFeatureBuilder


class DataEngine:
    def __init__(self, config: SystemConfig):
        self.config = config
        self.logger = get_logger("tier01")
        self.connectors = {s: ResilientMarketConnector(s, 1.1 + i * 0.02) for i, s in enumerate(config.symbols)}
        self.aggregators = {s: CandleAggregator() for s in config.symbols}
        self.features = {s: FeatureEngineer(config.feature_window) for s in config.symbols}
        self.micro = MicrostructureProcessor(config.micro_depth_levels)
        self.relational = RelationalFeatureBuilder(config.related_symbols)
        self.events = EventAligner()

    async def initialize(self) -> None:
        for c in self.connectors.values():
            await c.connect()

    async def cycle_symbol(self, symbol: str) -> MarketFeaturePacket:
        conn = self.connectors[symbol]
        tick = await conn.read_tick()
        book = await conn.read_order_book(self.config.micro_depth_levels)
        candle = self.aggregators[symbol].update(tick)
        feats = self.features[symbol].update(tick, self.aggregators[symbol])
        micro = self.micro.build_tensor(book)
        related_prices = {sym: 100 + i + tick.last * 10 for i, sym in enumerate(self.config.related_symbols)}
        relational = self.relational.update(related_prices)
        event_flags = self.events.features()

        packet = MarketFeaturePacket(
            timestamp=datetime.now(tz=timezone.utc).isoformat(),
            symbol=symbol,
            tick=TickState(bid=tick.bid, ask=tick.ask, last=tick.last, volume=tick.volume, spread=tick.ask - tick.bid),
            candles=CandleState(open=candle.open, high=candle.high, low=candle.low, close=candle.close, volume=candle.volume),
            features=feats,
            microstructure=micro,
            relational=relational,
            event_flags=event_flags,
        )
        return packet

    async def run_once(self) -> list[MarketFeaturePacket]:
        packets = [await self.cycle_symbol(symbol) for symbol in self.config.symbols]
        return packets

    async def stream(self, callback, interval_s: float = 1.0) -> None:
        await self.initialize()
        while True:
            try:
                packets = await self.run_once()
                for p in packets:
                    callback(p.model_dump())
            except Exception as exc:  # noqa: BLE001
                self.logger.error(f"data_engine_cycle_error: {exc}")
            await asyncio.sleep(interval_s)

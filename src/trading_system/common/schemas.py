from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


def utc_now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat()


class TickState(BaseModel):
    bid: float
    ask: float
    last: float
    volume: float = 0.0
    spread: float


class CandleState(BaseModel):
    timeframe: Literal["1m"] = "1m"
    open: float
    high: float
    low: float
    close: float
    volume: float


class MarketFeaturePacket(BaseModel):
    timestamp: str = Field(default_factory=utc_now_iso)
    symbol: str
    tick: TickState
    candles: CandleState
    features: dict[str, float]
    microstructure: dict[str, list[float] | list[list[float]] | float]
    relational: dict[str, float]
    event_flags: dict[str, float | int | bool]


class PredictionPacket(BaseModel):
    prediction_id: str
    timestamp: str = Field(default_factory=utc_now_iso)
    symbol: str
    direction: Literal["up", "down", "flat"]
    probability: float
    confidence: float
    expected_move: float
    regime: Literal["trending", "pullback", "mean_reverting", "breakout", "neutral"]
    action_bias: Literal["trend", "mean_reversion", "breakout", "neutral"]
    return_distribution: dict[str, float]


class LadderOrder(BaseModel):
    price: float
    volume: float
    type: Literal["buy_limit", "sell_limit"]
    ladder_index: int


class TradePlanPacket(BaseModel):
    prediction_id: str
    ladder_direction: Literal["long", "short", "flat"]
    ladder_orders: list[LadderOrder]
    regime: Literal["trending", "pullback", "mean_reverting", "breakout", "neutral"]
    spacing: float
    timestamp: str = Field(default_factory=utc_now_iso)


class ExecutionStatePacket(BaseModel):
    prediction_id: str
    open_orders: list[dict]
    filled_orders: list[dict]
    positions: list[dict]
    pnl: float
    peak_pnl: float
    timestamp: str = Field(default_factory=utc_now_iso)
    errors: list[str] = Field(default_factory=list)


class ExitStatePacket(BaseModel):
    position_id: str
    prediction_id: str
    ladder_index: int
    peak_profit: float
    current_profit: float
    threshold: float
    exit_triggered: bool
    timestamp: str = Field(default_factory=utc_now_iso)
    closed_positions: list[str] = Field(default_factory=list)

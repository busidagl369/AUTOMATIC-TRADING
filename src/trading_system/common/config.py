from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SystemConfig:
    symbols: list[str] = field(default_factory=lambda: ["EURUSD", "GBPUSD"])
    related_symbols: list[str] = field(default_factory=lambda: ["DXY", "SPX500"])
    feature_window: int = 120
    micro_depth_levels: int = 10
    planner_min_confidence: float = 0.58
    planner_min_probability: float = 0.57
    max_spread: float = 0.0004
    max_slippage: float = 0.0002

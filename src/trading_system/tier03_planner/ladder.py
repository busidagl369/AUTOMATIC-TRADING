from __future__ import annotations

import numpy as np

from trading_system.common.schemas import LadderOrder
from trading_system.tier03_planner.path_model import PathEnvelope


class LadderGenerator:
    def generate(
        self,
        envelope: PathEnvelope,
        direction: str,
        spacing: float,
        confidence: float,
        distribution: dict[str, float],
        base_volume: float = 0.1,
    ) -> list[LadderOrder]:
        if direction == "flat":
            return []
        lo, hi = sorted([envelope.lower, envelope.upper])
        n_orders = max(3, min(12, int(4 + confidence * 8)))
        prices = np.linspace(lo, hi, n_orders)
        center = distribution.get("p50", 0.0)
        probs = np.exp(-np.abs(prices - (envelope.mid + center * 0.1)) / (spacing + 1e-9))
        probs = probs / probs.sum()

        order_type = "buy_limit" if direction == "up" else "sell_limit"
        orders = []
        for i, p in enumerate(prices):
            vol = base_volume * (0.5 + confidence) * (0.7 + probs[i])
            orders.append(LadderOrder(price=float(round(p, 5)), volume=float(round(vol, 3)), type=order_type, ladder_index=i))
        return orders

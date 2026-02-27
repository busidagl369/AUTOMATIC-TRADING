from __future__ import annotations

import numpy as np

from trading_system.tier01_data.connectors import OrderBookSnapshot


class MicrostructureProcessor:
    def __init__(self, depth_levels: int = 10):
        self.depth_levels = depth_levels

    def build_tensor(self, book: OrderBookSnapshot) -> dict:
        bids = np.array(book.bids[: self.depth_levels])
        asks = np.array(book.asks[: self.depth_levels])
        bid_vol = bids[:, 1].sum() if len(bids) else 0.0
        ask_vol = asks[:, 1].sum() if len(asks) else 0.0
        imbalance = float((bid_vol - ask_vol) / (bid_vol + ask_vol + 1e-9))
        tensor = np.stack([bids[:, 0], bids[:, 1], asks[:, 0], asks[:, 1]], axis=1)
        norm = (tensor - tensor.mean(axis=0)) / (tensor.std(axis=0) + 1e-9)
        return {
            "imbalance": imbalance,
            "liquidity_density": float((bid_vol + ask_vol) / (2 * self.depth_levels)),
            "tensor": norm.tolist(),
        }

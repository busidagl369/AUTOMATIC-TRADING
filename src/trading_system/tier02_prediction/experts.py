from __future__ import annotations

import numpy as np

from trading_system.common.schemas import MarketFeaturePacket


class MicrostructureExpert:
    def infer(self, packet: MarketFeaturePacket) -> np.ndarray:
        imbalance = float(packet.microstructure.get("imbalance", 0.0))
        liq = float(packet.microstructure.get("liquidity_density", 0.0))
        return np.array([imbalance, np.tanh(liq / 20)])


class MacroTechnicalExpert:
    def infer(self, packet: MarketFeaturePacket) -> np.ndarray:
        f = packet.features
        return np.array([
            f.get("momentum_return", 0.0) * 10000,
            f.get("slope", 0.0) * 100000,
            -f.get("spread_mean", 0.0) * 5000,
        ])


class SentimentExpert:
    def infer(self, packet: MarketFeaturePacket) -> np.ndarray:
        sev = float(packet.event_flags.get("event_severity", 0))
        mins = float(packet.event_flags.get("minutes_to_event", 1e6))
        event_pressure = (sev / 3) * np.exp(-max(mins, 0) / 60)
        return np.array([-event_pressure, event_pressure])


class RelationalExpert:
    def infer(self, packet: MarketFeaturePacket) -> np.ndarray:
        r = packet.relational
        return np.array([r.get("cross_corr", 0.0), r.get("co_move", 0.0), -abs(r.get("spread_ref", 0.0)) / 100])

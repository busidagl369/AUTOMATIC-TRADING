from __future__ import annotations

import hashlib
import math
from datetime import datetime, timezone

import numpy as np

from trading_system.common.schemas import MarketFeaturePacket, PredictionPacket
from trading_system.tier02_prediction.experts import (
    MacroTechnicalExpert,
    MicrostructureExpert,
    RelationalExpert,
    SentimentExpert,
)
from trading_system.tier02_prediction.fusion import TemporalFusion
from trading_system.tier02_prediction.regime import RegimeClassifier


class PredictionEngine:
    def __init__(self):
        self.micro = MicrostructureExpert()
        self.macro = MacroTechnicalExpert()
        self.sentiment = SentimentExpert()
        self.rel = RelationalExpert()
        self.fusion = TemporalFusion()
        self.regime = RegimeClassifier()

    @staticmethod
    def _sigmoid(x: float) -> float:
        return 1 / (1 + math.exp(-x))

    def _prediction_id(self, packet: MarketFeaturePacket) -> str:
        raw = f"{packet.symbol}-{packet.timestamp}-{packet.tick.last:.5f}"
        return hashlib.sha1(raw.encode()).hexdigest()[:16]

    def infer(self, packet: MarketFeaturePacket, max_iter: int = 3) -> PredictionPacket:
        micro_v = self.micro.infer(packet)
        macro_v = self.macro.infer(packet)
        sent_v = self.sentiment.infer(packet)
        rel_v = self.rel.infer(packet)

        weights = np.array([0.30, 0.35, 0.15, 0.20])
        vectors = [micro_v.mean(), macro_v.mean(), sent_v.mean(), rel_v.mean()]
        disagreement = float(np.std(vectors))

        score = float(np.dot(weights, vectors))
        for _ in range(max_iter):
            conf = self._sigmoid(abs(score) * 2 - disagreement)
            weights = weights * (1 + conf - disagreement)
            weights = weights / weights.sum()
            score = float(np.dot(weights, vectors))

        fused = self.fusion.update(np.array([score, disagreement, float(packet.features.get("realized_vol", 0.0))]))
        regime = self.regime.classify(fused)
        probability = self._sigmoid(score)
        direction = "up" if probability > 0.54 else "down" if probability < 0.46 else "flat"
        expected_move = abs(score) * max(packet.features.get("atr", 0.0), 1e-5)

        # physics-aware clamp
        plausible_bound = max(2.5 * packet.features.get("realized_vol", 0.0), 1e-5)
        if expected_move > plausible_bound:
            expected_move = plausible_bound
            confidence = max(0.2, 1 - (expected_move / (plausible_bound + 1e-9)))
        else:
            confidence = self._sigmoid((1 - disagreement) + abs(score))

        action_bias = "neutral"
        if regime in {"trending", "pullback"}:
            action_bias = "trend"
        elif regime == "mean_reverting":
            action_bias = "mean_reversion"
        elif regime == "breakout":
            action_bias = "breakout"

        dist = {
            "p10": -expected_move * 0.8,
            "p50": expected_move * (1 if direction == "up" else -1 if direction == "down" else 0),
            "p90": expected_move * 1.2,
        }

        return PredictionPacket(
            prediction_id=self._prediction_id(packet),
            timestamp=datetime.now(tz=timezone.utc).isoformat(),
            symbol=packet.symbol,
            direction=direction,
            probability=float(probability),
            confidence=float(confidence),
            expected_move=float(expected_move),
            regime=regime,
            action_bias=action_bias,
            return_distribution=dist,
        )

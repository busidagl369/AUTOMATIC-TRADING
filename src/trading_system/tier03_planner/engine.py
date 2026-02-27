from __future__ import annotations

from trading_system.common.config import SystemConfig
from trading_system.common.schemas import MarketFeaturePacket, PredictionPacket, TradePlanPacket
from trading_system.tier03_planner.ladder import LadderGenerator
from trading_system.tier03_planner.path_model import PredictedPathModel


class TradePlanner:
    def __init__(self, config: SystemConfig):
        self.config = config
        self.path_model = PredictedPathModel()
        self.ladder = LadderGenerator()
        self.active_prediction_id: str | None = None

    def _should_activate(self, prediction: PredictionPacket) -> bool:
        return (
            prediction.confidence >= self.config.planner_min_confidence
            and prediction.probability >= self.config.planner_min_probability
            and prediction.action_bias != "neutral"
            and prediction.regime != "neutral"
            and prediction.direction != "flat"
        )

    def build_plan(self, prediction: PredictionPacket, market: MarketFeaturePacket) -> TradePlanPacket:
        if not self._should_activate(prediction):
            return TradePlanPacket(
                prediction_id=prediction.prediction_id,
                ladder_direction="flat",
                ladder_orders=[],
                regime="neutral",
                spacing=float(market.features.get("spread_mean", 0.0002)),
            )

        envelope = self.path_model.build(
            price=market.tick.last,
            expected_move=prediction.expected_move,
            direction=prediction.direction,
            vol=market.features.get("realized_vol", 0.0002),
        )
        spacing = max(market.features.get("spread_mean", 0.0001), market.features.get("realized_vol", 0.0001))
        orders = self.ladder.generate(
            envelope,
            prediction.direction,
            spacing,
            prediction.confidence,
            prediction.return_distribution,
        )
        ladder_direction = "long" if prediction.direction == "up" else "short"
        self.active_prediction_id = prediction.prediction_id
        return TradePlanPacket(
            prediction_id=prediction.prediction_id,
            ladder_direction=ladder_direction,
            ladder_orders=orders,
            regime=prediction.regime,
            spacing=spacing,
        )

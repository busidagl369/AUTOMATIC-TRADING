import asyncio

from trading_system.common.config import SystemConfig
from trading_system.tier01_data.engine import DataEngine
from trading_system.tier02_prediction.engine import PredictionEngine
from trading_system.tier03_planner.engine import TradePlanner


def test_trade_planner_generates_orders_or_flat():
    cfg = SystemConfig(symbols=["EURUSD"])
    de = DataEngine(cfg)
    pe = PredictionEngine()
    planner = TradePlanner(cfg)

    async def _run():
        await de.initialize()
        market = (await de.run_once())[0]
        pred = pe.infer(market)
        plan = planner.build_plan(pred, market)
        assert plan.prediction_id == pred.prediction_id
        if plan.ladder_direction != "flat":
            assert len(plan.ladder_orders) >= 3

    asyncio.run(_run())

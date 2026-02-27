import asyncio

from trading_system.common.config import SystemConfig
from trading_system.tier01_data.engine import DataEngine
from trading_system.tier02_prediction.engine import PredictionEngine


def test_prediction_engine_output_schema():
    de = DataEngine(SystemConfig(symbols=["EURUSD"]))
    pe = PredictionEngine()

    async def _run():
        await de.initialize()
        market = (await de.run_once())[0]
        pred = pe.infer(market)
        assert pred.direction in {"up", "down", "flat"}
        assert 0 <= pred.probability <= 1
        assert pred.regime in {"trending", "pullback", "mean_reverting", "breakout", "neutral"}

    asyncio.run(_run())

import asyncio

from trading_system.common.config import SystemConfig
from trading_system.tier01_data.engine import DataEngine


def test_data_engine_packets():
    engine = DataEngine(SystemConfig(symbols=["EURUSD"]))

    async def _run():
        await engine.initialize()
        packets = await engine.run_once()
        assert len(packets) == 1
        pkt = packets[0]
        assert pkt.symbol == "EURUSD"
        assert "realized_vol" in pkt.features
        assert "tensor" in pkt.microstructure

    asyncio.run(_run())

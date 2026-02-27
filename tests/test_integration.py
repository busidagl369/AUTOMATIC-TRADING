import asyncio

from trading_system.integration.simulation import run_simulation


def test_end_to_end_simulation():
    result = asyncio.run(run_simulation(5))
    assert "prediction" in result
    assert "execution" in result
    assert isinstance(result["exit"], list)

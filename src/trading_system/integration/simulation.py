from __future__ import annotations

import asyncio

from trading_system.common.config import SystemConfig
from trading_system.tier01_data.engine import DataEngine
from trading_system.tier02_prediction.engine import PredictionEngine
from trading_system.tier03_planner.engine import TradePlanner
from trading_system.tier04_execution.bridge import ExecutionBridge
from trading_system.tier05_ratchet.engine import RatchetExitManager


async def run_simulation(cycles: int = 20) -> dict:
    cfg = SystemConfig()
    data = DataEngine(cfg)
    pred = PredictionEngine()
    planner = TradePlanner(cfg)
    exec_engine = ExecutionBridge()
    ratchet = RatchetExitManager()

    await data.initialize()
    latest = {}
    for _ in range(cycles):
        packets = await data.run_once()
        for market in packets:
            p = pred.infer(market)
            plan = planner.build_plan(p, market)
            exec_engine.sync_plan(plan)
            state = exec_engine.on_tick(market.tick.last)
            exit_states = ratchet.process(state, p)
            latest = {
                "market": market.model_dump(),
                "prediction": p.model_dump(),
                "plan": plan.model_dump(),
                "execution": state.model_dump(),
                "exit": [x.model_dump() for x in exit_states],
            }
        await asyncio.sleep(0.01)
    return latest


if __name__ == "__main__":
    result = asyncio.run(run_simulation())
    print({k: (v if k != "exit" else len(v)) for k, v in result.items()})

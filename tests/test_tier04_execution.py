from trading_system.common.schemas import LadderOrder, TradePlanPacket
from trading_system.tier04_execution.bridge import ExecutionBridge


def test_execution_sync_and_tick_fill():
    bridge = ExecutionBridge()
    plan = TradePlanPacket(
        prediction_id="abc",
        ladder_direction="long",
        ladder_orders=[
            LadderOrder(price=1.0, volume=0.1, type="buy_limit", ladder_index=0),
            LadderOrder(price=0.99, volume=0.1, type="buy_limit", ladder_index=1),
        ],
        regime="trending",
        spacing=0.001,
    )
    bridge.sync_plan(plan)
    state = bridge.on_tick(0.995)
    assert state.prediction_id == "abc"
    assert len(state.filled_orders) >= 1

from trading_system.common.schemas import ExecutionStatePacket, PredictionPacket
from trading_system.tier05_ratchet.engine import RatchetExitManager


def test_ratchet_emits_exit_states():
    manager = RatchetExitManager()
    prediction = PredictionPacket(
        prediction_id="p1",
        symbol="EURUSD",
        direction="up",
        probability=0.7,
        confidence=0.8,
        expected_move=0.001,
        regime="trending",
        action_bias="trend",
        return_distribution={"p10": -0.0002, "p50": 0.0006, "p90": 0.0012},
    )
    execution = ExecutionStatePacket(
        prediction_id="p1",
        open_orders=[],
        filled_orders=[],
        positions=[{"ladder_index": 1, "type": "buy_limit"}],
        pnl=10.0,
        peak_pnl=10.0,
    )
    out = manager.process(execution, prediction)
    assert len(out) == 1
    assert out[0].prediction_id == "p1"

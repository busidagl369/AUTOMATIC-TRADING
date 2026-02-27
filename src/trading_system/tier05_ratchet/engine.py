from __future__ import annotations

from collections import defaultdict, deque

from trading_system.common.schemas import ExecutionStatePacket, ExitStatePacket, PredictionPacket


class RatchetExitManager:
    def __init__(self):
        self.peak_profit_by_position: dict[str, float] = defaultdict(float)
        self.retrace_windows: dict[str, deque[float]] = defaultdict(lambda: deque(maxlen=3))
        self.daily_loss_limit = -500.0
        self.consecutive_losses = 0

    def _threshold(self, prediction: PredictionPacket, ladder_index: int) -> float:
        base = 0.35 if prediction.regime in {"trending", "pullback"} else 0.2
        if prediction.confidence < 0.6:
            base *= 0.7
        if ladder_index >= 6:
            base *= 0.75
        return base

    def process(self, execution: ExecutionStatePacket, prediction: PredictionPacket) -> list[ExitStatePacket]:
        states: list[ExitStatePacket] = []
        for p in execution.positions:
            pid = f"{prediction.prediction_id}:{p['ladder_index']}:{p['type']}"
            current_profit = (execution.pnl / max(len(execution.positions), 1))
            self.peak_profit_by_position[pid] = max(self.peak_profit_by_position[pid], current_profit)
            peak = self.peak_profit_by_position[pid]
            th = self._threshold(prediction, p["ladder_index"])

            retrace = 0.0 if peak <= 0 else max(0.0, (peak - current_profit) / peak)
            window = self.retrace_windows[pid]
            window.append(retrace)
            sustained = len(window) == window.maxlen and all(r > th for r in window)

            align_break = prediction.direction == "flat" or prediction.action_bias == "neutral"
            exit_triggered = sustained or align_break
            closed = [pid] if exit_triggered else []
            states.append(
                ExitStatePacket(
                    position_id=pid,
                    prediction_id=prediction.prediction_id,
                    ladder_index=p["ladder_index"],
                    peak_profit=float(peak),
                    current_profit=float(current_profit),
                    threshold=float(th),
                    exit_triggered=exit_triggered,
                    closed_positions=closed,
                )
            )
        return states

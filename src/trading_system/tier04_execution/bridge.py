from __future__ import annotations

from trading_system.common.schemas import ExecutionStatePacket, TradePlanPacket


class ExecutionBridge:
    """Python-side execution simulator/bridge for MT5 EA integration tests."""

    def __init__(self):
        self.active_prediction_id: str | None = None
        self.pending_orders: list[dict] = []
        self.filled_orders: list[dict] = []
        self.positions: list[dict] = []
        self.peak_pnl = 0.0

    def sync_plan(self, plan: TradePlanPacket) -> None:
        if self.active_prediction_id and self.active_prediction_id != plan.prediction_id:
            self.pending_orders.clear()
        self.active_prediction_id = plan.prediction_id
        self.pending_orders = [o.model_dump() for o in plan.ladder_orders]

    def on_tick(self, price: float) -> ExecutionStatePacket:
        newly_filled = []
        remain = []
        for o in self.pending_orders:
            if (o["type"] == "buy_limit" and price <= o["price"]) or (o["type"] == "sell_limit" and price >= o["price"]):
                fill = {**o, "fill_price": price}
                newly_filled.append(fill)
                self.positions.append(fill)
            else:
                remain.append(o)
        self.pending_orders = remain
        self.filled_orders.extend(newly_filled)

        pnl = sum((price - p["fill_price"]) * (1 if p["type"] == "buy_limit" else -1) * p["volume"] * 10000 for p in self.positions)
        self.peak_pnl = max(self.peak_pnl, pnl)
        return ExecutionStatePacket(
            prediction_id=self.active_prediction_id or "none",
            open_orders=self.pending_orders,
            filled_orders=newly_filled,
            positions=self.positions,
            pnl=float(pnl),
            peak_pnl=float(self.peak_pnl),
        )

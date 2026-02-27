from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PathEnvelope:
    lower: float
    mid: float
    upper: float


class PredictedPathModel:
    def build(self, price: float, expected_move: float, direction: str, vol: float) -> PathEnvelope:
        signed = expected_move if direction == "up" else -expected_move if direction == "down" else 0.0
        mid = price + signed
        band = max(vol * 2, abs(expected_move) * 0.35)
        return PathEnvelope(lower=mid - band, mid=mid, upper=mid + band)

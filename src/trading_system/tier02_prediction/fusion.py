from __future__ import annotations

import numpy as np


class TemporalFusion:
    def __init__(self, window: int = 12):
        self.window = window
        self.states: list[np.ndarray] = []

    def update(self, state: np.ndarray) -> np.ndarray:
        self.states.append(state)
        self.states = self.states[-self.window :]
        weights = np.linspace(0.5, 1.0, len(self.states))
        stacked = np.vstack(self.states)
        fused = (stacked * weights[:, None]).sum(axis=0) / weights.sum()
        return fused

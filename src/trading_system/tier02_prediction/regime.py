from __future__ import annotations

import numpy as np


class RegimeClassifier:
    def classify(self, fused_state: np.ndarray) -> str:
        momentum = fused_state[0]
        noise = np.std(fused_state)
        if abs(momentum) > 0.7 and noise < 0.9:
            return "trending"
        if abs(momentum) > 0.5 and noise >= 0.9:
            return "breakout"
        if abs(momentum) < 0.2 and noise < 0.4:
            return "neutral"
        if abs(momentum) < 0.45:
            return "mean_reverting"
        return "pullback"

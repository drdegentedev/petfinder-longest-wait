"""From adoption-speed probabilities to the money a listing is expected to need."""

import numpy as np

# Representative days per AdoptionSpeed band: 0 same day, 1: 1-7 days, 2: 8-30,
# 3: 31-90 (midpoints). Band 4 is censored ("not adopted after 100 days"), so it
# enters at its observed floor and the result understates long waits (ADR-001).
SPEED_DAYS = (0.0, 4.0, 19.0, 60.5, 100.0)


def expected_days(probs):
    """Expected days until adoption for one distribution or one row per listing."""
    probs = np.asarray(probs, dtype=float)
    if probs.shape[-1] != len(SPEED_DAYS):
        raise ValueError(f"expected {len(SPEED_DAYS)} probabilities, got {probs.shape[-1]}")
    if (probs < 0).any() or not np.allclose(probs.sum(axis=-1), 1.0):
        raise ValueError("probabilities must be non-negative and sum to 1")
    return probs @ np.asarray(SPEED_DAYS)


def funding_gap(days, daily_cost):
    """Upkeep cost over the expected wait. daily_cost is the shelter's own figure."""
    if daily_cost < 0:
        raise ValueError("daily_cost must be non-negative")
    return days * daily_cost

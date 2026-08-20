"""Two adaptive planners over the exact belief tree: myopic greedy and exact optimum.

The objective is expected total identification information — the reduction in target
entropy — accumulated over a budget of CI tests. Because outcomes are deterministic in D,
the reachable beliefs form a finite tree keyed by the live-table support, so the exact
optimal adaptive policy is computable by memoized DP. Comparing greedy to that optimum is
the R1 measurement: adaptive submodularity would guarantee greedy >= (1 - 1/e) * optimum
at every budget and ceiling.

MEASURED (2026-07-15): adaptive submodularity does NOT hold here, yet greedy still reaches
~0.95 of optimum on rich 4-variable instances -- far above the (1 - 1/e) worst case. The
gap tracks correlation strength, and WIDENS as the ceiling loosens (larger n), so this is
not a depletion effect.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from .belief import (
    Model,
    condition,
    expected_info_gain,
    initial_joint,
    outcome_masses,
)


def _support_key(joint: NDArray[np.float64]) -> bytes:
    """A belief is fully determined by which tables carry mass (prior/likelihood are fixed)."""
    return (joint.sum(axis=0) > 0.0).tobytes()


def optimal_value(
    model: Model,
    joint: NDArray[np.float64] | None = None,
    used: frozenset[int] | None = None,
    budget: int = 1,
    memo: dict[tuple[bytes, frozenset[int], int], float] | None = None,
) -> float:
    """Expected total info gain of the exact optimal adaptive policy within `budget` tests."""
    joint = initial_joint(model) if joint is None else joint
    used = frozenset() if used is None else used
    memo = {} if memo is None else memo
    if budget <= 0 or len(used) == len(model.tests):
        return 0.0
    key = (_support_key(joint), used, budget)
    if key in memo:
        return memo[key]
    best = 0.0
    for ti in range(len(model.tests)):
        if ti in used:
            continue
        eig = expected_info_gain(model, joint, ti)
        masses = outcome_masses(model, joint, ti)
        future = 0.0
        for outcome, mass in enumerate(masses):
            if mass <= 0.0:
                continue
            child = condition(model, joint, ti, outcome)
            future += mass * optimal_value(model, child, used | {ti}, budget - 1, memo)
        best = max(best, eig + future)
    memo[key] = best
    return best


def greedy_value(
    model: Model,
    joint: NDArray[np.float64] | None = None,
    used: frozenset[int] | None = None,
    budget: int = 1,
) -> float:
    """Expected total info gain of the myopic policy: each step take the max-EIG test."""
    joint = initial_joint(model) if joint is None else joint
    used = frozenset() if used is None else used
    if budget <= 0 or len(used) == len(model.tests):
        return 0.0
    eigs = [
        (expected_info_gain(model, joint, ti) if ti not in used else -np.inf)
        for ti in range(len(model.tests))
    ]
    ti = int(np.argmax(eigs))
    eig = eigs[ti]
    masses = outcome_masses(model, joint, ti)
    future = 0.0
    for outcome, mass in enumerate(masses):
        if mass <= 0.0:
            continue
        child = condition(model, joint, ti, outcome)
        future += mass * greedy_value(model, child, used | {ti}, budget - 1)
    return eig + future

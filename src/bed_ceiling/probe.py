"""The R1 probe: measure greedy-vs-optimum and test adaptive submodularity as n varies.

Two independent readings of the same question:

  * approximation_sweep -- the empirical ratio greedy / optimum at each budget. Adaptive
    submodularity would force this >= 1 - 1/e ~ 0.632 at every ceiling.
  * submodularity_violations -- a direct pointwise check of the defining condition: the
    expected marginal info gain of a test e must not INCREASE after observing another
    test t (Golovin-Krause adaptive submodularity). A violation as n shrinks is depletion
    breaking the property, i.e. an R1 counterexample.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .belief import (
    Model,
    condition,
    expected_info_gain,
    initial_joint,
    outcome_masses,
)
from .policy import greedy_value, optimal_value


@dataclass(frozen=True)
class RatioRow:
    budget: int
    optimum: float
    greedy: float

    @property
    def ratio(self) -> float:
        return 1.0 if self.optimum <= 1e-12 else self.greedy / self.optimum


def approximation_sweep(model: Model, budgets: list[int] | None = None) -> list[RatioRow]:
    """Greedy and optimal expected info gain at each budget for one model (one ceiling)."""
    budgets = budgets if budgets is not None else list(range(1, len(model.tests) + 1))
    rows: list[RatioRow] = []
    for b in budgets:
        rows.append(RatioRow(b, optimal_value(model, budget=b), greedy_value(model, budget=b)))
    return rows


@dataclass(frozen=True)
class SubmodReport:
    checks: int
    violations: int
    max_excess: float  # largest amount by which a marginal gain rose after an observation


def submodularity_violations(model: Model, max_depth: int = 3, tol: float = 1e-9) -> SubmodReport:
    """Count violations of the adaptive-submodularity condition over reachable beliefs.

    For every reachable belief and every pair of distinct unused tests (e, t): the expected
    marginal gain of e must not rise after observing t on any outcome branch. Walks the
    belief tree to `max_depth`, deduplicating by (support, used).
    """
    checks = 0
    violations = 0
    max_excess = 0.0
    seen: set[tuple[bytes, frozenset[int]]] = set()

    def walk(joint: NDArray[np.float64], used: frozenset[int], depth: int) -> None:
        nonlocal checks, violations, max_excess
        key = ((joint.sum(axis=0) > 0.0).tobytes(), used)
        if key in seen:
            return
        seen.add(key)
        unused = [ti for ti in range(len(model.tests)) if ti not in used]
        eig = {ti: expected_info_gain(model, joint, ti) for ti in unused}
        if depth >= max_depth:
            return
        for t in unused:
            masses = outcome_masses(model, joint, t)
            for outcome, mass in enumerate(masses):
                if mass <= 0.0:
                    continue
                child = condition(model, joint, t, outcome)
                for e in unused:
                    if e == t:
                        continue
                    excess = expected_info_gain(model, child, e) - eig[e]
                    checks += 1
                    if excess > tol:
                        violations += 1
                        max_excess = max(max_excess, excess)
                walk(child, used | {t}, depth + 1)

    walk(initial_joint(model), frozenset(), 0)
    return SubmodReport(checks=checks, violations=violations, max_excess=max_excess)

"""Slice 4: planner structural guarantees (optimality, monotonicity, full-budget equality).

The (1 - 1/e) adaptive-submodular guarantee is deliberately NOT asserted here: whether it
survives depletion is the open R1 question the probe measures, not a fact to bake in.
"""

from __future__ import annotations

from bed_ceiling.belief import build_model
from bed_ceiling.policy import greedy_value, optimal_value


def test_optimum_dominates_greedy() -> None:
    model = build_model(n=6)
    for budget in range(0, len(model.tests) + 1):
        opt = optimal_value(model, budget=budget)
        grd = greedy_value(model, budget=budget)
        assert opt >= grd - 1e-12


def test_values_nondecreasing_in_budget() -> None:
    model = build_model(n=6)
    prev_opt = prev_grd = -1.0
    for budget in range(0, len(model.tests) + 1):
        opt = optimal_value(model, budget=budget)
        grd = greedy_value(model, budget=budget)
        assert opt >= prev_opt - 1e-12
        assert grd >= prev_grd - 1e-12
        prev_opt, prev_grd = opt, grd


def test_full_budget_values_agree() -> None:
    # Running the whole menu extracts all obtainable target information regardless of order.
    model = build_model(n=6)
    full = len(model.tests)
    assert abs(optimal_value(model, budget=full) - greedy_value(model, budget=full)) < 1e-9


def test_zero_budget_is_zero() -> None:
    model = build_model(n=6)
    assert optimal_value(model, budget=0) == 0.0
    assert greedy_value(model, budget=0) == 0.0

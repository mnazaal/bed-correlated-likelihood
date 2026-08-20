"""Harder R1 stress test: 4 binary variables, 24 CI tests, several near-degenerate hypotheses.

The 3-variable Tier-A instance saturated too fast for greedy to be trapped. Here the menu
is large and the budget is binding, so greedy can waste slots on myopically-attractive
tests while the optimum spends them on the tests that actually separate hard hypothesis
pairs. If greedy still tracks the optimum here, that is real evidence it is robust; if it
falls, we have the counterexample and can read off the regime.

Usage: uv run python experiments/run_stress.py [n] [max_budget]   (default: 4 5)
"""

from __future__ import annotations

import sys
from itertools import combinations
from math import comb

from bed_ceiling.belief import build_model, entropy_bits, initial_joint, target_posterior
from bed_ceiling.dags import default_structures_4v
from bed_ceiling.probe import (
    approximation_sweep,
    min_informative_ratio,
    submodularity_violations,
)

ONE_MINUS_INV_E = 1.0 - 1.0 / 2.718281828459045


def _min_target_distance(targets: list[str]) -> int:
    """Smallest Hamming distance between two distinct identification-target signatures."""
    distinct = sorted(set(targets))
    return min(
        sum(a != b for a, b in zip(s, t, strict=True)) for s, t in combinations(distinct, 2)
    )


def main(n: int, max_budget: int) -> None:
    structures = default_structures_4v()
    model = build_model(n=n, structures=structures)
    n_tables = comb(n + len(structures[0].probs) - 1, len(structures[0].probs) - 1)
    targets = [s.target for s in structures]
    prior_h = entropy_bits(target_posterior(model, initial_joint(model)))

    print(f"=== 4-var stress: n = {n}  ({n_tables} tables, {len(model.tests)} tests) ===")
    print(f"structures = {len(structures)}, distinct targets = {len(set(targets))}")
    print(f"prior target entropy = {prior_h:.4f} bits, min target Hamming distance = "
          f"{_min_target_distance(targets)} of {len(model.tests)}")

    budgets = list(range(1, max_budget + 1))
    rows = approximation_sweep(model, budgets)
    print(f"\n{'budget':>6} {'optimum':>9} {'greedy':>9} {'ratio':>7}")
    for r in rows:
        if not r.informative:
            print(f"{r.budget:>6} {r.optimum:>9.4f} {r.greedy:>9.4f} {'--':>7}  <-- menu exhausted, excluded")
            continue
        flag = "" if r.ratio >= ONE_MINUS_INV_E else "  <-- below (1-1/e)"
        print(f"{r.budget:>6} {r.optimum:>9.4f} {r.greedy:>9.4f} {r.ratio:>7.4f}{flag}")
    min_ratio, n_degenerate = min_informative_ratio(rows)
    skipped = f", {n_degenerate} degenerate budget(s) excluded" if n_degenerate else ""
    print(f"min greedy/opt ratio = {min_ratio:.4f}  (1 - 1/e = {ONE_MINUS_INV_E:.4f}{skipped})")

    rep = submodularity_violations(model, max_depth=2)
    print(
        f"adaptive submodularity: {rep.violations}/{rep.checks} violations, "
        f"max_excess = {rep.max_excess:.3e} -> {'HOLDS' if rep.violations == 0 else 'BROKEN'}"
    )


if __name__ == "__main__":
    args = sys.argv[1:]
    n = int(args[0]) if args else 4
    max_budget = int(args[1]) if len(args) > 1 else 5
    main(n, max_budget)

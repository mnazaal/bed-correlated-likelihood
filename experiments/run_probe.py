"""Run the R1 probe across reservoir sizes and print the greedy-vs-optimum + submodularity readings.

Usage: uv run python experiments/run_probe.py [n1 n2 ...]   (default: 4 6 8 10)
Ceiling tightens as n shrinks, so a break, if any, should appear at the small-n end.
"""

from __future__ import annotations

import sys
from math import comb

from bed_ceiling.belief import build_model
from bed_ceiling.probe import approximation_sweep, submodularity_violations
from bed_ceiling.reservoir import NCELLS

ONE_MINUS_INV_E = 1.0 - 1.0 / 2.718281828459045


def main(ns: list[int]) -> None:
    for n in ns:
        model = build_model(n=n)
        n_tables = comb(n + NCELLS - 1, NCELLS - 1)
        rows = approximation_sweep(model)
        rep = submodularity_violations(model, max_depth=3)
        min_ratio = min(r.ratio for r in rows)

        print(f"\n=== n = {n}  ({n_tables} reservoir tables) ===")
        print(f"{'budget':>6} {'optimum':>9} {'greedy':>9} {'ratio':>7}")
        for r in rows:
            print(f"{r.budget:>6} {r.optimum:>9.4f} {r.greedy:>9.4f} {r.ratio:>7.4f}")
        print(
            f"min greedy/opt ratio = {min_ratio:.4f} "
            f"(1 - 1/e = {ONE_MINUS_INV_E:.4f}; {'OK' if min_ratio >= ONE_MINUS_INV_E else 'BELOW GUARANTEE'})"
        )
        print(
            f"adaptive submodularity: {rep.violations}/{rep.checks} pointwise violations, "
            f"max_excess = {rep.max_excess:.3e} "
            f"-> {'HOLDS' if rep.violations == 0 else 'BROKEN'}"
        )


if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or [4, 6, 8, 10]
    main(ns)

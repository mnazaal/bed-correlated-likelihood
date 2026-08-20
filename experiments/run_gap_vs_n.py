"""Greedy-vs-optimum gap as a function of reservoir size n (ceiling tightness), 4-var instance.

Isolates the ceiling-dependence of the PLANNING loss, cheaply: exact OPT vs greedy at a fixed
binding budget, no submodularity walk. Companion to run_stress.py (which sweeps budget + does
the expensive violation count for one n). Result (2026-07-15, budget=3): ratio 0.9615 (n=4),
0.9505 (n=5), 0.9504 (n=6) -- the gap WIDENS as the ceiling loosens, then plateaus ~0.95,
mirroring the Tier-A violation-rate trend. So correlation, not depletion, costs the planner.

Usage: uv run python experiments/run_gap_vs_n.py [budget] [n1 n2 ...]   (default: 3 4 5 6)
Cost note: OPT is ~1.5s (n=4), ~14s (n=5), ~65s (n=6) at budget 3; budget 5+ needs pruning.
"""

from __future__ import annotations

import sys
import time
from math import comb

from bed_ceiling.belief import build_model
from bed_ceiling.dags import default_structures_4v
from bed_ceiling.policy import greedy_value, optimal_value
from bed_ceiling.probe import RatioRow


def main(budget: int, ns: list[int]) -> None:
    for n in ns:
        model = build_model(n=n, structures=default_structures_4v())
        ntab = comb(n + 15, 15)
        t = time.time()
        ov = optimal_value(model, budget=budget)
        gv = greedy_value(model, budget=budget)
        row = RatioRow(budget, ov, gv)
        ratio = f"{row.ratio:.4f}" if row.informative else "-- (menu exhausted)"
        print(
            f"n={n} ({ntab} tables) budget={budget}: opt={ov:.4f} greedy={gv:.4f} "
            f"ratio={ratio} ({time.time() - t:.1f}s)",
            flush=True,
        )


if __name__ == "__main__":
    args = sys.argv[1:]
    budget = int(args[0]) if args else 3
    ns = [int(a) for a in args[1:]] or [4, 5, 6]
    main(budget, ns)

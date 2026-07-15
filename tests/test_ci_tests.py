"""Slice 2: CI tests are correct deterministic functionals of the table.

Three-variable convention: X=0, Y=1, Z=2.
"""

from __future__ import annotations

import numpy as np

from bed_ceiling.ci_tests import (
    CHI2_CRIT_05,
    CITest,
    default_test_menu,
    g2_statistic,
    ci_outcome,
)
from bed_ceiling.reservoir import NCELLS, cell_index

X, Y, Z = 0, 1, 2


def _table(entries: dict[tuple[int, int, int], int]) -> np.ndarray:
    counts = np.zeros(NCELLS, dtype=np.int64)
    for (x, y, z), c in entries.items():
        counts[cell_index(x, y, z)] = c
    return counts


def test_perfect_independence_gives_zero_g2() -> None:
    # Marginal (X,Y) table with odds ratio 1: [[2,4],[3,6]] (2*6 == 4*3), all at z=0.
    counts = _table({(0, 0, 0): 2, (0, 1, 0): 4, (1, 0, 0): 3, (1, 1, 0): 6})
    assert g2_statistic(counts, CITest(X, Y), 3) < 1e-9
    assert ci_outcome(counts, CITest(X, Y), 3) == 0


def test_perfect_dependence_is_rejected() -> None:
    # Diagonal (X,Y) table: X == Y perfectly -> large G^2 -> rejected.
    counts = _table({(0, 0, 0): 10, (1, 1, 0): 10})
    g2 = g2_statistic(counts, CITest(X, Y), 3)
    assert g2 > CHI2_CRIT_05[1]
    assert ci_outcome(counts, CITest(X, Y), 3) == 1


def test_axis_mapping_isolates_the_right_pair() -> None:
    # Plant X-Z dependence (X==Z) while X,Y independent.
    counts = _table({(0, 0, 0): 5, (0, 1, 0): 5, (1, 0, 1): 5, (1, 1, 1): 5})
    assert g2_statistic(counts, CITest(X, Z), 3) > CHI2_CRIT_05[1]  # X depends on Z
    assert g2_statistic(counts, CITest(X, Y), 3) < 1e-9  # X independent of Y


def test_conditional_test_has_two_strata() -> None:
    # Empty table: every stratum has zero count -> G^2 = 0, df reported as 2.
    counts = np.zeros(NCELLS, dtype=np.int64)
    t = CITest(X, Y, frozenset({Z}))
    assert t.df == 2
    assert g2_statistic(counts, t, 3) == 0.0


def test_outcome_is_deterministic_and_binary() -> None:
    rng = np.random.default_rng(0)
    for _ in range(20):
        counts = rng.multinomial(12, np.full(NCELLS, 1 / NCELLS))
        for t in default_test_menu(3):
            o1 = ci_outcome(counts, t, 3)
            o2 = ci_outcome(counts.copy(), t, 3)
            assert o1 == o2 and o1 in (0, 1)

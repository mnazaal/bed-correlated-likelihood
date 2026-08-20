"""Conditional-independence tests as deterministic functionals of the reservoir D.

A test T_(i, j, cond) reads a contingency table over `n_vars` binary variables (2**n_vars
cell counts), computes the G^2 likelihood-ratio statistic for i _||_ j | cond, and
thresholds it at a chi-square critical value to a binary outcome. Variables are integer
indices 0..n_vars-1; `cond` is a (possibly empty) set of the remaining indices. Every test
reads the SAME table, which correlates their outcomes and, once enough are observed, pins
down D (depletion).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations

import numpy as np
from numpy.typing import NDArray

# Chi-square upper-tail critical values at alpha = 0.05 by degrees of freedom.
# A CI test i _||_ j | cond over binary variables has df = 2**|cond|.
CHI2_CRIT_05 = {1: 3.8414588, 2: 5.9914645, 4: 9.4877290, 8: 15.5073131}


@dataclass(frozen=True)
class CITest:
    """A conditional-independence query i _||_ j | cond over binary variables (integer indices)."""

    i: int
    j: int
    cond: frozenset[int] = field(default_factory=frozenset)

    @property
    def df(self) -> int:
        return 1 << len(self.cond)

    def __str__(self) -> str:
        base = f"{self.i}_||_{self.j}"
        return base + (f"|{{{','.join(map(str, sorted(self.cond)))}}}" if self.cond else "")


def default_test_menu(n_vars: int = 3, max_cond: int | None = None) -> list[CITest]:
    """Every CI query among `n_vars` binary variables, conditioning on subsets up to max_cond.

    For n_vars=3 this reproduces the original 6-test menu (each pair, conditioned on nothing
    or on the single third variable).
    """
    tests: list[CITest] = []
    for i, j in combinations(range(n_vars), 2):
        others = [k for k in range(n_vars) if k not in (i, j)]
        cap = len(others) if max_cond is None else min(max_cond, len(others))
        for size in range(cap + 1):
            for cond in combinations(others, size):
                tests.append(CITest(i, j, frozenset(cond)))
    return tests


def _strata(counts: NDArray[np.int64], test: CITest, n_vars: int) -> NDArray[np.float64]:
    """Arrange the table as strata of 2x2 (i, j) tables, shape (2**|cond|, 2, 2).

    Conditioning axes are summed over within strata; non-(i, j, cond) axes are marginalized.
    """
    tab = counts.reshape((2,) * n_vars).astype(np.float64)
    cond = sorted(test.cond)
    structured = cond + [test.i, test.j]  # axes we keep, in (cond..., i, j) order
    others = [a for a in range(n_vars) if a not in structured]
    tab = np.transpose(tab, others + structured)
    if others:
        tab = tab.sum(axis=tuple(range(len(others))))  # marginalize the leading 'others' axes
    return tab.reshape((1 << len(cond)), 2, 2)


def g2_statistic(counts: NDArray[np.int64], test: CITest, n_vars: int = 3) -> float:
    """G^2 likelihood-ratio statistic for i _||_ j | cond, computed from the table.

    Uses the standard 0*log(0) = 0 convention; strata with no observations contribute 0.
    """
    g2 = 0.0
    for tab in _strata(counts, test, n_vars):  # each (2, 2)
        n = tab.sum()
        if n == 0:
            continue
        row = tab.sum(axis=1, keepdims=True)
        col = tab.sum(axis=0, keepdims=True)
        expected = row * col / n
        mask = (tab > 0) & (expected > 0)
        g2 += 2.0 * np.sum(tab[mask] * np.log(tab[mask] / expected[mask]))
    return float(g2)


def ci_outcome(counts: NDArray[np.int64], test: CITest, n_vars: int = 3, alpha: float = 0.05) -> int:
    """Binary outcome: 1 if independence is rejected, else 0.

    Only alpha=0.05 is supported -- the critical values are tabulated, not computed, so the
    argument exists to make the level explicit at call sites, not to vary it. Passing
    anything else raises rather than silently using the 0.05 thresholds.
    """
    if alpha != 0.05:
        raise NotImplementedError("only alpha=0.05 critical values are tabulated")
    return int(g2_statistic(counts, test, n_vars) > CHI2_CRIT_05[test.df])

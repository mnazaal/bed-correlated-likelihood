"""The shared reservoir D: contingency tables over the cell space, and their generative law.

A structure theta fixes cell probabilities p_theta; the reservoir is one draw
D ~ Multinomial(n, p_theta). Because n is small we enumerate every possible D exactly, so
the posterior over D is exact.

`Structure`, `enumerate_tables` and `table_logpmfs` are general in the number of cells:
`dags.py` builds 4-variable (16-cell) structures through the same dataclass. The
module-level NVARS / NCELLS / CHI2 constants are the 3-variable defaults used by
`structures.py` and `run_probe.py`; anything wanting 4 variables passes its own cell count
rather than reading them.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import lgamma

import numpy as np
from numpy.typing import NDArray

NVARS = 3
NCELLS = 1 << NVARS  # 8

# Cell index encodes (x, y, z) as 4*x + 2*y + z, so bit 2 = X, bit 1 = Y, bit 0 = Z.


@dataclass(frozen=True)
class Structure:
    """A ground-truth joint over (X, Y, Z) plus the discrete identification target.

    `probs` are the 8 cell probabilities (indexed as above). `target` is the label the
    planner must pin down (here, the structure's own name / CI signature).
    """

    name: str
    probs: NDArray[np.float64]  # shape (NCELLS,), sums to 1
    target: str


def cell_index(*bits: int) -> int:
    """Map a binary assignment (big-endian, variable 0 most significant) to a cell index.

    cell_index(x, y, z) == 4*x + 2*y + z for three variables; generalizes to any arity.
    """
    idx = 0
    for b in bits:
        idx = (idx << 1) | b
    return idx


def enumerate_tables(n: int, k: int = NCELLS) -> NDArray[np.int64]:
    """All non-negative integer count vectors of length `k` summing to `n` (stars & bars).

    Returns an array of shape (num_tables, k). num_tables = C(n + k - 1, k - 1).
    """
    if k == 1:
        return np.array([[n]], dtype=np.int64)
    rows: list[NDArray[np.int64]] = []
    for first in range(n + 1):
        rest = enumerate_tables(n - first, k - 1)
        head = np.full((rest.shape[0], 1), first, dtype=np.int64)
        rows.append(np.hstack([head, rest]))
    return np.vstack(rows)


def multinomial_logpmf(counts: NDArray[np.int64], probs: NDArray[np.float64]) -> float:
    """log P(D = counts | Multinomial(n, probs)), with n = counts.sum().

    Cells with zero probability are allowed as long as their count is zero; a positive
    count in a zero-probability cell has log-pmf -inf.
    """
    n = int(counts.sum())
    log_coeff = lgamma(n + 1) - sum(lgamma(int(c) + 1) for c in counts)
    log_p = 0.0
    for c, p in zip(counts, probs, strict=True):
        if c == 0:
            continue
        if p <= 0.0:
            return float("-inf")
        log_p += int(c) * np.log(p)
    return log_coeff + log_p


def table_logpmfs(tables: NDArray[np.int64], probs: NDArray[np.float64]) -> NDArray[np.float64]:
    """Vectorized log-pmf of every enumerated table under one structure's cell probs.

    shape (num_tables,). Zero-probability cells contribute 0 where the count is 0 and
    -inf where the count is positive (via the log(0) = -inf convention, masked cleanly).
    """
    n = int(tables[0].sum())
    log_coeff = lgamma(n + 1) - np.sum(np.array([[lgamma(int(c) + 1) for c in row] for row in tables]), axis=1)
    with np.errstate(divide="ignore"):
        log_probs = np.where(probs > 0.0, np.log(np.where(probs > 0.0, probs, 1.0)), -np.inf)
    # counts * log_probs, treating 0 * -inf as 0 (no mass, no penalty).
    contrib = np.where(tables > 0, tables * log_probs[None, :], 0.0)
    return log_coeff + contrib.sum(axis=1)

"""Slice 1: reservoir enumeration + generative law are exact."""

from __future__ import annotations

from math import comb

import numpy as np

from bed_ceiling.reservoir import (
    NCELLS,
    enumerate_tables,
    multinomial_logpmf,
    table_logpmfs,
)
from bed_ceiling.structures import default_structures


def test_enumerate_count_and_sums() -> None:
    n, k = 6, NCELLS
    tables = enumerate_tables(n, k)
    assert tables.shape == (comb(n + k - 1, k - 1), k)
    assert np.all(tables.sum(axis=1) == n)
    assert np.all(tables >= 0)
    # Every row is distinct.
    assert len({tuple(row) for row in tables}) == tables.shape[0]


def test_structure_probs_are_distributions() -> None:
    for s in default_structures():
        assert s.probs.shape == (NCELLS,)
        assert np.isclose(s.probs.sum(), 1.0)
        assert np.all(s.probs >= 0.0)


def test_multinomial_normalizes_over_all_tables() -> None:
    # The strong exactness check: sum over every possible D of P(D | theta) == 1.
    n = 8
    tables = enumerate_tables(n)
    for s in default_structures():
        logp = table_logpmfs(tables, s.probs)
        assert np.isclose(np.exp(logp).sum(), 1.0, atol=1e-9)


def test_vectorized_matches_scalar() -> None:
    n = 5
    tables = enumerate_tables(n)
    s = default_structures()[0]
    vec = table_logpmfs(tables, s.probs)
    for i in range(0, tables.shape[0], 37):
        assert np.isclose(vec[i], multinomial_logpmf(tables[i], s.probs))

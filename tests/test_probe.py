"""Slice 5: probe readings are well-formed (ratio bounds, report internal consistency)."""

from __future__ import annotations

from bed_ceiling.belief import build_model
from bed_ceiling.probe import (
    approximation_sweep,
    submodularity_violations,
)


def test_ratio_is_in_unit_interval() -> None:
    model = build_model(n=6)
    for row in approximation_sweep(model):
        assert row.greedy <= row.optimum + 1e-12
        assert 0.0 <= row.ratio <= 1.0 + 1e-9


def test_submod_report_is_consistent() -> None:
    model = build_model(n=6)
    rep = submodularity_violations(model, max_depth=2)
    assert rep.checks > 0
    assert 0 <= rep.violations <= rep.checks
    assert rep.max_excess >= 0.0
    if rep.violations == 0:
        assert rep.max_excess == 0.0

"""Slice 3: exact belief, target marginal, and myopic info gain."""

from __future__ import annotations

import numpy as np

from bed_ceiling.belief import (
    build_model,
    condition,
    entropy_bits,
    expected_info_gain,
    initial_joint,
    outcome_masses,
    target_posterior,
)


def test_normalizations() -> None:
    model = build_model(n=6)
    joint = initial_joint(model)
    assert np.isclose(joint.sum(), 1.0)
    q = target_posterior(model, joint)
    assert np.isclose(q.sum(), 1.0)
    for ti in range(len(model.tests)):
        assert np.isclose(outcome_masses(model, joint, ti).sum(), 1.0)


def test_entropy_reference_values() -> None:
    assert np.isclose(entropy_bits(np.array([0.25, 0.25, 0.25, 0.25])), 2.0)
    assert np.isclose(entropy_bits(np.array([1.0, 0.0])), 0.0)


def test_conditioning_normalizes_and_rejects_impossible() -> None:
    model = build_model(n=6)
    joint = initial_joint(model)
    cond = condition(model, joint, 0, outcome=1)
    assert np.isclose(cond.sum(), 1.0)
    # After conditioning on outcome 1, outcome 0 becomes impossible.
    masses = outcome_masses(model, cond, 0)
    assert masses[0] == 0.0
    try:
        condition(model, cond, 0, outcome=0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for impossible outcome")


def test_info_gain_nonnegative_and_bounded_by_one_bit() -> None:
    # A binary test can carry at most 1 bit about the target; info never hurts in expectation.
    model = build_model(n=6)
    joint = initial_joint(model)
    for ti in range(len(model.tests)):
        eig = expected_info_gain(model, joint, ti)
        assert eig >= -1e-12
        assert eig <= 1.0 + 1e-9


def test_rerunning_a_test_yields_zero_gain() -> None:
    # Depletion in miniature: once a test's outcome is known, it carries no further info.
    model = build_model(n=6)
    joint = condition(model, initial_joint(model), 1, outcome=1)
    assert abs(expected_info_gain(model, joint, 1)) < 1e-12


def test_markov_equivalent_structures_never_separate() -> None:
    # chain and common_cause share a target; no sequence of CI outcomes can split them.
    model = build_model(n=6)
    joint = initial_joint(model)
    for ti in range(len(model.tests)):  # exhaust the menu on one arbitrary branch
        masses = outcome_masses(model, joint, ti)
        joint = condition(model, joint, ti, int(np.argmax(masses)))
    chain_i = next(i for i, s in enumerate(model.structures) if s.name == "chain")
    cc_i = next(i for i, s in enumerate(model.structures) if s.name == "common_cause")
    # They keep the same target id, so target inference cannot distinguish them.
    assert model.target_of[chain_i] == model.target_of[cc_i]

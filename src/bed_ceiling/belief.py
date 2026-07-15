"""Exact belief over (theta, D) and the identification target, and myopic info gain.

Because every CI test is a deterministic functional of D, observing a test outcome simply
restricts D to the consistent tables. We carry the exact joint over (theta, D) as a dense
matrix and marginalize to the identification target. Depletion is visible here: as tests
accumulate, the live-table support shrinks and the target posterior concentrates.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .ci_tests import CITest, ci_outcome, default_test_menu
from .reservoir import Structure, enumerate_tables, table_logpmfs
from .structures import default_structures


@dataclass(frozen=True)
class Model:
    """Precomputed enumerable model for a fixed reservoir size n.

    tables: (T, 8) every possible reservoir. likelihood: (S, T) with P(D | theta_s).
    outcomes: (Q, T) the deterministic outcome of each test on each table.
    target_of: (S,) maps each structure to its identification-target id; n_targets total.
    """

    n: int
    structures: list[Structure]
    tests: list[CITest]
    tables: NDArray[np.int64]
    prior: NDArray[np.float64]  # (S,)
    likelihood: NDArray[np.float64]  # (S, T), rows sum to 1
    outcomes: NDArray[np.int64]  # (Q, T)
    target_of: NDArray[np.int64]  # (S,)
    n_targets: int


def build_model(
    n: int,
    structures: list[Structure] | None = None,
    tests: list[CITest] | None = None,
    prior: NDArray[np.float64] | None = None,
) -> Model:
    """Enumerate tables and precompute likelihoods, test outcomes, and target ids."""
    structures = structures if structures is not None else default_structures()
    n_cells = len(structures[0].probs)
    n_vars = n_cells.bit_length() - 1  # n_cells == 2**n_vars
    tests = tests if tests is not None else default_test_menu(n_vars)
    tables = enumerate_tables(n, n_cells)
    likelihood = np.stack([np.exp(table_logpmfs(tables, s.probs)) for s in structures])
    outcomes = np.stack(
        [np.array([ci_outcome(row, t, n_vars) for row in tables], dtype=np.int64) for t in tests]
    )
    labels = sorted({s.target for s in structures})
    label_id = {lab: i for i, lab in enumerate(labels)}
    target_of = np.array([label_id[s.target] for s in structures], dtype=np.int64)
    if prior is None:
        prior = np.full(len(structures), 1.0 / len(structures))
    return Model(
        n=n,
        structures=structures,
        tests=tests,
        tables=tables,
        prior=prior,
        likelihood=likelihood,
        outcomes=outcomes,
        target_of=target_of,
        n_targets=len(labels),
    )


def initial_joint(model: Model) -> NDArray[np.float64]:
    """The prior joint over (theta, D), normalized to sum 1: shape (S, T)."""
    joint = model.prior[:, None] * model.likelihood
    return joint / joint.sum()


def target_posterior(model: Model, joint: NDArray[np.float64]) -> NDArray[np.float64]:
    """Posterior over the identification target, summing structures that share a target."""
    per_structure = joint.sum(axis=1)  # P(theta | evidence)
    q = np.zeros(model.n_targets)
    np.add.at(q, model.target_of, per_structure)
    total = q.sum()
    return q / total if total > 0 else q


def entropy_bits(p: NDArray[np.float64]) -> float:
    """Shannon entropy in bits, with the 0*log0 = 0 convention."""
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)))


def outcome_masses(model: Model, joint: NDArray[np.float64], test_idx: int) -> NDArray[np.float64]:
    """Marginal probability of each outcome {0, 1} of a test under the current joint."""
    o = model.outcomes[test_idx]
    col = joint.sum(axis=0)  # P(D | evidence)
    return np.array([col[o == 0].sum(), col[o == 1].sum()])


def condition(
    model: Model, joint: NDArray[np.float64], test_idx: int, outcome: int
) -> NDArray[np.float64]:
    """Restrict the joint to tables consistent with `outcome`, renormalized.

    Raises ValueError if the outcome has zero probability under `joint`.
    """
    o = model.outcomes[test_idx]
    restricted = np.where(o[None, :] == outcome, joint, 0.0)
    total = restricted.sum()
    if total <= 0.0:
        raise ValueError(f"outcome {outcome} of test {test_idx} is impossible under this belief")
    return restricted / total


def expected_info_gain(model: Model, joint: NDArray[np.float64], test_idx: int) -> float:
    """Myopic EIG: expected reduction in target-posterior entropy from running the test.

    Equals the mutual information I(target ; outcome_t | evidence) in bits. Zero for a
    test whose outcome is already determined (e.g. one already run) -> depletion shows up
    as EIG falling toward 0 as the support shrinks.
    """
    h_prior = entropy_bits(target_posterior(model, joint))
    masses = outcome_masses(model, joint, test_idx)
    h_post = 0.0
    for outcome, mass in enumerate(masses):
        if mass <= 0.0:
            continue
        cond = condition(model, joint, test_idx, outcome)
        h_post += mass * entropy_bits(target_posterior(model, cond))
    return h_prior - h_post

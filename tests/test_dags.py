"""Slice 7: DAG joints and population CI signatures behave as designed."""

from __future__ import annotations

import numpy as np

from bed_ceiling.ci_tests import CITest, default_test_menu
from bed_ceiling.dags import (
    build_joint,
    ci_signature,
    default_dags_4v,
    default_structures_4v,
    population_independent,
)


def test_joint_is_a_distribution() -> None:
    for dag in default_dags_4v().values():
        probs = build_joint(4, dag)
        assert np.isclose(probs.sum(), 1.0)
        assert np.all(probs >= 0.0)


def test_empty_dag_is_fully_independent() -> None:
    menu = default_test_menu(4)
    probs = build_joint(4, {})
    assert ci_signature(probs, menu, 4) == "I" * len(menu)


def test_chain_ci_relations() -> None:
    probs = build_joint(4, {1: [0], 2: [1], 3: [2]})
    # 0 _||_ 3 | {1,2} holds; 0 _||_ 3 marginally does not.
    assert population_independent(probs, CITest(0, 3, frozenset({1, 2})), 4)
    assert not population_independent(probs, CITest(0, 3), 4)


def test_markov_equivalent_chains_share_target() -> None:
    menu = default_test_menu(4)
    fwd = ci_signature(build_joint(4, {1: [0], 2: [1], 3: [2]}), menu, 4)
    rev = ci_signature(build_joint(4, {0: [1], 1: [2], 2: [3]}), menu, 4)
    assert fwd == rev


def test_adding_one_edge_flips_the_target_relation_and_couples_others() -> None:
    # Adding edge 0->3 flips 0 _||_ 3 | {1,2}, but CI relations are coupled, so several
    # others flip too -- exactly the synergy that makes CI tests non-submodular.
    menu = default_test_menu(4)
    chain = ci_signature(build_joint(4, {1: [0], 2: [1], 3: [2]}), menu, 4)
    plus = ci_signature(build_joint(4, {1: [0], 2: [1], 3: [2, 0]}), menu, 4)
    diffs = [menu[k] for k in range(len(menu)) if chain[k] != plus[k]]
    assert CITest(0, 3, frozenset({1, 2})) in diffs
    assert len(diffs) > 1


def test_structure_set_has_multiple_targets() -> None:
    structures = default_structures_4v()
    targets = {s.target for s in structures}
    assert len(targets) >= 3  # a non-trivial identification problem

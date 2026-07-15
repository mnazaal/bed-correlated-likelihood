"""Four-variable structures built from DAGs, with the identification target = population CI signature.

To stress the planner we need a bigger menu (24 CI tests over 4 binary vars) and several
near-degenerate hypotheses, so a binding budget forces real choices. Each structure is a
DAG turned into a joint; its identification target is the exact set of conditional
independences it satisfies at the population level. Markov-equivalent DAGs therefore share
a target automatically, and a pair differing in one conditional relation can only be
separated by running that one specific test -- the seed of a greedy trap.
"""

from __future__ import annotations

from itertools import product

import numpy as np
from numpy.typing import NDArray

from .ci_tests import CITest, default_test_menu
from .reservoir import Structure, cell_index

DAG = dict[int, list[int]]  # node -> list of parent indices (parents have smaller topo index)


def build_joint(n_vars: int, parents: DAG, w: float = 1.6, bias: float = 0.0) -> NDArray[np.float64]:
    """Joint over `n_vars` binary vars from a DAG with logistic CPDs.

    P(v=1 | pa) = sigmoid(bias + w * sum_{p in pa} (2*x_p - 1)); no parents -> P(v=1)=sigmoid(bias)=0.5.
    """
    probs = np.zeros(1 << n_vars)
    for assign in product((0, 1), repeat=n_vars):
        p = 1.0
        for v in range(n_vars):
            logit = bias + w * sum(2 * assign[pa] - 1 for pa in parents.get(v, []))
            pv1 = 1.0 / (1.0 + np.exp(-logit))
            p *= pv1 if assign[v] == 1 else (1.0 - pv1)
        probs[cell_index(*assign)] = p
    return probs / probs.sum()


def population_independent(
    probs: NDArray[np.float64], test: CITest, n_vars: int, tol: float = 1e-12
) -> bool:
    """True iff i _||_ j | cond holds exactly at the population joint `probs`."""
    tab = probs.reshape((2,) * n_vars)
    cond = sorted(test.cond)
    structured = cond + [test.i, test.j]
    others = [a for a in range(n_vars) if a not in structured]
    tab = np.transpose(tab, others + structured)
    if others:
        tab = tab.sum(axis=tuple(range(len(others))))
    strata = tab.reshape((1 << len(cond)), 2, 2)
    for s in strata:  # cross-product difference is scale-free within a stratum
        if abs(s[0, 0] * s[1, 1] - s[0, 1] * s[1, 0]) > tol:
            return False
    return True


def ci_signature(probs: NDArray[np.float64], menu: list[CITest], n_vars: int) -> str:
    """The population CI signature over the menu: a string of I (independent) / D (dependent)."""
    return "".join("I" if population_independent(probs, t, n_vars) else "D" for t in menu)


def default_dags_4v() -> dict[str, DAG]:
    """A spread of 4-variable DAGs including Markov-equivalent and near-degenerate pairs."""
    return {
        "empty": {},
        "chain": {1: [0], 2: [1], 3: [2]},  # 0->1->2->3
        "chain_rev": {0: [1], 1: [2], 2: [3]},  # 3->2->1->0, Markov-equivalent to chain
        "chain_plus_03": {1: [0], 2: [1], 3: [2, 0]},  # chain + 0->3 (breaks 0 _||_ 3 | {1,2})
        "fork": {1: [0], 2: [0], 3: [0]},  # common cause 0 -> {1,2,3}
        "collider2": {2: [1, 3]},  # 1 -> 2 <- 3, v-structure; 0 isolated
        "collider2_plus": {2: [1, 3], 1: [0]},  # add 0->1 to the collider
        "full_chainfork": {1: [0], 2: [0, 1], 3: [2]},  # 0->1, {0,1}->2, 2->3
    }


def default_structures_4v(w: float = 1.6) -> list[Structure]:
    """Build the 4-variable hypothesis set; target = population CI signature (Markov class)."""
    n_vars = 4
    menu = default_test_menu(n_vars)
    out: list[Structure] = []
    for name, dag in default_dags_4v().items():
        probs = build_joint(n_vars, dag, w=w)
        out.append(Structure(name, probs, target=ci_signature(probs, menu, n_vars)))
    return out

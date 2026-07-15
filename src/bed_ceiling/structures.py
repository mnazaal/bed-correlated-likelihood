"""Ground-truth structures over (X, Y, Z) and the identification target (the MEC signature).

The target the planner must pin down is the conditional-independence signature, NOT the
DAG: Markov-equivalent structures (a chain X->Z->Y and a common cause Z->X, Z->Y) share
the same target, so they are correctly unidentifiable from CI outcomes alone.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from .reservoir import NCELLS, Structure, cell_index


def _chain() -> NDArray[np.float64]:
    """X -> Z -> Y. Marginally X,Y dependent; X _||_ Y | Z."""
    probs = np.zeros(NCELLS)
    px = {0: 0.5, 1: 0.5}
    pz = {0: (0.8, 0.2), 1: (0.2, 0.8)}  # (P(Z=0|X), P(Z=1|X))
    py = {0: (0.8, 0.2), 1: (0.2, 0.8)}  # (P(Y=0|Z), P(Y=1|Z))
    for x in (0, 1):
        for z in (0, 1):
            for y in (0, 1):
                probs[cell_index(x, y, z)] = px[x] * pz[x][z] * py[z][y]
    return probs


def _common_cause() -> NDArray[np.float64]:
    """Z -> X, Z -> Y. Markov-equivalent to the chain: same X _||_ Y | Z signature."""
    probs = np.zeros(NCELLS)
    pz = {0: 0.5, 1: 0.5}
    px = {0: (0.8, 0.2), 1: (0.2, 0.8)}  # (P(X=0|Z), P(X=1|Z))
    py = {0: (0.8, 0.2), 1: (0.2, 0.8)}  # (P(Y=0|Z), P(Y=1|Z))
    for z in (0, 1):
        for x in (0, 1):
            for y in (0, 1):
                probs[cell_index(x, y, z)] = pz[z] * px[z][x] * py[z][y]
    return probs


def _collider() -> NDArray[np.float64]:
    """X -> Z <- Y. X _||_ Y marginally; dependent given Z."""
    probs = np.zeros(NCELLS)
    px = {0: 0.5, 1: 0.5}
    py = {0: 0.5, 1: 0.5}
    # P(Z=1 | X, Y): noisy-OR-ish, monotone in X and Y.
    pz1 = {(0, 0): 0.1, (0, 1): 0.5, (1, 0): 0.5, (1, 1): 0.9}
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                pz = pz1[(x, y)] if z == 1 else 1.0 - pz1[(x, y)]
                probs[cell_index(x, y, z)] = px[x] * py[y] * pz
    return probs


def _independent() -> NDArray[np.float64]:
    """All three variables mutually independent (uniform)."""
    return np.full(NCELLS, 1.0 / NCELLS)


def default_structures() -> list[Structure]:
    """The Tier-A hypothesis set. Two are Markov-equivalent (share a target)."""
    return [
        Structure("chain", _chain(), target="X_indep_Y_given_Z"),
        Structure("common_cause", _common_cause(), target="X_indep_Y_given_Z"),
        Structure("collider", _collider(), target="X_indep_Y"),
        Structure("independent", _independent(), target="all_indep"),
    ]

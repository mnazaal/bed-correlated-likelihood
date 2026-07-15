"""R1 toy probe: does depletion of a shared, finite reservoir preserve adaptive submodularity?

Tier A (exact, enumerable). Three binary variables X, Y, Z. A target theta fixes a
joint distribution; the reservoir D is a contingency table drawn Multinomial(n, p_theta).
Every conditional-independence test is a deterministic functional of the SAME D, so test
outcomes are correlated and, as they accumulate, the posterior over D concentrates
(depletion). We carry the exact posterior over D and compare a myopic greedy planner
against the exact optimal adaptive policy as the ceiling (set by n) tightens.
"""

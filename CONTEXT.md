# CONTEXT — glossary

Shared vocabulary for the methods paper. Pure glossary; decisions live in
PLAN.md, the novelty map in notes/lit-novelty-gate.html.

**Shared source / reservoir (D)** — the single fixed information object every
experiment queries (a dataset, its empirical distribution, or sufficient
statistics). Generative model: θ → D → {queries}.
_Avoid_: "data" (ambiguous), "environment".

**Depletion / information ceiling** — the finite bound on total information about
θ extractable from D; as queries accumulate, the posterior over D concentrates
and per-query information gain falls toward the ceiling. Distinct from ordinary
submodular diminishing-returns (which holds even with fresh i.i.d. draws).
_Avoid_: "budget" alone (reserve "budget" for a query/label/privacy count).

**Correlated likelihood (here)** — non-factorizing joint likelihood of query
outcomes given θ, induced by their shared dependence on D. Emergent, not a
separately-posited term.
_Avoid_: "noise" (too generic).

**Identification target** — the discrete quantity to be pinned down: the best
element of a finite set (best model / top-k for eval; which hypothesis for DP;
the MEC for causal discovery). NOT continuous estimation.
_Avoid_: "the answer", "the parameter".

**Reservoir summary** — a low-dimensional surrogate for the intractable
posterior over D, carried and updated so the planner can act. The chosen v1
representation; the fallback is induced-Σ marginalization (work with the induced
covariance on observations instead of a summary of D).

**Meta-dependence** — the statistical dependence between conditional-independence
test outcomes on one finite sample (Mazaheri–Zhang–Uhler 2025); the
causal-discovery instance of the correlated likelihood. See bed-d-sep.

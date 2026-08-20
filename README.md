# bed-correlated-likelihood

> Repo name `bed-correlated-likelihood`; import package `bed_ceiling`.

Bayesian experimental design where every "experiment" is a query against **one
fixed, depletable information reservoir**. Query outcomes are correlated through
the shared data, and the reservoir's information depletes toward a finite ceiling —
both departures from textbook BED, and both emergent from conditioning on one
shared source rather than posited separately.

Methods/theory paper. Companion to the `bed-d-sep` project, which is the
causal-discovery *application* (active CI-test selection) and the empirical
flagship; this project generalizes its correlated one-dataset channel.

This repository currently holds the **R1 probe**: an exact, fully enumerable toy
built to decide whether the depletion constraint preserves adaptive submodularity.
It does not — see `PLAN.md` for what that changed about the theory target.

## Overview
<!-- research-map:begin (generated from 6486c0e, 2026-08-20) -->
A structure θ (a DAG over 3 or 4 binary variables) generates a reservoir D — a
contingency table drawn Multinomial(n, p_θ). Every possible table is enumerated by
stars-and-bars, so the joint P(θ, D) is a dense matrix and nothing is ever sampled.
Each CI query is a G² statistic computed from that same table and thresholded at
χ²₀.₀₅, making it a *deterministic* binary functional of D; observing an outcome
simply masks the joint to consistent tables and renormalizes. The planner maximizes
the expected reduction in entropy of the identification target — the CI signature
(Markov class), not the DAG itself. Two planners run over the resulting finite
belief tree, myopic greedy and an exact memoized DP optimum, and the probe reports
greedy/OPT at each budget alongside a brute-force count of pointwise
adaptive-submodularity violations. Headline: adaptive submodularity is **false**
(violation rate 5% at n=4, rising to 42% at n=12–14), yet greedy still retains
γ ≈ 0.95 of the optimum on rich instances — far above the 1−1/e worst case. OPT
saturates at the extractable information for a given n (0.0844 at n=4, 0.1229 at n=6)
rather than decaying once the menu is exhausted, so that plateau height is the closest
thing the probe has to a measured ceiling. There is no learning, no optimizer, and no
I/O; the scripts print to stdout.

```mermaid
graph LR
  S[structures / DAGs<br/>+ CI-signature targets] --> E[enumerate ALL reservoir<br/>tables D: stars and bars]
  E --> J[dense joint P of theta,D<br/>no sampling]
  J --> O[CI outcomes: G2 thresholded<br/>deterministic given D]
  O --> L[selection loop]
  L --> G[greedy: argmax EIG]
  L --> X[exact optimum:<br/>memoized DP]
  G --> M[ratio + submodularity<br/>violation count]
  X --> M
  M --> P[stdout]
```

| Concept | Code |
|---|---|
| Generative model θ → D | `reservoir.py:29` `Structure`, `:52` `enumerate_tables`, `:85` `table_logpmfs` |
| Exact posterior / belief state | `belief.py:22` `Model`, `:75` `initial_joint`, `:103` `condition`, `:81` `target_posterior` |
| CI outcome as a functional of D | `ci_tests.py:25` `CITest`, `:72` `g2_statistic`, `:90` `ci_outcome` |
| Expected information gain | `belief.py:118` `expected_info_gain` (bits), `:90` `entropy_bits` |
| Greedy planner | `policy.py:68` `greedy_value` |
| Exact optimum (DP over the menu) | `policy.py:35` `optimal_value`, support-keyed memo at `:48` |
| Adaptive-submodularity violations | `probe.py:83` `submodularity_violations`, excess at `:114` |
| greedy/OPT ratio (γ) | `probe.py:39` `RatioRow`, `:60` `min_informative_ratio`, `:67` `approximation_sweep` |
| Structure enumeration + targets | 4-var `dags.py:63` `default_dags_4v`, `:58` `ci_signature`; 3-var `structures.py:62` `default_structures` |
<!-- research-map:end -->

## Setup

```bash
uv sync
.venv/bin/pytest -q     # 27 tests
```

`pytest` is not on PATH — call it from the venv as shown.

## Running the probe

| Command | Arguments | Emits |
|---|---|---|
| `uv run python experiments/run_probe.py` | `[n ...]`, default `4 6 8 10` | Per n: greedy/OPT over budgets 1–6, min ratio vs 1−1/e, violation count and max excess |
| `uv run python experiments/run_stress.py` | `[n] [max_budget]`, default `4 5` | 4-variable / 24-test / binding-budget stress sweep |
| `uv run python experiments/run_gap_vs_n.py` | `[budget] [n ...]`, default `3 4 5 6` | One line per n: optimum, greedy, ratio, wall-clock |

Two footguns worth knowing before you run these. `run_gap_vs_n.py` takes **budget
first**, so `3 4` means budget 3 at n=4 — passing bare n values silently runs a
budget sweep instead. And `run_stress.py` defaults to `max_budget=5`, but exact-OPT
DP only stays affordable to budget 4, so the bare invocation is the one that hangs.

## Layout

| Path | Contents |
|---|---|
| `PLAN.md` | Decisions, open risks, execution order. Cross-session state is the handoff block at the top. |
| `LOG.md` | Run and result log, newest first. |
| `CONTEXT.md` | Terminology glossary. |
| `notes/main.html` | Full project map — this Overview plus divergences and math. Generated. |
| `notes/claims.md` | Claims and evidence ledger. |
| `notes/lit-*`, `notes/deriv-*` | Working notes: literature placement, theory development. |
| `src/bed_ceiling/` | The probe library. |
| `experiments/` | Runnable probe scripts. |

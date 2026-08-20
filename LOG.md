# LOG — bed-correlated-likelihood

Prepend-only, newest first.

## 2026-08-20 (session 3) — ratio-floor caveat raised and CLEARED; no number affected

**Verdict:** the suspected measurement bug was real but **latent**. `RatioRow.ratio` scored
any budget with `optimum ≤ 1e-12` as a perfect 1.0, which could only inflate a
minimum-over-budgets headline — but **zero budgets are degenerate** at n=4 or n=6, so the
floor never fired and no reported number was affected.

**Why it cannot fire here:** OPT *saturates* at the extractable-information ceiling rather
than decaying toward 0 once the menu is exhausted — 0.0844 (n=4) and 0.1229 (n=6), flat
from budget 3 onward. Tier-A's "min ratio 1.0000" at n=4 is genuine, not an artifact.

**Reproduced 2026-08-20 — every figure an exact match to the 2026-07-15 entries below:**
- `run_probe.py 4 6`: n=4 → 44/849 = 5.2% violations, min ratio 1.0000, max_excess
  1.516e-01; n=6 → 283/1500 = 18.9%, min ratio 0.9964 at budget 3, max_excess 1.583e-01.
- `run_gap_vs_n.py 3 4`: `opt=0.2174 greedy=0.2090 ratio=0.9615`.
- 27 tests pass; ruff and ty clean.

**Follow-on worth taking:** the OPT plateau height *is* a measured extractable-information
quantity at that n — the cheapest instrument the probe has for the tightness sub-question,
which PLAN lists as blocked for want of any ceiling computation. Not yet pursued.

**Also this session (docs, no results):** standing docs and `notes/` realigned to
`context-project-docs` — README with a generated `research-map` block, `notes/main.html`,
`notes/claims.md`, prefixed note filenames, handoff moved out of this log into PLAN. Code
docstrings that still asserted the pre-Tier-A hypothesis ("the break appears as n shrinks")
corrected. Commits 9b970d1..fa0c3a6.

## 2026-07-15 (session 2) — epiplexity evaluated: not the objective, kept as a third axis

Considered epiplexity (Finzi–Qiu–Jiang–Izmailov–Kolter–Wilson, arXiv:2601.03220, 2026 —
asta-verified) as an alternative to mutual information for the planner. **Verdict: not the
objective** — category mismatch (it's a *data-selection* / compute-bounded-MDL measure, our
task is *model selection*), it does not remove the shared-D synergy that traps greedy (and is
deliberately order-dependent / compute-nonmonotone, i.e. anti-submodular), and it fixes
Shannon pathologies we don't have (discrete finite-target entropy is well-behaved). **Kept as
a genuine THIRD axis** of the shared reservoir, orthogonal to the two we separated: (1)
depletion = statistical ceiling, (2) correlation = planning difficulty, (3) compute-boundedness
= epiplexity. Only bites if CI tests are modeled as compute-limited estimators. Also a framing
bridge ("bounded observer applies deterministic transforms to one fixed dataset"). Full
reasoning + trigger conditions + strategic caveat: `notes/lit-epiplexity-third-axis.html`.

## 2026-07-15 (session 2) — R1 harder stress test: greedy IS trapped, gap grows with n

Generalized the core to N variables (behavior-preserving — Tier-A n=6 numbers reproduce
exactly). Added a 4-variable instance built from DAGs (`dags.py`): 8 structures, 7 distinct
targets (Markov-equivalent DAGs auto-share via population CI signature), 24 CI tests,
binding budget. Runners: `experiments/run_stress.py`, scratch gap-vs-n. 27 tests green,
ruff+ty clean.

**Verdict — the Tier-A caveat was right; greedy's near-optimality there WAS an easiness
artifact.** On the richer instance with a binding budget, greedy is genuinely suboptimal:
- greedy/OPT ratio at budget 3 = 0.9615 (n=4), 0.9505 (n=5), 0.9504 (n=6); budget 4
  (n=4) = 0.9568. That's a ~4–5% loss — roughly **10× the Tier-A gap** (which was ≤0.6%).
- The gap **widens as the ceiling loosens** (n up), then plateaus ~0.95 — same direction
  as Tier-A's violation-rate trend. So **depletion/tight-ceiling is NOT what costs greedy;
  shared-source correlation is**, and it is if anything worse with more data.
- Still far above worst case (1−1/e = 0.632): greedy **degrades gracefully (~5%)**, not
  catastrophically. Adaptive submodularity still broken (840/19566 violations at depth 2,
  max_excess 0.207 bits).

**Conceptual separation this forces (for the paper):** the shared reservoir induces two
distinct effects with different consequences — (1) *depletion* sets the finite information
CEILING (how much identification info is extractable at all); (2) *correlation/synergy*
sets the PLANNING difficulty (how well greedy approximates the optimum). Empirically (2) is
what costs the planner and does not vanish as the ceiling loosens. A framing that lumps
them under one banner must keep the guarantee story (about 2) separate from the ceiling
story (about 1).

**Refined theory target:** the pessimistic (1−1/e) is not the right lens — greedy achieves
γ≈0.95 empirically. Chase a *submodularity-ratio / bounded-curvature* guarantee (Das–Kempe)
with γ read off the correlation structure, rather than trying to prove exact adaptive
submodularity (false) or settling for the worst-case constant. Cost note: exact-OPT DP over
24 tests is affordable to budget 4 (~15s at n=4); budget 5+ needs pruning/branch-and-bound.

## 2026-07-15 (session 2) — R1 Tier-A probe built + first result

Repo scaffolded (`src/bed_ceiling/`, uv/pytest/ruff/ty, 21 tests green). Exact
enumerable toy: 3 binary vars, 4 structures (chain & common_cause Markov-equivalent →
share a target), reservoir D ~ Multinomial(n, p_θ) fully enumerated, 6 CI tests as
deterministic G²-threshold functionals of D, exact joint over (θ,D), greedy vs exact-OPT
DP over the belief tree. Objective = target-entropy reduction (identification info).

**Verdict — nuanced, on-thesis:** adaptive submodularity of the raw info-gain objective
is **FALSE** under the shared reservoir, **yet greedy stays near-optimal**.
- Pointwise adaptive-submodularity violations (a test's expected marginal gain *rises*
  after observing another): rate climbs with n and plateaus — 5% (n=4), 19% (n=6),
  37% (n=8), 40% (n=10), 42% (n=12,14); max_excess grows to ~0.20 bits. Real, not noise.
  This is the correlated-likelihood signature: shared D makes tests conditionally
  dependent given the target → exactly what kills submodularity of mutual information.
- Greedy/OPT ratio ≥ **0.994** at every n and budget (vs the 0.632 worst-case bound);
  dips are tiny and only mid-budget. The guarantee's *precondition* fails but greedy's
  *performance* does not.
- **Hypothesis refuted:** "tighter ceiling (small n) drives the break" — violation rate
  *rises* with n (looser ceiling). The non-submodularity is a correlation/synergy effect,
  not a depletion effect per se.

**Load-bearing caveat:** 6 tests / 3 targets is a small, fast-saturating instance; greedy
near-optimality may be an easiness artifact (greedy is never forced to sacrifice myopic
gain for a synergistic later payoff — the classic trap). Cannot yet conclude greedy is
robust.

**Refined R1 direction (→ PLAN R1):** stop trying to prove adaptive submodularity (Tier A
shows it's false for info gain). Instead either (a) adopt an EC²-style adaptive-submodular
*surrogate* objective (Golovin–Krause–Ray — already a neighbor in the encirclement map)
and probe ITS behavior under the ceiling, or (b) prove a *weaker* guarantee via bounded
synergy / submodularity ratio (Das–Kempe) that survives the correlation. Tier B (Σ-mass
knob) is now well-motivated: does increasing correlation grow the synergy AND eventually
open a real greedy gap? Probe runner: `experiments/run_probe.py`.

## 2026-07-14 (session 2) — composition-theory framing of the ceiling

Working note: `notes/deriv-composition-of-tests.html`. "Repeated CI test on one sample,
informativeness decays" = three established composition frameworks, one facet each —
**max-information / adaptive data analysis** (the literal ceiling, already owned →
scoop threat), **MI chain rule under a fixed sufficient statistic** (exact but
descriptive), **adaptive submodularity** (the planner's law). No framework covers the
integrated object; that's the gate's gap. Reframes **R1**: "operator composition" is
the wrong shape (the operator is stateful / non-idempotent / history-dependent), so
the object is a controlled process on the reservoir posterior (POMDP), and adaptive
submodularity is the *only* compositional law that can survive statefulness — R1 is
exactly whether it does. New probe knob: greedy gap vs off-diagonal induced-$\Sigma$
mass.

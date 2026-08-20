# LOG — bed-correlated-likelihood

Prepend-only, newest first.

## 2026-07-15 — SESSION HANDOFF (session 2): R1 probe built, greedy trapped, theory re-scoped

**Arc.** Session opened on a conceptual question (composition-of-operators theory for repeated
CI testing on one sample) and turned into building + running the R1 go/no-go probe. Net: the
theory core's central assumption is **falsified in a useful way**, and the guarantee target is
re-scoped.

**Done this session (each has its own LOG entry below + a notes/ artifact):**
1. Composition-theory framing of the ceiling → `notes/deriv-composition-of-tests.html`. Three
   established composition frameworks, one facet each; "operator algebra" is the wrong shape →
   belief-process/POMDP; adaptive submodularity is the only compositional law that could survive.
2. Built the exact enumerable R1 probe (`src/bed_ceiling/`, 27 tests, ruff+ty clean). Tier A
   (3-var) + harder stress test (4-var/24-test/binding budget via `dags.py`).
3. Epiplexity (Wilson lab) evaluated → `notes/lit-epiplexity-third-axis.html`: not the objective,
   kept as an orthogonal **third axis** (compute-boundedness).

**Load-bearing results (inlined so they survive artifact loss):**
- Tier A (3-var): adaptive submodularity of raw info gain is FALSE (violation rate 5%→42% as n
  grows), max_excess ~0.2 bits, YET greedy/OPT ≥ 0.994. Near-optimality was an easiness artifact.
- Stress test (4-var, 8 structures/7 targets, binding budget): greedy IS trapped —
  greedy/OPT = 0.9615 (n=4,b3), 0.9568 (n=4,b4), 0.9505 (n=5,b3), 0.9504 (n=6,b3). ~10× the
  Tier-A gap. Gap WIDENS as the ceiling loosens, then plateaus ~0.95. Still ≫ worst case (0.632).
- **Three orthogonal axes of the shared reservoir:** (1) depletion → statistical ceiling;
  (2) correlation/synergy → planning difficulty (this is what costs greedy, NOT depletion);
  (3) compute-boundedness → epiplexity (assumed away).
- **Re-scoped R1 / viability gate:** stop trying to prove exact adaptive submodularity (false);
  chase a **submodularity-ratio / bounded-synergy guarantee (Das–Kempe), γ≈0.95** read off the
  correlation structure. Not the pessimistic 1−1/e.

**What NOT to re-pursue / superseded:**
- Do NOT try to prove "depletion preserves adaptive submodularity" — Tier A shows it's false.
- Do NOT read greedy as robust from Tier A alone — the stress test shows it loses ~5% on rich
  instances; that near-optimality was a small-instance artifact.
- Do NOT swap the planner objective to epiplexity (category mismatch: data-selection vs our
  model-selection; anti-submodular; doesn't fix the synergy trap). Keep it as positioning + axis 3.
- Do NOT claim "depletion is what breaks greedy" — it's correlation; the gap grows as the ceiling
  LOOSENS.

**Env quirks (this environment):**
- Project is NOT under git (no repo) — cannot commit; `git init` needed if version control wanted.
- Exact-OPT DP over the 24-test menu is only affordable to **budget 4** (~15s at n=4, ~65s at
  n=6 budget 3); budget 5+ times out → needs branch-and-bound / pruning before going deeper.
- pytest collects any module-level `test_`-prefixed name imported into a test file (bit us once:
  the public `ci_outcome` was originally `test_outcome`). Keep library fns off the `test_` prefix.
- (Carried from session 1: Bash blocked on `~/projects/bed-d-sep` paths — use Read/Write/Edit.)

**Entry point next session:** read this block → `PLAN.md` "Load-bearing open risk" (R1, now
re-scoped) + "Next actions". Concrete next action: **(a)** attempt the submodularity-ratio /
bounded-synergy bound (γ from the correlation structure) — the real viability question; OR
**(b)** Tier B — sweep the greedy gap vs off-diagonal induced-Σ mass to tie γ directly to
meta-dependence (`experiments/run_gap_vs_n.py` is the closest existing harness; needs a Σ-mass
knob added). Reproduce sanity: `uv run pytest -q` (27 green); `uv run python experiments/run_probe.py 6`.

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

## 2026-07-14 — SESSION HANDOFF: framing + novelty gate + sequencing (session 1)

**Verdict:** methods paper scoped and gated. Novelty verdict **REFINE** — the
integrated object is unclaimed but flanked on every axis; lead with the theory
core, not the eval/DP applications. No code yet; project runs as a dual-use
co-thread behind bed-d-sep.

**Done this session**
- Literature survey (BED under correlated likelihoods) → the **shared depletable
  information source** framing: θ→D→{queries}, where inter-query correlation AND a
  finite information ceiling both emerge from conditioning on one reservoir D.
- Scope fixed via plan-interview (see PLAN.md "Interview decisions"): setting B;
  discrete-identification target; planner is the headline; reservoir-summary
  surrogate first (fallback induced-Σ); adaptive-submodular planner; eval + DP
  demoted to illustrations.
- Adversarial novelty gate: 4 asta search waves + citation-tree expansion on the
  two closest anchors. Full encirclement map + citations: notes/lit-novelty-gate.html.
- Sequencing (decide-priority): bed-d-sep = de-risked floor; theory = dual-use
  co-thread; viability gate DECOUPLED from bed-d-sep's submission (theory may lead
  → bed-d-sep becomes its causal-discovery application).

**Load-bearing facts (inlined so they survive artifact loss)**
- Closest scoop threats (asta-verified 2026-07-14): **Frazier–Powell–Dayanik 2009**
  (knowledge-gradient, correlated beliefs) owns the planner-under-correlation;
  **DP-BAI (Chen et al. 2024, ICLR)** + **Blind Targeting (Shchetkina 2025)** own
  the DP app; **Active Testing (Kossen et al. 2021)** + the **Zrnic–Candès "Active
  Statistical Inference" (2024)** PPI-for-eval tree own the eval app — incl.
  Best-Arm-ID with LLM Judges (2026) and SIREN winner's-curse adaptive benchmarking
  (2026, = the depletion phenomenon).
- Depletion-ceiling theory already owned: max-information / DP composition
  (Rogers–Roth–Smith–Thakkar 2016); adaptive data analysis (Dwork et al. 2015).
- **Surviving differentiator — defend this sentence or the paper folds:** "a
  Bayesian shared-source planner with a provable guarantee under a finite
  information ceiling."

**Open (load-bearing) — R1**
Does the finite-ceiling / depletion constraint PRESERVE adaptive submodularity, or
break it (as correlation broke plain submodularity)? Probe = synthetic toy with an
enumerable reservoir D; greedy adaptive-submodular vs the exact computable optimum
as the reservoir depletes. Dual-use: also validates bed-d-sep's greedy selection.
Decides whether the theory core has a theorem or a counterexample.

**What NOT to re-pursue / superseded**
- Do NOT reframe eval or DP as the paper's headline empirical showcase — both are
  crowded and being colonized in 2025–26. Illustrations only.
- Do NOT resurrect "promote paper 2 only after bed-d-sep is submitted" — corrected
  (conflated scheduling with viability); the theory may lead.
- Do NOT resurrect the solo-premise "split-execution dominated / hand theory to one
  collaborator" branch — team works on everything together; no per-person split.
- Do NOT claim the general "BED under any non-factorizing likelihood" setting —
  crowded (Iqbal non-exchangeable; ECED). The reservoir/ceiling framing is the
  sharper, defensible one.

**Env quirks (this environment)**
- Bash is blocked on `~/projects/bed-d-sep` paths ("sensitive path in command —
  protected"); use Read/Write/Edit (which work) for that repo, not shell.
- asta-mcp `get_citations` on high-cite papers returns huge payloads saved to a
  scratchpad file — query with jq, don't inline. (Those dump files are NOT
  load-bearing; conclusions are in notes/lit-novelty-gate.html.)

**Entry point next session:** read this project's `PLAN.md` → `notes/lit-novelty-gate.html`.
Next action: bed-d-sep manuscript (pull/interpret E9, scaffold LaTeX per
bed-d-sep/PLAN.md) as the team focus, with the R1 toy probe as the dual-use
side-task. Scoop re-check ~Oct 2026 (PPI-eval tree + DP-BAI / Blind-Targeting
citers).

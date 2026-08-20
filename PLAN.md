# bed-correlated-likelihood: BED over a shared, depletable information source

<!-- session-handoff:begin (2026-08-20) -->
**Branch.** `claude/fix-stale-docstrings` off `main`, three commits (`fa0c3a6` code fixes,
`6486c0e` docs/handoff, `47305bc` regenerated map), unmerged, no remote. `main` already
carries the six docs commits (`9b970d1..f89bc50`) from earlier this session. Merge with
`git checkout main && git merge --ff-only claude/fix-stale-docstrings`.
Repo has a pre-commit hook requiring `claude/*` branches — committing from `main` is
rejected, so branch before staging.

**UNCOMMITTED WORK IN ANOTHER REPO — do this first.** `~/projects/bed-d-sep` has the whole
manuscript boundary cleanup applied but NOT committed: 17 modified files, plus an untracked
`manuscript/.gitignore` that needs an explicit `git add` or it will be missed. Verified
working (`make paper` produced a 74 KB `build/main.pdf`, zero LaTeX errors). If that tree is
discarded, the entire manuscript cleanup is lost. Commit it, then `make overleaf-pull` and
`make overleaf-push`, then confirm with `git ls-tree overleaf/main` that only manuscript
contents crossed.

**Where the research stands.** R1 is re-scoped, not closed. Exact adaptive submodularity is
FALSE and greedy is measurably trapped (γ≈0.95), so the viability gate is now a
submodularity-ratio / bounded-synergy bound (Das–Kempe) — which exists neither in code nor
on paper. Read "Load-bearing open risk" below.

**Corrections from the 2026-08-20 code map — all now closed.** The four code-side items
(ratio floor, three stale docstring sets, the `alpha` docstring, `reservoir.py`'s 3-variable
framing) are fixed in `fa0c3a6`. The three PLAN-side ones (setting scope, decision 3 status,
tightness blocked) were applied earlier. The ratio floor turned out to be **latent** — no
number was affected; see the 2026-08-20 LOG entry. Nothing on that list is still open.

**Still genuinely open** (in the plan body, not defects): nothing computes the ceiling
I(θ;D); decision 3's reservoir summary is decided but unbuilt; no test asserts any
load-bearing number, and nothing is persisted to disk.

**Env quirks.**
- Exact-OPT DP is affordable only to budget 4 (~15 s at n=4; ~65 s at n=6 budget 3);
  budget 5+ times out. `run_stress.py` DEFAULTS to `max_budget=5`, so the bare invocation
  is the one that hangs.
- `run_gap_vs_n.py` argv is `[budget] [n ...]`, positional and unguarded — passing bare n
  values silently runs a budget sweep instead.
- pytest collects any module-level `test_`-prefixed name imported into a test file; keep
  library functions off that prefix.
- `pytest` is not on PATH — use `.venv/bin/pytest`.
- This harness blocks Bash on `~/projects/bed-d-sep` paths and on any command matching
  `**/*.tex`, and that repo is read-only to the agent — hand the user a script under
  `~/.cache/` instead of editing directly.
- asta-mcp `get_citations` on high-cite papers returns huge payloads; query the saved file
  with jq rather than inlining it.
- `.gitignore` covers `__pycache__/`, `.venv/` and the pytest/ruff caches, so an untracked
  entry in `git status` is real and worth reading.

**Entry point.** Read "Load-bearing open risk" below, then pick one:
(a) attempt the submodularity-ratio / bounded-synergy bound with γ read off the correlation
structure — the real viability question, and the gate the paper turns on;
(b) Tier B — sweep the greedy gap against off-diagonal induced-Σ mass to tie γ to
meta-dependence. Harness is `experiments/run_gap_vs_n.py`, but **the Σ-mass knob does not
exist**: `dags.py:24` `build_joint(..., w=1.6)` is the nearest seam and no script exposes
`w`, so it needs plumbing first;
(c) NEW, cheapest — instrument the ceiling from the OPT plateau. OPT saturates at the
extractable information for that n (0.0844 at n=4, 0.1229 at n=6, flat from budget 3), which
is a measured ceiling quantity already sitting in output that is currently thrown away. This
is the first concrete route into the tightness sub-question, which PLAN lists as blocked.

**Exit criteria** (all re-run and passing 2026-08-20, post-fix):
- `.venv/bin/pytest -q` → `27 passed`; `.venv/bin/ruff check .` and `.venv/bin/ty check` clean
- `uv run python experiments/run_gap_vs_n.py 3 4` → `opt=0.2174 greedy=0.2090 ratio=0.9615`
- `uv run python experiments/run_probe.py 4 6` → 44/849 and 283/1500 violations, min ratio
  0.9964 at n=6 budget 3, no degenerate budgets reported

**Deviations from the agreed plan** (agent-decided, both stated at the time): the docs work
was reordered so PLAN corrections preceded the handoff and the map was generated last; and
the "(noisy) functional" wording was NOT softened as originally proposed, because the
noiseless-given-D probe is a deliberate special case and softening would have narrowed the
theory to match a toy.

**Scratchpad.** Nothing to promote. Temporary scripts written for the user were deleted
after use; this session's output is entirely committed except the bed-d-sep tree noted above.
<!-- session-handoff:end -->

Methods/theory paper. General Bayesian experimental design where every
"experiment" is a query against ONE fixed information reservoir, so query
outcomes are correlated (through the shared data) and the reservoir's
information depletes toward a ceiling. Companion to `~/projects/bed-d-sep`,
which is the causal-discovery *application* (active CI-test selection) and the
uncontested empirical flagship; this project generalizes its correlated
one-dataset channel.

Status: R1 probe CODE EXISTS (`src/bed_ceiling/`, exact enumerable toy, 27 tests
green). Framing + adversarial novelty gate done 2026-07-14 (notes/lit-novelty-gate.html).
R1 partially resolved 2026-07-15 (adaptive submodularity false, greedy trapped ~5%,
γ≈0.95 target). Running as a **dual-use co-thread** behind bed-d-sep (see Sequencing)
— NOT cold-parked. Cross-session state: the handoff block above.

## Setting (candidate B)

One latent = the shared source. Generative model θ → D → {T_k}: a target θ
generates a finite reservoir D; each query T_k is a (noisy) functional of the
SAME D. Both departures from standard BED emerge from conditioning on D:
- **correlation** — T_j, T_k are dependent even given θ (shared-D noise), so the
  likelihood does not factorize;
- **depletion** — the posterior over D concentrates, so future queries face a
  finite information ceiling. Standard BED assumes fresh i.i.d. draws (no
  depletion); this is the departure.

_Probe scope (stated 2026-08-20):_ the setting above is the general one; the R1
probe deliberately instantiates its **noiseless-given-D special case**. A query is
a hard χ² threshold on the shared contingency table (`ci_tests.py:90`) and
conditioning is exact masking (`belief.py:104`), so given D there is zero query
noise and **100% of the measured correlation is shared-D correlation**. That is the
point — added query noise would only dilute the mechanism under test. Keep the
"(noisy)" generality in the paper's setting; the probe is the clean instance.

## Interview decisions (2026-07-14)

1. **Inference target: discrete identification everywhere** — pick the best
   element of a finite set (eval → best model / top-k; DP → which hypothesis;
   causal → MEC). Chosen over continuous estimation to keep the
   adaptive-submodular planner valid.
2. **Headline contribution: the planner** — resting on the generative model +
   an efficient utility (EIG/VoI) estimator.
3. **Source-posterior surrogate: low-dim reservoir summary first**; keep a clean
   seam to pivot to **induced-Σ marginalization** (bed-d-sep's route) if it
   dead-ends. _Status (2026-08-20): DECIDED, NOT IMPLEMENTED._ Neither branch
   exists in code — `belief.py:75` carries the full exact joint, which the toy can
   afford, and there is no surrogate seam. Expected at this stage, but the decision
   must not be read as built.
4. **Planner: adaptive-submodular surrogate first**; amortization deferred /
   possibly its own project.
5. **Novelty seam:** primary = the integrated object (correlation + finite
   ceiling emergent from one shared-source model, planned against WITH a
   guarantee under the ceiling). The gate narrowed this — see below.
6. **Applications: eval + DP, DEMOTED to illustrations** (both crowded — gate).
   bed-d-sep (causal discovery) is the real empirical flagship.

## Novelty gate (2026-07-14, asta-verified) — verdict REFINE

Full encirclement map + citations: notes/lit-novelty-gate.html. Verdict:
- The integrated object is UNCLAIMED, but every component is owned separately,
  and both showcase applications (eval, DP) are crowded and fast-moving.
- **Lead with the THEORY CORE** (generative model + ceiling + planner guarantee
  — the thing all neighbor lineages structurally lack), NOT eval/DP as headline
  showcases. Uncontested empirical ground is bed-d-sep.
- The one-sentence differentiator this project must defend: **"a Bayesian
  shared-source planner with a provable guarantee under a finite information
  ceiling"** — because "best-model ID under budget" (PPI-for-eval) and
  "correlated-belief VoI" (Frazier 2009) are both taken.
- **Do NOT broaden to "BED under any non-factorizing likelihood"** — that setting is
  crowded (Iqbal non-exchangeable; ECED). The reservoir/ceiling framing is the
  sharper and defensible one. (Gate dead end, 2026-07-14; relocated here from the
  session-1 LOG handoff so it survives that entry's removal.)
- **Frequentist dual = adaptive data analysis (ADA)** (verified 2026-07-19,
  `notes/lit-ada-frequentist-dual.html`): ADA is the distribution-free treatment of
  axis-1 depletion — one sample answers only ~linear adaptive queries naively,
  ~n² with DP/reusable-holdout stabilization, and n^{3+o(1)} is efficiently
  impossible (Dwork–Feldman–Hardt–Pitassi–Reingold–Roth STOC 2015 + Science 2015;
  Hardt–Ullman FOCS 2014; Rogers–Roth–Smith–Thakkar max-information FOCS 2016).
  We are the model-based dual (ceiling = I(θ;D), adaptivity valid by the
  likelihood/stopping-rule principle IF the model holds). Silent on axis-2
  (planning), so the differentiator stands; cite as the frequentist dual, not a
  competitor.

## Load-bearing open risk

**R1 (dominant):** does the finite-ceiling / depletion constraint PRESERVE
adaptive submodularity, or break it (as correlation broke plain submodularity)?
The synthetic-toy probe — enumerable reservoir D, greedy vs exact optimum as the
reservoir depletes — decides whether the theory core has a theorem or a
counterexample. Dual-use: it also validates bed-d-sep's greedy selection.

_Reframe (session 2, notes/deriv-composition-of-tests.html):_ "repeated test on one
sample" is NOT an operator algebra — the operator is stateful, non-idempotent,
history-dependent (its transfer function is the current reservoir posterior). The
right object is a controlled process on that posterior (a POMDP with the reservoir
summary as belief state), and **adaptive submodularity is the only compositional
law that can survive statefulness** (it holds pointwise over histories). So R1 =
exactly whether that law holds; positive → a genuine composition theorem, negative
→ generic POMDP-hardness → the downgrade. Existing composition theories cover one
leg each and none the whole: max-information / adaptive data analysis (the ceiling,
already owned → scoop threat), the MI chain rule under a fixed sufficient statistic
(exact but descriptive), adaptive submodularity (the planner's law).
- **Added probe knob:** measure the greedy gap as a function of off-diagonal
  induced-$\Sigma$ mass — does meta-dependence accelerate depletion (hurts) or add
  redundancy submodularity already handles (helps)?
- **Tightness sub-question:** is the additive max-information bound tight enough to
  be the ceiling the planner plans against, or only a loose envelope (forcing the
  sample-specific chain-rule ceiling, which is harder to certify)?
  _Blocked (2026-08-20): no code hook._ Nothing computes I(θ;D) or any
  max-information bound; depletion is currently observable only indirectly, as
  EIG→0. This sub-question cannot be answered until the ceiling is instrumented.

**Measurement caveat — RAISED AND CLEARED 2026-08-20.** `probe.py` scored any budget with
`optimum ≤ 1e-12` as `ratio = 1.0`, which could only inflate a minimum-over-budgets
headline. Re-run with degenerate budgets excluded: **zero budgets are degenerate at n=4 or
n=6**, so no reported number was affected — Tier-A's "min ratio 1.0000" at n=4 is real, not
an artifact. The floor never fired because OPT *saturates* at the extractable-information
ceiling (0.0844 at n=4, 0.1229 at n=6) once the menu is exhausted, rather than decaying
toward 0. The code now returns NaN and excludes such budgets explicitly, closing the
failure mode for richer instances where OPT could start near zero.

_That saturation is itself the depletion signal_ — the plateau height IS the extractable
information at that n, which is the closest thing the probe currently has to a measured
ceiling. Worth considering as the cheap instrument for the tightness sub-question above.

_Tier-A result (2026-07-15, see LOG + `experiments/run_probe.py`):_ adaptive
submodularity of the raw info-gain objective is **FALSE** under the shared reservoir
(pointwise violation rate ↑ to ~42%, driven by shared-D correlation, NOT by ceiling
tightness — it rises with n), **yet greedy stays ≥0.994 of optimum**. So the theory
target shifts: don't prove adaptive submodularity — it doesn't hold. Chase instead
**(a)** an EC²-style adaptive-submodular *surrogate* objective (Golovin–Krause–Ray,
a neighbor in the gate map), or **(b)** a *weaker* guarantee via bounded synergy /
submodularity ratio (Das–Kempe).

_Harder stress test (2026-07-15, 4-var / 24-test / binding budget, see LOG):_ the Tier-A
caveat was right — greedy IS trapped once the instance is rich (γ ≈ 0.95 vs OPT, ~10× the
Tier-A gap), and the gap **widens as the ceiling loosens**. Two conclusions fix the theory:
- **Separate the effects — now three axes** (see `notes/lit-epiplexity-third-axis.html`).
  (1) *depletion* → statistical information *ceiling* (how much is extractable);
  (2) *correlation/synergy* → *planning* difficulty (how well greedy tracks OPT — empirically
  the planning loss is the correlation's doing, not the ceiling's); (3) *compute-boundedness*
  → epiplexity (Finzi–…–Wilson 2026), the info a bounded observer can extract — orthogonal,
  currently assumed away (unbounded-compute planner, exact posteriors). Keep the three stories
  distinct in the writeup.
  - **Decision:** planner objective stays VoI/EIG (or its EC² submodular surrogate). Epiplexity
    is NOT the objective (category mismatch: data-selection vs our model-selection; doesn't fix
    the synergy trap; anti-submodular). Keep it as *positioning* + an *optional third axis* that
    only bites if CI tests are modeled as compute-limited estimators. Don't entangle the core
    with it (Jan-2026, crowded/moving citer cloud).
- **Direction (b) is now the target**, with γ read off the correlation structure (greedy
  degrades gracefully to ~0.95, nowhere near the pessimistic 1−1/e). Not (a)-first, not an
  exact-adaptive-submodularity claim (false).

## Sequencing (2026-07-14, resolved)

Team works on everything together (shared focus, NOT per-workstream assignment of
theory-to-one-person / coding-to-another). So the unit of execution focus is the
team, and **single-execution-focus + a shared dual-use co-thread** is the natural
fit — the "hand the theory guarantee to one collaborator and run true parallel
tracks" option is CLOSED (not how this team operates). Extra collective bandwidth
+ free idea cross-pollination in discussion let the co-thread and the R1 probe run
more actively than a solo researcher could.

- bed-d-sep is the de-risked **floor** (results exist, uncontested window) and the
  natural default focus; the theory core runs as a **dual-use co-thread** that may
  itself become the LEAD if its guarantee matures first (then bed-d-sep is its
  causal-discovery application — the original general→specific framing). See the
  viability gate.
- **Protect-the-floor rule** (replaces the earlier "defer paper-2 work" rule):
  bed-d-sep stays independently submittable and is never blocked by the theory's
  progress. Beyond that, push the theory as hard as its tractability rewards;
  prefer dual-use work, but purely-paper-2 work is allowed once the theory clears
  its viability gate (R1 positive) — NOT gated on bed-d-sep's submission.
- Bidirectional channels: *application→theory* (bed-d-sep's Σ, shared-regression
  correlation, |Z|-power schedule, E5/E6 results = the facts the theorem must
  match); *theory→application* (a clean ceiling formalization sharpens
  decision 14, may tighten its EIG derivation, and supplies the "beyond causal
  discovery" motivation).

## Viability gate & revisit triggers

The theory paper's gate is its OWN viability — **a guarantee in hand + the
differentiator sentence surviving** — NOT bed-d-sep's submission status (2026-07-14
correction: conflated scheduling with viability). R1 re-scoped 2026-07-15: exact
adaptive submodularity is FALSE (Tier A) and greedy is measurably suboptimal (stress
test), so "R1 positive" now means **a submodularity-ratio / bounded-synergy guarantee
(γ ≈ 0.95 empirically) that survives the correlation and holds under the ceiling** — not
"depletion preserves adaptive submodularity." Submission ORDER is decided late by
readiness; both orders are scientifically clean:
- theory guarantee lands fast → **theory paper leads**, bed-d-sep is its
  causal-discovery application (original general→specific framing);
- guarantee slow/uncertain → **bed-d-sep ships standalone**, theory generalizes it.
- Only hard constraint: bed-d-sep (the de-risked floor) stays independently
  submittable — the theory's uncertainty must never stall the sure paper.
- **Downgrade** the theory to a discussion section / short note if R1 breaks with
  no clean surrogate.
- **Fold entirely** if the integrated object is published first — re-check the
  Zrnic–Candès PPI-for-eval tree + DP-BAI / Blind-Targeting citers ~Oct 2026.
- (Sequencing resolved 2026-07-14 — team works on everything together; no
  per-person allocation branch to revisit.)

## Next actions

1. bed-d-sep mainline: pull/interpret E9, scaffold the manuscript (its plan).
2. R1 toy probe — Tier A + harder stress test DONE (greedy trapped, γ≈0.95, gap grows
   with n; see LOG). Next: (a) THEORY — a submodularity-ratio / bounded-synergy bound
   (Das–Kempe) with γ read off the correlation structure, the real viability question;
   (b) Tier B — sweep the greedy gap vs off-diagonal induced-$\Sigma$ mass to tie γ to
   meta-dependence directly; (c) optional — EC²-style adaptive-submodular surrogate
   objective as an alternative route to a clean guarantee.
3. Keep the theory co-thread's idea-capture live in notes/ as bed-d-sep drafting
   surfaces generalizations (shared discussion is the channel).

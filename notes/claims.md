# Claims and evidence ledger

Curated primary state — edited in ordinary commits, never regenerated. Claims are
what the paper will assert; evidence is what backs them *today*. Numbers here must
match `../LOG.md`. Project map: `main.html`. Decisions and execution order:
`../PLAN.md`.

---

# Core claim — the differentiator

## Exact wording

> "A Bayesian shared-source planner with a provable guarantee under a finite
> information ceiling."

From the 2026-07-14 novelty gate. The paper folds if this sentence stops being
defensible — it *is* the viability gate (`../PLAN.md`).

## Evidence

- **The integrated object is unclaimed** — asta-verified encirclement, four search
  waves plus citation-tree expansion on the two closest anchors.
  `lit-novelty-gate.html`.
- **Every component is separately owned**, which is precisely why the *integration*
  is the claim: correlated-belief VoI (Frazier–Powell–Dayanik 2009); the
  ceiling / max-information line (Rogers–Roth–Smith–Thakkar 2016; Dwork et al.
  2015); best-model ID under budget (the Zrnic–Candès PPI-for-eval tree).
- **The frequentist dual is not a competitor** — ADA treats axis-1 depletion
  distribution-free and is silent on axis-2 planning.
  `lit-ada-frequentist-dual.html`.
- **The "provable guarantee" half is NOT evidenced.** No guarantee exists, in code
  or on paper. This is the load-bearing gap in the sentence.

## Required experiments

- The submodularity-ratio / bounded-synergy bound (Das–Kempe), with γ read off the
  correlation structure. This is the viability gate itself.
- Tier B — greedy gap against off-diagonal induced-Σ mass, tying γ to
  meta-dependence. **Blocked:** the Σ-mass knob does not exist (`dags.py:24`'s `w`
  is the nearest seam and no script exposes it).
- Instrument the ceiling. Nothing computes I(θ;D), so "under a finite information
  ceiling" is currently asserted rather than measured.

## Figure/table support

None — no manuscript yet.

## Known weaknesses

Found 2026-08-20 by a full code map; the open code-side items are listed in
`../PLAN.md`'s handoff block.

- "Provable guarantee" has no proof and no candidate proof.
- The ceiling is never computed; depletion is visible only indirectly, as EIG→0.
- The probe is the noiseless-given-D special case. Deliberate — it isolates shared-D
  correlation — but a reviewer will ask whether the result survives query noise.
- Decision 3's reservoir summary is decided, not implemented. The "Bayesian planner"
  currently runs on an exact enumerable joint that does not scale.

## Reviewer objections

- *"This is Frazier 2009 renamed."* → Frazier owns correlated beliefs but has no
  finite ceiling. The depletion axis is the separator.
- *"This is adaptive data analysis."* → ADA is distribution-free and silent on
  planning; we are the model-based dual. Cite it, do not contest it.
- *"Your applications are crowded."* → Conceded. Eval and DP are illustrations;
  bed-d-sep is the uncontested empirical ground.
- *"Does the guarantee survive if the model is wrong?"* → No, and the paper must say
  so plainly: adaptivity is valid by the likelihood/stopping-rule principle *if* the
  model holds.

## Status

**AT RISK.** Half the sentence is evidenced (shared-source planner; unclaimed
integration), half is not (provable guarantee). Scoop re-check ~Oct 2026 on the
PPI-for-eval tree and the DP-BAI / Blind-Targeting citers.

---

# Secondary claim — greedy degrades gracefully, not catastrophically

## Exact wording

> "Under a shared depletable reservoir, exact adaptive submodularity fails, yet
> greedy retains γ ≈ 0.95 of the optimum — far above the 1−1/e worst case."

## Evidence

- Adaptive submodularity is **false**: pointwise violation rate 5% (n=4) → 42%
  (n=12, 14), max_excess ~0.20 bits. The rate *rises* with n, so the driver is
  correlation, not ceiling tightness. `../LOG.md` 2026-07-15.
- Greedy is trapped on rich instances (4-var / 24-test / binding budget):
  0.9615 (n=4, b3), 0.9568 (n=4, b4), 0.9505 (n=5, b3), 0.9504 (n=6, b3).
- Reproduced 2026-08-20: `.venv/bin/pytest -q` → 27 passed;
  `run_gap_vs_n.py 3 4` → `ratio=0.9615`, exact.

## Required experiments

- ~~Re-check Tier-A's n=4 "min ratio 1.0000" with degenerate budgets excluded.~~ Done
  2026-08-20: no budget is degenerate, the figure stands.
- Extend past budget 4 — exact-OPT DP times out at budget 5+; needs branch-and-bound
  or pruning.

## Figure/table support

None yet. The two obvious artifacts are γ-vs-n and γ-vs-Σ-mass.

## Known weaknesses

- ~~A measurement bug touches the headline.~~ **Raised and cleared 2026-08-20.** The
  `ratio = 1.0` floor on degenerate budgets could only inflate a minimum, but zero
  budgets are degenerate at n=4 or n=6 — OPT saturates at the extractable-information
  ceiling rather than decaying to 0, so the floor never fired and no reported number
  was affected. Code now excludes such budgets explicitly.
- **No number is asserted anywhere.** `tests/test_probe.py` checks well-formedness
  only, and `tests/test_policy.py:5-7` explicitly declines to assert the (1−1/e)
  bound. Nothing is persisted — the scripts print to stdout and there is no
  `results/` directory, so every figure above survives only as prose.
- γ ≈ 0.95 is read off printed output by hand; there is no `gamma` symbol in the
  codebase.

## Status

**SUPPORTED.** Direction and magnitude reproduce exactly, and the one measurement
caveat was raised and cleared on 2026-08-20. The remaining gap is coverage, not
correctness: no number is asserted in a test, and nothing past budget 4 has been
computed.

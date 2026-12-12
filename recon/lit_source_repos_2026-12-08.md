# Source-code research logs surfaced by the new --source channel (2026-12-08)

The GitHub code channel found two non-paper sources with numbers. Both are
literature inputs (LIT_CACHE rows 73-74), not adopted bytes.

## `Acceleratorer/quantum-circuit-compilation-clean` (research log, 2026-11-27)

* `knowledge/directions/D-005-width-preserving-bm-history.md`: **closed no-go**.
  Their source-owned exp-063 DQI = 356,677.49 mean T @ Q=890; a tie with their
  leader needs <=279,171.55T (21.73%), the buffered screen gate 273,588.12T
  (23.30%). The released BM circuit is 442,397T @ Q=1,837 => Q^2T about 6.75x
  their tie allowance. The screen found no corresponding BM-history state in
  their pinned builder. Projected portfolio 34.737 (+0.233 over their leader)
  **only if** the 83,089T saving is achieved; subjective 5-15% success range.
* `knowledge/directions/D-004-public-392k-dqi.md`: **parked**. Their exp-074 DQI
  profile = 318,972 static Toffoli @ Q=900; `decoder_return` 109,515 (largest
  stage), four D16 substitutions only 850T. Required mean-T cut 37,346.25
  (11.81%) to match `Cat with 2 Qubits` at 34.50408 on 2026-11-26.
* `knowledge/claims.md`: C-001 (width-preserving BM history recovery) remains
  `hypothesis / confidence low / untested`.

Verdict: **independent confirmation of our own BM closure, no transferable
number to our generator**. Their 318,972 static Toffoli @ Q=900 matches our
shipped family's 318,972 exactly — the two agents converged on the same public
circuit, so the "independent" measurements are not independent evidence of a
new mechanism.

## `any-context/kaggle-google-quantum-ai` (score registry, 2025-10/11)

Historical scores only (best public 1.11751, rank 710; submission registry max
25.14). No score >=34, no 18-file tree. Its `tools/evo/` search kernels and
`dqi_salt_summary.py` are interesting but the salt route is already closed by
measurement in our ledger. Verdict: OUT-OF-SCOPE.

## Conclusion

The new code channel found real sources, and they confirm rather than overturn
the closure: no tree above 33.62521, no portable BM number. H196's bytes route
is killed; its mechanism port is still untested and remains the only active
research question.

## Kaggle `yuna5577/vqcc-33-62521-why-330-teams-tie-measured` (2026-12-08)

Independent measurement notebook, no tree. Numbers (LIT_CACHE row 76):
332 teams tie at 33.62521; chemistry C=44 would be +0.07 but the best single
column drop lands at **several hundred mHa vs a 20 mHa bound**, and a penalised
L-BFGS refit at C=44 also failed; DQI has ~**0.87 expected failures** per scoring
run and one failure costs ~**−0.051**; invsqrt cost is a hash-seeded random draw
(4x shots → half the spread). All three independently confirm our closures.
Verdict: research-ledger, no transferable gain.

## Liveness profile of the published BM decoder (H196 port target)

From the repo's own `circuits/discovered/liveness.json`: 374 phases; overall
peak 1,837 q; persistent 840 (the fixed syndrome). `init`/`zlin` peak at **863**
(inside our 865 budget); `bm/seed` 887, `bm/r00` 942, `bm/r01` 990 … `bm/r68`
1,813; `euclid/R` and `euclid_inv/R` peak 1,837. Only 2/374 phases fit our
budget. Live ancillas grow ~13 per BM round, reaching ~997 at peak versus our
A<=25 — a 40x live-workspace reduction is the exact mechanism target.

## alexon-v8/quantum-circuit-compilation-invsqrt — a fabricated PASS badge (LIT_CACHE row 81)

The highest-value lead of the day: Q=51, 220 Toffoli, claimed QxC = 22,411.95 (our
36q/60,127.79 is 2.6x worse). Its badge claims "Official Verifier PASS" but the repo
ships its OWN `verify_submission_invsqrt.py`, which only computes cost, sets
`status: PASS` unconditionally with a 50-shot check, and uses a 6.85 rotation cost
instead of the official 7.1. The unmodified official verifier (validated against our
own 19ac00a3, which PASSes with 200,540,928 shots) **fails** their invsqrt.kmb:
`x=1: phase error -3.119e-01 turns exceeds tolerance 5.960e-08`. Dead: a
wrong-function circuit cannot be adopted at any cost.

## Quantified #4 target (H198)

Holding our invsqrt + chemistry fixed, #4 needs DQI cost <= 282.81e9 (mean T 293,089 at
Q=900, R=1.19126) — a 7.28% DQI cut. The full Q/T surface to beat:
Q=910 -> 309,206; Q=924 -> 299,908; Q=940 -> 289,785; Q=960 -> 277,836.

## b05204047elias/vqcc-dqi-889q-source-tree — the generator our lane said did not exist

Built locally from source (our kickmix, 149 s reproducible):
`BUILT dqi.kmb 7cbe8ecf6f6e... / 455590024 bytes in 149s` — matching the vendor's
SHA table exactly. Generator asserts **Q=889, 384,003 static Toffoli-like**.

* Comparison: ours 900q / 318,972 static / cost 305.026e9; theirs Q²T = 3.035e11
  vs our 2.581e11 → **17.6% worse** → the shipped point is not adoptable.
* `WIDTH_COMPATIBILITY.md`: "The selected source model keeps the complete maximum
  at Q889... No whole-circuit width gain is claimed by this composition." The
  Q=840/865 assertions in v5b/v6 are internal sub-builders, not full widths.
* Helper family across variants: 10/18/22/24/30; documented phase budgets
  (62-T quotient phase, 191-T matched prefixes, 195-T returns, transpose14).

This unblocks ACTIVE_BUILD's stated blocker ("neither an in-place decoder source
nor the KMX assembler exists on disk"): both the decoder source and the assembler
are now on disk and reproducible. The lane's work is now a re-composition
(H199), not a search.

## Built-contract details for H199 (from the successful v7 build log)

`build.json` of the reproduced build: Q=889, 455,590,024 bytes, 53,911 classical
bits, `candidate = post_v3_fixed_v7_T_only`, `fixed_schedule = True`,
`j_min = 15`, and 65 `runtime_bindings` (the parameter surface). Notables:
`adaptive_gauge.expected_T_saving_exact = 21.650726134792` with
`normalization_instructions_per_direction = 307013`,
`adaptive_additional_quantum_bits = 0`,
`adaptive_candidates = 64`, `adaptive_count_cap = 7`,
`adaptive_fixed_zero_points = 69`,
`finish_geometry.finish_module = projective_finish_infinity3` (modulus degree 32,
infinity jet words 3, freed pivot field value 70).

The generator source is now durable at
`work/gens/b05204047elias_dqi_889q_generator/` (574 files) — it was volatile in
/tmp/opencode before. Next build step (H199): add a `--report-builders` pass that
prints each builder's own (allocated_qubits, static Toffoli) so the Q/T surface can
be measured instead of guessed, then sweep the helper schedule.

## H199 measured numbers (from the generator's own probe)

`check_key_boundary.py` (integration_v7) builds the key prefix with
`set_max_qubits(889)`, asserts `b.num_allocated_qubits == 865` (840 syndrome +
25 helpers = our ACTIVE_BUILD target width) and asserts
`expected_prefix = 101884 - 300 - 418 - 3 - 3 + 32 ≈ 101,192` Toffoli-like.
The full v7 circuit = 889 q / 384,003 static Toffoli.

Break-even at Q=865 (our formula): T ≤ 318,972 x (900/865)^2 = 344,681.
The prefix alone spends 101,192 of that budget and the family's whole circuit
spends 384,003 → over budget by 39,322 even at 11 fewer qubits than ours.
Two independent measurements dominate the family.

## Family surface measured through the lab builder

| variant | static T | Q | note |
|---|---:|---|---|
| integration_v7 | 384,003 | 889 | the shipped package build (sha 7cbe8ecf) |
| integration_v6 | 383,992 | 889 | sha e69fd546, 45,821,580 ops, 130 s |
| integration_v5b | — | — | build fails: NATIVE_COMPONENT_GATES.json absent (needs `prepare_component_gates.py`) |
| integration_v4 / v5 | — | — | pinned hosts only |

Both buildable points are dominated by our 900 q / 318,972 circuit. The value is
the BUILD PATH: `worker` → `dqi_gen` builder → measured (Q, static T) in ~130 s.

## v171 durability note (2026-12-12)

The GitHub mirror skips release assets >100 MB; v171's submission.zip is 151 MB
(Kaggle source zip sha dc2aeb33bdeb90e37658e29a0069c19e721b02b5f79db88277739e2d88d30487,
gate zip sha 9cb33950771a48a8). The mirror instead keeps
`work/sha_tables/sha_table_v171.txt` + `work/receipts/V171_RECEIPT.json`, and the
bytes are reproducible: `kaggle kernels output mizeroluckygall/quantum-circuits-33-63202-cost-surface-3-220`
yields the exact 160 MB source zip (sha dc2aeb33...), whose 18 members hash to the
recorded table. The source tree is public (Atakan Aldemir / cosmorin), so no
private bytes were lost.

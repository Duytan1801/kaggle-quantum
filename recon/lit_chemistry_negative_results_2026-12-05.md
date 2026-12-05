# Independent negative-results ledger — what is actually closed, and the one route that is not

2026-12-05. Pulled `manwithacat/vqcc-chemistry-negative-results` (8,220,249 B,
2026-12-03 17:21 UTC, Apache-2.0) via the global Kaggle CLI identity after the
autonomous daemon's `qaenv` identity failed. It contains `premises.csv` (15 rows),
a DQI failure atlas, a parquet ledger, and checkable CPU scripts.

## The verdicts that matter

| premise | status | our cross-check |
|---|---|---|
| **PM-12 component-price** — a hand-derived Toffoli/rank/counting floor is correct | **held** | Agrees with the measured `QUBIT_CAP=128` bound and the checked 185-product k=0 plan: no owned engine closes the hard groups. Do not re-litigate. |
| **PM-05 fixed-design-scope** — a closure priced alternatives within one design; a different construction beat it | held | Agrees with the two-family discovery (measurement-cache vs static-plan loaders). A new construction can beat a "closed" family. |
| **PM-04 dqi-draw-power** — 16-draw fast ranks are underpowered; rank with the 48-draw sweep | held | Exactly our 48-salt audit, which showed every public DQI file has P(k=0) 0.50-0.54. |
| **PM-09 angle-word-quantisation** — "angle words are fixed at the verifier's 8-bit quantisation, and integerisation/rounding methods tried are representative" | **DOUBTED** | **This is the open route.** Their note: *"A rounding method materially cheaper at high rank, or a different word code, would change the rounding cost that decided many chemistry closures."* And: *"7-bit integerisation is feasible with a GPU fit race and rounding with refit at a shape we did not try."* |

## Their measured negatives (useful to avoid repeating)

* Precision without refit: 12→11-bit words → `error_1` 76.9 mHa, `error_2` 29.7 mHa (limit 20); control 3.19 / 18.64 mHa PASS. So precision is a **joint variable with weights and offsets**, not an independent knob.
* Same factorization at 10 and 8-bit words → `error_2` 40.0 and 155.4 mHa (local prescreen); mrmeows reports ~111 mHa for plain 8-bit rounding of a good 10-bit fit.
* Gauge and offset descent on public factors: weakest-copy prune +0.29% λ_eff; fixed-word refit −0.08% after 10 stages, decaying toward ~−0.13%. Lambda is a **one-norm on a cusped surface** — which is exactly why the one-norm-kink refit (our v162, −0.008%) found a step that an ordinary gradient refit missed.
* mrmeows bounds the gain on a fixed factorisation near 0.5% (~0.17% of GM, author-reported) — this matches our finding that all weight refits are worth ≤0.0009 GM.

## Verdict

**H80 (NEW): the angle-word CODE is the one unclosed chemistry lever.** Rank (PM-12 held), rank budget (C=44 infeasible), loader construction (capped at 128 qubits) and weight refit (KKT/kink, ≤0.0009 GM) are all closed with numbers. A different integer→angle map at 7 bits that preserves both residuals and the gap is not, and PM-09 is explicitly *doubted* by its own authors.

Pre-registered test and kill criterion are in `work/RESEARCH_STATE.md` (H80).

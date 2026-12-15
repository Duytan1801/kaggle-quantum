# Deep read — 2612.20052 (Longoni): Agentic AI Optimization of a Verifiable 1/√x Circuit
Read 2026-12-15 (sections 4.5, 5.1, 5.2, 6, 7 — full method + results). Technique card:
`work/recon/technique_cards/2612.20052.md`.

## Key methods
1. **13-knob parameterization** of the kickmix invsqrt circuit: 5 fractional bit-widths
   (delta_bits, coef_bits, square_bits, product_bits, result_bits) + 8 cubic coefficients
   (poly_a/poly_b over two Horner intervals). Verifier, cost accountant, reference frozen.
2. **Closed loop**: propose → validate → **exact fixed-point surrogate screen** → build →
   screen verify → full verify → promote (frozen `verify_submission_invsqrt.py`, never
   modified; promote only if PASS and strictly lower).
3. **Surrogate economics**: bit-exact classical model, ~6 ms (n_p=6) / ~1.5 s (n_p=10) per
   candidate vs ~3 h full 64-shot verification (8 cores). Rejects register overflow and
   worst-case rel error > 2⁻²⁴.
4. **Fitness**: `static_cost − 3000 × margin_bits`, `margin_bits = −24 − log2(max_rel_err)`.
5. **Proposers**: random / anneal / CMA-ES(1+1, 1/5-rule) / **tabu (short-term memory; best
   at both scales)** / GA (pop 12–20, tournament) / LLM (semantic direction) / **hybrid (LLM
   direction + search repair)** / reflect (self-reprompt with the exact model verdict).

## Key results (numbers)
- n_p=10 (competition scale): reference 260 q / 7,735 T / 2,076,774 → hybrid champion 256 q /
  7,327 T / **1,939,830 (−6.6%, submitted)**; **tabu champion 251 q / 6,989 T / 1,819,124
  (−12.4%)** — not submitted: err/tol 0.952 vs 0.734 (error headroom consumed).
- n_p=6: reference 244 q / 6,473 T / 1,629,315 → tabu 231 q / 5,871 T / **1,402,426 (−14.0%)**.
- LLM's promotion was a **set-bit minimization of the coefficient constants** (free win —
  coefficients are rounded to integer × 2^−coef_bits inside the circuit anyway).
- LLM systematically overestimates the error budget (cannot evaluate the exact model); search
  finds feasible combinations but has no semantics. **Neither alone was sufficient.**
- The n_p=6 optimum does NOT transfer to n_p=10 (column-truncated multiplier error grows with
  operand width): screening proxies ≠ certification.

## Limits
- Exact model is hand-written per benchmark (no released code for other legs).
- LLM proposer needs an OpenAI-compatible endpoint; reflect proposer did not beat the champion
  in the smoke test; GA had a population-collapse bug (fixed by bounding refills).
- Search objective is a proxy (static cost + margin bonus), not the verified score.

## Research questions this raises for OUR campaign (literature-formulated)
- **RQ1** Can a bit-exact GF(256) fixed-point surrogate of the Reed–Solomon syndrome/BM
  arithmetic screen decoder proposals at ms scale (the paper's loop applied to the DQI leg),
  given the decoder is deterministic arithmetic with no shots in the inner loop?
- **RQ2** Does tabu + surrogate over the window-rewrite move set (WIDTHS × phase-check plans,
  22 compositions, 3 known-feasible) find feasible plans the 2^20 brute oracle did not?
- **RQ3** Does the LLM set-bit/refit move class transfer to the chemistry npz coefficients
  (244,110,464.141 floor) without consuming the chemistry error headroom (error_1/error_2 ≤ 0.02)?
- **RQ4** Why is de246c 3/3 on the board while our 5-6/8-screen variants are 0/3 — is the
  board salt distribution disjoint from alexchilton's private-1..7, and can a census over
  48 board-like salts replace the screen? (manwithacat's dqi_draw_risk.csv is the start.)

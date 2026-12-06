# GOALS — breakthrough goals + leverage map (agent-maintained)

## Last refresh: 2026-12-06 02:5x UTC — post-v163, strategy pass complete
# Operating point: v163 = 33.62270, rank 870 of 4,274; #4 = 34.16254; gap +0.53984 GM.
# Best public blend 33.62329 / plateau 33.62344 (RezOps, topic 765274).
# New #1 Z3C1oherence 35.36103 = +5.2% over public blend; "nothing public explains the gap yet."

## Verdict: NO priced or measurable lane remains open

Every goal ever ranked in this file is now CLOSED by a measurement of built bytes,
a hard bound, or an exact certificate. The full adjudication — with a file/line
pointer for each — is in `work/recon/strategy_pass_2026-12-06.md` §1. The two
decisive latest closures are:

| former goal | closure | evidence |
|---|---|---|
| **H64b** — conditional routing (last unpriced literature mechanism, +0.69 GM ceiling) | **CLOSED +0.00000 GM** | 288,611 CCX census: 0 branch-dependent conjugates `U_b=R_b^{-1}KR_b`; only 396 conditional CCX (0.14%), all classical HMR feedforward. `work/recon/h64b_conditional_routing_2026-12-06.md` |
| **H81** — rank/ensemble reduction (+0.354 GM ceiling) | **CLOSED** | R8 truncation error_2 15.55 Hartree = 775x the 0.02 rail; jinusun's C45 floor error_2 0.02035. `work/RESEARCH_STATE.md` 2026-12-06 02:1x |
| **H72/H48** — loader rank floor (+0.64758 GM ceiling) | **CLOSED** | verifier hard-enforces QUBIT_CAP=128; checked 185-product plan needs 88 wires vs 82 free and emits 259 CCX > shipped 245. `work/recon/loader_construction_families_2026-12-05.md` addendum |
| **H80** — word codes / joint word-weight fit | **CLOSED** | adjacent-swap codes fail error_1 0.22-3.31; 2-sweep polish through official verifier gives error_1 88.84, lambda_eff 668.35. `work/recon/h80_final_closure_2026-12-05.md` |
| **H78 / DQI byte swaps** — lower failure rate | **CLOSED** | 48-salt audit: best byte gain 0.00004 GM vs 0.051 GM one-failure penalty (1275x-bad bet); `0af13d33` has no moat-lab receipt. `work/recon/dqi_lane_closed_48salts_2026-12-02.md` |
| **G1 / sub-900-qubit DQI** (+0.98 GM ceiling) | **CLOSED** | spec fixes 70x12=840 syndrome qubits; all 60 ancillas used, 0 idle — Q=900 fully utilized. `work/evo/results.tsv` 2026-12-06 |
| **public-release adoption** | **SATURATED** | frontier ceiling 33.62344 is +0.00074 above us but is a DQI salt artifact; 24+ releases adjudicated to 0. `work/recon/topics_cache/765274.md` |
| **H59, H62, H63, H49, H31-H33, H51-H58, H65-H77, G2-G5** | **CLOSED / STALE** | full pointer list in `work/recon/strategy_pass_2026-12-06.md` §1 |

### Why the map is now empty (not a process failure)

- Every closed lane was killed by **measuring built bytes** with the unmodified
  official verifiers, not by re-pricing, re-seeding or re-reading a paper.
- The score is a geometric mean of three leg costs. Our invsqrt (36q, 60,127.79),
  DQI (900q, 316,113 T) and chemistry (405q, C45) are each within ~0.1% of the
  public floor. Closing +0.53984 GM needs ~4.8% on every leg or ~14% on one —
  architecture-scale, not adjudication-scale.
- RezOps independently re-verified the public per-task picks and concluded the
  leader's 35.36103 is +5.2% above them with "nothing public explaining it."

## Appendix — unpriced PRIVATE work (no target on disk; NOT build goals)

These are the only mechanisms that could span the gap. None has a priced
construction, bytes, or an editable generator in this workspace. They are
recorded so no future wake mistakes "no goal" for "no research".

1. **A DQI decoder architecture with fewer than 60 ancillas** — Q=900 is fixed
   by the register contract (840 syndrome + 60 decoder ancillas, all used).
   A different RS decoder would be needed; the published Google optimizers are
   1.4-18x costlier and 2x wider than ours (`LIT_CACHE.md` rows 33, 35).
2. **A qubit-efficient low-Toffoli chemistry loader** — the 185-product static
   plan is checked but exceeds the verifier's 128-qubit cap; the shipped
   measurement-cache construction is the only one that reclaims helper wires.
3. **A rank<9 or bases<127 FeMoCo factorization that still passes the rails** —
   truncation blows error_2 to 15.55 Hartree (775x), and jinusun's PSD refit
   cannot close a 775x gap.

## Discipline (binding)

- PROBE <=30 min, BUILD <=1 day, SPRINT only for CONFIRMED >=+0.05 GM.
- Pre-register kill/success criteria before testing; every prediction vs actual
  goes in `work/CALIBRATION.md`; keep/discard in `work/evo/results.tsv`.
- Never re-run a killed test. A lane reopens only with a NEW construction, not
  a re-seed or a looser predicate.
- NO-SILENT-DAY: reason (c) is recorded in `KERNEL_WATCH.md` — no submission can
  close the gap today because every measurable mechanism is closed; v163 is the
  best gated tree submitted.

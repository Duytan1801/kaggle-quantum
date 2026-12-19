# RezOps briefing 769770 (2026-12-18): independent draw-risk confirmation

Observed leaderboard: Entangled Team 36.81243 (+1.09% over Z3C1oherence 36.41418).
Medal lines (5,168 teams): gold ≤20 → 34.74393; silver ≤258 → 33.64885;
bronze ≤516 → 33.64344. Our banked 33.63870 sits below the single-draw bronze line,
but the line is a snapshot of a draw-dominated plateau, not a stable threshold.

Public cheapest legs (their re-verification): invsqrt f926b359 60,076.03 (36 q),
dqi 52c16613 3.04972e11 (900 q), chem fe13b519 244,110,076.89 (405 q).

Their latent-failure screen of new DQI files (one draw each):
- 52c16613d889: 1 latent failure, ~0.17% extra DQI cost
- 3792b58e1a6c: 1 latent failure, ~0.34% extra DQI cost
- 480869d9e6ed: 0 in their local prescreen; OUR in-kernel 8-salt receipt found
  errors at private-1/2/4/5/7 → our official measurement supersedes their screen.
- one failed shot ≈ 0.15% of overall score (~0.05 GM) >> 0.00016 step gaps.

Impact on our strategy: none of the fragile plateau files can enter a tree under the
two-receipt gate (our 8-salt standard). Banked 7bfa is the only file with zero failures
across all observed periods — keep it; micro-gains come only from salt-robust chem
(139c43aa → 8c1b3464, both verified at default + 3 private salts).
No new build lane. LIT_CACHE row 148; topic adjudicated adopted-knowledge.

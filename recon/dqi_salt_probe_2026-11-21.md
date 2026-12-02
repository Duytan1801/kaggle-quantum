# DQI salt probe — v135/v136 `dqi.kmb` = 4b572141 (H21, CONFIRMED)

Artifact: `/tmp/opencode/saltout/SALT_PROBE.json` (kernel `badboyhalo1801/salt-probe`,
version 1, COMPLETE), produced by `work/tools/build_salt_probe.py`.

The official DQI verifier at five salts on the EXACT snapshot bytes
(`badboyhalo1801/qcc-release-v136`):

| salt | status | value errors | phase errors | score | T_mean | R(eps) |
|---|---|---:|---:|---:|---:|---:|
| (default) | PASS | 0 | 0 | 305,041,647,011.3978 | 316,131.2216 | 1.1912604648 |
| salt-v135-a | PASS | 1 | 0 | 306,442,828,117.3464 | 316,131.4626 | 1.1967314992 |
| salt-v135-b | PASS | 1 | 0 | 306,442,799,424.8906 | 316,131.4330 | 1.1967314992 |
| salt-v135-c | PASS | 1 | 0 | 306,442,538,608.4797 | 316,131.1639 | 1.1967314992 |
| salt-v135-d | PASS | 0 | 0 | 305,043,204,774.5454 | 316,132.8360 | 1.1912604648 |

## What the verifier's repetition factor really does

`eps_plus` is the one-sided Clopper-Pearson upper bound at confidence `1 - 2^-128`
on the per-shot error rate, from `k` failed shots out of `n = 102,400`:

    score = R(eps_plus) * Q^2 * T_mean,   R(eps) = ln2 / -ln(1/2 + 2 sqrt(eps))

| failed shots k | eps_plus | R | DQI score | vs clean |
|---:|---:|---:|---:|---:|
| 0 | 8.660587e-04 | 1.19126046 | 3.050416e11 | +0.000 % |
| 1 | 9.104198e-04 | 1.19673150 | 3.064426e11 | +0.459 % |
| 2 | 9.488156e-04 | 1.20138806 | 3.076350e11 | +0.850 % |
| 3 | 9.839091e-04 | 1.20558432 | 3.087095e11 | +1.202 % |
| 5 | 1.047950e-03 | 1.21310521 | 3.106353e11 | +1.834 % |
| 10 | 1.188030e-03 | 1.22901053 | 3.147082e11 | +3.169 % |
| 20 | 1.427223e-03 | 1.25475432 | 3.213003e11 | +5.330 % |
| 50 | 2.021930e-03 | 1.31340450 | 3.363186e11 | +10.253 % |
| 100 | 2.864760e-03 | 1.38865721 | 3.555883e11 | +16.570 % |

Three facts that matter:

1. **R is essentially fixed for a clean draw.**  With `k = 0` the bound is
   `1 - 2^(-128/102400) = 8.66e-4` regardless of the circuit's true error rate,
   so a *better* decoder does NOT lower the public score — but it DOES raise the
   chance of a clean draw at the unknown private salt.
2. **The penalty for one failed shot is +0.459 % of the DQI leg**, i.e.
   -0.153 % of GM = **-0.051 GM** (and it doubles with two failures).
3. **The per-shot failure probability of this decoder is ~1e-5**: 1 error in
   102,400 shots at 3 of 5 salts, 0 at 2 of 5.  So
   `P(at least one failed shot at the private salt) ~= 1 - (1-1e-5)^102400 ~= 64 %`,
   and the expected private-board penalty of our current DQI is **~ -0.05 GM**
   (bounded, NOT a zero — alexchilton's estimate was right).

## Consequence for the endgame (new hypothesis H22)

The private board re-runs the verifiers with an unknown salt.  Every team ships
one tree and draws ONE salt, so the private ranking is partly a lottery.  A
DQI with the same clean cost but a lower per-shot failure probability is worth
up to **+0.05 GM of expected private score** and costs NOTHING publicly.

That makes "reduce the DQI per-shot failure probability at equal clean cost" a
real, public-invisible lever — worth hunting with the public DQI generator
(`tonylica/quantum-ai-32-85306-task-generators`: `dqi/decoder/*.kmx.xz`,
`dqi/d16/*`, `dqi/selector.py`, `dqi/stages.json`).

# H26 — invsqrt angle refit: MEASURED, KILLED (2026-11-21)

**Claim.** The invsqrt phase error is a deterministic function of the *fitted
angles*, so re-fitting the 33 priced rotation angles could enlarge
`min_margin`, and since `eps = pi*min_margin/2^64/n_rot` a larger margin buys
cheaper rotations (≈ +0.031 GM per doubling of the margin factor).

**Result: the current angles are already minimax-optimal, and the whole lane
is bounded at +0.13 GM.**  Four independent measurements:

## 0. Instrumentation (new tools, all in `work/tools/`)

* `kmxsim.py` (copied into `work/tools/`, durable) — exact bit-sliced simulator
  of the 37 q circuit over all 3,133,452 inputs; reproduces the official
  verifier's phase, margin, eps and score to the last digit.
* `invsqrt_sens.py` — one instrumented simulation extracts the **sense matrix**
  `V[k,x] ∈ {0,1}` ("does rotation k fire on input x?") and the pi-phase
  bookkeeping, so the phase becomes an exact LINEAR model in the angles:
  `theta(x) = sum_k u_k V[k,x] + sign(x)`.
* `invsqrt_refit.py` — constraint-generation Chebyshev LP (scipy/HiGHS).
* `invsqrt_lab.py` — score-aware DROP / ADD experiments.
* `invsqrt_shrink.py` — delete rotations, re-fit, rewrite the KMX, re-simulate.
* `invsqrt_rank.py` — Gram-matrix rank analysis of the indicator basis.

## 1. The phase error is SALT-INVARIANT (good news, now proven)

Four independent outcome streams (seeds 1/2/3/4, plus forced-zero and
forced-one) give **bit-identical signed phase errors** at every one of the
3,133,452 inputs (`np.array_equal(err_s, err_1) == True`).

Mechanism: the outcome-dependent part of the circuit lives entirely in the
**17 free Clifford/T rotations** (indices 39–55, 10 clifford + 13 T); their
indicator flips are exactly compensated by the pi-phase kickback.  The **33
priced rotations have stream-independent indicators** (verified per rotation).
Consequence: any refit that only moves priced rotations stays salt-invariant,
and the private-salt risk of H21 does not apply to this lane.

## 2. The current angles are already minimax-optimal

The LP maximises `m` subject to `|err_s(x)| <= tol(x) - m` for every x and
every stream — i.e. it maximises exactly the quantity the scorer uses
(`min_margin = min_x (tol(x) - |err(x)|)`).

```
LP m = 36,584,657.8 units      scanned min margin 36,584,657.8      violations 0
current circuit                min margin 36,584,657
```

No improvement is possible inside the span of the 33 priced indicators.  (The
LP had a sign bug at first — the `-m` coefficient — which showed up as an
"unbounded" model; fixed in `work/tools/invsqrt_refit.py`.  A second bug: the
LP must be SCALED, because after deleting a rotation the error is ~2^64 units
while tol is ~1e9 units; unscaled HiGHS was killed by the harness watchdog.)

## 3. The lane's ceiling is +0.13 GM, not +0.25

`min_margin <= min_x tol(x) = tol(max_x) = 2^-24/sqrt(3133452) = 6.21e8 units`,
i.e. a factor 16.98 over the current 3.66e7.  That corresponds to
`eps 1.888e-13 -> 3.206e-12`, `rot_t 28.97 -> 26.68`, score
60,955.3 -> 60,256 (**-699 cost = +0.13 GM at best**).  So the +0.25 GM target
in the hypothesis was arithmetically impossible: the tolerance at the largest
x caps the margin.

The binding constraint is NOT at x=252 (max *ratio* 0.99947) but at large x
(x≈1.25e6, tol≈7e8…1.3e9, ratio 0.95…0.97); the margin is a plateau of
36,584,657 units over hundreds of x, i.e. `|err(x)| = tol(x) - C` — the fit's
relative error is a uniform ≈2^-24.

## 4. DROP a priced rotation: catastrophic

The (buggy, kept-contribution) first LP suggested any rotation could be
dropped for free.  With the corrected model (the deleted gate's phase
contribution is *removed*) the true result is:

```
drop priced rot 34 -> LP min margin  -144,963,006,534 units   (negative)
```

The 33 indicators are linearly independent (Gram eigenvalues 12.87 … 1.48e-4,
numerical rank 33); every one of them is needed to reproduce the phase.

## 5. ADD a rotation: the price exceeds the gain

New basis functions were tried as Z_POWs on the x-register wires
(`bit_i(x)`, legal: Z_POW does not disturb the register, and the x bits are
live at the top of the circuit).  Score for k extra rotations:

| k added | LP margin | vs current | score | Δ score |
|---|---|---|---|---|
| 1 | 36,848,271 | ×1.01 | 61,229.0 | **+273.7 (worse)** |
| 2 | 40,803,701 | ×1.12 | 61,478.1 | +522.8 (worse) |
| 4 | 41,822,774 | ×1.14 | 62,021.8 | +1,066.5 (worse) |
| 8 | 44,917,810 | ×1.23 | 63,102.7 | +2,147.4 (worse) |
| 22 | 48,575,239 | ×1.33 | 66,944.2 | +5,988.9 (worse) |

Each new rotation costs `rot_t/4 ≈ 7.24` Toffoli-equivalents (≈ 268 cost
units) and the bit basis buys at most ×1.33 of margin — far short of the
×2.96 needed to break even.

**Verdict: KILLED.**  The invsqrt leg is at its floor for angle-level edits:
the fit is minimax-optimal, the basis is full rank, and the margin ceiling
(+0.13 GM) is unreachable by adding rotations.  The only remaining invsqrt
lever is **structural**: a different circuit with fewer qubits (H24) or fewer
Toffolis.

## Artifacts

* `work/tools/kmxsim.py`, `work/tools/invsqrt_sens.py`, `work/tools/invsqrt_refit.py`,
  `work/tools/invsqrt_lab.py`, `work/tools/invsqrt_shrink.py`, `work/tools/invsqrt_rank.py`
* `/tmp/opencode/inv37_sens.npz` (sense matrix + errors, 4 streams),
  `/tmp/opencode/refit1.json`, `/tmp/opencode/lab1.log`, `/tmp/opencode/rank1.log`

# The O(C) row gauge in `lambda_h2` — an exact flat direction in the score (H58)

**Date:** 2026-12-01 03:2x UTC. **Verdict:** the invariance is REAL and exact
(verified to 1e-16 on the unchanged official evaluator), but the shipped basis
sits at a **local optimum of the gauge orbit that beats 30 random restarts**,
so the lever yields **no score** — and it explains, structurally, why every
public refit lands at `Lambda = 283…308`.

## 1. The observation

Read `verifiers/dfthcsos/scoreinfra/dfthc_math.py:evaluate_dfthc_vectors` as
algebra. With `w` of shape `(R, B, C)` and the verified offsets
`W = H2_I - sum_b w`, the *entire* physics is

```
X_rc      = sum_b w_rcb u_rb u_rb^T
error_2   = || sum_rc X_rc (x) X_rc - tei - (S(x)I + I(x)S)/2 ||_F     <- w only
h1'       = H1_THC - (eta/2)S + beta1 I - sum_rc W_rc X_rc
error_1   = || H1_THC(rows, h1') - H1_THC ||_F
lambda_h1 = sum |eig(h1')|
E_SOS     = ecore - N beta1 - (lambda_h1 - sum_j lambda_j) - 0.5 ||W||_F^2
E_gap     = upper - E_SOS
lambda_h2 = 0.25 * sum_rc ( ||w_rc||_1 + |H2_I_rc| )^2
lambda_eff= sqrt(E_gap (2 Lambda - E_gap)),  Lambda = lambda_h1 + lambda_h2
```

Now take **any** orthogonal `Q` in `O(C)` *per bank r* and send

```
w[:, :, c] -> sum_c' Q[c,c'] w[:, :, c']        (w @ Q^T)
H2_I[:, c] -> sum_c' Q[c,c'] H2_I[:, c']        (H2_I @ Q^T)
```

Then, using `Q^T Q = I`:

| quantity | under the rotation | why |
|---|---|---|
| `sum_c X_c (x) X_c` | **invariant** | `sum_c (QX)_c (x) (QX)_c = sum_c X_c (x) X_c` |
| `sum_c W_c X_c` | **invariant** | `(Qh)^T (Qw) = h^T w` |
| `sum_c W_c^2` | **invariant** | `||Q W|| = ||W||` |
| `H2_I_c` | rotates as a C-vector | so `|H2_I_c|` changes |
| `lambda_h2` | **NOT invariant** | `0.25 sum_c || row_c([w^T | H2_I]) ||_1^2` |

So the score has a `9 * 46*45/2 = 9,315`-dimensional continuous flat direction
in **every** term except `lambda_h2`, and `lambda_h2` is exactly the term that
pays (`d lambda_eff / d Lambda = E_gap/lambda_eff = 0.08346`).

The cleanest way to see it: `lambda_h2` is the sum of squares of the **L1 norms
of the submitted rows**, i.e. a *basis-dependent* functional of a
*basis-independent* object. The rows form a rigid configuration (their 46x46
Gram matrix is fixed by `error_2`); `Q` is a rigid motion of that configuration
inside its own frame.

## 2. Verified on the shipped npz (unchanged official code)

`work/tools/chem_rowgauge.py`, called on
`work/trees/v158_invsqrt36/dfthcsos/submission.npz`:

```
base    Lambda 283.013294017  e1 0.020000000  e2 0.020000000  Egap 3.914898000  lam 46.910659036
randQ   Lambda 552.745231864  e1 0.020000000  e2 0.020000000  Egap 3.914898000  lam 65.670053901
        dLam +269.73   dEgap 0.0e+00   de1 +4.6e-16   de2 -1.7e-17
```

`error_1`, `error_2` and `E_gap` are unchanged to machine precision while
`Lambda` moves by +270. **The invariance is exact, not approximate.**

## 3. The headroom, and why it is not reachable

For each bank, with `M_r = [w_r^T | H2_I_r]` (46 x 128) and
`a_c = ||row_c(M_r)||_1`:

```
lambda_h2 = 0.25 * sum_c a_c^2 ,   a_c >= ||row_c||_2  =>  lambda_h2 >= 0.25*||M_r||_F^2
```

| bank | `sum a^2` (shipped) | `||M||_F^2` (rigid floor) | ratio | `a_min .. a_max` | `L1/L2` |
|---:|---:|---:|---:|---|---:|
| 0 | 134.11 | 15.54 | 8.63 | 1.02 .. 3.48 | 2.92 |
| 1 | 128.57 | 13.59 | 9.46 | 0.92 .. 5.16 | 3.55 |
| 2 | 188.41 | 22.85 | 8.25 | 1.20 .. 5.81 | 2.85 |
| 3 | 97.87 | 11.01 | 8.89 | 0.97 .. 2.52 | 2.99 |
| 4 | 110.62 | 13.88 | 7.97 | 1.17 .. 2.73 | 2.86 |
| 5 | 85.47 | 9.96 | 8.58 | 1.03 .. 1.71 | 2.97 |
| 6 | 102.45 | 12.83 | 7.99 | 1.03 .. 3.34 | 2.86 |
| 7 | 119.55 | 12.65 | 9.45 | 1.00 .. 4.38 | 3.06 |
| 8 | 113.15 | 16.04 | 7.05 | 0.61 .. 3.27 | 2.59 |
| **total** | **1,080.20** | **128.35** | **8.42** | | |

`lambda_h2 = 270.049` (`Lambda - lambda_h1`), so the *rigid* floor is
`0.25 * 128.35 = 32.09` — **8.4x below** where we are. But that floor needs
every row to be a single spike (`a_c = ||row_c||_2`) and `H2_I = 0`, which the
target `R` does not permit; it is a bound, not an attainable value.

## 4. Search: the shipped basis is an attractor

Givens coordinate descent on the 46 rows (exact 1-D minimisation of
`a_c^2 + a_c'^2` over the full circle `t in [0,pi)`, since `t -> t+pi` negates
both rows; 40 sweeps, 128-point scan + local refine):

| start | bank 2 | bank 8 |
|---|---:|---:|
| shipped basis | 188.4083 -> **188.4083** (+0.000 %) | 113.1487 -> **113.1487** (+0.000 %) |
| random `Q` | 328.0340 -> 225.1519 | 212.4329 -> 128.3502 |

Two facts:

1. **Zero improvement from the shipped basis in one sweep** — the subgradient
   condition of the objective we were penalised on already holds, so the
   shipped `w` is a local optimum of the gauge orbit.
2. **Random starts descend to 13–20 % ABOVE the shipped value** — the basin the
   fit found is better than what this local search reaches from anywhere else.

**Pre-registered closure criterion (written before the run, 03:15 UTC):** *H58 is
CLOSED if, on the two banks with the largest `sum a^2` (bank 2 = 188.41, bank 7 =
119.55), 30 random-restart Givens descents per bank fail to beat the shipped cost by
more than 0.1 %; LIVE if any restart beats it by >= 1 % (>= +0.10 GM).*

**Result (final, `work/recon/lambda_rowgauge_multistart.json`):**

```
bank 2: shipped 188.40831577377614  best-of-30 188.40831577377614  beats 0/30
bank 7: shipped 119.54892659076526  best-of-30 119.54892659076526  beats 0/30
```

**0/30 on both -> CLOSED.**  The gauge orbit has no score in it.

(An earlier `[0, pi/2)` scan reported a false "no improvement"; the half-circle
restriction was a bug: the two rows are not interchangeable, so `[0,pi)` is the
correct domain. The corrected scan still finds nothing.)

**Consequence:** `Lambda = 283` is not an optimiser accident — it is the gauge
optimum of an L1-penalised fit, which is why the whole public frontier
(283, 291, 308, kozykappa's independent refit 47.8/283-ish) clusters there.
That corroborates `work/recon/lambda_eff_lever_2026-11-29.md` §A4's conclusion
("the lambda lever is closed") with a **structural reason** instead of a
search log, and it corrects nothing about that note except its A3/A5 sign
error (see §6).

## 5. What this does and does not buy

* **Does:** prove the score is invariant under a 9,315-dimensional group except
  for `lambda_h2`; give an exact, 20-second, zero-risk certificate tool; and
  pin the *rigid* floor of the λ lane at `lambda_h2 >= 0.25 ||w||_F^2` (32.09),
  which is 8.4x below the shipped 270.05 and therefore tells us the L1
  penalisation, not the target, is what sets `Lambda`.
* **Does not:** give any score. The orbit's optimum is where we already are.
  The only remaining λ direction is a *different Gram matrix* `G = w w^T`,
  i.e. a different two-body factorisation at the same 20 mHa corner — the
  lane `work/recon/lambda_eff_lever_2026-11-29.md` §A4 already searched
  (48k evaluations, +0.003 %) and the public frontier corroborates.

## 6. The sign error in the older note (unchanged finding)

`lambda_eff = sqrt(E_gap (2 Lambda - E_gap))` is **increasing** in `E_gap` for
`E_gap < Lambda` (`d lambda_eff/d E_gap = (Lambda - E_gap)/lambda_eff > 0`), so
"raise `E_gap` to gain" (that note's A3/A5) is backwards. `E_gap` is also
pinned from below by the PASS rule (`E_gap > 3.914898`) and our value is
`3.914898000254` — 2.5e-10 above the floor. So `E_gap` is at its *optimal*
value already, and `Lambda` is the only live λ parameter. This note's §2
rotation confirms it: `E_gap` is *invariant*, so the gauge is a pure Λ lever.

## 7. Reproduce

```bash
cd /home/bandoc/Downloads/opencode
work/toolchain/venv/bin/python work/tools/chem_rowgauge.py \
    --npz work/trees/v158_invsqrt36/dfthcsos/submission.npz --outdir /tmp/opencode/gauge
```

The tool prints the per-bank table, runs the descent, re-evaluates the rotated
submission with the unchanged official `evaluate_dfthc_vectors`, and reports
`dGM`. Nothing it writes touches a submitted byte.

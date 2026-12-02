# The chemistry score factor `lambda_eff` is a separate, large, unexploited lever

*2026-11-28/29 — badboyhalo1801 — tools: `work/tools/chem_lam.py`, `chem_lam2.py`,
`chem_l1opt.py`, `chem_solve.py`*

## TL;DR

The chemistry benchmark's score is `lambda_eff * T_total * Q_total`. We have been
optimising only `T` (the loader Toffoli count). **`lambda_eff` has never been
optimised by us, and the official verifier says it has a huge amount of headroom:**

```
lambda_eff = sqrt(E_gap * (2*Lambda - E_gap))
Lambda     = lambda_h1 + lambda_h2
LAMBDA_FLOOR = 49.0        # strict acceptance floor, from verify.py
E_GAP_FLOOR = 3.914898     # strict acceptance floor, from verify.py
```

Measured on our own v153 tree (`work/tools/chem_lam.py`, which reproduces the
official `lambda_eff = 46.912012523842144` to 9 decimals):

| quantity | ours | floor | note |
|---|---:|---:|---|
| `E_gap` | **3.914898000017** | > 3.914898 | **already at the floor** — cannot be reduced |
| `lambda_h1` | 12.938215919 | — | 4.6 % of Lambda |
| `lambda_h2` | **270.091296648** | — | **95.4 % of Lambda** |
| `Lambda` | 283.029512567 | > 49.0 | **5.8x above the floor** |
| `lambda_eff` | 46.912012524 | none | |

So `E_gap` is pinned and **`Lambda` is the only lever on `lambda_eff`**, and
`lambda_h2` is where `Lambda` lives.

## What `lambda_h2` is

From `verifiers/dfthcsos/scoreinfra/dfthc_math.py`:

```python
w_b_rho_c : (R=9, B=127, C=46)      # params["W"]      -- OURS
W_rho_c   : (R=9, C=46)             # params["H2_I"] - sum_b w_b   -- OURS
X^(rho,c) = sum_b w_b^(rho,c) u_b^(rho) u_b^(rho)^T   (no identity term)
lambda_h2 = 0.25 * sum_(rho,c) ( sum_b |w_b^(rho,c)| + |H2_I^(rho,c)| )^2
```

and the two-body operator is reconstructed as `sum_(rho,c) X^(rho,c) (x) X^(rho,c)`.
The 1219 submitted rows are 76 one-body rows + 9*127 = 1143 two-body rows; the
1143 rows are the unit vectors `u_b^(rho)`, and they come from the **angle
words** via the Givens tree (7-bit quantised).

**Only `H1_I` and `Hsym_lower` are fixed by the verifier** (`load_fixed_shifts`);
`W` (the 52,578 coefficients) and `H2_I` are ours to submit.

## Why there is a big gap

`R := tei + (S (x) I + I (x) S)/2` is the FIXED target the blocks must
reproduce, and `||R||_F = 12.184185` (`work/tools/chem_lam2.py`).
Since `L1_c >= ||X_c||_* >= ||X_c||_F` and `sum_c ||X_c||_F^2 >= ||R||_F`,

```
lambda_h2  >=  0.25 * ||R||_F  =  3.046
```

but we measure **270.09** — an **88.7x** gap.  The gap is not in the blocks
(theirs `sum_c ||X_c||_F^2 = 53.22` is only 4.4x the bound) but in the
**coefficient L1 norms**: per rho, `sum L1^2 / sum ||X||_F^2 = 14..42`.

## What I tried, and what it proved (negative results, all cheap)

### R1 — re-express the SAME `X_c` with a smaller L1 coefficient vector. DEAD.

`work/tools/chem_l1opt.py`.  If `w_b` can be replaced by `w'_b` with the same
`X^(rho,c)` **and** the same `sum_b w'_b` (so `W^(rho,c)` and therefore
`h1_prime`, `error_1`, `E_gap` are bit-identical), then ONLY `lambda_h2`
moves — a zero-loader-change win if the L1 can be reduced.  Solved exactly as
an LP (HiGHS via `scipy.optimize.linprog`; minimise `sum_b |w'_b|` subject to
`A w' = vec(X_c)` and `1^T w' = sum_b w_b`).

**Result: the current `w_b` is already L1-minimal.**  For rho=0,c=0 the LP
returned exactly the same objective (0.867253 = `|sum_b w_b|`, and every
coefficient has the same sign, i.e. `X_c` is PSD and `||X_c||_* = sum_b w_b`).
So the L1 is already the nuclear norm and there is **no** free win from
re-coordinating the coefficients.  (For rho=8,c=3 the LP reported infeasible —
float noise in a rank-127 basis; irrelevant, the conclusion is unchanged.)

### R2 — the split inside `lambda_h2`. MEASURED.

```
sum_b |w_b|   : mean 1.0694   -> 0.25 * sum = 130.51
|H2_I|        : mean 0.4696   -> 0.25 * sum =  26.40
cross term 2*sum                -> 0.25 * sum = 113.18
```

Both terms matter; `H2_I` alone is ~26 of the 270.

### R3 — the verifier's own accuracy budget is SATURATED.

`error_1 = 0.01999999976490837` and `error_2 = 0.019999999775538183` against a
threshold of exactly `0.020`, and `E_gap` sits 1.7e-11 above its floor.  The
factorization was trained to use the whole 20 mHa budget and to place `E_SOS`
exactly on the gap floor.  The baseline shipped by the competition scores
`Lambda = 308.456` (ours 283.03), so the teams HAVE been optimising `Lambda`
— but only by ~8 %, while the floor is 49.

## Why this is not a cheap win anyway

`u_b^(rho)` (the 1143 two-body rows) are the **rows of the angle-word table**,
so changing them changes the word table, which changes the 30 delta functions
each loader must implement, which invalidates **all 15 loaders** — and the
loader product solver is private to goodpjw2008 (H48 is still blocked on
building one).  A surgical `W`/`H2_I`-only re-optimisation keeps the loaders
untouched but has much less room: the `u_b` basis is what forces the L1.

## External corroboration

`kozykappa/quantum-circuits-sparse-sos-factors-and-circuit` (a *different*
competition, but the same "DFT-HC-SOS" style chemistry) reports
`lambda_eff ~ 47.806` after a fresh classical factor search with
`60 -> 30 ensemble columns`, a two-body residual of 19.98 mHa (at the limit)
and a one-body residual of 13.26 mHa (not at the limit).  An independent team
optimising the factorisation from scratch lands at the same `lambda_eff ~ 47`
ballpark, which suggests **~47 is the practical optimum of this formulation**
and that `LAMBDA_FLOOR = 49.0` is a "reject a degenerate normalisation" guard
well below the reachable optimum, not a target.

## Next step (pre-registered)

**H50.**  The cheapest discriminating test is a *restricted* re-optimisation
that keeps every `u_b` and every angle word fixed and only re-solves
`(w_b, H2_I)` against the two constraints

  * `|| sum_(rho,c) X^(rho,c) (x) X^(rho,c) - R ||_F <= 0.02`,
  * `error_1 <= 0.02` for the (unchanged) 76 one-body vectors, and
    `E_gap > 3.914898`,

minimising `0.25 * sum (sum_b |w_b| + |H2_I|)^2`.  This is convex (quadratic
constraint, convex objective) and **touches no loader**.

* **SUCCESS (pre-registered):** `lambda_h2` drops by >= 20 % (i.e.
  `lambda_eff <= 42.6`, `Lambda <= 219`), which is worth **>= +0.07 GM** with
  zero loader work -> promote to a build lane.
* **KILL:** `lambda_h2` drops by < 5 % under a converged restricted solve ->
  the lever lives entirely in the `u_b` basis, which forces a full loader
  re-solve; park H50 behind H48 and do not re-run the restricted solve.
* **INCONCLUSIVE:** 5..20 % -> refine (try a per-rho trust region, or allow
  the 76 one-body vectors to move).

---

# ADDENDUM (2026-11-29 01:45 UTC) — the lever is real, but NOT where I first looked

Tools: `work/tools/chem_h50.py` (probe/opt/surface), `work/tools/chem_words.py`.

## A1. Two measurement traps (both found the hard way)

1. **The authoritative `u` vectors come from the LOADER CIRCUITS, not from the
   npz.**  The verifier calls `recover_words_from_circuits` and decodes the
   words it reads back from the word registers; `submission.npz`'s
   `angle_words` array is only a convenience copy.  For V36 the copy happens
   to be identical (`work/tools/chem_words.py --cmp`: 0/91,425 differing
   entries), but nothing guarantees it.
2. **`brot = 7`, so the Givens angle is `word / 2^(brot-1) = word / 64`, NOT
   `word / 128`.**  With the wrong `brot` the decoded vectors are wrong and
   `lambda_h1` comes out as 578.16 instead of 12.94 and `error_1` as 127.2
   instead of 0.02 — silently, with no error message.  `chem_h50.py` now
   reads `brot` from the circuit layout (`detect_brot`).

With both fixed, `chem_h50.py` reproduces the official baseline **exactly**:
`lambda_eff 46.910872870910524`, `error_1 0.01999999995976672`,
`E_gap 3.914898000017274`, `Lambda 283.0158563328458`.

## A2. THE STRUCTURE — everything hinges on 414 numbers

Because the `u_b^(rho)` are UNIT vectors, `tr(X^(rho c)) = sum_b w_b^(rho c)`.
Writing `z_c := W_c + sum_b w_b^(rho c)` (= the verifier's `w_B^(rho c)`) and
`L_c := sum_b |w_b^(rho c)|`:

```
lambda_h2 = 0.25 sum_c ( |z_c| + L_c )^2                (L_c fixed if w is fixed)
E_gap     = K' + sum_j |lambda_j| + 0.5 sum_c ( z_c^2 - s_c^2 )
h1_prime  = H1_THC - (eta/2) S + beta_1 I - sum_c (z_c - s_c) X_c
error_2   = || sum X (x) X - target ||_F                (INDEPENDENT of z)
```

So the **414 one-body coefficients `z_c` are the ONLY thing that moves
`lambda_h2`, `E_gap` and `h1_prime`** — and the 15 loader `.kmb` files (the
expensive part) stay untouched, because the word table is unchanged.

## A3. The score wants a BIGGER `Lambda`, not a smaller one

`lambda_eff = sqrt(E_gap * (2 Lambda - E_gap))` and `E_gap << Lambda`, so
`lambda_eff ~ sqrt(2 E_gap * Lambda)`: **lambda_eff INCREASES with Lambda** and
is even more sensitive to `E_gap` (doubling `E_gap` at constant `Lambda` gives
+41 % lambda_eff).  This inverts the usual intuition:

* the competition baseline has `Lambda = 308.456` (ours: 283.03) — i.e. the
  baseline's `lambda_eff` would be **48.99** against our **46.91**;
* the public refits (goodpjw V36, mizeroluckygall, ...) all SHRINK `Lambda`
  (283..294), which SHRINKS `lambda_eff`.  They optimised the wrong objective
  (`Lambda` is the natural LCU norm, but the score is `lambda_eff`).

**=> The genuine lever is to re-solve the factorisation for
`lambda_eff = sqrt(E_gap (2 Lambda - E_gap))` directly**, and to spend the
20 mHa accuracy budget on raising `E_gap` (which is worth ~20x more than
lowering `Lambda`).

## A4. The `z`-only lever is DEAD (measured, not guessed)

The baseline has **three saturated constraints**: `error_1 = 0.02 - 4e-11`,
`E_gap = floor + 1.7e-11`, `error_2 = 0.02 - 4e-11`.  The radial direction is
brutally stiff:

| move | error_1 | E_gap | Lambda | lambda_eff |
|---|---:|---:|---:|---:|
| t = 0.99 | 0.1140 | 4.26 | 282.76 | 48.90 |
| t = 1.00 (baseline) | 0.0200 | 3.915 | 283.02 | 46.91 |
| t = 1.05 | 0.5574 | 8.28 | 290.33 | 68.84 |

i.e. a 1 % radial move of `z` breaks `error_1` by 5.7x, while `lambda_eff`
would jump to 68.8.  **The constraint is what blocks the prize, and it is
`error_1`** (the submitted one-body rows must be the eigenvectors of
`h1_prime`; `error_2` does not depend on `z` at all).

A projected-gradient search on the constraint surface (projecting out BOTH
`grad(error_1)` and `grad(E_gap)`, L-BFGS-B with a squared-hinge penalty,
48k model evaluations) moves only

```
lambda_eff 46.910873 -> 46.912156   (+0.003 %, +0.00001 GM)
```

and a penalty L-BFGS-B run (48k evaluations) reaches +0.092 % but ends
marginally infeasible.  **=> KILL the `z`-only sub-lane of H50: the baseline
is a sharp local optimum in the 414-dimensional `z` space; the remaining
freedom is ~0.003 % of lambda_eff.**

## A5. Where the lever must live

`error_1` pins `h1_prime` to the 76-dimensional cone
`{V diag(lambda) V^T}` spanned by the submitted one-body rows (which are
fixed by the word table, hence by the loaders).  The reachable `h1_prime`'s
are `A - sum_c W_c X_c` with `M = sum_c W_c X_c` in the 414-dimensional span
of the `X_c`.  Changing `w` changes the `X_c`, hence the reachable set and
the `error_1` geometry.  So:

**H50 must move to the `w` space (52,578 coefficients): find a factorisation
whose `X_c` make a *different* `h1_prime` feasible with a much larger
`E_gap` (and therefore a much larger `lambda_eff`), without touching the
word table (so the loaders stay valid).**

Pre-registered criteria for that sub-lane:
* **SUCCESS**: a factorisation with `lambda_eff >= 49.0` (the competition
  baseline's implied value) that still passes the official verifier with the
  SAME 15 loaders => `>= +0.14 GM`; `lambda_eff >= 52` => `>= +0.34 GM`.
* **KILL**: no `w` perturbation of norm < 0.5 (relative) can raise `E_gap`
  above 4.5 Ha while keeping `error_1 <= 0.02` => the `E_gap` is pinned by
  the fixed word table and H50 is closed.
* **INCONCLUSIVE**: `E_gap` rises but `lambda_eff` does not => the `Lambda`
  increase cancels it; then optimise `w` for `lambda_eff` directly.

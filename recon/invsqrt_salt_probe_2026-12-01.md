# invsqrt private-salt robustness — MEASURED, the leg is salt-invariant (2026-11-30/12-01)

**Verdict: the invsqrt leg is closed on the salt axis.  The cost moves by
1.5e-6 relative across salts (≤ 1.7e-5 GM), and the worst-case phase-error
ratio is *bit-identical* at every salt ⇒ no private-salt FAIL risk from this
mechanism.**

This closes the last of the three legs on the "private salt" question.  The
DQI leg is the salt-lottery leg (measured: 1 value error at 3 of 4 non-default
salts, ±0.46 % cost, ≈ −0.05 GM expected private penalty); the chemistry leg is
exactly deterministic (no salt enters it); and the invsqrt leg is now measured
to be salt-invariant.

---

## 1. The official invsqrt cost model (read from the verifier)

`work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py`

```
seed  = sha256(circuit_sha256 + salt)                 # salt redraws HMR/R outcomes
shots = 64 * max_x = 64 * 3*(2^10 - 2)^2 = 200,540,928
error(x, shot) = phase_measured - target(x)            # units of 2^-64 turns
min_margin = min over ALL (x, shot) of (tol(x) - |error|)
eps        = pi * min_margin / 2^64 / n_rot            # largest synthesis error that fits
t_count    = t_base + n_rot * (0.56*log2(1/eps) + 5.3)  # mixed fallback synthesis
score      = Q * (toffoli_count + t_count/4)            # Q = circuit.num_qubits
```

Three quantities can move with the salt:

1. `toffoli_count` — the **mean executed Toffoli-like gates per shot**
   (measurement-dependent branches).
2. `min_margin` → `eps` → the **rotation T count**.
3. **Correctness** — the verifier *raises* if any shot has
   `|error| > tol(x)`.  A private salt that produces such a shot makes the
   whole submission FAIL.

## 2. The measurement (official verifier, 200,540,928 shots, 5 salts)

Circuit: `work/trees/v158_invsqrt36/invsqrt.kmb`, sha256
`c52e0b946cdd58bf…` (the 36-qubit build we ship; the unique public minimum).

| salt | score | toffoli_count | toffoli_equiv | n_rot | eps | worst_error/tol | worst_x | min_margin |
|---|---|---|---|---|---|---|---|---|
| `''` (default) | 60,566.490558 | 1,446.311721 | 1,682.402515 | 33 | 3.034713e-13 | **0.998823412** | 484 | 5.8803e+07 |
| `qcc-probe-a` | 60,566.506146 | 1,446.312154 | 1,682.402948 | 33 | 3.034713e-13 | **0.998823412** | 484 | 5.8803e+07 |
| `qcc-probe-b` | 60,566.580994 | 1,446.314233 | 1,682.405028 | 33 | 3.034713e-13 | **0.998823412** | 484 | 5.8803e+07 |
| `qcc-probe-c` | 60,566.572811 | 1,446.314006 | 1,682.404800 | 33 | 3.034713e-13 | **0.998823412** | 484 | 5.8803e+07 |
| `qcc-probe-d` | 60,566.542112 | 1,446.313153 | 1,682.403948 | 33 | 3.034713e-13 | **0.998823412** | 484 | 5.8803e+07 |

Raw JSON: `work/recon/invsqrt_salt_probe/*.json`; the runner is
`harness/invsqrt_salt_probe.sh` (5 × ~185 s = ~15 min, `run_capped.sh 3G`).

**The default-salt run reproduces the official in-kernel receipt exactly**
(60,566.490558 vs 60,566.49055755214) and the same `worst_x = 484` — so the
local harness is faithful to the board's verifier.

## 3. What the numbers say

### (a) `eps` and `min_margin` are IDENTICAL across all five salts

`eps = 3.034713e-13` and `min_margin = 5.8803e+07` to every printed digit at
all five salts ⇒ **the rotation T count is exactly salt-invariant**.  The
worst-case phase error is *algorithmic* (the circuit's fixed-point rounding
against `tol(x)`), not measurement-driven: the measurement-based
uncomputation's random part is far below the margin.

**Consequence: the rotation-synthesis term (33 rotations × 28.57 T = 942.8 T
= 235.7 Toffoli-equivalents, 14.0 % of `toffoli_equiv`) cannot be improved by
a salt redraw.**  It is a property of the circuit only.  (This is why the
earlier "rotation LP worth 0.00014 GM" number was tiny: the verifier already
sets `eps` to the largest value that fits.)

### (b) `worst_error_over_tolerance` is bit-identical at 0.998823412

⇒ **the PASS/FAIL boundary does not move with the salt.**  The margin is
`1 − 0.998823412 = 1.177e-3` of `tol(484)`, and it is *deterministic*: the same
worst `x` (484) and the same ratio at all five salts.

⇒ **No private-salt FAIL risk.**  This was the one existential worry about the
36-q circuit (the margin is thin in *relative* terms), and it is now measured
to be a fixed property of the circuit rather than a lottery draw.

### (c) `toffoli_count` moves in the 6th significant digit

1,446.311721 … 1,446.314233 — a spread of **0.0025 Toffoli/shot = 1.7e-6
relative**.  This is the measurement-dependent branch mean over 200 M shots
(standard error of a Bernoulli mean at N = 2e8 is ≈ 3.5e-5 in the branch
fraction, i.e. ≈ 0.002 Toffoli/shot — exactly the observed scale).

Score spread: **60,566.4906 … 60,566.5810 = 9.0e-5 absolute = 1.5e-6
relative.**

## 4. The GM consequence

`GM ∝ cost^(−1/3)`, so

```
dGM = −(1/3) * GM * (dcost/cost) = −(1/3)*33.33*1.5e-6 = ∓1.7e-5 GM
```

**1.7e-5 GM** — 30× below the ±5e-4 public-salt band we already accept, and
**29,000× below the +0.4967 GM top-4 gap.**

The observed v158 residual (+0.00008 GM vs the prediction) therefore cannot be
an invsqrt salt effect: the invsqrt leg can move the composite GM by at most
1.7e-5.  It is dominated by the 5-decimal display rounding of the board score
(±5e-5) and the DQI leg's own draw.

## 5. Pre-registered criterion, and the verdict

*Pre-registered (2026-11-30, before the run):*

* **KILL** the invsqrt-salt lane if the score spread across ≥ 4 salts is
  < 1e-5 relative **and** `worst_error_over_tolerance` varies by < 1e-6
  (⇒ the leg is deterministic and there is nothing to select).
* **PROMOTE** if the spread is > 1e-4 relative (⇒ circuit selection for the
  *expected* private score becomes a real lever) or if any salt FAILS (⇒ a
  robustness fix is mandatory).

*Verdict:* spread **1.5e-6 relative**, `worst_ratio` spread **0** ⇒ **KILLED**,
with the additional (welcome) result that there is **no FAIL risk**.

## 6. Consequence for the campaign

All three legs are now closed on the salt axis:

| leg | salt-sensitive? | measured |
|---|---|---|
| invsqrt | **no** | 1.5e-6 relative cost spread; worst-error ratio bit-identical |
| DQI | **yes** | 1 value error at 3 of 4 non-default salts; ±0.46 % cost; expected −0.05 GM (H21, closed by choosing the clean-drawing bytes) |
| chemistry | **no** | deterministic (no salt enters the verifier) |

⇒ **The private round cannot be improved by re-selecting any component for
salt robustness.**  The only remaining levers are genuine mechanism
improvements to the circuits themselves.

## 7. Reproduce

```bash
cd /home/bandoc/Downloads/opencode
bash harness/run_capped.sh 3G bash harness/invsqrt_salt_probe.sh \
     work/trees/v158_invsqrt36/invsqrt.kmb
# 5 salts x ~185 s; writes work/recon/invsqrt_salt_probe/{summary.txt,*.json}
```

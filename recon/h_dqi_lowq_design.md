# H-DQI-LOWQ — design feasibility (written BEFORE any build) — 2026-12-07

## 0. Correction to ACTIVE_BUILD.md's step 1

The previous next-command proposed "radix-3 / packed GF(2^12) representation that stores
3 field elements in 2 registers (840 syndrome -> ~560 wires)". **That is illegal.**
`verify_submission_dqi.py::validate_registers` (lines 205–223) requires:

* registers must be **exactly** `S0..S69` and `E0..E4094`
* every `Si` must have **exactly** `degree = 12` qubits
* `Ej` are classical bits

So 70 × 12 = **840 syndrome qubits are a fixed contract**. There is no legal way to
pack, merge, or re-encode them. The ONLY reducible quantity is the ancilla count:

```
num_qubits Q = 840 (fixed syndrome) + A (ancilla workspace)
current:   Q = 900 = 840 + 60
target:    Q <= 865 = 840 + A with A <= 25
floor:     Q = 840 with A = 0 (would need an in-place decoder)
```

## 1. The score target (from the lab's 157 measured DQI candidates)

`cost_DQI = R(eps) · Q² · T`, with R pinned at ~1.19 for k=0. Geo-mean score gain is
`(Q_old²T_old / Q_new²T_new)^(1/3)`. With shipped Q=900, T=318,959:

| Q (A ancillas) | T_max for break-even | max GM gain |
|---:|---:|---:|
| 890 (A=50) | 326,052 | +0.33 |
| 865 (A=25) | 345,100 | **+0.98** |
| 840 (A=0) | 366,300 | **+1.58** |

Measured lower-Q circuits we own all FAIL the trade: Q=890 comes with T=332,642
(Q²T 263.49e9 vs our 258.36e9, **2% worse**). So reducing Q without a matching
T bound is a net loss. The gain requires a decoder whose workspace shrinks while
its Toffoli count grows by **at most 8.2%** (A<=25) or 14.8% (A=0).

## 2. Why the existing circuit cannot be reworked (measured, not argued)

Recovered the 24 compiled native stages from `tonylica/quantum-ai-32-85306-task-generators`.
On `quantum_decoder_to_field_1.kmx.xz` (12,419,616 ops):

* all **60** helpers are first used before op 7,268; first HMR (uncompute) is op 23,462
  → the whole helper set is live together in a bulk setup phase
* **352,689 CX + 5,840 CZ + 3,180 CCX** couple helper *pairs* → one interdependent
  GF(2) linear-algebra network, not independent temporaries
* peak **combined** live wires (syndrome + helper) = **900** in 5 of 6 stages,
  842 in the 6th (interval sweep, conservative upper bound) → **no wire is ever free**

Renumbering, helper serialisation, and syndrome-wire reuse are all ruled out by these
numbers. Only a decoder with *inherently* lower workspace can work.

## 3. What the decoder actually computes (the real design question)

`GF(2^12)`, order 4095, primitive element α; `n=70` syndromes, `r=2016` bent-function
support `= (2^12 − 2^6)/2`; corrects `l = n/2 = 35` errors. The 60 helpers = 5 × 12-qubit
GF(2^12) working registers — the standard Berlekamp–Massey / Chien / Forney pipeline.
A ≤25-ancilla decoder must perform the same synthesis with ≤2 GF(2^12) working registers
held simultaneously.

Known constructions that reduce workspace exist but change the T/Q trade badly:
Google's OPI DQI work (arXiv 2510.10967) uses 1,885 qubits / 5.72M Toffoli — 6× wider
and 18× costlier than ours. No published construction meets Q<=865, T<=345,100 for this
exact instance (need_search 2026-12-07: 14 arXiv + 10 Kaggle + web).

## 4. Verdict of this pre-build design pass

**NOT BUILDABLE FROM EXISTING PARTS.** The two ingredient changes needed are:

1. an **in-place / low-working-register** RS decoder (≤2 GF(2¹²) registers live), and
2. re-emission through the native stage assembler (`selector.py` emits only classical
   bits; the decoder schedule is compiled KMX whose upstream optimiser was not recovered).

Neither exists on disk or in the public pool. This is an original algorithm project,
not a parameter search. Per the doctrine, it may only be promoted to a BUILD once a
concrete construction with a live-width and Toffoli estimate exists — this document
provides the bounds but NOT such a construction.

## 5. Honest recommendation

Do not emit a candidate DQI by guessing at the KMX schedule: the submit gate and the
official verifier would reject it, and it would consume a daily submission slot for a
measurement we can already predict (Q²T >= baseline ⇒ no gain). Keep the lane OPEN in
`ACTIVE_BUILD.md` and let `need_search`/the daemon look for the low-workspace decoder
construction. If a human can supply the in-place decoder source or the original KMX
scheduler, that is the missing input — flag it as a user-provided blocker rather than
fabricate bytes.

# H25 — extra salt-invariant angle basis: MEASURED, KILLED (2026-11-21)

**Claim.** One additional priced `Z_POW` on a scratch wire can enlarge the
inverse-square-root phase span enough to pay for the extra rotation.  The
pre-registered break-even criterion was a margin improvement greater than
**x2.96**.

**Result: the best legal candidate improves the exact minimax margin only
x1.0820 (36,584,657.8 -> 39,585,698.8 units), far below x2.96.  The best
one-rotation circuit is also 255.53 score units WORSE.**  H25 is killed.

## Exact catalogue

The submitted v136 inverse-square-root circuit was converted losslessly to
KMX (`/tmp/opencode/inv37_v136.kmx`, 60,767 ops, 37 wires, 56 `Z_POW`, of
which 33 are priced rotations).

New durable tool `work/tools/invsqrt_basis_probe.py` records the complete value
of every scratch wire immediately before each of the 33 priced-rotation
positions.  It compares **six independent HMR outcome streams**:

* four independent random streams (seeds 1, 1001, 2001, 3001);
* the all-zero forced stream;
* the all-one forced stream.

Result:

* 495 wire/position occurrences;
* **zero stream mismatches** (every retained value is exactly salt-invariant);
* 104 distinct bit-vector functions after exact deduplication;
* frequencies span 0 .. 3,133,239 of the 3,133,452 legal `x` values.

The forced-stream catalogue is byte-identical to the four-random-stream
catalogue.  X-register bits are excluded because H26 already tested them.

## Exact LP

New durable tool `work/tools/invsqrt_basis_lp.py` extends H26's exact
Chebyshev model with one candidate column and one angle variable:

```
maximise m
subject to |err(x) + sum_j V[j,x] du_j + f[x] z| <= tol(x) - m
```

for every one of the 3,133,452 inputs.  Constraint generation starts from the
4,000 most binding inputs, solves with HiGHS, scans every input exactly, and
adds violations.  Every one of the 104 candidates converged to **zero scanned
violations**.

Top candidates:

| candidate | frequency | exact min margin | ratio vs current |
|---:|---:|---:|---:|
| 90 | 1,566,067 | 39,585,698.8 | **x1.082030** |
| 30 | 1,567,071 | 38,476,389.7 | x1.051708 |
| 21 | 1,566,492 | 38,354,000.9 | x1.048363 |
| 16 | 1,568,418 | 38,295,352.4 | x1.046760 |
| 0 | 1,568,654 | 37,918,969.9 | x1.036472 |

Candidate 90 occurs on q35 at op 17,025 and on q34 at six later priced
positions.  Its constraint-generation history converged after two iterations
with 13,447 initial violations and then **0** violations over the complete
input domain.

## Score consequence

Using the official score model (`rotation_t_count = 0.56 log2(1/eps) + 5.3`,
one extra rotation, 37 physical qubits):

* current: margin 36,584,657.8, 33 rotations, score **60,955.3267**;
* best candidate 90: margin 39,585,698.8, 34 rotations, score **61,210.8541**;
* delta: **+255.5274 cost** (worse), despite the x1.082 margin gain.

The x2.96 break-even requirement is not close: the best measured candidate is
only **x1.082**, a factor 2.74 short of break-even.

## Verdict

**KILLED.  Do not re-enter the angle-basis lane.**  The complete legal
scratch-wire catalogue at all 33 priced positions was tested, every candidate
is salt-invariant under six outcome streams, and the exact all-input LP says
none can pay for itself.

## Artifacts

* `work/tools/invsqrt_basis_probe.py`
* `work/tools/invsqrt_basis_lp.py`
* `/tmp/opencode/inv37_basis_forced.npz` — 104-function salt-invariant catalogue
* `/tmp/opencode/inv37_basis_lp_all.json` — exact LP ranking for all 104
* `/tmp/opencode/inv37_basis_lp_all.log` — solver transcript

# Chemistry loader floor — measured 2026-11-21 (H20 evidence)

## Why this file exists

The chemistry leg is `cost = lambda_eff * T * Q` with `lambda_eff = 46.918298421794454`,
`T = 13,292` Toffolis, `Q = 405` qubits.  The 15 "angle loaders" are QROMs that
load the 1,219 x 75 angle-word table; the loaders are used twice (two passes), so

    T = 2 * (sum of the 15 per-loader Toffoli counts) + 6,500 (state prep / Givens / outer)

Check: 2 * 3,396 + 6,500 = 13,292  ✓

So **every Toffoli we can shave off a loader is worth 2 Toffolis of chem T**
(1 chem Toffoli = +0.00083 GM at the v136 operating point).

## Public loader variants and their per-block Toffoli counts

Sources: `rithvikredrouthu/qcc-milestone-set` (submission_final.pack),
`rupam2020/qcc-no-bodies-milestone`, `almondlabs/almond-labs-qcc-31-70105`
output, and 14 variants inside `prvsiyan/vqcc-verified-best-of-circuits-1106a`
(210 loader files = 14 x 15).

| k | rithvik | rupam | almond | almond_2339 | tony_0023 | v30 r46 | v31 mix |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | **247** | 263 | 263 | 263 | 263 | 263 | 263 |
| 1 | **242** | 251 | 251 | 251 | 251 | 251 | 251 |
| 2 | 223 | **220** | 222 | 222 | 221 | 223 | 223 |
| 3 | 221 | **219** | 221 | 221 | 220 | 221 | 221 |
| 4 | 222 | **220** | 221 | 221 | 221 | 222 | 222 |
| 5 | **242** | 251 | 251 | 251 | 250 | 251 | 251 |
| 6 | 222 | 220 | 221 | **221** | **221** | 222 | 221 |
| 7 | **242** | 251 | 251 | 251 | 250 | 251 | 251 |
| 8 | 216 | **214** | 217 | 217 | 215 | 217 | 217 |
| 9 | 221 | **219** | 221 | 221 | 221 | 221 | 221 |
| 10 | 221 | **220** | 221 | 221 | 220 | 221 | 221 |
| 11 | **242** | 250 | 250 | 250 | 250 | 250 | 250 |
| 12 | 221 | **219** | 221 | 221 | 221 | 221 | 221 |
| 13 | 216 | **214** | 216 | 216 | **214** | 217 | 217 |
| 14 | 216 | 214 | 217 | 217 | **212** | 217 | 217 |
| **sum** | 3,438 | 3,450 | 3,464 | 3,464 | 3,450 | 3,467 | 3,467 |

`v136` (our submitted tree, boristown's multi-block splice) =
rithvik(0,1,5,6,7,11) + rupam(2,3,4,8,9,10,12,13,14) = **3,396** per pass.

The *unconstrained* per-k minimum over all public variants is 3,393
(`+ rithvik(0,1,5,7,11) + rupam(2,3,4,8,9,10,12,13) + almond/tony(6) + tony(14)`),
i.e. **3 Toffolis/pass = 6 Toffolis = +0.005 GM** above v136.  Kotaro Terada's
board row 33.10520 is exactly that score, so the public floor for chemistry is
`T = 13,286`.

## Why the -3/pass floor is NOT reachable with the public bytes

Swapping a loader changes the angle words it encodes, and the chemistry verifier
rejects a mismatched table (error_1 must stay <= 20 mHa).  Measured with the
UNCHANGED official verifier (`verifiers/dfthcsos/verify.py --shots-per-address 1`):

| candidate | result |
|---|---|
| v136 + tony_0023 k=14 | FAIL, error_1 = 256.5535 mHa (close but > 20) |
| v136 + almond_2339 k=6 | FAIL, error_1 = 9262.1520 mHa |
| v136 + tony_0023 k=6 | FAIL, error_1 = 2424.8069 mHa |
| v136 + both (k=14 tony, k=6 almond_2339) | FAIL, error_1 = 9232.6187 mHa |

Bit-level check (`work/tools/loader_compat.py`): only the rithvik k=0 loader is
bit-identical to the base npz's columns 0-4; every other public loader encodes a
*different* discretisation of the same angles.  That is why boristown's splice
works only at "matching batch boundaries" (match_b = [0,1,2,4,7,10,11]).

## Loader anatomy (why a cheaper loader is not a cheap win)

`work/tools/loader_anatomy.py` on `tonylica/.../chemistry/loaders_kmx/angle_k_0.kmx`:

* registers: `selection` = 11 qubits (the ADDRESS INPUT), `word_0..word_4` = 7
  bits each (35 output bits), plus ~79 ancillas;
* gates: 263 CCX (79 in the decoder before the first output write, 184 in the
  output stage), 39,713 CX, 79 HMR, 79 CZ;
* every output bit is a dense random-looking Boolean function of the 11 address
  bits: the ANF over the address has ~670 monomials per bit (out of 2,048), and
  ~50 % ones over the 2,048 addresses.

Consequences:
* an ANF/sparse-Boolean rewrite is dead (the functions are dense);
* the loader is a QROM that already spends ~7.5 Toffolis per 35-bit output row,
  i.e. ~5.3 Toffolis per output bit, using a shared v-tree decoder — close to
  the practical floor for a dense 2,048-entry table.

**Verdict: the chemistry loader lane is at its public floor (T = 13,292 with the
bytes we hold).  A further chemistry gain needs a NEW angle-word table (a
different discretisation that is also cheaper to load), not a re-splice.**

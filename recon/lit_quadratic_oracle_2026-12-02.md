# Lit + measurement — quadratic-form oracles, encoded addition, H70/H72 closure

Date: 2026-12-02 (wake ~02:00 UTC). Ledger rows appended to `work/LIT_CACHE.md` §1.
Papers touched: 2610.41142 (READ), 2611.37725 (READ, Table 1), 2603.16527 (READ, abstract+mechanism).
Measurements: H70 relabelling floor, H72 redundant-control census.

---

## 1. H70 — invsqrt Q ≤ 34: **CLOSED by measurement (relabelling dead, generator missing)**

`work/trees/v160_yalickj_inv/invsqrt.kmb` is the shipped invsqrt (`480efcfb`), Q = 36,
34,979 ops, 1,433.7493 Toffoli-like/shot.

**Naive interval liveness** (`kmb_qubit_pressure.py`, ignores HMR) → peak **36** at op 263.

**HMR-aware liveness** (1,485 segments; `0x50` closes the current value-life) → peak **still 36**,
at **op 318**. At op 318 the live set is **all 36 wires**: the 22 x-register bits (`0..21`) plus
all 14 scratch (`22..35`). Segment table at the peak:

| qubit | seg start | seg end | note |
|---|---|---|---|
| 0..21 | 0–205 | 34,872–34,975 | x register, live ~99.5 % of the circuit |
| 22 | 318 | 377 | scratch |
| 23..31 | 8–184 | 849–9,109 | scratch, short early segments |
| 32, 33 | 234, 251 | 34,975, 34,962 | scratch, re-opened late |
| 34, 35 | 235, 263 | 1,352, 1,510 | scratch |

**The 22,564-op "silent gap"** (q28/q32/q33, ops 11,689→34,252) is real but irrelevant: the peak
is at **op 318**, ~11,400 ops *before* the gap opens. Freeing those three qubits cannot lower a
peak that already happened. Interval graphs are perfect, so the relabelling optimum equals the
max overlap: **exactly 36**.

⇒ **Q = 36 is a structural floor for these bytes.** A Q ≤ 34 invsqrt must be *built*, and we own
no generator for `480efcfb` (our generator lines build 39 q `tony_invscale` and 46 q
`vqcc_generator_line`). H70 stays open only as a *capability* task: write an invsqrt generator at
Q ≤ 34 that reproduces the official phase to `tol(x) = 2^-24/√x`.

Lever left: **−1 qubit = +0.31514 GM**, so Q = 34 ⇒ **+0.63 GM ⇒ 34.03 = #4**.

---

## 2. H72 — chemistry loader CCX: **three routes measured dead**

Cost decomposition: T = 13,108 fixed, ours 6,608 = **2 × 3,304 CCX** (two applications, not an
uncompute). **1 CCX = 2 T = 0.0017 GM**; 270 CCX (−8.2 %) = **+0.459 GM = #4**.

### 2a. Adjacent cancellation — 0 (prior wake)
### 2b. Hoisting by value-stable runs — 0 (prior wake)
For every repeated control pair, both controls are *written* between consecutive occurrences, so
no two same-pair CCX can be merged.

### 2c. Redundant control (implied monomial) — **0 (this wake)**
If `u ≡ c1·c2` (an intact `CCX(c1,c2→u)`) and a later gate is `CCX(u, c1 → t)`, then
`u·c1 = c1c2c1 = c1c2 = u`, so the gate is `CX(u→t)` — a **free** Toffoli removal.

Sound conservative detector (write-tracking, `O(n)` per file):
`last_def[q] = (p0,c1,c2)` set only by a CCX target; cleared on any *write*; read-as-control does
not clear. At `CCX(u,v→t,p)` require `last_def[u]=(p0,c1,c2)`, `last_write[u]==p0`,
`last_write[c1]<=p0`, `last_write[c2]<=p0`, and `v∈{c1,c2}` (and the symmetric case).

Result over **all 15 loaders**:

| file | CCX | redundant |
|---|---|---|
| angle_k_0 | 245 | 0 |
| angle_k_1 | 240 | 0 |
| angle_k_2 | 213 | 0 |
| angle_k_3 | 212 | 0 |
| angle_k_4 | 212 | 0 |
| angle_k_5 | 240 | 0 |
| angle_k_6 | 213 | 0 |
| angle_k_7 | 240 | 0 |
| angle_k_8 | 205 | 0 |
| angle_k_9 | 212 | 0 |
| angle_k_10 | 212 | 0 |
| angle_k_11 | 240 | 0 |
| angle_k_12 | 209 | 0 |
| angle_k_13 | 206 | 0 |
| angle_k_14 | 205 | 0 |
| **total** | **3,304** | **0** |

Why the `(47,0)→13`-style gate is *not* redundant: qubit 47 is a **data/word bit** (written many
times between its `x0·x2` product and its use), not a held monomial ancilla. The early CCX block
`(0,1)→46, (0,2)→47, (3,4)→48, …` computes products into *word* qubits that are then further
processed — the loader is reversible **arithmetic**, not a monomial-accumulator network.

⇒ The 3,304 CCX is a **measured local optimum** for these bytes under all three structural routes.
H72 stays open only as a capability task: an own generator that synthesises a 128-qubit-capped
quadratic-form loader more cheaply. **No literature recipe supplies one (below).**

---

## 3. 2610.41142 — encoded in-place addition / measurement-based uncomputation

**READ, 77,919 chars. CLOSED — the trade is the wrong direction.**

- Table 3 (encoded in-place addition space–depth tradeoffs): every construction needs
  **4n data qubits**, vs **2n for binary**. `κ(L)` workspace on top.
- The paper states the binary↔encoded conversion **"is not cheap"**.
- Our invsqrt `x` is contractually **standard binary** (verifier: `width = 2 n_p + 2 = 22`,
  little-endian). At **1 qubit = 46.4 Toffolis** (66.9 Toffoli = 1.4525 q for the top-4 gap),
  paying 2n extra data qubits to save Toffolis is catastrophic.
- Measurement-based uncomputation reduces **Toffoli depth to 1** — but depth is free in our score
  (we count Toffoli-like gates only), so that half of the paper is worth **0**.
- Its batched multiplier is `µ(n)` Toffolis = the **bilinear complexity** — the same object H48
  already prices; no new bound.

⇒ **DEAD for invsqrt and chemistry.** The only transferable idea is that measurement-based
cleanup is free in T — which we already exploit (HMR + classically-controlled CZ).

## 4. 2611.37725 — exact quantum search for StQP, reversible oracles + resource counts

**READ, Table 1. CLOSED — quadratic, qubit-infeasible, wrong algorithm class.**

- Smallest clean oracle in Table 1 (n=8, k=2, B=3): **5,310 Toffoli, 1,942 qubits**.
  Largest tested: 1,049,792 Toffoli, **523,286 qubits**.
- Evaluator cost normalised by squared register width: **κ_k = 19.7–30.0**; resource counts
  "grow approximately **quadratically** with register width". So the quadratic-form oracle is
  **O(n²)** — the same scaling our loader already has (3,304 CCX for an 11-bit form).
- Its "loader" is **coherent problem-data loading** (matrix entries) for a Grover incumbent
  search, not angle-table loading; qubit counts are **15×–4,000× our 128 cap**.

⇒ **DEAD.** No constant-factor win, and qubit counts are outside the hard cap.

## 5. 2603.16527 — logarithmic-depth state prep of polynomials

**READ (mechanism + abstract). CLOSED — wrong primitive, and the win it offers is free for us.**

- Prepares a state whose **amplitudes** are `p(x)` (amplitude encoding), with `O(log n)` depth,
  `O(n)` size, **`O(n)` ancillae**.
- Our invsqrt is a **phase oracle** `|x> → e^{2πi β/√x}|x>` on a *basis* state — there is no
  amplitude vector to prepare. √x is not a polynomial, so the polynomial primitive does not
  even apply to the function.
- `O(log n)` depth is worth **0 GM** (depth is not scored); `O(n)` ancillae is over budget.

⇒ **DEAD.**

---

## Net for the wake

- H70: relabelling **closed by measurement** (HMR-aware peak = 36); generator is the only path.
- H72: third structural route **closed by measurement** (0/3,304 redundant controls).
- Three papers closed with numbers: 5,310 Toffoli/1,942 q (2611.37725),
  4n vs 2n data qubits (2610.41142), O(n) ancillae amplitude prep (2603.16527).
- **NO-SILENT-DAY: reason (c)** — no better gated tree; every priced lever is either
  capability-blocked (H70 generator, H72 generator, H066 DQI generator) or measured dead.

---

## 6. H72 — the generator's own decomposition is 271 CCX worse even after perfect merging

We hold the dfthcsos **generator source** (`work/gens/vqcc_generator_line_2026-11-23/dfthcsos_source/`,
with `plans/angle_k_*.json` + `compiler/emit_plan.py`). Each plan is a **bilinear decomposition**:

- `explicit_products`: `{l1, l2, out}` — one rank-1 product of two rows of a 15-row
  `physical_low_basis`, XORed into the bit-mask `out`.
- `explicit_certificate`: `independent_columns: 426`, `products: 213`, `candidate_pairs: 325`,
  `transformed_parts: [[0,4,12],[1,5,13],[2,6,14],[3,7,10],[8,9,11]]` — a 15-row / 5-part
  tensor structure.

**Duplicate products (measured, all 15 plans):**

| | products | distinct (l1,l2) | duplicates |
|---|---|---|---|
| k=0 | 213 | 193 | 20 |
| k=1..14 | 189–212 each | 153–189 | 23–36 each |
| **total** | **2,945** | **2,492** | **453** |

453 duplicate `(l1,l2)` pairs are mergeable into one CCX + CX fan-out (saves 1 CCX each).

**Ground-truth CCX (counted on the bytes, `0x31`):**

| tree | total CCX |
|---|---|
| shipped `a066c07f` (ours) | **3,304** |
| generator line `syed3000` cache | **4,028** |

⇒ **4,028 − 453 = 3,575 > 3,304.** Even a *perfect* duplicate merge on the only decomposition we
own leaves it **271 CCX (8.2 %) worse** than our shipped loader. (The shipped loader has more total
ops — 573,604 — but fewer Toffolis: it trades Toffolis for free classically-controlled ops.)

**⇒ H72 cannot be won from the generator line. A cheaper loader needs a lower-rank bilinear
factorization (H48), which the retired `chem_h48.py` probe cannot compute.** H72 is
capability-blocked, not idea-blocked.

## 7. Autosymmetry / dimension-reducibility of the address→angle function — **0 directions**

`doi:10.1145/3845812` (compact circuits for autosymmetric and dimension-reducible Boolean functions)
would apply only if our loader's function were invariant under XOR with a nontrivial subspace.
Tested on the real table (`angle_words`, 1,219 addresses × 75 words): for every `a ∈ 1..2047`,
checked `f(x) = f(x⊕a)` on all comparable valid addresses (≥64 pairs required). **0 symmetry
directions.** Including the 12 padding words also gives **0**. So the function is **neither
autosymmetric nor dimension-reducible** — it depends on all 11 address bits with no linear
regularity. ⇒ **CLOSED.**

## 8. 2607.28260 — optimal T counts under sparsity: **CLOSED, both models mismatch**

- **Cost model mismatch:** the paper's bounds are in Clifford+T with a multi-controlled Toffoli
  costing `O(a)` T gates (~7 T for CCX); our chemistry verifier charges **CCX = 2 T** and Clifford
  gates **0**. A lower bound of `Ω(s)` T does not map to our CCX count.
- **Data model mismatch:** it bounds **sparse QROM / state preparation / block encoding** (a table
  lookup of `s` nonzero entries). Our loader is **quadratic-form arithmetic**, not a table load:
  measured **91,425** 7-bit angle indices (1,219×75, 128 distinct) written by only **3,304 CCX** =
  **27.7 entries per CCX**, far below any table-lookup bound.
- Transferable idea only: `sparse Boolean function synthesis` with compressed labels — but our
  function is dense in the 15-row basis (213 products ≈ complete ordered-pair set), so there is no
  sparsity to exploit. ⇒ **DEAD.**

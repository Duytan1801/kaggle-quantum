# H71 — Factorized Boolean representations: circuit-level yes, transferable no (2026-12-02)

Read of **2608.27430** (Shah/Fiszer/Perkowski, *Factorized Boolean representations for efficient
quantum synthesis*, v2 2026-09-01) plus **2606.04038** (Martiel & Mukhopadhyay, *Graphical and
algebraic methods for Boolean factoring*, 2026-06-02). Both are on the chemistry-loader lane
(AND-count = Toffoli count). Both are **closed**, and closing them re-priced the chemistry leg.

---

## 1. What 2608.27430 actually measures

The pre-registered question was: *does the qubit reduction survive translation to an executable
circuit, or only exist at the representation level?*

**It survives, and the paper says so in its own tables.** Measured quantities:

| quantity | value |
|---|---|
| circuits exported and compared | 50 |
| required fewer qubits than conventional | **39** (10 unchanged, 1 worse) |
| median qubit reduction (improvers) | **28.1 %** (138→90, 88→56, 67→37) |
| the 7 largest (PyZX >10 min) | qubits fell in **every** instance, median **32.2 %** (26.3–46.6 %) |
| live auxiliary qubits | **≤ 2 at any point, independent of function size** (3 to 100 variables, ≤600 terms) |
| T-count, pre-optimization | median **−16.7 %** (vs −33.5 % at representation level) |
| T-count, after PyZX | additional **−17.8 %** median; lower T in 24 of 34 (sign test p=0.0005) |
| worst case | in **3 of 34** the factorized circuit has a *higher* T-count before optimization |

So the answer to H71's discriminating question is **circuit-level**, not representation-level. The
factorization is a preprocessing step that exposes rewrites PyZX cannot reach, and its auxiliary
lines are uncomputed by **measurement**, so they cost no non-Clifford budget.

## 2. Why it cannot help us: chemistry `Q` is not ours to move

This is the decisive number, read from the official V160 chemistry receipt
(`work/receipts/V160_CHEM_VERIFY.log`) and the verifier's own accounting
(`verifiers/dfthcsos/verify.py:491-516`):

```
qubits = heuristic.persistent + angles.persistent
       + max(heuristic.temporary, angles.temporary)
       = 83 + 35 + max(287, 82)
       = 405
```

* Our loader is **128 qubits** (35 persistent + 82 temporary), and it sits exactly at
  `QUBIT_CAP = 128` (`verify.py:134`) — `angles_within_cap: true`.
* `angles.temporary = 82` is **below** `heuristic.temporary = 287`, so the `max()` throws it away.
* `angles.persistent = batch_size × brot = 5 × 7 = 35` is fixed by the problem, not by the loader.

**Therefore a loader qubit reduction has exactly zero GM value.** A 28 % cut of 128 qubits —
the paper's median — would take `angles_qubits` 128→92 and change the scored `Q` from 405 to 405.
The paper's headline benefit is worthless on this leg, and this is a structural fact, not a
measurement accident: it would remain true for *any* loader at the cap with ≤287 temporary qubits.

The same holds for the paper's T gain: it comes from removing **wide multi-controlled gates**, and
our circuits have **no gate wider than 3 qubits** (`.kmb` caps at CCX/CCZ/CSWAP). A 5-control gate
that the paper pays 141 quantum-cost for does not exist in our tree; it is already a flat-cost
3-qubit network. Factorization on a flat-cost, 3-qubit-capped model can only *add* gates.

## 3. Independent check: the loader is not an ESOP network at all

If the loader were a product-sum-EXOR realization (what both papers optimize), its output bits
would have a small ESOP. They do not. Computed the exact algebraic normal form over the 11-bit
address space for all 15 batches × 35 word bits:

| batch | ANF monomials | est. CCX to realize them | max degree |
|---|---:|---:|---:|
| 0 | 35,586 | 160,055 | 11 |
| … (all 15 batches) | 35,524–36,200 | 160,055–163,188 | 11 |
| **total** | **537,856** | **2,423,905** | 11 |

Shipped: **3,304 CCX**. The ANF realization is **~700× worse**. So the loader is not computing
these functions from the address with an AND/XOR network.

It is doing something better: the table is written through **classically-controlled gates**, whose
control pattern is data stored in the circuit file and which cost **no Toffoli**. Measured anatomy
of the 15 loaders — 573,604 ops, of which **52,437 are conditional**
(20,153 `Z if`, 32,284 `CZ if`, plus 1,543 `HMR`), and only **3,304 CCX**. That is why 220 CCX can
load 35 bits × 1,219 addresses: the information lives in the classical control, not in the quantum
gate count.

Both papers optimize a representation we do not use. **H71 closed; 2606.04038 closed by the same
argument** (its whole premise is "AND-count determines Toffoli count" for an SOP/ESOP form).

## 4. Two supporting measurements (both negative, both cheap)

* **No scheduling slack.** Peak simultaneous liveness per loader: 128 qubits in 128 (idle 0), and
  124–127 in the rest. Every wire is live at peak; there is nothing to relabel.
* **No cancelling gates.** 245 CCX in `angle_k_0` but only 186 distinct control-target triples.
  Tested every repeated triple for an adjacent repeat on the same target: **0 cancelling pairs in
  all 15 files**, so the 3,304 CCX are genuine work, not a redundancy we could delete for free.

## 5. What this changes: the chemistry leg has exactly one lever

Fixed costs the verifier charges regardless of our bytes:

| component | Toffoli |
|---|---:|
| heuristic | 6,500 |
| inner state prep | 4,213 |
| givens rotations | 1,950 |
| outer state prep | 337 |
| **fixed subtotal** | **13,000** |
| **our ANGLE loaders (2 passes)** | **6,608** |
| total | 13,108 |

So `Q = 405` is fixed and 99.2 % of `T` is fixed; the **entire controllable surface is the 6,608
loader T**, and because the verifier charges forward + reverse, **1 loader CCX = 2 T**.

New standing price: **1 loader CCX = 2 T = 0.0017 GM**, and

> **270 of the 3,304 loader CCX (−8.2 %) = 540 T = +0.459 GM = the #4 line.**

That is the smallest concrete prize on the board that needs no new algorithm class — but it needs a
loader generator we do not have, and both papers that claimed to supply one optimize the wrong
representation. Recorded as the chemistry target; not buildable from public material today.

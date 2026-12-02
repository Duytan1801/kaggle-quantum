# Loader constructions, read and priced — 2026-12-02

Companion to `work/recon/chem_loader_plan_gap_2026-12-02.md` (the measurement of the
shipped loaders against the engine we own). This file records the *literature* side:
every construction family we could find for the chemistry loader, and what it is worth.

The object: our chemistry leg loads a **11-bit address → 35-bit word** table (1,219 valid
addresses, 128 distinct 7-bit word values) with **3,304 CCX per pass**, 82 temporary
qubits, under a hard **128-qubit per-loader cap** (`angles_qubits = 128` = `QUBIT_CAP`).
A gain needs **−270 CCX/pass** (= +0.459 GM, a #4 slot).

---

## 1. 2407.01671 — free BDD / FBDD phase oracle: **CLOSED, structurally impossible**

Tanaka, Yamasaki & Murao, *Quantum state preparation via free binary decision diagram*.
The mechanism: for a Boolean function f whose **weighted FBDD has N nodes**, there is a
circuit `|x> → e^{iθf(x)}|x>` using **O(N) Toffoli gates and N−1 ancillary qubits**
(they also give an O(n²)-gate / O(n²)-ancilla example).

This is a *different construction family* from the C-4 closure we ship, so it had to be
priced, not dismissed.

**Measurement** (`work/tools/bdd_loader_bound.py`, `work/recon/bdd_loader_bound.json`),
on the exact shipped table `work/trees/v160_yalickj_inv/dfthcsos/submission.npz`:

| loader | MOBDD nodes | MOBDD leaves | Σ single-output BDD nodes | shipped CCX |
|---|---|---|---|---|
| 0 | 2,443 | 1,219 | 9,720 | 245 |
| 1 | 2,443 | 1,219 | 9,754 | 240 |
| 2 | 2,443 | 1,219 | 9,739 | 213 |
| … | 2,443 (all 15) | 1,219 (all 15) | 9,627–9,754 | 205–245 |

Two numbers do the closing:

1. **The leaf count is forced.** The table has **1,219 distinct 35-bit outputs** (every
   address is unique in its 5-word block — measured). A decision-tree representation can
   only merge two addresses if their *whole* output vector agrees, so it needs **≥ 1,219
   leaves**. The measured MOBDD has exactly 1,219 leaves + 1,224 internal nodes = 2,443.
   ⇒ **N − 1 ≥ 1,218 ancillas**, against a **128-qubit loader cap** (we already sit
   exactly at `QUBIT_CAP`). The construction is **19× over the width budget**.
2. **The gate count is 11× over.** O(N) with N = 2,443 against our 205–245 CCX/loader.
   Even the single-output reading (the paper's own setting) gives Σ ≈ 9,700 nodes/loader.

⇒ **The whole BDD/FBDD family is dead for the loader.** Note the direction of the
argument: the obstruction is *not* "the table is random" — it is that a table with
1,219 distinct outputs needs 1,219 leaves whatever you do. Any construction that beats
3,304 CCX must exploit the **algebraic** structure of the table (bilinear/low rank), not
its decision-tree structure. That is exactly what makes **H48** the only remaining
loader lane.

## 2. 2609.04160 — exact CNOT synthesis is NP-hard: **CLOSED as a bound, not a lever**

Lian & Guan, *Vanilla Exact Synthesis of CNOT Circuits is NP-hard*. Minimum-size CNOT
synthesis on a fixed qubit count, with no ancillas and all-to-all connectivity, is
**NP-hard**, and its bounded decision version is **NP-complete**; hardness persists under
several structural relaxations. The paper also states that the same argument "covers
**Toffoli-count minimization in classical reversible circuits**", and that minimising
T-count/depth or CNOT/H-count of Clifford+T circuits is NP-hard under poly-time Turing
reductions.

⇒ **There is no generic exact algorithm that would find H72's plan.** The −270 CCX must
come from a structure-specific construction. This is the theoretical reason the campaign
keeps re-deriving the same dead ends (2606.04038, 2609.20854, 2607.28260 — all
Boolean-oracle synthesis) and why the one live chemistry lane is a *rank* question.

Corroborated by 2611.33938 (NPN-class distance bounds for 4–6-input switching functions;
best variable order NP-hard) — classical logic synthesis, no gate-count bound for
reversible circuits.

## 3. Papers read and closed this wake (numbers in `work/LIT_CACHE.md` §1)

| id | verdict in one line |
|---|---|
| 2609.04160 | NP-hardness of exact Toffoli/CNOT-count minimization ⇒ no generic exact plan search (H72 needs structure, not a solver) |
| 2407.01671 | FBDD phase oracle: O(N) Toffoli + N−1 ancillas ⇒ 2,443 nodes / 2,442 ancillas per loader vs 220 CCX / 128 cap ⇒ impossible |
| 2503.03227 | SSR optimizer: **depth**-optimal CNOT rewriting on 6–16 qubits ⇒ wrong metric, wrong scale |
| 2606.15113 | Optimal **Toffoli-depth** MCT in 2D layouts ⇒ depth/connectivity metric; our score is count × width |
| 2611.33938 | NPN equivalence/distance bounds ⇒ classical logic synthesis, no reversible gate bound |
| 2603.28259 | PyEncode: amplitude encoding, Ω(2^m) gate lower bound ⇒ wrong primitive (we write a table / apply a phase) |
| doi:10.3390/electronics15112334 | Non-restoring **√x** with 2n+1 qubits, no garbage ⇒ wrong function (we need 1/√x as a phase) and wrong cost axis (Clifford+T vs Toffoli-equivalent) |
| doi:10.22331/q-2026-07-22-2168 | Optimal-T-count state preparation for **arbitrary** states ⇒ generic bound, wrong object |
| doi:10.22331/q-2026-09-10-2208 | Sparse state preparation ⇒ our table is dense (91,425 entries, 128 distinct, 27.7 entries/CCX) |
| doi:10.3390/quantum8030097 | Ancilla-shared time multiplexing of FCC sheet codes ⇒ qLDPC code layout, wrong domain |

The remaining 47 candidates of the 77-row pool were closed off-lane with a concrete
mismatch each (qLDPC decoding, tensor networks, Hamiltonian simulation, simulator
benchmarks, VQE ansätze, peer-reviewed logic synthesis) — see the ledger rows.

## 4. The pool shrank for a reason, and the sensor stayed honest

`harness/mcp_search.py::arxiv_ids_in_ledger()` parses the ledger by arXiv id.
After this write-back the parsed set is **123 ids (was 72)** and the 57 new rows are
excluded from the next sweep by construction — the dedupe is mechanical, not a habit.
The anti-rediscovery bug fixed at 02:1x (blind to 5-col/3-col rows and §7) must not
regress: `arxiv_ids_in_ledger()` treats §2/§3 as the only candidate sections.

## 5. What is left on the chemistry loader (unchanged, now with two exact sub-targets)

| component | CCX | GM | needs |
|---|---|---|---|
| 5 hard loaders (k0, k1, k5, k7, k11) down to the 205–213 sibling level | 155 | +0.2635 | a closure for the generic groups where ThemBones' C-4 has **no solve** (10/10 failures at 4,000 tries × 2 seeds) |
| the 10.3 % plan-quality gap on all 15 (155 products where the shipped plan needs ≈139) | 115 | +0.1955 | a strictly better plan search — NP-hard in general (2609.04160), so it must exploit the table's bilinear/low-rank structure (**H48**) |
| **total** | **270** | **+0.4590** | |

And the width direction is closed for BDD-style constructions (§1) and for
autosymmetry (0 XOR-symmetry directions, doi:10.1145/3845812).

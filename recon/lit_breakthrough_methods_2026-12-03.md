# Literature: published METHODS for the two live bottlenecks (2026-12-03)

Subagent recon note. Working dir `/home/bandoc/Downloads/opencode`.

## Protocol compliance

1. Read `work/LIT_CACHE.md` (§1 verdicts, §2 read queue, §7 harvest ledger) and
   `work/recon/mcp_paper_cache.md` (35 downloaded papers) and
   `work/recon/mcp_alerts.md` (0 new watch papers) **before** searching.
2. Checked every candidate against existing verdicts. Did **not** re-read any
   paper already carrying a verdict: 2609.04160 (NP-hard), 2407.01671 (FBDD),
   H73/H76/H77, 2611.31158, 2610.22367 (row 35), 2510.10967 (row 33),
   2511.20618 (row 26), 2608.27430 (row 90). The web surfaced the
   "12× Reed–Solomon decoder" claim of 2610.22367 again — it is **row 35,
   already priced** (we are 1.39× cheaper / 2.04× narrower), so it was not
   re-opened.
3. `arxiv.get_abstract` returned HTTP **429 on all six calls** (documented IP
   rate-limit). Did not busy-loop. Fell back to `langsearch.web_search` (4
   targeted queries + 2 follow-ups) and to the campaign's own PDF transport
   `harness/lit_sources.fulltext()` (`arxiv.org/pdf/`, which serves this IP).
   All 9 "READ" verdicts below are full-text reads with a number extracted;
   one "ABS" row is abstract-level only.

**Bottom line:** no published method in this sweep breaks either bottleneck on
our cost axis. Two papers are method-level WATCH items for bottleneck 1 (both
need a priced extraction of our loader before they can move a score); the rest
are CLOSED with a concrete reason. Bottleneck 2 produced **no** on-lane method:
every inversion/decoder construction found is either on the wrong field
(2-adic or prime vs our GF(2^12)), or optimises latency/LER/depth (all unscored),
or is already below our shipped cost.

---

## Bottleneck 1 — reversible synthesis of the 11→35-bit chemistry loader

Shipped: 199–245 CCX/loader, 3,304 CCX total; rank-theorem floor 2,867/pass vs
3,225 shipped; exact general minimisation is NP-hard (closed rows). Need a
**structured** construction that closes the 5 hard groups.

### 2612.00850 — A Framework for Composing Pebbling Strategies in Clean-Ancilla Reversible Synthesis (Ueda, 2026-12-01)
- **Mechanism (one sentence):** two-level Pebbling Strategy Composition — build a small deterministic portfolio of topological orders of an XOR–AND graph (original vs output-cone), atomise each into one-AND atoms, construct a frontier-balanced laminar interval family, assign Bennett / divide-and-conquer / eager-cleanup to each interval, and let a fixed-budget DP select the minimum-Toffoli plan at a requested total-qubit cap.
- **Number/bound:** across **24 ISCAS85 + EPFL XAGs at 253 sampled total-qubit caps**, PSC has **strictly fewer Toffoli at 174/225 jointly feasible caps (77.3 %)**, ties at **51 (22.7 %)**, and is the **only feasible method at 28 additional caps**; the framework returns a minimum-Toffoli plan *within its generated interval family*, not globally. Complexity wall stated in the paper: deciding whether a given number of pebbles suffices for a DAG is **PSPACE-complete**, and reversible pebbling space is **PSPACE-hard to approximate within any additive constant**.
- **Where it applies:** our loader is exactly "clean reversible synthesis of a Boolean function under a hard total-qubit cap" (128 q). This is the first *structured* construction found that shares that shape. **But** the price must be measured: our loader's table is carried by **52,437 classically-controlled ops (free in T)** and only **~187 products/loader**, so an XAG/AND-node model counts a different quantity; and the pebbling trade buys Toffoli by spending workspace qubits, which we do not have (loaders sit at the cap). No absolute Toffoli number is published for our function.
- **Verdict: WATCH (method only).** To convert to a number: extract our loader into an XAG, count its AND nodes, run the per-order DP at B=128, compare to 3,304 CCX. Until that measurement, no GM claim.

### 2605.21380 — Modeling and Resource Optimization for Quantum Oracles (Li et al., IEEE Trans. Computers, 2026-08-30)
- **Mechanism (one sentence):** FORM models an oracle as a tree-composition of single-function LUT oracles (compute/uncompute governed by a reversible pebble game) and ShallowGrow greedily grows that tree to provably minimise the number of function evaluations at a fixed ancilla budget.
- **Number/bound:** global gate cost is `c(O) = Σ_{leaves} 2^{d(U_i)}·δ + Σ_{non-leaves} 2^{d(U_i)}·Γ(U_i)` — **node depth has an exponential effect on gates**; ShallowGrow gives **−54.1 % Qiskit-measured circuit depth** on Boolean quadratic equation systems and **−43.7 % average depth on EPFL combinational networks** at a scarce ancilla budget (max **−49.9 %**, c6288; −33.1 % at middle budget), with W-cycle comparisons of 43.7–50.0 % and 59.2–74.2 %. Cited Zhang et al. divide-and-conquer pebbling: **−90 % qubits at 3–4× more quantum operations**.
- **Where it applies:** our 15 `ANGLE_k` loaders are precisely a multi-function oracle composition, and the FORM `2^d` term is a plausible instrument for why a flat/saturated composition wastes gates. **But** the published metric is **depth**, which our score (`Toffoli-like count × width`) does not charge; "function evaluations" is not Toffoli count; and our loader's 2× cost is two *applications*, not an uncompute (row 304). The −90 %-qubits / +3–4×-ops trade is the wrong direction at Q=405.
- **Verdict: WATCH (instrument only, metric mismatch).** The transferable object is the FORM cost recursion, not a gate-count improvement.

### 2611.34740 — Unitary Synthesis with a Unary Tracker (Sun, 2026-11-25)
- **Mechanism:** a unary-encoded ancillary register tracks the computational-basis label, so Boolean lookups use only CNOTs and the precision-dependent CSD-branch synthesis cost is shared across branches.
- **Number/bound:** `T = O(K + N·L)` with `N = 2^n`, `L = n + log(1/ε)`, using `N + O(L)` clean ancillas; unary-register Shannon decomposition gives space-depth volume `O(N²)`.
- **Where it applies:** at our n=11 address width, `N = 2^11 = 2,048` ancillas vs our **128-qubit loader cap**; gate model is Clifford+T/CSD, our verifier charges Toffoli-like gates and our loader is a table write, not a general unitary synthesis.
- **Verdict: CLOSED — exponential ancilla + wrong primitive/gate set.**

### 2602.23848 — MAFFT-inspired Quantum Shift-based Sequence Alignment and its Efficient Simulation on Decision Diagrams (Kimura & Takita, 2026-02-27)
- **Mechanism:** QShift-SA builds a Grover oracle for shift-wise Hamming-distance scoring and *simulates* it classically on decision diagrams to estimate resources.
- **Number/bound:** decision-diagram **simulation** of the quantum oracle (no circuit-level Toffoli/ancilla bound for table loading is given).
- **Where it applies:** this is a DD-based simulator, not a DD-based table-loading circuit; our bottleneck is a reversible circuit construction, and the FBDD/BDD family is already closed by the 1,219-leaf / 1,218-ancilla bound (row 106).
- **Verdict: CLOSED — off-lane (simulator throughput, no construction).**

### 2611.32163 — Low-Degree Torus Approximations of the AND Function and ACC⁰ Circuits (Osaki & Mori, 2026-11-24)
- **Mechanism:** samples Fourier terms and approximates them by low-degree torus polynomials to approximate AND_n/2.
- **Number/bound:** `AND_n/2` has an ε-approximating torus polynomial of degree `O(log(n/ε))` (was `O(log²(n/ε))`); a degree-D torus approximation is a linear combination of at most `(n+1)^D` parities.
- **Where it applies:** ACC⁰ lower-bound machinery. Our verifier charges **exact** Toffoli-like gates and the phase tolerance already sits at its limit (row 161: an approximate gate cannot be charged less), so a low-degree *approximate* AND gives us no cheaper charged gate.
- **Verdict: CLOSED — approximates the wrong cost axis.**

### (abstract-only) 2211.06818 — CFLOBDDs: Context-Free-Language Ordered Binary Decision Diagrams
- **Mechanism:** hierarchically recursive, plug-compatible replacement for OBDDs using procedure-call-style sharing.
- **Number/bound:** **exponentially more succinct than BDDs for functions with regular/recursive structure**; polynomial-size bounds relative to OBDD size on those classes. No quantum gate/ancilla construction is given.
- **Where it applies:** this is the named "decision-diagram alternative that beats BDD" the mandate asked for. Our measured address→angle function has **0 symmetry/invariance directions** and a **dense 1,219-distinct-35-bit-output table** (rows 98/106), i.e. exactly no recursive regularity to exploit; the leaf count is forced.
- **Verdict: CLOSED — checked; no structure in our table for CFLOBDD to compress, and no circuit bound.**

---

## Bottleneck 2 — RS MBUC syndrome decoder for DQI (900 q, ~316k Toffoli/shot)

Published decoders already below our cost (rows 33/35) or on different code
families. Need algorithmic ideas that make a decoder narrower/cheaper **and**
reliable.

### 2611.26605 — Fast, in-place, and ancilla-free quantum algorithms for integer multiplication and inversion (Halpenny, Sireesh & Wallden, 2026-11-19)
- **Mechanism:** recursive Toom–Cook-style phase-encoded multiplication plus Newton–Hensel iteration gives in-place arithmetic over `Z/2^m` with zero workspace.
- **Number/bound:** in-place modular multiplication **and** inversion modulo a **power of two** in `O(n^{1+ε})` gates with **0 ancillas** (Thm 5.2; Thm 5.4 uses `s ∈ [0,m−1]` ancillas). Concrete: at `m = 256`, `s = 0 / 8 / 32 / 128` clean ancillas give **43 / 27 / 15 / 3 modular multiplications**.
- **Where it applies:** the "in-place, zero-ancilla inversion" idea is generic, but the algebra is **2-adic (`Z/2^m`)**, not **GF(2^12) with modulus 0x1053** (characteristic 2). Hensel lifting does not transfer. Our published GF(2^12) inversion is already **4 QQ-mults = 204 Toffolis** (row 33); an `n^{1+ε}` construction has no constant at n=12.
- **Verdict: CLOSED — wrong field; no constant-factor win at b=12.**

### 2604.02311 — Space-Efficient Quantum Algorithm for Elliptic Curve Discrete Logarithms with Resource Estimation (Luo et al., 2026-04-18)
- **Mechanism:** register-sharing extended Euclidean algorithm with length registers and location-controlled arithmetic for *exact* reversible modular inversion over a prime field.
- **Number/bound:** one modular inversion uses **`3n + 4⌊log₂ n⌋ + 20` qubits and `204 n² log₂ n + O(n²)` Toffoli gates**; full ECDLP `5n+4⌊log₂ n⌋+O(1)` q and `O(n³)` Toffoli; **`1,333` qubits at n=256** (vs 2,124 prior). (A related approach removes inversion entirely via an RNS + Legendre-symbol compression.)
- **Where it applies:** this is the explicit gate/ancilla bound for modular inversion the mandate asked for, but it is over **`F_p` (prime field)** with EEA. At our width n=12 the bound evaluates to ≈ `204·144·3.58 ≈ 1.05×10⁵` Toffoli vs our **204** — ~500× worse. Prime-field EEA ≠ GF(2^12) polynomial EEA.
- **Verdict: CLOSED — wrong field and ~500× worse at b=12; retain the numbers as an explicit inversion bound.**

### 2611.12833 — GARI++: A General-Purpose Decoder for Quantum Error Correction (Maan et al., 2026-11-09)
- **Mechanism:** two-stage decoding — normalized min-sum with random serial scheduling (GARI), then a configurable residual decoder fed the residual syndrome and soft information with predictive selection of first-stage outputs.
- **Number/bound:** FPGA GARI latency **201 ns – 11.8 µs per round** at physical error rate 0.001 for surface-code distances 7–25; residual decode **< 1 µs** on one Apple M2 core up to distance 51 (Union-Find), accuracy on par with correlated MWPM.
- **Where it applies:** optimises **logical error rate and wall-clock latency**, both unscored; it is a QEC CSS/surface/bivariate-bicycle decoder, while our DQI leg is a **compiled classical RS decoder** (continued-fraction / Forney / BM over GF(2^12)). No Toffoli or qubit construction is offered. Same closure as rows 30/46/53.
- **Verdict: CLOSED — wrong decoder family and wrong objective.**

### 2611.41790 — An Efficient Sequential Algorithm for Structured Quantum State Preparation (Shukla, 2026-11-30)
- **Mechanism:** two-dimensional norm-preserving representation of residual amplitudes with one memory qubit borrowed from the register, preparing shifted-geometric and single-frequency Fourier states exactly.
- **Number/bound:** **ancilla-free**, optimal adjacent two-qubit interaction counts **at most linear in `m`** (`N=2^m`), each local two-qubit gate synthesises with ≤2 CNOT ⇒ **CNOT count `O(m)`**.
- **Where it applies:** amplitude preparation; our invsqrt is a **phase oracle on a basis state** and our DQI leg is a decoder, not state prep. CNOT is free in our score; `O(m)` Fourier-state prep was already closed at row 12.
- **Verdict: CLOSED — wrong primitive, gate type is free in our score.**

---

## Cross-cutting mandated checks

| requested item | finding |
|---|---|
| reversible synthesis tools / benchmarks | 2612.00850 (PSC, XAG pebbling DP — WATCH), 2605.21380 (FORM/ShallowGrow — WATCH); `doi:10.3390/quantum8030079` MINLP + Toffoli-permutation + local search (Crossref abstract only: four-phase NCT-optimal → NCV decomposition, no absolute gate bound for our function — no row, no new number); Reversible Logic Synthesis Benchmarks page gives GF(2^14) multiply at CNT 28 / quantum cost 1,019 (benchmark datum, not a method). |
| DD alternative beating BDD for table loading | **CFLOBDD** 2211.06818 (exponential succinctness on regular functions — closed on our 0-symmetry dense table). FBDD (2407.01671) and X-map DD (2609.20854) already closed in rows 106/99. No DD construction with a gate/ancilla bound survives for our loader. |
| GF(2^12) inversion / division circuits | 2611.26605 is 2-adic, 2604.02311 is prime-field; both CLOSED. 2511.20618 (row 26) already gives ancilla-free GF(2^m) mult/div `O(m^1.585)` and is closed for H48. Our shipped GF(2^12) inverse = 204 Toffoli (row 33) remains the best published number for *our* instance. |
| explicit gate-count/ancilla bound for syndrome decoding | 2604.02311 gives the cleanest explicit inversion bound above; GARI++ (2611.12833) gives latency/LER, not gates. No paper gives a Toffoli/ancilla bound for a **Reed–Solomon MBUC** decoder cheaper than rows 33/35. |

## Ledger hygiene

- `work/LIT_CACHE.md` line 305 still carries a stale duplicate row for 2608.27430
  ("READ QUEUE #1 — abstract only so far / OPEN LEAD"), contradicted by the
  closed READ row at line 90. A future wake could re-open it. Fixed in this
  wake's ledger edit to point at the closed verdict.
- All 9 READ papers + 1 ABS paper below were given verdict rows in §1 of the
  ledger in the same wake.

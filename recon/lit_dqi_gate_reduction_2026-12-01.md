# LIT — DQI / Toffoli gate-reduction triage (2026-12-01)

**Subagent task:** literature triage for the Kaggle `google-verifiable-quantum-circuit-compilation`
campaign, arXiv-only (no langsearch, no Kaggle). Goal: find any *published mechanism* that can cut
the DQI leg's Toffoli count (need ≈ **−12,590 Toff/shot, −3.98 %**, at fixed Q=900) or bound how
much room is left; secondary: invsqrt (36 q / 1433.75 Toff-like/shot) and chemistry
(405 q / 13108 Toff/pass) levers.

**Result in one line:** the published DQI-decoder literature is **18× and 1.4× *worse* than the
circuit we already ship**, its two big mechanisms (synchronized EEA; in-place Berlekamp–Massey)
were **already priced and killed inside the competition's own public negative-results ledger**, and
the only *unpriced* sub-mechanism with a number attached is **conditional routing (a factor-2
Toffoli cut on multiply-accumulate)**. Our DQI gate-count lane is therefore **near the floor of
the public literature**, and the remaining literature levers are on the *other two legs*.

**Papers downloaded & deeply read (6, the cap):** 2510.10967, 2610.23832, 2610.22367, 2504.18334,
2610.34446, 1812.00954. Plus ~20 abstract-only adjudications (listed in §7).

**Instrument used throughout (exchange rates, from `score = R·Q²·T`):**

| leg | Q | T | cost of **+1 qubit** (in Toffolis, at fixed T) |
|---|---:|---:|---:|
| DQI | 900 | 316,113 | 2/900 × 316,113 ≈ **702 Toffolis** |
| chemistry | 405 | 13,108 | 2/405 × 13,108 ≈ **65 Toffolis** |
| invsqrt | 36 | 1,433.75 | 2/36 × 1,433.75 ≈ **80 Toffolis** |

⇒ At DQI width, **any ancilla-spending trick must save > ~700 Toffolis per extra qubit** to pay.
At chemistry width the exchange rate is 10× friendlier (65 Toffolis/qubit) — that is where
"borrow dirty qubits to cut gates" ideas still have a business case.

---

## 1. 2510.10967 — *Verifiable Quantum Advantage via Optimized DQI Circuits* (Khattar, Shutty, Gidney, Zalcman, Yosri, Maslov, Babbush, Jordan; arXiv 2025-10-13, v2)

**Verdict: WATCH (provenance + hard numbers). DEAD as an adoption lever — its circuits are 18× worse than ours.**

Read: §II.0.4–II.0.7 (Main Results), §VI (Resource Estimates, Table 7), Table 6 (§III.2.4),
App. B (Sparse Dicke), App. C.1 (Parity Control Toffoli), App. D.2 (Half-PEEA cycle bound),
App. F (reference Python implementation).

**This paper is the published ancestor of our exact DQI task.** The competition's DQI verifier
spec (`work/recon/dqi_cost_model_2026-11-29.md` §4) is *m = 4095 positions, n = 70 syndrome bits,
b = 12 (GF(2^12), 0x1053), r = 2016, max_errors = 35* — i.e. precisely the paper's OPI instance
family (m = q−1 = 4095, n = 70, b = 12, r = 2016).

### Concrete numbers

| quantity | value | where |
|---|---|---|
| Published optimised DQI/OPI circuit, our instance row (4095, 70, 12, 2016) | **5,717,729 Toffoli, 151,649,309 Clifford, 1,885 logical qubits** (per shot) | Table 7 |
| Locator-solve share of that circuit | **≈ 1.9 M Toffolis** (synchronized EEA) | quoted by 2610.22367 Fig. 2a |
| EEA space complexity | `2nb + O(log₂ n)` qubits (explicit **and** implicit access models) | Thm II.10 |
| RS decoder space (Half-EEA + Chien + Forney) | `2nb + O(log₂ n)` qubits | Thm II.11 |
| **Access-model trade-off (Table 6)** — EEA / Chien+Forney | explicit: `3n²` QQ mults, `mn` QC mults, `m+6n` inversions; implicit: `2mn+n²` QQ mults, `mn/2` QC mults, `m+n` inversions | Table 6 |
| GF(2^b) quantum–quantum multiplication | Karatsuba, `O(b^log₂3)` Toffolis, `O(b²)` CNOTs, **no ancilla**; **b=10 → 39** parity-Toffolis, **b=12 → 51** PCTOF | §III.2.4 / App. C.1 |
| Field inversion | reduced to `O(log₂ b)` QQ multiplications ⇒ 4 QQ mults = **204 Toffolis** at b=12 | §III.2.4 |
| Half-PEEA (RS decoding) worst-case cycle bound | `T_max = 6⌈n/2⌉` ⇒ **210 cycles at n=70** | Thm D.6, App. D.2 |
| Sparse Dicke state prep | `2kb + b` qubits, `O(m·k + k²b²)` Toffolis | Thm II.8 / App. B.2 |
| Explicit access is cheaper when m ≫ n | because quantum–*classical* mult is Clifford-only while quantum–quantum mult is Toffoli-expensive | §III.2.4, §VI.1 |

### Our arithmetic cross-check (reproduces their number)

Plugging our instance (m=4095, n=70, b=12) into Table 6, explicit access:
`3n² = 14,700` QQ mults × 51 PCTOF = **749,700 Toffolis**, plus `m+6n = 4,515` inversions × 204
Toffolis = **921,060** ⇒ **≈ 1.67 M Toffolis for the EEA+inversion alone** — matches their
"≈1.9 M Toffolis for the locator solve". (Implicit access would cost `578,200` QQ mults ≈ **30.3 M
Toffolis** ⇒ hopeless at our width.)

### Applicability to our three legs

* **DQI (900 q / 316,113 Toff):** our **entire** circuit is **5.3× cheaper than the published
  locator solve alone** and **18.1× cheaper than the published full circuit**
  (5,717,729/316,113), at **2.09× fewer qubits** (1,885/900). The paper's construction family is
  therefore *below* us in cost; adopting it is a catastrophic regression. Its value to us is:
  (i) it certifies that the *published* frontier for our task is 12–18× above us (no competitor
  is near us); (ii) it gives the **decision rule** for the one architectural question we have not
  closed — "should the locator be explicit (σ(z) materialised ⇒ Chien/Forney becomes Clifford-only)
  or implicit (Dialog ⇒ quantum–quantum mult per field point)?" — and the answer for m ≫ n is
  *explicit*, at a price of ≈1.67 M Toffolis for the EEA alone, which our whole budget cannot pay ⇒
  **the explicit-access rewrite is DEAD for our leg**; (iii) the **Half-PEEA cycle bound (210
  cycles at n=70)** bounds how much our `extract`/`synthesis` stages can be unrolled — a hard
  ceiling on that lever; (iv) the per-multiplication constants (51 PCTOF at b=12; 204 Toffolis per
  inversion) are the right units to price any field-arithmetic rewrite.
* **invsqrt / chemistry:** nothing in this paper touches amplitude loading or Givens rotations.
* **Action:** nothing to adopt. **Do not re-read.** Keep the four constants above as pricing units.

---

## 2. 2610.23832 — *Leveraging verifiable structure in quantum circuits to find more efficient compilations with agentic AI* (Khattar, Rubin, Gidney, Broughton, Low, Babbush; arXiv 2026-10-16, v2)

**Verdict: LIVE (method + benchmark reference + cost constants).** This is the **seed paper of our
own competition** ("we discuss reference implementations of these algorithms and how they can be
constrained and verified in the interest of seeding a Kaggle competition"), and it is the only
public paper that describes all three of our legs at once.

Read: §I–§III (benchmarks), §III.1.3 (pricing), App. A.1 (chemistry adder model), Acknowledgements.

### Concrete numbers

| quantity | value |
|---|---|
| **Benchmark I (invsqrt, n_p = 10 ⇒ 22-bit x)** reference circuit | **Q = 260, 7,735 Toffoli, 1 T, 37 non-Clifford Z_POW, Toffoli-equivalent C = 7,988, Q×C = 2.08×10⁶, worst-case relative error 2.84×10⁻⁸ = 2⁻²⁵·⁰⁷ (at x = 2,588,411)** |
| Our invsqrt leg on the *same* benchmark (verifier spec: `n_p=10`, `max_x = 3,133,452`, `tol(x)=2⁻²⁴β/√x`) | **Q = 36, 1,433.75 Toff-like/shot ⇒ Q×T = 5.16×10⁴** ⇒ **40× better than the seed paper's own reference under its own Q×C metric** |
| Angle price (matches LIT_CACHE row 5) | each finer Z_POW rotation priced by mixed fallback at **0.56·log₂(1/ε) + 5.3 T**, with `ε = π·min_x(tol(x)−|error(x)|)/n_rot` |
| **HMR uncomputation lever** | uncomputing a temporary logical-AND wire `|x₁∧x₂⟩` needs **one HMR + a classically controlled CZ** instead of a Toffoli ⇒ **saves 1 Toffoli per temporary-AND wire** |
| Chemistry: cost of the `t`-th Givens rotation | a `b_t`-bit **controlled adder = `2b_t − 1` Toffolis** (App. A.1) |
| Prior-art effect of the same harness on ECDSA.Fail | **100+ participants, most non-experts, cut Toffoli counts by "roughly half"** using AI coding agents on a public leaderboard ranked by qubit × Toffoli |

### Applicability

* **DQI:** our DQI `.kmb` already contains **80,632 HMR** instructions and **515,259 PUSH/POP_CONDITION**
  pairs, i.e. the classical-control machinery the HMR lever needs exists. The paper's claim is
  per-instance: one temporary-AND wire costs 1 Toffoli unless it is uncomputed with HMR+CZ.
  **Our ledger says this lane was already mined**: NR-0084 (replay/HMR of the `unextract` stage,
  118,546 static T) → *kill*, and NR-0081 (HMR release/recompute, 889→888 q at **+424 T**) →
  *partial*. So the *stage-level* HMR levers are closed; what remains unpriced is a **per-wire
  census of our 312,310 CCX + 6,718 CCZ**: how many are "compute a temporary AND then uncompute it
  with a second CCX" pairs that could become HMR+CZ? If ≥ 12,590 of them exist, this alone closes
  the −4 % DQI gap. **This is a cheap, concrete, unpriced probe.**
* **invsqrt:** the seed paper's reference is 40× behind us ⇒ nothing to import; but its
  `0.56 log₂(1/ε)+5.3` pricing *with the explicit ε-splitting rule* is the canonical statement of
  the angle tax we already pay (LIT_CACHE #5) ⇒ confirms that lane is closed.
* **chemistry:** `2b_t − 1` Toffolis per controlled adder is our adders' price; if our chemistry
  leg's `b_t` is larger than the minimum, a smaller adder width is a lever — cheap to check
  against our 13,108 Toff/pass budget.
* **Method:** the paper is the statement of the fuzz-test certification protocol (Fiat–Shamir +
  kickmix simulator) that our own submissions already use.

---

## 3. 2610.22367 — *Discovering state-of-the-art quantum circuits with large language models* (Gu, Kemeny, Yelin, Lukin; arXiv 2026-10-15)

**Verdict: WATCH.** Contains the *best published* RS-DQI decoder for our exact task and two
transferable mechanisms (conditional routing; branch-decoded divsteps). But the **architecture-level
levers it offers were already priced and killed inside the competition's own public
negative-results ledger** (NR-0234, NR-0083, NR-0187) — so the residual value is the two
*sub-mechanisms*, not the circuits.

Read: §I (incl. Fig. 2 + Table 1), §II (Hermitian-DQI-decoder table), §III (divsteps),
Methods, App. A.

### Concrete numbers

| task | baseline (T, Q) | theirs (T, Q) | G_TQ |
|---|---|---|---|
| **Reed–Solomon DQI decoder** (our task!) | (5.1×10⁶, 1,938) | **(4.4×10⁵, 1,837)** | ≈12.2× |
| HHL rotation angle | (1.6×10⁴, 300) | (1,348, 115) | 32× |
| Coulomb potential | (6,355, 252) | (1,140, 142) | 9.9× |
| Fixed-point Gaussian | (2.4×10⁴, 362) | (1,583, 139) | 39× |
| Fe₂S₂ alias–Select | (5.5×10⁴, 139) | (1.5×10⁴, 126) | 4.1× |
| Nonabelian lattice-gauge simulation | (1.3×10⁶, 1,927) | (1.7×10⁵, 1,859) | 7.7× |
| Prime-field modular inversion | none exists | (4.0×10⁶, 935) | — |

Mechanisms with numbers:

* **Berlekamp–Massey locator solve ≈ 140,000 Toffolis** vs Khattar's synchronized EEA
  **≈ 1.9 M Toffolis** ⇒ **13.6× cheaper**, at the price of "naïvely accumulated intermediate
  information" (a history stack) — recovered by **conditional routing** (Fig. 2c).
* **Conditional routing lemma:** for a branch-dependent multiply-accumulate that can be written
  `U_b = R_b^{-1} K R_b`, one uncontrolled multiply-add suffices ⇒
  `T_naive(n) = 3n² + 17n − 2` → `T_routed(n) = (3n² + 17n − 2)/2` ⇒ **factor-2 Toffoli cut**.
* **Locator as a convolution with the syndrome sequence** (Fig. 2d): the discrepancy Δ is the
  convolution at the next syndrome; a non-zero Δ triggers a locator update (⇒ no Euclidean
  quotient unrolling).
* **Branch decoding + failure budget for divsteps (prime-field inversion):** with cutoff
  `j_store = 5`, only **12.4 %** of ambiguous decisions go to the history stack; average stack
  **21 qubits**, worst case 263, but they reserve **60** and *allow failure* on overflow:
  **2.4×10⁻⁶ failure probability per inversion** (saving 203 qubits); the circuit schedules
  **533 of the 590 worst-case divsteps** and only tests termination from step 499 on.
  Complete benchmark circuit: **4.0 M Toffolis / 935 qubits**.
* Their own cross-check of Khattar's released code: **5.0 M Toffolis / 1,885 qubits** (within 2 %
  of their decoder-stage estimate).

### Applicability to our legs

* **DQI:** the published SOTA for our exact task is **4.4×10⁵ Toffoli / 1,837 qubits**; ours is
  **316,113 / 900** ⇒ we are already **1.39× cheaper in Toffolis and 2.04× narrower** than the
  best published DQI decoder. *Architecture adoption is dead*: the competition's own public ledger
  already priced it — **NR-0234** ("in-place Berlekamp–Massey after Gu et al. … **1.44×** (best
  **1.13×**) more products; Gu as published **4.91×**; Khattar two-row **5.5–9.4×**", kill) and
  **NR-0083** ("Gu half-degree 180.6k T but **≈586k with the +420-q Psi bank**", kill). The
  failure-budget framing is also already priced: **NR-0187** (deleting rarely firing guards adds
  **≈4,851 failing shots per draw**, kill) and **NR-0292** (crackercoder's failure-budget /
  measure-and-repay variant, closed with no counts published).
  **Residual, unpriced, with a number:** the **conditional-routing factor-2** on multiply-accumulate.
  Our DQI `middle` stage is "Forney quotient X = N/D′ mod D" and `extract` is "continued-fraction
  query products and divisions" — both are multiply-accumulate shaped. Our ledger prices a
  12-bit GF product at **42 T** (NR-0083) and our extract at **≈1,117 product-equivalents**
  (NR-0234). If even 300 of our products are branch-dependent multiply-accumulates, routing halves
  them ⇒ ≈6,300 Toffolis ≈ **half of the −12,590 we need**. **This is the one concrete literature
  mechanism that is (i) published, (ii) numeric, (iii) not in the public ledger, and (iv) aimed at
  exactly our arithmetic stage.** It is a *sub-mechanism*, so it needs a target search over our own
  netlist, not a re-planning of the decoder.
  **Caveat on divsteps:** the paper's divstep inversion is over the **prime field** (mod 2^j);
  our DQI arithmetic is over **GF(2^12)** (characteristic 2), so the divstep architecture does
  **not** transfer directly — only the *method* (recover classical algorithmic efficiency under
  reversibility; branch-decode the rare branch; spend a bounded failure budget) transfers.
* **invsqrt:** the paper's Coulomb-potential row (6,355 → 1,140 Toffoli) is a *different*
  benchmark than ours and both are far above our 1,433.75 Toff-like at 36 q; no transfer.
* **chemistry:** Fe₂S₂ alias–Select (5.5×10⁴ → 1.5×10⁴ Toffoli, 139 → 126 q) is an
  alias-selection circuit, not our loader; our loader lane is bounded by the public ledger at
  ≈+0.6 GM (NR-0268) with a counting floor of **187 products/loader** (NR-0309).
* **Already used by us:** our invsqrt generator cites this paper for coefficient fitting
  (`work/gens/q2026_v154/isr/.../invsqrt_gen_model.py`), so the invsqrt leg has already imported
  the part of it that transfers.

---

## 4. 2504.18334 — *Quantum Circuit Design for Decoded Quantum Interferometry* (Patamawisut, Benchasattabuse, Hajdušek, Van Meter; arXiv 2025-04-25, v2)

**Verdict: DEAD for our legs (OUT-OF-SCOPE scale and decoder family).** Read §VI.B (Table II).

* Reversible **Gauss–Jordan elimination** decoding stage: at m = 15 (ℓ = 2, p = 2, r = 1):
  **46 gates, depth 39, 30 qubits** vs the **lookup-table decoder at m = 15: 67,027 gates,
  depth 62,547, 30 qubits** ⇒ **GJE is 1,457× cheaper than table lookup** at m = 15.
  Constraint encoding 30 gates / 8 depth; Dicke-state prep 452 gates / 320 depth at m = 15.
* **Applicability:** our DQI leg is not a Gauss–Jordan decoder (it is a continued-fraction /
  Forney / Berlekamp–Massey decoder over GF(2^12) with 4095 positions, 70 syndromes, 35 errors);
  the paper's instances are ≤ 30 qubits with ℓ = 2 (MaxCut), transpiled into a generic
  {Z, CNOT, Rx, Rz, Ry, SWAP} basis — no Toffoli accounting, no `.kmb` gate set, no 900-qubit
  regime. It is a *pedagogical* DQI circuit paper, and it is 2 years of circuit-design practice
  behind the 2025-10/2026-10 papers above.
* One reusable data point: "a lookup-table decoder costs O(m²) gates and must be avoided" — our
  ledger already forbids table-lookup decoding.

## 5. 2610.34446 — *Ancilla-free optimal quantum adder* (Nie, Tang, Sun, Zi; arXiv 2026-10-25)

**Verdict: WATCH (lane c), but the Q²·T exchange rate makes it mostly moot at DQI width.**

Read: §1 (Thm 1), §1.2 (main techniques), §4.3 (resource bounds).

* **Theorem 1:** an exact `n`-bit quantum adder with **O(n) X/CNOT/Toffoli gates, O(log n) depth,
  NO ancillary qubits**, all-to-all connectivity, classically reversible. Both bounds are
  **asymptotically optimal** (Ω(n) gates, Ω(log n) depth are unavoidable).
* Recursive variant: **O(n log log n) gates, O(log n) depth**, obtained by *reusing existing
  control qubits as conditional (dirty) workspace* (`S(n) ≤ (r+1)S(b)+O(n)`,
  `D(n) ≤ D(b)+O(log(n+1))`, `r = Θ(√n)`, `b = Θ(√n)`, `O(log log n)` levels).
  A non-recursive variant gets back to **O(n) gates** by using two short-path "forest" operations.
* Technique worth stealing: **"echo"** — to update an endpoint without a spare wire, borrow an
  existing interior bit and *cancel its unknown initial value* using the Pascal decomposition
  `J = Q₁Q₀` with `Q₀² = Q₁² = I`; a borrowed bit is used as a **dirty flag**
  (`f_i = 1 + m_i + χ_i`).
* **Applicability:** our chemistry leg's controlled adders are priced at **`2b_t − 1` Toffolis**
  (from 2610.23832 App. A.1) — an O(n)-gate, O(log n)-depth, ancilla-free adder would let us trade
  **width for depth/Toffolis**; at Q = 405 the exchange rate is only **65 Toffolis per qubit**, so a
  1-qubit-for-200-Toffoli trade is profitable *there* and hopeless at DQI width (702 Toffolis per
  qubit). The **dirty-flag / echo trick** is also the clean way to spend the chemistry loader's
  spare workspace (our per-stage cap: 11 selection + 35 word + 82 workspace = 128).
  For the DQI leg: our field arithmetic is GF(2^12) carryless, not integer addition, so the adder
  itself is not the hot spot (the hot spot is the *multiplication*, priced at 42 T/product).

## 6. 1812.00954 — *Trading T gates for dirty qubits in state preparation and unitary synthesis* (Low, Kliuchnikov, Schaeffer; arXiv 2018-12-03, v2)

**Verdict: WATCH as the only unconditional lower-bound instrument in this triage; DEAD as a bound
on our legs (our targets are structured, the bound is for generic states).**

Read: §5 (Lower bound), App. C.

* **Lower bounds (counting arguments, unconditional):**
  * data-lookup oracle on `N` values of `b` bits: **`q·Γ = Ω(bN − q²)`** (space × T-count product);
  * state preparation of dimension `N` to accuracy ε: **`q·Γ = Ω(N·log(1/ε) − q²)`**;
  * state preparation with ancillae **and** post-selected Pauli measurements:
    **`Ω(√(N log N log(1/ε)))` T-gates**.
  * Counting argument: a Clifford+T circuit with Γ T-gates on q qubits has at most
    `O(4^{qΓ+O(q²)})` distinct circuits; the number of distinct ε-approximable real states is
    `Ω(√N ε^{-(N-1)})`.
* **Construction (upper bound, matches the lower bound up to logs):** `O(log(N/ε))` clean qubits plus
  a tunable **≈ λ·log(log N/ε) dirty qubits**, T-cost
  **`O(N/λ + λ·log(N/ε)·log(log N/ε))`** — optimal up to log factors, and a **quadratic**
  improvement in T-count over ancillary-free approaches; `SelectSwap` complexity
  `qΓ = O(λ²b² + bN + log N (1/λ + λb))`; indicator functions can be done with **O(N) T-gates,
  depth O(log²N), zero ancilla** (App. C, Thm 1).
* **Applicability:** our chemistry loaders are **structured** maps (controlled-phase products over
  a table), so the generic-state counting bound does **not** bind them — the bound only says "a
  *generic* 2048-entry loader cannot be done in fewer than ≈384 T-gates at q = 128"
  (from `qΓ = Ω(N log(1/ε) − q²)`, N = 2048, ε = 2⁻²⁴, q = 128), whereas our loader sits at
  **187 products/loader** (public floor NR-0309) ⇒ our loader is *below* the generic bound, which is
  only possible because it is structured (linear/affine + phase). Use this paper when someone
  proposes "a generic table loader": it proves the generic route cannot beat our structured one.
  For the DQI leg it gives no bound (the decoder output is structured).

---

## 7. Abstract-only triage of the candidate pool (`work/recon/mcp_search.md`, 82 open rows)

Adjudicated with `arxiv.get_abstract` (cheap). Numbers quoted are from the abstract.

| arXiv | title | verdict | key number / why it fails |
|---|---|---|---|
| 2611.37781 | Tilting the 3-D toric code | OUT-OF-SCOPE | code geometry only: `n ≥ 19d_Z³/36` data qubits; no gate counts |
| 2611.28353 | Tailored magic states | OUT-OF-SCOPE | CSS-TP codes / "synthillation" = physical-level magic-state distillation, not logical Toffoli count |
| 2611.30014 | Spin-adapted state prep for QC | OUT-OF-SCOPE | DMRG/MPS multiplet-count loading cost; our chemistry leg is a loader/angle problem |
| 2611.30676 | THeatA | OUT-OF-SCOPE | QCCD transport/heating simulation framework; no gate-count model |
| 2611.32388 | Thermal state prep, shallow circuits | OUT-OF-SCOPE | PP-VarQITE; 2–10× shallower than TN compilation on Ising/Heisenberg; no Toffoli model |
| 2611.27640 | Ancilla-free exact Dicke-state synthesis | WATCH (tiny) | `O(n)` gates, `O(log n)` depth, **no ancilla**, asymptotically optimal; disproves the conjectured `Ω(k)` depth bound. Our legs do not prepare Dicke states, but note 2510.10967's DQI prep uses **Sparse Dicke** (`2kb+b` qubits, `O(mk+k²b²)` Toffolis) ⇒ a *width* lever for the DQI `prep` stage, not a Toffoli lever |
| 2611.36465 | Fermionic & bosonic synthesis, optimal resource cost | OUT-OF-SCOPE | optimal `Θ(√D)` state prep / `Θ(D)` unitary synthesis (D = 2^n modes) with Gaussian unitaries free; lower bounds hold even with arbitrarily many ancilla modes; reaching minimal gate counts needs **exponential circuit width** ⇒ a *no-go for ancilla reduction* in that model, not our gate set |
| 2611.12718 | No exp. advantage for DQI with local decoders | DEAD | decoder theory (Gibbs phase transitions, tree reconstruction); no gate counts; our DQI failure rate is 0–1 per 102,400 shots, not decoder-limited |
| 2609.09582 | ECDSA.Fail (Open Autoresearch) | WATCH (method) | same objective shape `S = Q×T`; participants cut **S by 86.1 %**; best circuit **1,151 q / 1,299,453 Toffolis**; coherent variant **1,162 q / 1,684,161 Toffolis**; 2610.23832 adds that 100+ participants roughly *halved* Toffoli counts. Precedent that a public evaluator-verified benchmark + AI agents beats published state of the art by ≈2× |
| 2606.31791 | Context-verified, error-budget-aware decomposition selection | DEAD for our score | savings are in **two-qubit** gates: stage 1 removes **31.0 %**, certified resynthesis of ≤10-qubit classical circuits raises it to **43.1 %** (primary) / **57.5 %** (20 RevLib circuits); relative-phase Toffolis *change the unitary* ⇒ our Toffoli-like count is unchanged |
| 2605.18169 | Adaptive Clifford+T decomposition of large Toffolis, 1 clean ancilla | DEAD | resource bounds are in **T-count/T-depth** (our gate set has no T); measurement-conditioned corrections are outside `.kmb` |
| 2605.18159 | Measurement-driven adaptive multi-controlled Toffoli | DEAD | same: T-count/T-depth focus; static `.kmb` semantics |
| 2611.03845 | Entanglement-aware optimisation by globally optimal partitioning | WATCH (tool) | ILP over qubit-feasible convex subcircuits + operator-Schmidt-rank resynthesis: **741 vs 617** verified syntheses on 772 local targets, matches or improves CNOT count in all 617 jointly verified pairs. Objective is **CNOT**, ours is Toffoli ⇒ a candidate *tool*, not a bound |
| 2611.06909 | Arithmetic depth for single-qubit dyadic programs | DEAD | `Fdepth = Adepth = Rdepth` for the dyadic fragment (cyclotomic tower `K_D`); the angle tax is already closed (LIT_CACHE #5) |
| 2611.19715 | Proxima (SEC scheduling for qLDPC) | DEAD — **closes read-queue #1** | objective is **logical error rate / circuit distance** (LER ↓1.4–2.6× vs strongest baseline); our DQI leg is a *compiled classical decoder*, not a CSS syndrome-extraction circuit, and gate *ordering* cannot change our Toffoli count |
| 2611.15794 | Multi-constrained path finding via DQI | OUT-OF-SCOPE | application paper; no circuit cost |
| 2605.18877 | Logical resource estimation for state prep with compilation | WATCH (no number yet) | sampling-based state prep is **asymptotically lower in T-count** and keeps the advantage after compilation overhead; abstract gives no absolute counts ⇒ fetch only if a state-prep lever is pursued |

Own-search hits that were triaged and closed: 2607.04462 (noise-aware qLDPC *encoder* synthesis —
objective LER), 2607.16166 (logical ops in qLDPC via resource states), 2610.37840 (cat-qubit
ground-state energy estimate), 2503.03798 / 1302.5382 / 2312.11644 / 2512.11938 (permutation &
multi-controlled-Toffoli synthesis, no Toffoli-count lever for our product networks),
2604.25861 (already LIT_CACHE #27).

---

## 8. Lane coverage — what is EMPTY in the literature

Searches actually run (arXiv MCP `search_papers`, quant-ph / cs.ET), with hit counts:

| lane | query | hits | usable |
|---|---|---:|---|
| reversible lower bounds | `"reversible circuit" AND ("lower bound" OR "optimal") AND (Toffoli OR "gate count")` | 21 | only classic 2004–2016 work (e.g. `quant-ph/0407035` Toffoli lower bound via quantum-information concepts) — none for our arithmetic |
| compiled LDPC/QEC decoder cost | `("LDPC" OR "quantum decoder") AND ("gate count" OR Toffoli OR "circuit cost") AND (compile OR compilation OR "resource")` | 4 | all LER/resource-state papers |
| **additive FFT / NTT over GF(p)** | `"additive FFT" OR "number theoretic transform" AND (reversible OR quantum)` | 2 | **both irrelevant** (PQC/FPGA) ⇒ **LANE EMPTY** |
| **continued fraction → reversible circuit** | `"continued fraction" AND (reversible OR quantum OR "circuit")` | 47 | all condensed-matter Green's-function papers ⇒ **LANE EMPTY** |
| **Berlekamp–Massey** | `"Berlekamp-Massey" AND (quantum OR reversible OR circuit)` | 1 | a qudit-code paper ⇒ **LANE EMPTY** |
| **polynomial evaluation/division over a finite field, reversible** | `("finite field" OR "GF(2)") AND ("polynomial division" OR "polynomial evaluation") AND (reversible OR "quantum circuit") AND (cost OR Toffoli)` | 0 | **LANE EMPTY** |
| **amortised Toffoli cost of repeated multiplication** | `(amortization OR amortised OR amortized) AND (Toffoli OR "T-count") AND (multiplication OR "repeated" OR "modular")` | 0 | **LANE EMPTY** |
| quantum–quantum vs quantum–classical multiplication | `("lookup table" OR "amplitude loading" OR "state preparation") AND (Toffoli OR "gate count") AND (optimal OR bound OR lower)` | 62 | 2605.18877, 2611.36465, 2401.08950-family, 2018 dirty-qubit tradeoff ⇒ lane (d) is *thin but not empty* |
| DQI circuit cost | `"decoded quantum interferometry" AND ("gate count" OR "circuit cost" OR "resource estimate" OR qubits)` | 9 | **2510.10967 + 2504.18334 + 2610.22367** ⇒ the lane exists but **all of it is already behind us** |

**Proposed new arXiv queries** (add to `harness/mcp_queries.json` — the parent session owns that
file; this subagent only writes `work/LIT_CACHE.md` and `work/recon/`):

1. `("additive FFT" OR "additive number theoretic transform" OR "additive DFT") AND (reversible OR "quantum circuit" OR Toffoli OR ancilla)` — our DQI generator already ships an `additive_fft_phase_scan`; there is **zero** literature on its cost.
2. `("Chien search" OR "Forney" OR "syndrome decoding") AND (reversible OR "quantum circuit") AND (Toffoli OR "gate count" OR ancilla)` — the scan/Forney stage of our DQI.
3. `("Berlekamp-Massey" OR "half GCD" OR "half PEEA") AND (Toffoli OR "gate count" OR reversible OR "quantum circuit")` — our `key_equation_other` stage.
4. `("conditional routing" OR "branch decoding" OR "history stack") AND (Toffoli OR "gate count") AND (quantum OR reversible)` — the one unpriced mechanism of 2610.22367.
5. `("reversible" OR "quantum") AND ("modular inversion" OR "modular division" OR "continued fraction") AND ("gate count" OR Toffoli OR ancilla)` — lane (b) proper.
6. `("reversible circuit" OR "quantum circuit") AND ("lower bound" OR "optimality") AND ("modular arithmetic" OR "polynomial" OR "Euclidean")` — lower bounds for reversible arithmetic.
7. `("uncomputation" OR "dirty ancilla" OR "borrowed workspace") AND (Toffoli OR "gate count") AND (quantum OR reversible)` — lane (c) proper.

---

## 9. Synthesis for the DQI −3.98 % target (what this triage actually changes)

1. **The published frontier is below us.** Best published DQI decoder for our exact instance:
   4.4×10⁵ Toffoli / 1,837 q (2610.22367) vs our **316,113 / 900** (1.39× / 2.04× better);
   the published *locator solve alone* costs ≈1.67–1.9 M Toffolis, i.e. **5.3× our whole circuit**.
   ⇒ No "adopt the published circuit" lever exists, and no competitor is within 30 % of us.
2. **Both published architectures are already priced and killed** by the competition's own public
   ledger (NR-0234: in-place BM 1.13–1.44× worse; Gu-as-published 4.91×; Khattar two-row
   5.5–9.4×; NR-0083: Gu half-degree ≈586k T at +420 q; NR-0187: failure-budget guard deletion
   adds ≈4,851 failing shots/draw; NR-0292: crackercoder's failure-budget variant, no numbers).
3. **The two surviving published mechanisms, with numbers:**
   * **conditional routing** ⇒ factor-2 cut on any branch-dependent multiply-accumulate
     (`(3n²+17n−2)/2`); our `extract` (continued-fraction products/divisions) and `middle`
     (Forney quotient) are exactly that shape; our ledger prices a 12-bit product at **42 T** and
     extract at **≈1,117 product-equivalents** ⇒ routing a few hundred products would deliver a
     large fraction of the −12,590 needed.
   * **branch-decoded rare branches with a bounded failure budget** (2610.22367 divsteps:
     `j_store=5` ⇒ 12.4 % of ambiguous branches stored, 60-qubit stack, **2.4×10⁻⁶ failure per
     inversion**, 533/590 steps scheduled) ⇒ a *budgeted* version of the DQI failure trade; but
     the campaign has already priced guard deletion at ≈4,851 extra failures/draw (NR-0187), i.e.
     the failure budget on this leg is nearly exhausted (our rep_factor step 1.19126 → 1.19673
     costs +0.46 % of the leg score for one failed shot).
4. **A cheap local probe that the literature enables but nobody in the campaign has priced:**
   census our own 312,310 CCX + 6,718 CCZ for "temporary-AND compute + Toffoli uncompute" pairs
   that could become **HMR + classically-controlled CZ** (2610.23832 §I: *saves 1 Toffoli per
   temporary-AND wire*). ≥ 12,590 such pairs ⇒ the DQI gap closes with no width change.
   (Stage-level HMR work is already closed: NR-0081, NR-0084.)
5. **Width-side conclusion:** at Q = 900 one extra qubit costs ≈ **702 Toffolis**, so every
   ancilla-spending idea (dirty-flag echo adders, extra Psi/half-degree banks, divstep history
   stacks) must save > 700 Toffolis per qubit. The chemistry leg (65 Toffolis/qubit) is the only
   place where "spend qubits to save gates" still clears the exchange rate — and the public
   chemistry ledger already caps that lane at ≈+0.6 GM (NR-0268).

**Net verdict: the literature does not contain a ready-made −4 % DQI lever.** It contains one
mechanism (conditional routing) that is plausibly worth several percent and has never been priced
on our netlist, one cheap census (HMR-able temporary-AND pairs) that the seed paper of our own
competition suggests, and a large body of work that is *behind* our shipped circuit.

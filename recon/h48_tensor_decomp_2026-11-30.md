# H48 recon — arXiv 2602.15285 "Tensor Decomposition for Non-Clifford Gate Minimization" + follow-ups

*Date:* 2026-11-30 UTC · *Author:* recon wake (H48 blocker sweep)
*Primary target:* 2602.15285 (Khoruzhii, Gelß, Pokutta) — read in full.
*Question:* can the decomposition mechanism of 2602.15285 satisfy H48's constraint — a
codim-2-perturbed rank-r map whose perturbation must lie in the absorber's `P_{k+1}`,
with **nP ≤ 157 products** (1 product = 1 CCX; loader cost `82 + nP`)?
*Pre-registered kill criterion:* **NO-GO unless a construction is shown that maps a
codim-2-perturbed rank-r map to ≤157 CCX with nP ≤ 157 products.**
*MCP traffic this wake:* `arxiv.check_alerts` (8 watches, **0 new papers**),
`arxiv.get_abstract` ×7, `arxiv.search_papers` ×4, `arxiv.citation_graph(2602.15285)`
(4 citations / 50 refs), `arxiv.download_paper` (2610.01024, 2502.06264 — now cached).

---

## 0. VERDICT

**NO-GO on 2602.15285 as-is.** The paper's *algebraic object is literally our objective
function* — its bilinear formalism (`|a,b,c⟩ ↦ |a,b,c ⊕ g(a,b)>`) is a CP/tensor-rank
decomposition of a 3-index tensor over GF(2), and H48's product set is exactly a
rank-1 factorisation of one such tensor — but the paper supplies **no mechanism for the
constrained perturbation** (it searches decompositions of a *fixed* target; H48 must
choose the target *inside* a prescribed affine family and simultaneously satisfy
`δ ∈ P_{k+1}`), **no optimality certificate** ("no claim of optimality"), and its own
measured effect size on comparable bilinear instances is **0 improvements on 60
benchmark circuits** and **7–18 % above the known optimum** on GF(2^p) multiplication.

**But the paper is not dead as a component.** Three transferable items are recorded in
§6 (the exact flip-graph operations for the bilinear setting; the fact that our tensor
is *exactly* its bilinear tensor; the "broader dependency checks" reduction it explicitly
did **not** implement).

---

## 1. The H48 target, restated (so the numbers below are comparable)

| quantity | value | source |
|---|---|---|
| loader cost model | `82 + nP` (82 cached features + nP products; **1 product = 1 CCX**) | `work/tools/chem_solve.py` |
| current group-start loaders (k=0,1,5,7,11) | 144 features + 96 products = **240 CCX** (k=0: 245) | `work/RESEARCH_STATE.md` L1472–1485 |
| solved wired loaders | 82 features + **123–132** products = 205–214 CCX | same |
| kill criterion | **nP ≤ 157** ⇒ ≤239 CCX (a 1-Toffoli win); **nP ≤ 132** ⇒ 214 CCX (full +0.24 GM over 5 loaders) | L1505–1507, L1731–1734 |
| rigorous lower bound | **nP ≥ 39** (`ceil(77/2)`, direction bound) | L1170–1200 |
| feature space | `F` = 99-dim (1 + 11 address bits + 5 QUADs + 68 bank ANDs + 6 low ANDs + 8 mixed) | `chem_solve.py`, `chem_span.py` |
| product pool | 9901 candidate reduced products in `F×F` (out of 2^198 raw) | `chem_solve.py` |
| codim-2 fact | `span(F + all products)` = 1217 of 1219 ⇒ target complement **2-dimensional**; for k=11 the dead-word budget gives **35/35** legal perturbations, support 1–2 addresses (median 1) | L1537–1556, L1626–1644 |
| chain constraint | absorber k+1 must apply `D_{k+1}+δ` ⇒ **`δ ∈ P_{k+1}`** (linear membership test) | L1719–1723 |

**The tensor H48 actually needs.** The loader's quadratic part is

```
out_i = R_i·F  XOR  Σ_{p : i ∈ M_p} (U_p·F) AND (V_p·F)      (U_p, V_p ∈ F, M_p a 30-bit output mask)
```

so with `G[i,j,k]` = coefficient of `feature_j × feature_k` in output `k`'s corrected
quadratic part (mod the feature span), the H48 objective is exactly

```
G ∈ F_2^{99×99×30},    G = Σ_p U_p ⊗ V_p ⊗ W_p ,   W_p = mask ∈ F_2^{30}
⇒  nP = CP rank of G over GF(2)          (one CP term = one product = one CCX)
```

**This is the single most important positive finding of this recon: H48 *is* the paper's
bilinear tensor-rank problem, stated in the paper's own variables.** The blocker is not
the algebra; it is that the paper's *search* is (i) uncertified, (ii) of the wrong
complexity for our instance, and (iii) silent on the constrained-target problem.

---

## 2. Primary paper: 2602.15285 — deep read

*Read:* Abstract, Introduction, Results, Barenco-Toffoli benchmark, Discussion, Methods
(full, via `read_paper_section` on all 8 outline sections), plus the **LaTeX source**
(`~/.arxiv-mcp-server/papers/.latex/2602.15285.json`) to disambiguate Tables 1–3 column
alignment. No re-download (already cached).

### (a) Decomposition mechanism

Two distinct decompositions over **GF(2)** (not over the Clifford+T ring):

* **CP / canonical-polyadic decomposition (Toffoli count).**
  `T_ijk = Σ_{q=1}^{r_cp} U_qi V_qj W_qk` (Eq. 4). Each rank-1 term `(U_q,V_q,W_q)` is
  the triple of parities of one CCZ; `r_cp` = **Toffoli count**. Cubic case only:
  `GL(3,2)` symmetry — a term depends only on the 3-dim subspace `<u,v,w>` (its
  "seven-set", Fano plane, 28 triangles), and the induced lower-degree phase is absorbed
  into `φ`, so Toffoli minimisation is formally a *skew-symmetric* tensor decomposition.
* **Waring decomposition (T count).** `S_ijk = Σ_q A_qi A_qj A_qk` (Eq. 13) — the
  signature tensor; `r_w` = T count. Each CP term expands into 7 Waring terms
  `{u,v,w,u⊕v,u⊕w,v⊕w,u⊕v⊕w}` ⇒ **`r_w ≤ 7·r_cp`**.
* **Bilinear circuits (our case).** `|a,b,c⟩ ↦ |a,b,c ⊕ g(a,b)⟩` with
  `g_k(a,b) = Σ_ij G_ijk a_i b_j` (Eq. 18). After Hadamard conjugation of the
  accumulator the non-Clifford part is `f_3 = Σ_ijk G_ijk a_i b_j c_k`, and
  **minimising the Toffoli count = minimising the CP rank of `G`**. A CP term
  `(U_q,V_q,W_q)` implements `c ← c ⊕ W_q (U_q·a)(V_q·b)` = one **PCTOF**
  (parity-controlled Toffoli) = 1 Toffoli + CNOTs. Here `G` has dims `(n_a,n_b,n_c)`,
  **`GL(3,2)` symmetry does NOT apply**, and the search is the *original* bilinear flip
  graph (Kauers–Moosbauer): flips on pairs sharing a common factor along any of the
  three axes, reductions when terms sharing a factor have linearly dependent vectors
  along another axis, plus-transitions adding a third term from two disjoint terms.

**Three-stage pipeline:** `BCO` (basis-change optimisation = all CNOTs before all CCZ;
search space `O(2^{n²})`; greedy/beam over `x_i ← x_i ⊕ x_j`; beam width `2^{10}`) →
`SGE` (symplectic Gaussian elimination on the alternating form of the terms sharing a
factor; `O(n³)` per scan; the alternating matrix `B_ij = Σ_{q∈T_z}(u_qi v_qj + u_qj v_qi)`
has canonical form with `r` 2×2 blocks ⇒ `|T_z|` terms reduce to `r`) → `FGS`
(flip-graph search: random walks over decompositions, pool `S = 10³` per rank level,
`P = 5×10⁴` no-reduction steps before a plus-transition, `L = 10⁶` steps per walk, full
SGE scan every `R = 10⁴` steps, `~10⁶` flip steps/s/thread).

### (b) Gate-count model

* Non-Clifford cost of a phase polynomial `f = f_1 + 2f_2 + 4f_3 + φ`:
  `c_1|f_1| + c_2|f_2| + c_3|f_3|` with `(c_1,c_2,c_3) = (1,3,7)` (unitary T
  decomposition) or `(1,2,2)` (dedicated CCZ factories).
* `r_cp` terms ⇒ `r_cp` Toffolis/CCZ; `r_w` Waring terms ⇒ `r_w` T gates; bridge
  `r_w ≤ 7 r_cp`; a CS gate = 3 T, a CCZ = 7 T.
* CNOT model: after the decomposition is fixed, **CPR** (cubic-phase routing) routes the
  three parities of every term (beam 32 cubic / 1024 field; greedy-PMH basis restore),
  **QPR** (quadratic-phase routing) realises the leftover quadratic phase; CZ counted
  as 1 CNOT; single-qubit Cliffords free; all-to-all connectivity.
* Headline CNOT result (25 cubic circuits): naive compute-CCZ-uncompute + direct
  quadratic phase = **27,296 CNOT**; this work = **560 Toffoli** + 13,432 CPR CNOT
  (incl. basis restoration) + 6,543 direct quadratic → **3,824** after QPR ⇒
  **17,256 CNOT total** (vs 52,391 for the AlphaTensor-Quantum baseline on the same
  circuits).
* Bilinear circuits: `r` terms ⇒ `r` PCTOFs ⇒ `r` Toffolis + CNOT routing.
* Multiplicative-complexity context: `μ_2(p) ≤ (189/22)p + 18` (uniform), asymptotic
  bound **7**; `GF(2^p)` circuits (Table 3, Toffoli/CNOT): p=2 `3/6`, p=4 `9/26`,
  p=8 `24/137`, p=10 `33/260`, p=12 `42/308`, p=16 `60/690`, p=32 `135/3078`,
  p=64 `300/15358`, p=128 `672/68571`.

### (c) Constrained-case handling — **the H48-critical gap**

* There is **no** mechanism anywhere in the paper for (i) perturbing the target inside a
  prescribed subspace, or (ii) jointly optimising a perturbation and the factorisation.
  BCO/SGE/FGS all optimise the decomposition of a **fixed** target tensor; the plus
  transition ("temporarily increase rank to escape local plateaus") preserves the target
  polynomial exactly — it is a *search* perturbation, not a *target* perturbation.
* The only place where a "low-rank correction" idea appears is one paragraph of the
  Discussion, quoting it verbatim:

  > "In [29], PCTOF gates serve as primitives for lattice surgery, and their number is
  > reduced using linear dependencies among products of input parities. A dependence
  > among `U_q ⊗ V_q` allows a term to be removed (and analogously for the other two
  > factor pairs). Our bilinear search restricts reduction checks to groups sharing a
  > factor to keep them inexpensive during the random walks. **Applying broader
  > dependency checks may be useful**, particularly for larger bilinear circuits."

  ⇒ the paper explicitly leaves the *broad* dependency check **unimplemented**.
* The H48 chain constraint `δ ∈ P_{k+1}` (the absorber's own scheme must be able to
  apply `D_{k+1}+δ`) is a *linear membership test on the target side*; the paper has no
  analogue and no way to search it.

### (d) Overhead / crossover

* Planted-cubic benchmark (512 tensors): cumulative wall-clock on **one 48-thread CPU** —
  BCO **23 min**, SGE **9 min**, **FGS ≈ 9 days**.
* On the 25-circuit cubic benchmark: BCO+SGE (beam) improves on the best prior Toffoli
  count in **7/25**, matches the other 18; **FGS finds no further improvement**.
* On the extra 35-circuit suite (binary addition, Hamming-weight phasing, unary
  iteration, **quantum chemistry**, up to 72 qubits): BCO+SGE matches within **1 min per
  circuit**; **FGS finds no further improvement**.
* Bilinear (GF(2^p)): the *general* pipeline matches prior results only for small fields
  and struggles for `p ≥ 7`; the *bilinear* formulation matches/improves all prior
  automated results and reproduces most of the bounds of [15]; **but it remains above
  the known constructions for p = 8, 9, 10**: best found `26` vs known `24` (p=8),
  `32` vs `30` (p=9), `39` vs `33` (p=10) ⇒ **+8 %, +7 %, +18 % overshoot on exactly the
  kind of structured bilinear F_2 tensor H48 needs.**
* T-count initialisation from FGS decompositions: 4 improvements on Table 2; cumulative
  ≈ **54 h** on a 48-thread CPU.
* CNOT cross-over: bilinear search beats the general `(n,n,n)` pipeline for `p ≥ 7`;
  their GF(2^16) circuit: Toffoli 81→**60** but CNOT 615→**690**.

### (e) Scope

* Gate sets `{CNOT, CCZ}` / Toffoli **phase** circuits (phase-polynomial formalism),
  plus the bilinear accumulator form. The Methods state the scope limit explicitly:

  > "The phase polynomial framework works with CCZ gates directly, **bypassing the
  > compute/uncompute structure and ancilla management inherent in AND-count
  > optimization**."

  H48's loader *is* an AND-count/quadratic reversible circuit, not a phase circuit.
* MCX-style circuits are reachable only via the phase-polynomial route (Barenco
  `Tof_3/4/5/10`: `r_cp` 13/23/33/83 with `n = 3/4/5/10`, `h = 5/7/9/19`,
  Size 8/14/20/50) — i.e. the paper does *not* natively optimise "many controls, one
  target".
* The bilinear formalism assumes **disjoint** registers `a`, `b`, `c` ("For bilinear
  circuits, the three factors occupy disjoint registers, so their bases are routed
  separately"). In H48 the two factor axes are **the same** 99-dim feature register
  (`a = b = F`); the *rank* question survives this (it is a rank-1 factorisation of the
  same tensor) but the CNOT-routing / "disjoint supports induce no lower-degree phase"
  arguments do not, and the per-product parity computation of `U_p·x` and `V_p·x` from
  one register is a coupled routing problem the paper does not address.

### (f) Optimality statements — what the paper does **not** claim

> "The CP rank of `T` is the minimum value of `r_cp` over all its CP decompositions;
> **unless stated otherwise, reported rank values denote the number of terms in the
> corresponding decomposition, with no claim of optimality.**"

Toffoli-count minimisation is NP-hard in general [44, 26]; the paper is explicit that
its numbers are **not** certified minima. ⇒ **the paper cannot certify `nP ≤ 157`; it
can only exhibit a decomposition.**

---

## 3. Paper table (one row per paper touched)

| arXiv id | title | what was read | concrete numbers | applicability to H48 |
|---|---|---|---|---|
| **2602.15285** | Tensor Decomposition for Non-Clifford Gate Minimization | full paper (all 8 sections) + LaTeX source for table alignment | `r_cp` = Toffoli count; `r_w ≤ 7 r_cp`; `(c1,c2,c3) = (1,3,7)` / `(1,2,2)`; FGS ≈ **9 days / 48-thread** for 512 planted tensors (BCO 23 min, SGE 9 min); **0 FGS improvements** on 25 cubic + 35-circuit (≤72 q) suites; bilinear search **+8/+7/+18 %** over known `GF(2^p)` minima at p=8/9/10; `μ_2(p) ≤ (189/22)p+18`, asymptotic 7; `GF(2^16)` 60 T + 690 CNOT; `GF(2^128)` 672 T + 68,571 CNOT; 17,256 vs 27,296 CNOT on 25 circuits | **ALGEBRA = our objective** (bilinear CP rank over GF(2) of `G ∈ F_2^{99×99×30}`); **NO mechanism** for the constrained perturbation `δ ∈ P_{k+1}`; **no optimality certificate**; wrong search scale; `a=b=F` breaks the disjoint-register routing story. **NO-GO as-is** |
| **2610.01024** | Exact T-counts of CCZ layers from an isotropy bound (Mazumder) | abstract + §1.3 Contributions + §2 technical overview (partial) | isotropy floor `δ(U) ≥ 2(n−d*)−r`, `d*` = radical dimension of the moment tensor, `r` = rank of quadratic moments, both `O(n³)`; floor never below stabilizer nullity `ν`; **exact `6m+1`** for `m` disjoint CCZ (first optimality proof); `4m+3` for a fan-out of Toffolis; `2ν+1` for pure-cubic; floor gives `6k+1` for the `GF(2^k)` oracle; certifies **193/311** PyZX phase blocks optimal (vs 113 by nullity), **37/72** of blocks too large to decode exactly | **Right instrument, wrong quantity.** It bounds the **T-count of a diagonal level-3 gate**, not the GF(2) CP rank of a bilinear tensor ⇒ gives **no lower bound on nP**. But it demonstrates that a *certified* floor for our problem is implementable (`O(n³)` Gaussian elimination) and that "certified optimality" is now table stakes in this literature — the missing instrument for H48 is a CP-rank lower bound |
| **2502.06264** | Flip Graphs for Polynomial Multiplication (Chen, Kauers) | abstract + §3–4 (Toom-Cook representation, Theorem 1) | Toom-Cook rank `n+m+1` is **optimal** for degree-(n,m) polynomial multiplication (independent interpolants); **Theorem 1**: a flip-graph path of ≤ `nm(2n+2m+1)` flips and `nm` reductions connects the standard rank-`(n+1)(m+1)` representation to the rank-`n+m+1` Toom-Cook one; further paths reach rank `⌈(3/2)(n+1)⌉` (degrees n,1) and `2n+1` (degrees n,2) | Shows the flip graph *can* be provably driven to a known optimum **when the optimum has interpolation structure**. H48's target is a planted/unstructured loader target with no Toom-Cook-like structure ⇒ the corresponding "there exists a path to rank ≤157" theorem is unavailable and would have to be invented. **Mechanism source, no lever** |
| **2502.04514** | Flip Graphs with Symmetry and New Matrix Multiplication Schemes (Moosbauer, Poole) | abstract | symmetry-restricted flip graph "significantly reduces the size of the search space"; new schemes: **5×5 in 93 multiplications**, **6×6 in 153** over arbitrary fields | Transferable *idea*: restrict the walk to decompositions respecting a symmetry group (our `G` has `S_30` output-permutation and an a↔b swap symmetry). But a generic planted target has no symmetry to exploit ⇒ likely inapplicable. **Low priority** |
| **2511.10786** | Faster Algorithms for Structured Matrix Multiplication via Flip Graph Search (Khoruzhii, Gelß, Pokutta) | abstract | 4×4 **rank-34** schemes (general×transpose, triangular×general); asymptotic factor 8/13=0.615 → **22/37=0.595**; improves **13/15** structured formats; 2×2 symmetric×symmetric rank **5** over Q (needs 1/2); 3×3 skew×general rank **14** (vs AlphaTensor 15) | Same flip-graph engine, but on *structured* targets with constructive recursion. H48's target is unstructured ⇒ **DEAD for H48** (keep as the canonical "flip graph needs structure" citation) |
| **2603.29894** | LLM-Guided Evolutionary Search for Algebraic T-Count Optimization (Fisher et al.) | abstract | matches or improves the lowest listed reference T-count on **every** evaluated instance; on `GF(2^n)` multiplier benchmarks **mean relative reduction 7.0 %** | The only follow-up that changes the **search policy** rather than the algebra (VarTODD budget allocation steered by an LLM). Effect size 7.0 % on a comparable multiplier family vs the *unknown* gap H48 needs (from a 240-CCX loader to 214 CCX at nP ≤ 132). Different objective (T-count, not bilinear rank). **Weak positive, separate hypothesis** |
| **2606.28473** | Classification of Boolean Cubic Forms in Ten Variables (Khoruzhii, Gelß, Pokutta) | abstract | **3,691,560** nonzero `GL(10,2)`-orbits; per orbit: small-monomial representative, stabilizer order, alternating rank + explicit decomposition; complete classification of alternating trilinear forms in dim 10 over GF(2) | A *complete catalogue* with explicit minimal decompositions ⇒ a certificate where it applies. Our tensor lives in dim ~134 (99+99+30 embedded), 10 variables is far out of range ⇒ **DEAD at our dimension**; note it as the shape of the instrument we would want at dimension 99 |
| **2607.02365** | The Weight Distribution of the Third-Order Reed-Muller Code of Length 2048 (Khoruzhii, Gelß, Pokutta) | abstract | `RM(3,11)` weight enumerator via 3,691,560 `GL(10,2)`-orbits; relative covering radius `RM(2,10)⊂RM(3,10)` = **408** (improves 400), attained on 179 orbits; heuristic `RM(6,10)⊂RM(7,10)` ≤ **32** (improves 50) | Reed–Muller coding of phase polynomials. "Covering radius" = the T-count analogue of a rank lower bound. **No gate count, no H48 lever** (off-target) |
| **2212.01175** | Flip Graphs for Matrix Multiplication (Kauers, Moosbauer) | abstract | reduces multiplications for formats (4,4,5) and (5,5,5), char 2 and arbitrary fields | The original flip-graph framework that 2602.15285 adapts for bilinear circuits. Mechanism provenance only |
| **2510.19787** | Exploring the Meta Flip Graph for Matrix Multiplication (Kauers, Wood) | abstract | improved **rank bounds** for ≈30 matrix formats | The *bounding* direction (rank **lower** bounds) — closest literature to the certificate H48 needs, but for matrix-multiplication formats, not planted bilinear targets. Worth one deep read if H48 needs a lower-bound instrument |
| **2511.20618** | Asymptotic yet practical optimization of quantum circuits implementing GF(2^m) multiplication and division (Yosri, Gavinsky, Maslov) | abstract | ancilla-free GF mult `O(m^1.585)` (was `O(m²)`); `O(m)` circuit for multiplication by `1+x^⌈m/2⌉` ⇒ **100+ CNOT** reduction; division `O(m² log log m / log m)` (was `O(m² log m)`) | Construction, not search; H48's target is a loader map, not field multiplication ⇒ **DEAD for H48** (retain if the chemistry leg ever needs a multiplier) |
| **2604.25861** | Minimum Toffoli depth for the multi-controlled Toffoli gate via teleportation (Tserkis et al.) | abstract | **unit Toffoli depth** independent of the number of controls; lowest Toffoli count for >5 controls at a **linear ancilla overhead** | H48's products are 3-qubit CCX with *computed-parity* controls, not many native controls; ancilla overhead is not affordable under the `82 + nP` budget ⇒ **DEAD** |

---

## 4. Why NO-GO (the four gaps), in H48 terms

1. **Wrong search space (the fatal one).** H48's admissible targets are the 35
   dead-word-adjusted corrections of `D_k`, each of which must additionally satisfy
   `δ ∈ P_{k+1}`. The paper's search space is *decompositions of a fixed tensor*.
   Transferring the mechanism means running an expensive stochastic search **per
   candidate target** (35 for k=11, 175 across the five group-start batches), each on a
   99×99×30 tensor with target rank ~130–157 — with **no certificate** that the best
   rank found is below 157.
2. **No optimality certificate.** Explicitly disclaimed (see §2(f)). H48's kill
   criterion is a *threshold on the achieved count*, so a certificate is not strictly
   needed to pass it — but without one, a "not found" result cannot distinguish
   "impossible" from "search too weak", which is exactly the situation that keeps H48
   open-but-fruitless.
3. **Wrong scale / wrong effect size.** The paper's own bilinear instances are
   `p ≤ 10` (tensors ≤ 10×10×10, rank ≤ 39); there the automatic search lands **7–18 %
   above** the known optimum. H48's tensor is `99×99×30` — roughly `10³`× more entries
   and `4×` the target rank — and FGS already cost **≈9 days on 48 threads for 512
   small planted tensors**, with `~10⁶` flips/s/thread. A 175-target FGS sweep at our
   size is far outside the campaign's compute envelope, and the paper's empirical record
   (0/60 improvements) predicts a weak return.
4. **Scope mismatch on the circuit side.** The paper's bilinear formalism assumes
   *disjoint* registers `a,b,c` and works in the phase-polynomial/CCZ world while
   explicitly bypassing AND-count optimisation; H48 is an AND-count quadratic loader
   with `a = b = F` (same register). The rank question transfers; the routing and
   lower-degree-phase arguments do not, and we would still have to rebuild the
   CNOT-level story ourselves.

**Score against the pre-registered kill criterion:** no construction is shown in this
paper (or in the follow-ups read) that maps a codim-2-perturbed rank-r map to ≤157 CCX
with `nP ≤ 157` products ⇒ **NO-GO**.

---

## 5. What would flip the verdict (falsifiers — pre-registered)

* **F1.** A flip-graph walk on our actual corrected target tensor
  (`G ∈ F_2^{99×99×30}` for k=11, δ from the 35 legal perturbations) produces a
  decomposition with `r_cp ≤ 157` — then the paper's mechanism is *sufficient* (as an
  existence proof) and we ship it. Cheap falsifier: run their bilinear FGS (or a
  re-implementation of the stated flip/reduction/plus rules) on **one** candidate target
  for a bounded wall-clock and watch the rank.
* **F2.** A CP-rank **lower bound** ≥ 158 for the k=11 corrected target — then the
  82-feature scheme is dead for k11 regardless of search quality (a much stronger
  result than the current `nP ≥ 39` direction bound). Instrument to borrow:
  2610.01024's isotropy-floor style (Gaussian elimination, `O(n³)`), but applied to
  bilinear tensor rank, not T-count.
* **F3.** Evidence that the *broad* dependency check of §2(c) (dependence among
  `U_q ⊗ V_q` across **all** terms, not just groups sharing a factor) removes terms
  from a 157-term decomposition — this is a post-processing pass, implementable in our
  own `chem_cover2.py`/`chem_pcount.py` stack in hours, and it is the one mechanism the
  paper explicitly leaves open. **Cheapest possible test of the paper's value to us.**

---

## 6. Transferable items (recorded so this paper is not re-read)

1. **The exact bilinear flip-graph rules** (Methods, "Bilinear circuits"): flips on
   pairs sharing a common factor along any of the three axes; reductions when terms
   sharing a factor have linearly dependent vectors along another axis; plus transitions
   adding a third term from two terms with no shared factors; parameters
   `S=10³, P=5×10⁴, L=10⁶, R=10⁴`; `~10⁶` flips/s/thread. This is a complete
   specification — enough to re-implement the search on our tensor without the paper.
2. **Our objective is literally its bilinear CP rank** (see §1) — no translation loss.
3. **The unimplemented "broader dependency check"** (Discussion) — the one concrete
   gate-count reduction the paper names but does not do; it is a GF(2) linear-algebra
   pass over the product set (test F3 above).
4. **Its negative evidence, which is reusable as a prior:** FGS = 0 improvements over
   BCO+SGE on 60 benchmark circuits; bilinear automatic search +7…+18 % over known
   minima at p = 8/9/10. Any future proposal to "just run flip-graph search on our
   target" must answer this.

---

## 7. Actions taken / not taken

* Written: this file. Updated: `work/LIT_CACHE.md` (2602.15285 `CACHED → READ` with the
  verdict; new rows for every paper in §3). Refreshed: `work/recon/mcp_paper_cache.md`
  (2610.01024 and 2502.06264 are now in the MCP cache).
* **Not** touched: `work/RESEARCH_STATE.md`, `work/GOALS.md`, `KERNEL_WATCH.md`, any
  submission tree, any receipt.
* Next recon step (if H48 stays alive): deep-read **2510.19787** (meta flip graph =
  rank *bounds*) and **2502.04514** (symmetry-restricted flip graph) as the only two
  literature items that could supply a *lower-bound* or *search-space-shrinking*
  instrument; and implement F3 (broad dependency check) as a local experiment, since it
  is the paper's own named-but-unimplemented lever and costs hours, not literature.

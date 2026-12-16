# Reversible/decoder + loader-synthesis literature sweep — 2026-12-16 (mandate R7)

**Target:** any post-2026-12-01 construction reaching **<=80 products** on a
**1,219-address / 35-bit** loader (leaderboard #1 = 36.40105, ours 33.63202),
via reversible/quantum loader synthesis, the Winograd inner-product trick in
GF(2), matroid-parity / low-rank planting for bilinear maps, separable loader
rank floors, or "fewer products" finite-field multiplication.

**Bottom line:** **NO construction reaching <=80 products on a 1,219-address /
35-bit loader exists in any accessible corpus.** One on-lane mechanism family
with concrete numbers was found (AncillaQ matroid-parity loaders / dead-slot
planting), but its product count is **3,357 Toffoli per loader pass** — a
QROM-style table load, ~15x above our ~220 CCX/loader — and its *verified*
chemistry cost (251.09M) is **worse** than our 244,111,063. It is a technique
source, not a bytes lever. See leads A-E below.

## Method note / tool constraint

- The `skill` tool for `qcc-mcp-recon` was **permission-denied** in this
  subagent, so the MCP tool sequence in that skill could not be invoked.
  Reconnaissance used `websearch` + `webfetch` (arXiv abstract/list/PDF HTML,
  almond.org, GitHub raw) plus local `grep` of the repository. `harness/need_search.py`
  was read but deliberately **not run**: it writes side files
  (`work/recon/need_search_*.md`, `need_search_state.json`), which would violate
  this subagent's "write ONLY your output file" mandate. No files other than this
  report were created or modified.

## Anti-rediscovery pre-check (done before searching)

Read `work/STATE_DIGEST.md`; read `work/LIT_CACHE.md` head (rows 1-106) + tail
(rows 107-248) and the read queue. Grepped the whole ledger for
`Winograd|matroid|planting|separable|finite-field multiplication|reversible decoder|
loader rank|fewer products|inner product|bilinear complexity`. Already CLOSED and
**not re-read**: row 18 (2502.06264 flip-graph optimal Toom-Cook only with
interpolation structure), row 20 (2511.10786 flip-graph needs structured target),
row 16 (2602.15285 tensor decomp, no optimality / 0 FGS improvements), row 46
(2610.22367 Gu BM), row 89 (2011.03494 THC already absorbed), row 105
(2601.02515 decoder AND-XOR synthesis, DEAD), row 91 (2612.11-13 window batch
close), row 96 (mzishran projection-only), rows 98/99 (2026-12-13 all-negative
component triage), row 223's predecessor file
`work/recon/lit_reversible_decoder_synthesis_2026-12-12.md` (no on-lane number).
Repo-wide grep for `AncillaQ|almond-lab|almond.org|Strata 0.7|matroid-parity
loader|DeadSlotPlanter` found only Almond Labs Kaggle notebook credits and
Design-Patterns citations — **the AncillaQ v1.0 matroid-parity-loader
construction below is new to the campaign ledger.**

## Source coverage / date window

- The arXiv quant-ph recent listing has advanced since the 2026-12-12 sweep: its
  edge is now **2612.22958 @ Tue 15 Dec 2026** (629 entries for Dec 9-15),
  versus 2612.17341 @ Dec 10 in the predecessor file. Dec 11-15 papers are now
  addressable; I screened the Dec-15 new listing (first 50 entries) plus targeted
  queries for loader/bilinear/Winograd/matroid/Toffoli terms in the 2612.xxxxx
  range. No on-lane construction appeared.
- `2603.07280` (Winograd bilinear lower-bound instrument) and the Winograd
  1968 inner-product identity are pre-Dec-1 but are the theoretical substrate of
  the mandate, so they are recorded with verdicts for completeness.

## Leads (arxiv id / URL | concrete number | applies-to leg | verdict)

### A. AncillaQ v1.0.0 — matroid-parity loaders / dead-slot planting / rank floors  **[ON-LANE mechanism, not adoptable]**
- URL: https://almond.org/writing/announcing-ancillaq (S. Lalwani, **2026-11-26**,
  v1.0.0) · source https://github.com/almond-lab/AncillaQ (Apache-2.0, 3 commits;
  CHANGELOG v0.2-v1.0 all dated 2026-11-17..26).
- Concrete numbers (FeMoCo loader progression, per-pass Toffoli @ qubits /
  verified circuit cost):
  - 10-bit starter: **11,400** Toffoli/pass @427q / 3,355.60M
  - 8-bit refitted table: **4,022** @427q / 294.64M
  - 7-bit coded table (encode XOR *transitions*, not raw values): **3,396** @405q / 252.86M
  - + dead-slot planting (`DeadSlotPlanter`): **3,388** @405q / 252.27M
  - + **matroid-parity loaders** (`lovasz_matroid_parity_rank`,
    `LinearMatroidParityPlanner`, "pair quadratic terms over finite fields,
    extract free affine CX parity bits and share nonlinear ANDs across output
    lanes"): **3,357** @405q / **251.09M**
  - `CurveRankBound` finite-field multiplier bounds (Chudnovsky–Chudnovsky /
    Cenk–Özbudak): **GF(2^6):15, GF(2^12):42, GF(2^24):99**.
  - Composite GM speedup 33.32x (v0.7 33.18x); MBU/wire-loans take invsqrt 62q->37q.
- Applies-to leg: **chemistry (dfthcsos) loader**; the `CurveRankBound` number
  touches the **DQI GF(2^12)** multiplication; MBU/wire-loans touch **invsqrt**.
- Verdict: **ON-LANE but NOT a bytes lever and NOT <=80 products.** The matroid-parity
  loader is a **QROM-style table load** at 3,357 Toffoli/pass — orders above our
  compiled loader's ~205-245 CCX (52,437 free classically-controlled ops). Its
  best verified chemistry cost 251.09M **exceeds** our 244,111,063 by ~2.9%, and
  its composite 33.32x is **below** our 33.63202, so it is **not the source of the
  36.40105 jump** and offers no adoption gain. `CurveRankBound` GF(2^12):**42**
  exactly matches our Karatsuba 42 T/product (row 33) — no new multiplier.
  **Still worth keeping** as the only public, Apache-2.0 implementation of the
  mandated mechanisms: shared nonlinear ANDs via linear matroid parity, dead-slot
  planting, invertible GF(2) output-basis annealing (`B23PlaneAnnealer`), and a
  `flip_graph_gf2_fast` rank+1 plus-escape search — all directly reusable as
  *instruments* for an H48/H57-style loader rank reduction. The repo's own
  acceptance ledger states no contest gain is claimed, no automatic submission
  command, and its historical no-hint discovery benchmarks remain unestablished.

### B. 2603.07280 — Automated Lower Bounds for Bilinear Complexity over Finite Fields **[INSTRUMENT ONLY]**
- URL: https://arxiv.org/abs/2603.07280 (Chengu Wang, v1 2026-03-07, v11 2026-08-29).
- Concrete numbers: `R_{F2}(<3,3,3>) >= 20` (raises Bläser's 19 from 2003);
  **18 new lower bounds** over F2/F3 for full / cyclic / truncated (`mod x^N`) /
  negacyclic polynomial products; general Winograd bound **2N-k products** for
  multiplication modulo a polynomial with `k` distinct irreducible factors
  (Alder–Strassen extension); machine-checkable orbit-DP symmetry certificates.
- Applies-to leg: chemistry bilinear loader / DQI GF(2^12) arithmetic — as a
  **rank lower-bound instrument**, analogous to our row 17 isotropy bound.
- Verdict: **INSTRUMENT, no construction.** It pushes floors for *matrix and
  polynomial multiplication*, not for our planted 1,219-address table target,
  which has no interpolation structure (same closure that killed the Toom-Cook
  flip-graph lever in row 18). For our GF(2^12) irreducible modulus (k=1) it
  yields >=23 products, far below the 42 we already pay — no help toward <=80 on
  the loader, and no upper-bound construction at all. Not previously in the ledger.

### C. Winograd inner-product trick (Winograd 1968, "A New Algorithm for Inner Product", IEEE Trans. Computers) **[FOUNDATIONAL, pre-2026]**
- URL: https://xn--2-umb.com/24/inner-product (identity + matrix-multiplication
  consequence); Semantic Scholar ref
  https://www.semanticscholar.org/paper/23fbe80fc979847e3134e3cea74012f916f1d7a9.
- Concrete number: `a0*b0 + a1*b1 = (a0+b1)(a1+b0) - a0*a1 - b0*b1` — turns
  two cross multiplications into **one** cross multiplication plus two
  single-input products precomputable once per row; for length-n dot products
  ~**n/2** cross multiplications after pre-processing; 4x4 matrix multiply
  **48** multiplications (vs Strassen 49, AlphaTensor 47). Requires commutativity
  (GF(2) commutes, so it applies in principle).
- Applies-to leg: chemistry loader bilinear products / DQI inner products — theory.
- Verdict: **SUBSTRATE, not a new result.** This is the 1968 origin of the
  rank-reduction idea that rows 16/18/20/105 and lead A operationalize; no
  post-Dec-1 paper extends it, and no concrete product count for a 1,219-address
  / 35-bit loader is derived anywhere. No number to adopt.

### D. Linear/Graphic matroid-parity algorithms (2611.02287, 2610.03030, 2207.07946, 1905.13371) **[OFF-LANE as constructions]**
- URLs: https://arxiv.org/abs/2611.02287 (Terao, graphic matroid parity
  ~O(n^1.5 sqrt(m)+sqrt(n)m), v2 2026-11-11); https://arxiv.org/abs/2610.03030
  (Hamada, linear matroid parity O(n r^2 log r), FOCS'26); https://arxiv.org/abs/2207.07946
  (fractional linear matroid parity via nc-rank); https://arxiv.org/abs/1905.13371
  (weighted linear matroid parity).
- Concrete number: algorithmic **time** complexities only (above); rank of the
  symbolic matrix = 2x max matching / parity-set size. No gate count, no product
  count, no loader rank floor.
- Applies-to leg: none directly — these are the optimization primitives a tool
  like AncillaQ's `LinearMatroidParityPlanner` calls (lead A).
- Verdict: **OFF-LANE.** They solve the *combinatorial* parity problem, they do
  not construct reversible circuits. Recorded so the mandate's "matroid-parity"
  keyword is not mistaken for a circuit construction.

### E. Post-2026-12-01 matroid / tensor / rank papers screened **[OFF-LANE]**
- 2612.12821 "A Complete Three-Way Classification of Twist Polynomials of Binary
  Delta-Matroids" (2026-12-08): symmetric binary matrix / F2 delta-matroid
  parity criterion — pure combinatorics, no circuit number.
- 2612.02473 "White's conjecture, exchange defects and sharp Groebner bounds for
  matroids" (2026-11-11) and 2612.14521 "Generation of Matroids with Ten Elements"
  (2026-12-09), 2612.14131 "Orientable matroids representable only in
  characteristic p" (2026-12-09): matroid structure/enumeration only; the
  ten-element / <=5-rank scopes are far below our dim ~134 loader.
- 2612.06048 "Randomized Incremental Tensor Train Decomposition" (2026-12-03):
  streaming TT/DMD, 20x speedup / 80-100x compression — *data* compression, not
  reversible products.
- 2612.03052 "Strassen-Winograd Matrix Multiplies and Apple Silicon"
  (2026-12-03): implementation/hardware, no new product count.
- 2612.22172 "Structure-Aware Exact Peeling for the Minimum Birkhoff
  Decomposition, with a Controlled Test of QAOA Proposals" (Dec 15): low-rank/
  Birkhoff decomposition but QAOA test, no circuit number.
- 2612.22763 "Exponential lower bounds on approximate stabilizer rank from planar
  tensor stability" (Dec 15): stabilizer/magic rank, not Toffoli products.
- Verdict: **OFF-LANE**, all screened from abstract / listing title; none has a
  number applicable to the three fixed `.kmb` legs.

## Explicit negative statement

Nothing on-lane was found for any of the mandate sub-topics besides leads A/B:
- reversible/quantum **loader synthesis** with <=80 products: **0**;
- **Winograd inner-product in GF(2)** giving a new loader product count: **0**
  (only the 1968 identity, lead C);
- **matroid-parity / low-rank planting for bilinear maps** with a product or
  rank floor on a 1,219-address/35-bit loader: only lead A (3,357 Toffoli/pass,
  worse than ours) and lead B (lower bounds on multiplication, not our target);
- **separable loader rank floors**: **0**;
- **"fewer products" finite-field multiplication**: only GF(2^12):42
  (lead A, = our existing Karatsuba) and the Winograd 2N-k floor (lead B).

## Search queries run (for reproducibility)

- `Winograd inner product trick GF(2) finite field multiplication fewer products 2026 arxiv`
- `reversible quantum loader synthesis low rank table write products 2026 arxiv`
- `matroid parity low rank bilinear map multiplication GF(2) rank 2026 arxiv`
- `arxiv December 2026 quantum loader synthesis table loading fewer products rank 1219 35-bit chemistry`
- `"verifiable quantum circuit compilation" chemistry loader product count Toffoli December 2026 leaderboard`
- `arxiv 2612.17 2612.18 2612.19 December 2026 reversible circuit synthesis Toffoli rank GF(2) Winograd`
- `"matroid-parity loader" OR "dead-slot planting" OR "AncillaQ" arxiv FeMoCo loader 2026`
- `arxiv 2612 reversible loader synthesis matroid parity planting bilinear products table write December 2026`
- `"AncillaQ" v2 OR v1.1 December 2026 matroid parity loader FeMoCo 35 products`
- `site:arxiv.org/abs/2612 "toffoli" AND ("loader" OR "bilinear" OR "tensor rank" OR "winograd" OR "product")`
- Fetches: `arxiv.org/abs/2603.07280`; `arxiv.org/list/quant-ph/recent`;
  `almond.org/writing/announcing-ancillaq`; `github.com/almond-lab/AncillaQ`;
  `raw.githubusercontent.com/almond-lab/AncillaQ/main/CHANGELOG.md`.
- Local greps: `work/LIT_CACHE.md` (topic keywords), whole repo (AncillaQ /
  almond / matroid-parity loader / DeadSlotPlanter).

# LIT — loader-lane research sweep 2026-12-01 (arXiv ACTIVE search)

*Date:* 2026-12-01 05:30–06:10 UTC · *Author:* recon wake (H57 loader lane)
*Trigger:* the wake pipeline gained an **ACTIVE search stage** (`harness/mcp_search.py`,
query bank `harness/mcp_queries.json`). First full sweep surfaced **77 fresh
candidates**; the five below were triaged with `arxiv.get_abstract`, and the two
on-lane ones were downloaded and read section-by-section.
*MCP traffic:* `arxiv.search_papers` ×12 (via `harness/mcp_search.py`),
`arxiv.get_abstract` ×5, `arxiv.download_paper` ×2, `arxiv.get_paper_outline` ×2,
`arxiv.read_paper_section` ×4, `langsearch.web_search` ×7, `kaggle.search_datasets`,
`arxiv.check_alerts` (8 watches, **0 new**).

---

## 0. VERDICT SUMMARY

| arXiv | title | verdict | the number that decides it |
|---|---|---|---|
| **2611.31158** | Reducing RSA-2048 Factoring Resources Below One Billion Toffolis via LLM-Driven Verifiable Quantum Compilation | **LIVE (method)** — not a mechanism we can import, but two *general* design principles that are directly on our loader lane, with a quantified cost curve | Q·T frontier **−70.1 %** vs Gidney; expected factoring Toffolis **−78.6 %**; per-prime Stage-(ii) **504 → 238 Toffolis (−53 %)**; batch sharing drives per-prime cost as ≈**1/k** until k≈20–22, then qubits dominate ⇒ a **valley** |
| **2611.24687** | On Reaction Depth and Fast Fault-Tolerant Boolean Logic | **DEAD for our cost model** (method transferable, objective orthogonal) | Thm 1.3: any Boolean function of n vars in constant quantum+reaction depth using **O(2ⁿ) ancillae** (n=11 ⇒ 2048 ≫ our 128-qubit cap); their `AutoAND` needs **8 ancillae on top of 2 qubits** and *adaptive* Pauli corrections; their `AND` costs **≥1 Toffoli state** — ours costs exactly **1 CCX** |
| **2611.25825** | Structure-Guided Synthesis of Low-Error Syndrome Extraction Circuits | **DEAD for our DQI leg** (objective is logical error rate, not resource cost; and it is a CSS syndrome-extraction circuit, not a DQI interferometer) | median **11.4 %** LER reduction vs ASC over 15 qLDPC codes; CP-SAT decides shared gate orders + execution times. No Toffoli-count lever for us |
| **2611.25448** | Atlas: Accelerating Quantum FTQC Compilation with Optimized Algebraic Rotation Synthesis | **DEAD** — it is a *wall-clock* optimisation of rotation synthesis (search pruning, adaptive big-int arithmetic, batch scheduling), not a T-count reduction | our angle tax is already closed (LIT_CACHE rows 1–9): verifier price ≈ `0.56·log2(1/eps)+5.3` per rotation; Atlas cannot change the price, only the synthesis time |
| **2611.22315** | Circuit compilation in the quspect quantum SDK: selecting routings after coupling-constrained resynthesis | **WATCH (invsqrt, low priority)** — a *certified* CX-minimum search over phase polynomials is a tool we do not have | uses **0.616×** as many CNOTs as alternatives on 55 circuits from 41 arXiv papers; parity-state **A\*** certifies the minimum CX count within budget |

---

## 1. 2611.31158 — LLM-driven verifiable compilation (LIVE, method)

### Why it is on our lane
It is the closest published analogue to *this campaign*: a coupled pipeline
(shared ancillas + measurement-based uncomputation tightly couple the stages),
rare failure events that random simulation cannot see, an LLM in the search loop,
a **deterministic compiler** producing a Pareto frontier, and dual-backend
verification. Its three cross-stage mechanisms are the interesting part.

### The mechanisms, with numbers (§II–III, Table 1–2)
1. **Aligning representations across stages** (§II.1). The largest single win was
   *not* a cheaper gate: it was removing a representation mismatch between
   consecutive stages. Centering the discrete-log sum and storing it in
   `D∈{26,27}` bits instead of 32, then doing **non-restoring division** that
   exploits `ctz(p−1)` (the trailing zeros leave the low wires untouched, so each
   division step acts on a narrowed slice of width `w_div = ℓ+1−t`):
   **504 → 238 Toffolis per prime (−53 %), 5.29×10⁶ Toffolis saved per run.**
   *Transfer to us:* our loader chain has the same disease — **the plan format is
   table-specific**. Measured earlier this wake: goodpjw2008's published plans
   reproduce *our* v158 table for k=6..14 but **fail for k=1..5**. A loader plan
   is not a circuit, it is a *plan for one table*; the table is the representation,
   and every stage must be planned against the SAME representation. ⇒ **H57 must
   re-plan all 15 batches against one table, not adopt 10 public plans.**
2. **Fused dyadic CRT on the torus** (§II.1 eq. 3): mapping each lifted CRT slice
   to the nearest f-bit dyadic grid point and accumulating with *natural overflow*
   removes the borrow qubit and the comparator, and cuts the per-slice error
   diameter by **1/3**.
   *Transfer to us:* the analogous "free" direction for us is the **bit-6 derived
   output** — already exploited (5 of our 30 output bits cost 0 products).
3. **The sharing/space valley** (§III.1): sharing a Stage-(i) lookup across `k`
   primes divides its per-prime cost by `k`, while each extra lane costs `D`
   work qubits. The `Q_peak·T` product therefore has a **global minimum at
   k=22** (2,433 qubits, 2.380×10¹², −70.1 % vs Gidney) and turns *upward*
   after k≈20–22 (each extra lane raises Q faster than it lowers T).
   *Transfer to us:* this is the exact shape of the loader trade-off —
   **sharing a product across outputs/batches lowers Toffolis ~1/n, but the cache
   ancillas it needs grow linearly, and our 128-qubit cap is a hard wall**
   (loaders = 11 selection + 35 word + 82 workspace exactly). ⇒ any H57 win must
   come from products that are cheap *in workspace*, not from sharing more.

### What we take as an action (not a mechanism)
- **Re-plan all 15 batches against ONE table** (our v158 table), instead of
  adopting the public plans that only match k=6..14. This is now the concrete
  H57 build, and it is cheap: we already have the published compiler
  (`build_loader`) and the exact simulator.
- **Certify by exact simulation, not by sampling** — we are already stronger
  than their approach (we simulate all 1,219 addresses exactly, they certify
  32 trajectories + analytic MGF tail bounds).
- Their analytic tail-bound idea (moment-generating-function bounds with upward
  rounding ⇒ `η ≤ 3.37×10⁻⁵`, then a Stinespring dilation argument
  `2√p_bad ≤ η`) is the right *shape* for our own "rare branch" claims, but we
  have no rare branches: our loaders are exact and deterministic.

### Dead end recorded
Their stage costs are RSA/RNS-specific (QROM lanes, CRT accumulators, dyadic
torus). **No RNS mechanism transfers.** Only the two structural principles above.

---

## 2. 2611.24687 — reaction depth and fast fault-tolerant Boolean logic (DEAD)

### The result
- **Thm 1.3 (informal)**: any Boolean function `B` of `n` inputs admits a
  circuit over `{PPM_Z, PPM_X, |CCX⟩}` in **constant quantum depth and constant
  reaction depth**, using **O(2ⁿ) ancilla qubits** left dirty.
- **Lemma 4.10/4.11**: `AND` needs a Toffoli magic state; `AutoAND` needs
  **8 ancillae on top of the 2 data qubits**, plus *adaptive* Pauli corrections
  (two-stage Z-type then X-type PPMs), and corrections depend on measurement
  outcomes.

### Why it is DEAD for us
- Our scorer is `cost = λ_eff · T · Q` for chemistry (Toffolis × qubits).
  **Depth and reaction depth are not scored** — the whole objective is orthogonal.
- `O(2ⁿ)` ancillae for n=11 address bits ⇒ **2,048 ancillae**, vs our hard
  **128-qubit cap** (11 selection + 35 word + 82 workspace). Dead on the cap.
- Their `AND` is not cheaper than ours in Toffolis: it needs **≥1 Toffoli
  magic state** plus 8 ancillae; our product is **exactly 1 CCX** on an existing
  ancilla, and our products are *not* magic-state based at all.
- Adaptive corrections are impossible for us: the `.kmb` gate set has no
  measurement-dependent classical feed-forward (our own loader uses HMR+CZ only
  for *erasing* caches, with the phase repaired deterministically).

### Transferable fragment (recorded, not acted on)
"Constant depth via PPMs + magic states" is a *depth* lever. If the competition
ever scores depth, this is the paper to reopen. It is not now.

---

## 3. 2611.25825 — structure-guided syndrome extraction (DEAD for our DQI)

Groups CSS checks by recurring connectivity, shares **one relative gate order per
group**, and lets **CP-SAT** jointly choose the shared orders and each physical
gate's execution time under resource and measurement constraints; noisy
simulation with decoding picks the final circuit. **Median 11.4 % LER reduction
vs ASC** (the strongest baseline) over 15 qLDPC codes from 10 families.

**DEAD for us:** (a) the objective is *logical error rate*, not resource cost —
our DQI leg is scored on qubits/Toffolis/failed-shots; (b) it is a CSS
**syndrome-extraction** circuit, while our DQI leg is a **decoded interferometer**
(the 36×36 tridiagonal eigenvector of DQI Lemma 9.2 — LIT_CACHE row 15);
(c) gate *ordering* cannot change our Toffoli count (the same stabilizer
measurements in a different order have the same gate multiset).
**Watch item:** if our DQI leg ever shows a *decoder-limited* failure count
(we currently sit at 0–1 failed shots / 102,400), the CP-SAT ordering idea is
the right paper to reopen for that failure mode.

---

## 4. 2611.25448 — Atlas algebraic rotation synthesis (DEAD)

Identifies two sources of delay in rotation synthesis (redundant computation
during synthesis; uneven synthesis times leaving workers idle) and attacks them
with search pruning by statistical inference, adaptive arithmetic (avoiding
big-integer/float work) and batch scheduling. **All three are wall-clock
optimisations**; the T-count of a rotation is unchanged. Our angle tax is
already closed (LIT_CACHE rows 1–9, esp. 2203.10064: the verifier charges
`0.56·log2(1/eps)+5.3` per rotation). Atlas cannot lower the price, only the
time to pay it. **DEAD.**

## 5. 2611.22315 — quspect compiler (WATCH, low priority)

Chooses routings **after** coupling-constrained resynthesis: parity-state **A\***
search for small CNOT-phase regions (which **certifies the minimum CX count**
when it reaches a goal within budget), heuristic synthesis for larger regions,
and numerical three-qubit instantiation with a per-block 10⁻⁹ check. Over 55
circuits from 41 arXiv papers on five topologies it uses **0.616×** as many CNOTs
as the alternatives.

**Why we keep it:** our invsqrt leg is 37 q / **1,402 Toffolis**, and a
certified-minimum-CX search over phase polynomials is a *tool* we do not have
(our invsqrt rewrites so far are hand peepholes). Caveat: their objective is
**CX count**, ours is Toffoli count (≈0.0068 GM per Toffoli), and their
"certification" is a **numerical 10⁻⁹ per-block check**, which our exact
verifier must replace by an exact equivalence proof. Priority: **low** — the
invsqrt leg's whole prize is ≈+0.10 GM, versus H57's ≈+3 GM.

---

## 6. Pipeline change made in this wake (the reason the above exists)

The campaign's literature input used to be **passive**: `harness/mcp_pulse.py`
only *polled* eight narrow arXiv topic watches, which report only papers
published since the previous check, on eight pre-declared topics. No query was
ever run, so a paper on a lane we had not pre-declared a watch for was invisible.

**Now:** `harness/mcp_search.py` runs every query in `harness/mcp_queries.json`
(12 arXiv queries + 2 web queries) through the same code path the MCP tools
expose, dedupes against `work/LIT_CACHE.md` (verdict table only) + the local
paper cache + a durable seen-state, and writes **`work/recon/mcp_search.md`** —
a standing candidate pool that only empties when a candidate gets a verdict.
First run: **77 fresh candidates in 35 s**; full pipeline stage (alerts + search
+ web sweep): **75 s**. The wake prompt now makes this file the FIRST thing to
read, and the agent contract says: *if the search found nothing for your lane,
add a query to the bank — never edit the search code.*

**This sweep's yield: 1 live method paper (2611.31158), 3 dead ends with
reasons, 1 watch item — from one pipeline run.** Under the old passive pipeline
the same 75 candidates would never have been surfaced.

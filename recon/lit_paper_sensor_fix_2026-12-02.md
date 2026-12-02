# The paper sensor was dead; now it isn't — and what the first live sweep found (2026-12-02)

**Two results in this file:** (1) a root-cause fix to the campaign's literature pipeline, and
(2) the four on-lane verdicts from the first sweep that actually worked.

---

# 1. Root cause: the search pipeline had one transport and it was blocked

## The failure

`harness/mcp_search.py` had a **single** transport: the `arxiv-mcp-server` code path, which
queries `https://export.arxiv.org/api/query`. Since 2026-12-01 that host answers **403
Forbidden** for this IP on *every* request. Measured this wake:

| endpoint | result |
|---|---|
| `https://export.arxiv.org/api/query` | **403** (with and without a browser UA) |
| `http://export.arxiv.org/api/query` | 301 → 403 |
| `https://arxiv.org/api/query` | 302 (not the API) |
| `https://api.semanticscholar.org/graph/v1/paper/search` | **429** |
| `https://api.openalex.org/works` | **200** |
| `https://api.crossref.org/works` | **200** |

`handle_search` swallows the error and returns `[]`, so every wake wrote
**"0 NEW candidate(s)"** — the pipeline reported *"nothing was published"* when in truth it
**could not see anything**. That is precisely the failure the user named: the model cannot find
the papers it needs. It was not a query problem and not a triage problem.

Two secondary bugs made it worse:

* `from arxiv_mcp_server.tools.search import handle_search` sat **outside** the retry block, so a
  missing/broken transport raised `ModuleNotFoundError` and killed the entire sweep instead of
  degrading.
* Crossref's relevance ranking floods a boolean query with junk (a DQI query returned *"Additive
  Manufacturing of Children's Foods"*). A naive fallback would have replaced one failure with
  noise.

## The fix

* New module `harness/lit_sources.py`: **OpenAlex** (primary fallback, indexes arXiv preprints
  and ships the abstract as an inverted index, so a candidate is triageable with no second
  network call) and **Crossref** (third tier), both returning the record shape
  `mcp_search.py` already consumes. arXiv ids are recovered from landing pages so the ledger
  dedupe keeps working.
* A **relevance guard**: a fallback hit must carry an abstract and mention ≥2 query keywords.
  This is what kills the "Children's Foods" class of result.
* `mcp_search.py`: the arXiv import moved inside the retry guard; when arXiv returns nothing the
  sweep falls through to `lit_sources.search(...)`; the per-query census records the source, so
  a degraded transport is **visible** instead of silent.

## Measured effect

| | before | after |
|---|---:|---:|
| queries with any hits | 1 of 19 (arXiv, intermittently) | **19 of 19** |
| fresh candidates written | **0** | **142** |
| sources used | arxiv only | arxiv (when it answers) + openalex + crossref |

The first live sweep immediately produced the four papers below. **A lane with no query is a lane
that is not researched — but a lane whose transport 403s is a lane that is not researched either,
and that failure was invisible.**

---

# 2. The four on-lane verdicts

## 2610.38189 — *Ancilla-free randomized Toffoli gates and the T-count of Boolean oracles*
**(Mazumder, 2026-10-28) — DOES NOT APPLY to H70**

The claim: "on four or more qubits every exact Toffoli gate needs an extra qubit"; GKZ's
randomised sampler makes the T-count size-independent but uses "about one extra qubit per bit of
precision"; the paper removes that by "computing the sampled parities in place, on the gate's own
controls … each random circuit then uses about **8 T gates per bit of precision** and borrows only
the gate's own idle inputs."

Why it does not transfer: **our circuits contain no gate on ≥4 qubits.** The `.kmb` opcode set
tops out at three-qubit gates (`0x30` CCZ, `0x31` CCX, `0x32` CSWAP), and the measured invsqrt
histogram is 1q 8,173 / 2q 21,392 / **3q 1,729** — every "Toffoli-like" is a 3-qubit gate, which
needs no ancilla. Our 14 scratch qubits are **arithmetic working registers**, not Toffoli
ancillas (q28/q32/q33 each hold a value across a 22,564-op window).

And even if a target existed, the price is wrong: 8 T per precision bit per gate against an
exchange rate of **1 qubit = 185.6 T**, i.e. a budget of 0.129 T per Toffoli at 1,433 Toffolis.
The paper's construction is ~60× too expensive for our cost function.

**Verdict: closed. H70 has no literature recipe; it must be built.**

## 2611.31585 — *How Small Can a Single Shor Run Be?* (Guang et al., 2026-11-23)
**Same objective, non-transferable lever**

This paper minimises **peak logical qubits × Toffoli count** — literally our invsqrt score
(`Q × (Toffolis + T/4)`) and the same "spacetime volume" shape as our DQI (`Q²·T`). Its lever is
**Ekerå's repetition tradeoff**: shrink the largest run by using more runs (proved: a linear run
fixed in advance reveals at most `log2(1 + (|S|−1)/r)` bits; splitting alone shrinks the largest
run at most **1.86×** within budget). Its second lever is window tables that share one table point
across six curve symmetries.

Neither transfers: our verifier **fixes the shot count** (64 shots per x over all 3,133,452
inputs), so "more runs" is not a parameter we own; and our tables have no symmetry group.

*Value kept:* the confirmation that the community prices the exact objective we do, and the 1.86×
splitting bound as a reference for how much a repetition trade can buy.

## 2611.08907 — *Shared Lookups and Lazy Residues* (Sharma & Lau, 2026-11-06)
**Two mechanisms; both measured non-transferable, one at ≤4 Toffolis**

Mechanism A, **shared address decode**: "every prime reads the same address — a single lookup can
return a packed vector of entries for k primes, paying the address-decoding cost once", worth
`(k−1)(2^{w1} − w1 − 1)` Toffolis. Our chemistry leg has 15 `ANGLE_k` loaders, so this looked
like a large win — and the verifier **accepts a single circuit file**, so merging was legal.

Measured on the shipped bytes (`work/trees/v160_yalickj_inv/dfthcsos/angle_k_*.kmb`):

* 15 files, 573,604 ops, **3,304 CCX** (all Toffoli-like), 1,543 HMR, 20,153 `Z if`,
  32,284 `CZ if`, **0 `Z_POW`**.
* The 15 opcode streams diverge after **5–6 ops**, and of the 3,304 CCX operand triples
  **only 4 are common to all 15 files** (887 triples occur in exactly one file).
* Therefore packing the tables into one file saves **≤ 4 Toffolis**, not the ~1,036 a shared
  decode would have been worth. **The paper's premise — every table reads the same address — is
  false for our loaders.** Closed.

Mechanism B, **lazy residues**: retain the multiplication input and uncompute by subtraction,
eliminating per-step modular reductions. Our loaders cost **6,608 T = 2 × 3,304**, so a factor of
two looked exposed. Measured: the decode CCX sit at the **start** (74 of 245 in the first tenth of
`angle_k_0`) and are **not mirrored** at the end (2 CCX in the last tenth); the scratch is cleaned
by `HMR` at the very end. The doubling is therefore **two applications** of the loader family, not
an uncompute, and the loaders already use measurement-based cleanup. Closed.

## 2608.27430 — *Factorized Boolean representations for efficient quantum synthesis*
**(Shah, Fiszer, Perkowski, 2026-08-27) — READ QUEUE, the one live lead**

Claim: "minimized expressions retain algebraic structure minimization cannot reach … **the
decisive quantity is not a circuit's operation count but the control count of its widest
operation, a superlinear cost; extracting shared factors trades a few wide operations for many
narrow ones and reduces qubit count**", with a construction-level guarantee that the
representation never increases either cost measure.

Why it is on-lane: our chemistry loader is exactly a Boolean specification (load the angle words
as a function of the address), the chemistry leg's weak spot is `Q·T·λ_eff` with **Q = 405**
including 35 persistent + 82 temporary loader qubits, and **1 chemistry qubit = 32 Toffolis**
(0.02754 vs 0.00085 GM). A representation that trades operations for qubits is therefore the
right shape for us.

Why it is *not* yet a result: the paper's cost model treats a wide gate as superlinear, while our
verifier charges **1 Toffoli for CCX, CCZ and CSWAP alike** and the `.kmb` format caps gates at
three qubits. So the representation-level gain may not survive translation to our cost function —
the paper itself says "translation to an executable circuit returns part of that advantage, since
auxiliary lines must be uncomputed". **This needs a section read (the benchmark tables) before it
is priced.** Queued in `work/LIT_CACHE.md`.

---

# 3. What this changes

* **Pipeline:** the literature sensor is now multi-source and its degradation is visible in the
  census. This is the fix the user asked for, and it is measurable: 0 → 142 candidates.
* **H70 (invsqrt Q ≤ 34):** no literature recipe; the ancilla-free-Toffoli lead is closed by the
  3-qubit gate cap.
* **Chemistry loader:** the two "fewer Toffolis" mechanisms in the newest factoring paper are both
  closed on our bytes, the shared-decode one at ≤4 Toffolis.
* **New read:** 2608.27430 — the only lead whose mechanism matches our actual cost function
  (trading operations for qubits).

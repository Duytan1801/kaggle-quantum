# Mandate R7 (literature): RS-decoder lanes sweep — 2026-12-13

**Target:** the only gap-spanning DQI lever — in-place Reed-Solomon decoder at
Q<=865 / T<= ~317k (or any decoder under break-even `T <= 316115.87*(900/Q)^2`).
**Mandate lanes:** (1) space-efficient in-place RS/BCH decoder circuits;
(2) syndrome computation / Berlekamp-Massey with reduced Toffoli (count/depth);
(3) QROM / windowed quantum lookup tables with fewer Toffolis at 900-qubit scale;
(4) measurement-based uncompute of algebraic circuits. Literature ONLY.

## Anti-rediscovery pre-check (before any search)

- `work/STATE_DIGEST.md`: best gated tree v175 = 33.63281; gap to #4 = +0.98849 GM.
- `work/LIT_CACHE.md` rows 33-99 read; NOT re-read: 2510.10967 (Khattar, row 33),
  2610.22367 (Gu BM, row 35), 2504.18334 (GJE, row 36), 2611.22315/30/53 (syndrome
  scheduling, DEAD), row 88 (manwithacat BM generators), row 89 (qarena rslocator),
  row 90 (sub-900 survey), row 91 (the 2026-12-12 four-query RS/BCH/BM/EEA sweep),
  row 99 (2026-12-13 four-mandate recon).
- `work/recon/lit_reversible_decoder_synthesis_2026-12-12.md`: the prior R7 closed
  everything through arXiv **2612.17341 @ 2026-12-10T18:59Z** and explicitly wrote
  "reopen only when a Dec 11+ arXiv paper actually appears".

## Search coverage — why the window is empty

1. **arXiv MCP index edge is STILL 2026-12-10.** Verified twice this wake:
   - topic query (`abs:"Reed-Solomon" OR abs:"Berlekamp" OR abs:"BCH decoding" OR
     abs:QROM OR abs:"lookup table" OR abs:uncomputation OR abs:Toffoli`,
     cat quant-ph/cs.ET, `date_from=2026-12-11`, sort by date): **0 hits**;
   - bare `cat:quant-ph`, `date_from=2026-12-11`: **0 hits** — the index contains
     **no Dec 11/12/13 papers at all** yet, so no paper newer than 2612.17341 is
     addressable through arXiv today.
2. **Crossref** (`from-pub-date:2026-12-11`, query = RS decoder / Berlekamp / QROM /
   uncomputation): 1,498 raw hits but the date filter is ignored (documented in row
   91); every relevant record is a 2027-dated *coding-theory journal issue*
   (generalized RS code hulls, twisted RS, NMDS constructions) — zero decoder-circuit
   records. One new on-lane-adjacent record surfaced:
   **"Erasynth: Improving Quantum Uncomputation with Structural Measurements"**
   (ACM, DOI `10.1145/3845814.3850084`, record dated 2027-04) — the conference-track
   member of the 2611.18325 / 2608.09578 automatic-uncomputation lineage; its record
   carries no gate number. Same closure family as rows 103/104 below; watch only.
3. **OpenAlex** (`from_publication_date:2026-12-11`): **0 results**.
4. **Open web** (langsearch, `freshness=oneWeek`, 2 queries on the four lanes):
   10+10 results, **0 on-lane** — only QEC-hardware decoder press (Quantinuum/NVIDIA
   BP+OSD 1.17 ms feedback, MIT SOGRAND >100x LER — logical-error-rate objectives,
   same closure as rows 30/46/53), a write-up of our own closed row 35
   (arXiv 2610.22367), and the DPWL activation compiler (row 84, closed).
5. **Kaggle MCP discovery call** (mandatory touch; `search_content`, query
   "Reed-Solomon decoder Berlekamp Toffoli", Kernel+Dataset, newest first):
   freshest items are 2026-11-18/19 tutorial kernels (best public score 28.23) —
   nothing new, consistent with row 99 (public plateau = our v175).
6. **`harness/need_search.py --arxiv` (4 mandate queries; ledger-deduped):**
   4+1+6+6 = 17 fresh hits, all older papers absent from the ledger; every hit with
   a number is triaged below. `arxiv.check_alerts`: checked_topics 0, alerts empty
   (the LIT_CACHE §5 watch table is stale, as row 91 already found).

**Queries used (for the negative record):** "space-efficient in-place Reed-Solomon
BCH decoder quantum circuit reduced Toffoli count" (4) · "Berlekamp-Massey syndrome
computation reversible circuit fewer Toffoli gates depth" (1) · "QROM windowed
quantum lookup table Toffoli reduction 900 qubits" (6) · "measurement-based
uncomputation algebraic arithmetic reversible circuit ancilla" (6) · arXiv API
date-edge probes (2) · Crossref/OpenAlex date-filtered (2) · langsearch oneWeek (2).

## Triage table — every candidate with a number, vs the Q=900 RS decoder

| id | title (date) | the one concrete number | could it apply at Q=900? |
|---|---|---|---|
| **2610.02321** | Halving the cost of QROM again via dense encoding (2026-10-01) | qubit-constrained QROM leading Toffoli `2N/λ` (SelectSwap) → **`N/λ`** (dense Z+X-basis encoding) → **`½(1+1/b)·N/λ`** combined with sequential bit packets ≈ **4× SelectSwap** at practical b | **No.** Our decoder contains **zero coherent table lookups** — that is precisely why it is 18× cheaper than Khattar's explicit-access model (row 33: 1.67M T is lookup-dominated). Best case, a 4,095×12-bit syndrome-table QROM at λ≈5 spare qubits would *add* ≈819 T to a circuit that currently has no such block. No existing stage can be replaced by it. DEAD. |
| **2605.20334** | Halving the cost of QROM (2026-05-19) | SelectSwap `2N/λ + 4b(λ−1)` → SelectCopy **`2N/λ + 2b(λ−1) + 2λ−6`**; qubit-constrained **`(1+1/b)·N/λ`** (≈50% cut) | Same closure: no lookup block exists in our 318,933-T circuit to halve. DEAD. |
| **2609.31605** | Measurement-Based Uncomputation from an Error Correction Perspective (2026-09-25) | post-selected MBU success rate set by the **affine rank of the populated garbage support** (rank ≪ garbage qubits possible); deterministic variant requires **reusing the uncomputation oracle** for phase correction of every syndrome class | **Both branches priced dead on our bytes.** Deterministic-corrected MBU = exactly the kali guarded-uncompute family measured in row 80: 349 splices → cost **307.62e9 > 305.03e9 (+0.85%)**, mean T saved **2.16**, **2 value errors**, R degraded. Post-selected MBU multiplies shot failures (we run 0–1 failures / 102,400 shots; 1 failure = **−0.050 GM**, row 76). No third branch. DEAD. |
| **2611.18325** | Formulating Uncomputation Beyond Classical Ancilla Use (2026-11-13) | (theory) role/functionality gate specification + Use-first uncompute synthesis + complete inference system; **no Toffoli number for algebraic circuits** | Same family as row 103 (2608.09578, coNP-hard automatic uncomputation). Our circuits are hand-scheduled; the H63 census already closed HMR-uncompute at **153 convertible pairs vs 12,590 needed**. PL machinery, no count, no lever. DEAD. |
| **2502.17325** | Optimized circuits for windowed modular arithmetic (RSA) (2025-02-24) | unlookup cost **−66%** asymptotically; **3%** Toffoli + depth for modexp; RSA-2048 expected runtime **−2…6%** | Prime-field modexp with coherent windowed lookups + unlookups; our GF(2^12) decoder has neither lookups nor unlookups. Wrong field, wrong primitive. DEAD. |
| **2601.02515** | Minimization of AND-XOR Expressions with Decoders for Quantum Circuits (2026-01-05) | MVI-FPRM 3-level decoder-based Toffoli synthesis; goal = shrink **Toffoli input width** (quantum cost) vs 2-level ESOP | Our DQI bilinear lever is closed with an exact certificate (flattening ranks 12/12/12, 0 rank-one cross products, kickmix run); GF(2^12) QQ-mult already at Karatsuba **42 T** (row 33). On the loader, ESOP-family was measured ≈**700×** worse than shipped (row 2606.04038). No GF arithmetic number in the paper. DEAD. |
| quant-ph/0407035 | Lower bound on the number of Toffoli gates … quantum information concepts (2004) | method-only bound instrument (no new construction) | Superseded bound family; our nP lower-bound instrument gap was already mapped (row 17: isotropy bound gives no nP bound). Not new, not applicable. DEAD. |

## Batch verdict

**NEGATIVE with numbers.** No paper dated 2026-12-11…13 exists in the addressable
arXiv index at all (edge still 2612.17341 / Dec 10); Crossref/OpenAlex/web/Kaggle
surface nothing on-lane either. The mandate's four lanes contain **zero new
candidates this window**. The best 2025-26 papers the lanes have ever produced
(QROM halving ×2, MBU-from-ECC, PL uncomputation) all carry concrete numbers but
**none attaches to a Q=900 RS decoder**: the decoder's cheapness *comes from* having
no coherent table access (so QROM improvements only cheapen the access models we
already beat), and every MBU branch is priced as a net loss on our bytes (deterministic
= kali +0.85% cost; post-selected = failure-count explosion at −0.05 GM/failure).

**Consequence:** the in-place RS decoder blocker (Q<=865 / T<=~317k) still has no
source in any accessible corpus — the ACTIVE_BUILD user-provided-input blocker
stands. Do NOT re-search these titles/queries; reopen only when the arXiv index
actually ingests Dec 11+ papers or a new mechanism is named.

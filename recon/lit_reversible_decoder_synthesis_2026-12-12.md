# Post-2026-12-10 reversible-decoder / synthesis literature sweep — 2026-12-12 (mandate R7)

**Target:** DQI decoder Q<=865 at mean Toffoli <= 316115.87*(900/Q)^2, or a
chemistry/invsqrt component better than 244111063.569 / 60127.7864 by >0.01%.
**Mandate:** literature ONLY — post-2026-12-10 papers on reversible
Reed-Solomon/BCH decoding, in-place EEA / Berlekamp-Massey, low-ancilla
finite-field arithmetic, exact reversible synthesis bounds, or quantum circuit
compilation with concrete gate counts.

## Anti-rediscovery pre-check (done before any search)

Read `work/STATE_DIGEST.md`, `work/LIT_CACHE.md` rows 33/35/70-90, the §1
verdict table (rows 1-90), `work/recon/mcp_alerts.md` (checked_topics 0) and
`work/recon/mcp_paper_cache.md` (0 cached papers). Rows 33 (2510.10967 Khattar),
35 (2610.22367 Gu BM), and 86 (the eight 2612.09-10 papers incl. 2612.15372)
are **already closed** — not re-read. `arxiv.list_watches` returns **no watches**
and `check_alerts` returns no alerts (the §5 watch table in LIT_CACHE is stale).

## Source coverage / why the date window is what it is

- **arXiv MCP** (`search_papers`, `get_abstract`): the live index's newest paper
  is **2612.17341 @ 2026-12-10T18:59:51Z**. There are **no Dec 11-12 papers in
  the index at all** — `date_from=2026-12-11` returns 0 hits on every query.
  The freshest addressable window is therefore 2026-12-09..10, of which
  LIT_CACHE row 86 already swept 2612.14103-17296. The un-swept remainder is
  2612.17297-17341 plus a handful of Dec-9/10 IDs not in row 86.
- **Crossref / OpenAlex** (direct HTTP, `from-pub-date|from_publication_date
  =2026-12-11`): **0 on-lane hits**. OpenAlex count 0-2 per query and the two
  items returned are future-dated 2027 review/perspective records with no
  circuit number. Crossref ignores the from-date filter (returns 2028-2106
  junk), so it is not evidence. No journal version of a Dec-10 preprint exists
  yet.

## Triage ladder results (abstract -> get_abstract -> targeted read only if on-lane number)

No candidate reached the "targeted section read" step: none carried a number
applicable to any of the three fixed legs. Full abstracts were fetched for the
five closest; the numbers below are the *only* quantitative content and each is
shown against the scoring model (cost = gate-count x width; depth unscored;
gate set tops out at 3-qubit CCX/CCZ/CSWAP, no T gate).

| arXiv | exact title | number in abstract | why it does not apply |
|---|---|---|---|
| 2612.15209 | "Compact-Address SELECT Circuits on Lattices via Coordinate Factorization" | exact nearest-neighbor Clifford+T SELECT circuit depth `O(log log N)`, `O(N)` ancillary sites for N coordinate-type slots; `O(1)` depth with arbitrary exact 1q gates | Depth is **unscored**; Clifford+T T-count is not our Toffoli-like count; it is a **SELECT-address decode** for qubitized lattice-Hamiltonian walks, not our RS/GF(2^12) continuation decoder or our angle-loader table write. Three-axis mismatch. |
| 2612.16497 | "Extensive robust magic cost of controlled-Clifford gates" | single-copy and asymptotic `Θ(n)` T-count for controlled-Clifford on n targets at fixed small error | Magic/T-count, not Toffoli; our `.kmb` gate set has **no T gate**. Off-lane (same closure as rows 48-50). |
| 2612.17305 | "Universal local decoders for confined quantum LDPC codes" | average decoding time `E[t_dec]=O(n)`, worst-case `O(n)`; threshold via local inference | Decoding *time* and QEC threshold, **no gate/ancilla count**; CSS qLDPC local-inference decoder, not our compiled continued-fraction/Forney/BM decoder. Same closure as rows 30/46/53/116. |
| 2612.17210 | "A General Framework for Decoding Equivalences" | threshold-preservation conditions for code-deformation decoding equivalences | Framework/theory, **no gate count**; QEC code equivalences, not our number-theory decoder. Same closure. |
| 2612.15372 | "QC-optimal reversible circuits for n>=4 use at most one maximal Toffoli gate" | QC-optimal circuits use **0 maximal Toffolis for even functions, exactly 1 for odd** (n>=4); **no non-maximal Toffoli with >4 controls for n>=7** | **Already closed in LIT_CACHE row 86.** Structural bound on *quantum-cost-optimal* circuits; our objective is Toffoli-count x width on 3-qubit opcodes, and our loaders are table writes with 52,437 free classically-controlled ops. No new lever. |

**Topic-level negative results (zero papers, so no row per paper):**
- reversible Reed-Solomon / BCH **decoding**: 0 in the window (the one
  "Reed-Solomon" hit, 2612.16305 "Good Multiplicative Locally Testable Codes
  from Coset Complexes over Matrix Algebras", is an LTC construction, no decoder
  circuit and no gate count).
- in-place EEA / Berlekamp-Massey / continued-fraction: **0** hits
  (`"Berlekamp"` matches only 2612.16887 Eventown and 2612.16682 Hackenbush,
  both false positives on author/text).
- low-ancilla finite-field arithmetic with Toffoli counts: **0** hits; the 13
  "finite field" hits are coding-theory/physics/math, none a reversible
  arithmetic construction.
- exact reversible synthesis bounds: only the already-closed 2612.15372.
- compilation with concrete gate counts: the two hits above plus
  2612.15363 (wave-propagation, already row 86) and 2612.14542 (QNN
  activation, already row 84) — both already adjudicated off-lane.

## Batch verdict

**NEGATIVE.** The freshest arXiv window contains no reversible RS/BCH decoder,
no in-place EEA/BM construction, no low-ancilla GF arithmetic construction, and
no exact-synthesis bound with a number that transfers to the three fixed
verifiers. Every quantitative abstract in the window is off-lane on metric
(depth / T-count / decode time rather than Toffoli-count x width) or on
primitive (SELECT oracle / controlled-Clifford / QEC CSS decoder rather than
our continuation decoder and table loaders). Closed compactly in LIT_CACHE row
91. **Do not re-search these titles or these four queries next wake** — reopen
only when a Dec 11+ arXiv paper actually appears or a new mechanism is named.

# Need-driven search sweep — 2026-12-05 07:56 UTC

`harness/need_sweep.py` · **7 needs** (0 duplicates dropped)

Needs come from `work/harvest/NEEDS.tsv` (what the model itself registered) and from the live `H<nn>` entries in `work/RESEARCH_STATE.md` — not from a fixed keyword list.

## 1. [NEEDS.tsv] a DQI Reed-Solomon MBUC decoder circuit with a lower per-shot failure rate than 1e-5 at equal clean cost, from the public tonylica generator or from o
*why:* H22 — the ONLY real DQI lever. Every public file (6f292c66, 4b572141, b183c793, 6f78ecdd) draws from the same ~1e-5-per-

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_a-dqi-reed-solomon-mbuc-decoder-circuit-with-a-l.md (0 fresh arxiv hits, 22 kg datase

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py 'a DQI Reed-Solomon MBUC decoder circuit with a lower per-sho'`.

## 2. [NEEDS.tsv] the tonylica dqi generator sources: decoder stages, selector, stages.json for the 900-qubit MBUC decoder
*why:* H22 — need the editable generator to synthesise a lower-error decoder; the shipped .kmx.xz stages are compiled

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_the-tonylica-dqi-generator-sources-decoder-stage.md (0 fresh arxiv hits, 9 kg dataset

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py 'the tonylica dqi generator sources: decoder stages, selector'`.

## 3. [NEEDS.tsv] a public DQI circuit below 900 qubits or below 316000 Toffoli per shot for the Reed-Solomon MBUC decoder
*why:* The board gap to #4 is +0.31844 GM after v161 (33.62175 vs 33.94019) and +1.54624 GM to #1 (35.16799). The DQI ratio dom

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_a-public-dqi-circuit-below-900-qubits-or-below-3.md (0 fresh arxiv hits, 15 kg datase

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py 'a public DQI circuit below 900 qubits or below 316000 Toffol'`.

## 4. [NEEDS.tsv] a FeMoCo chemistry word table with lambda_eff below 46.865644 at T 12872 or fewer Toffoli per pass
*why:* Our v161 chemistry is lambda_eff 46.865644404544625 T 12,872 Q 405 = 244,340,458. goodpjw2008 v50 reached 244,309,440.86

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_a-femoco-chemistry-word-table-with-lambda-eff-be.md (0 fresh arxiv hits, 10 kg datase

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py 'a FeMoCo chemistry word table with lambda_eff below 46.86564'`.

## 5. [NEEDS.tsv] cold-rebuild the Q899 DQI decoder from jackvd's Apache-2.0 source: dqi-dual-moment-decoder, dqi_q899_public_logic_20261202/rebuild_waves.py with the e
*why:* H79 — worth +0.1284 GM, 40% of the +0.31844 gap to #4. The tape is NOT public (jackvd/quantum-ai-bests v270 is unlisted)

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_cold-rebuild-the-q899-dqi-decoder-from-jackvd-s-.md (0 fresh arxiv hits, 20 kg datase

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py "cold-rebuild the Q899 DQI decoder from jackvd's Apache-2.0 s"`.

## 6. [NEEDS.tsv] the e330 parent tape and the 21-chart reference selector for the Q899 rebuild
*why:* H79 — the two inputs the rebuild recipe requires; check both input digests as the recipe specifies.

**FAILED (rc=1):** [need_search] wrote /home/bandoc/Downloads/opencode/work/recon/need_search_the-e330-parent-tape-and-the-21-chart-reference-.md (0 fresh arxiv hits, 0 kg dataset

*A search that fails must say so. Re-run it by hand: `python3 harness/need_search.py 'the e330 parent tape and the 21-chart reference selector for'`.

## 7. [NEEDS.tsv] a FeMoCo THC factorization with rank below 9 or bases below 127 that still passes error_1 and error_2 at 20 mHa and E_gap at 3.914898
*why:* The ONLY unclosed chemistry lever: our T_total 12,872 contains a 6,422 heuristic part (outer 337 + inner 4,213 + givens 

**FOUND — 8 fresh hits (`/home/bandoc/Downloads/opencode/work/recon/need_search_a-femoco-thc-factorization-with-rank-below-9-or-.md`):**

* 2408.13687** — Quantum error correction below the surface code threshold
* Quantum error correction provides a path to reach practical quantum computing by combining multiple physical qubits into a logical qubit, where the logical error rate is suppressed exponentially as more qubits are added.
* 2011.03494** — Even more efficient quantum computations of chemistry through tensor hypercontraction
* We describe quantum circuits with only $\widetilde{\cal O}(N)$ Toffoli complexity that block encode the spectra of quantum chemistry Hamiltonians in a basis of $N$ arbitrary (e.g., molecular) orbitals. With ${\cal O}(λ/ 
* quant-ph/0612051** — A Quantum Logic of Down Below
* This chapter is offered as a contribution to the logic of down below. We attempt to demonstrate that the nature of human agency necessitates that there actually be such a logic. The ensuing sections develop the suggestio
* `manwithacat/vqcc-chemistry-negative-results` (, 8220249 B, 2026-12-03T17:21:04.427000)
* `matousakura/best-of-public-portfolio` (, 1569454 B, 2026-11-12T02:25:05.057000)

---

**1 needs answered · 0 nothing new · 6 failed.**

A need with no fresh hits is not a dead lane — it is a lane whose answer is already on disk. A need that FAILED is a sensor outage: fix the transport, do not conclude "nothing published".

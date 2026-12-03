# Need-driven search sweep — 2026-12-03 01:45 UTC

`harness/need_sweep.py` · **6 needs** (0 duplicates dropped)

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

**FOUND — 8 fresh hits (`/home/bandoc/Downloads/opencode/work/recon/need_search_a-public-dqi-circuit-below-900-qubits-or-below-3.md`):**

* 2607.13105** — Biased-Noise Quantum Reed-Solomon Codes and a Tornado Concatenation for Cat Qubits
* Dissipative cat qubits exponentially suppress one Pauli error channel with the mean photon number, leaving the conjugate bit-flip error as the dominant failure mode. This strong noise bias makes the full machinery of gen
* `manwithacat/vqcc-hedge-wizardry` (, 542182245 B, 2026-12-03T01:07:02.540000)
* `manwithacat/vqcc-apache-public-circuits` (, 10576312188 B, 2026-12-02T23:33:20.437000)
* `adisak/vqcc-dqi-failed-shot-audit-48-salts` (, 4517 B, 2026-12-02T06:38:42.870000)
* `manwithacat/vqcc-private-dqi-candidates` (, 62713041 B, 2026-12-01T05:05:47.200000)
* `asteriospanoras/qcc-circuit-atlas` (, 750457565 B, 2026-11-20T21:24:45.673000)
* `arizalfirdaus123/vqcc-tuned-circuit-portfolio` (, 55140255 B, 2026-11-18T09:15:39.150000)

## 4. [NEEDS.tsv] a FeMoCo chemistry word table with lambda_eff below 46.865644 at T 12872 or fewer Toffoli per pass
*why:* Our v161 chemistry is lambda_eff 46.865644404544625 T 12,872 Q 405 = 244,340,458. goodpjw2008 v50 reached 244,309,440.86

**FOUND — 8 fresh hits (`/home/bandoc/Downloads/opencode/work/recon/need_search_a-femoco-chemistry-word-table-with-lambda-eff-be.md`):**

* 2510.07223** — Multi-qubit Toffoli with exponentially fewer T gates
* Prior work of Beverland et al. has shown that any exact Clifford+$T$ implementation of the $n$-qubit Toffoli gate must use at least $n$ $T$ gates. Here we show how to get away with exponentially fewer $T$ gates, at the c
* 2410.00899** — Quantum schoolbook multiplication with fewer Toffoli gates
* This paper presents a method for constructing quantum circuits for schoolbook multiplication using controlled add-subtract circuits, asymptotically halving the Toffoli count compared to traditional controlled-adder-based
* 2004.05117** — A Jordan-Wigner gadget that reduces T count by more than 6x for quantum chemistry applications
* Quantum computers have the potential to be a profoundly transformative technology, particularly in the context of quantum chemistry. However, running a chemistry application that is demonstrably useful currently requires
* `dmitriigluzdov/vqcc-femoco-public-factorization` (, 388653853 B, 2026-11-07T12:26:12.307000)
* `ahmedberatozer/df-thc-group-compression-factorization` (, 89735330 B, 2026-10-26T15:31:57.537000)

## 5. [NEEDS.tsv] cold-rebuild the Q899 DQI decoder from jackvd's Apache-2.0 source: dqi-dual-moment-decoder, dqi_q899_public_logic_20261202/rebuild_waves.py with the e
*why:* H79 — worth +0.1284 GM, 40% of the +0.31844 gap to #4. The tape is NOT public (jackvd/quantum-ai-bests v270 is unlisted)

**FOUND — 8 fresh hits (`/home/bandoc/Downloads/opencode/work/recon/need_search_cold-rebuild-the-q899-dqi-decoder-from-jackvd-s-.md`):**

* 2605.16955** — From Constraint to Code: DQI-Kit -- A Software Framework for Decoded Quantum Interferometry
* Trying to solve hard optimisation problems with quantum techniques requires transformations of domain objectives and constraints into formats compatible with a chosen quantum algorithm. This often introduces inefficienci
* 2401.10902** — The lower energy consumption in cryptocurrency mining processes by SHA-256 Quantum circuit design used in hybrid computing domains
* Cryptocurrency mining processes always lead to a high energy consumption at considerably high production cost, which is nearly one-third of cryptocurrency (e.g. Bitcoin) price itself. As the core of mining process is bas
* 1603.09383** — Estimating the cost of generic quantum pre-image attacks on SHA-2 and SHA-3
* We investigate the cost of Grover's quantum search algorithm when used in the context of pre-image attacks on the SHA-2 and SHA-3 families of hash functions. Our cost model assumes that the attack is run on a surface cod
* `jackvd/dqi-dual-moment-decoder` (, 4567367 B, 2026-12-03T01:30:14.217000)
* `manwithacat/vqcc-hedge-wizardry` (, 542182245 B, 2026-12-03T01:07:02.540000)

## 6. [NEEDS.tsv] the e330 parent tape and the 21-chart reference selector for the Q899 rebuild
*why:* H79 — the two inputs the rebuild recipe requires; check both input digests as the recipe specifies.

**FOUND — 8 fresh hits (`/home/bandoc/Downloads/opencode/work/recon/need_search_the-e330-parent-tape-and-the-21-chart-reference-.md`):**

* 2607.05355** — Faithfulness to Refusal: A Causal Audit of Neuron Selectors
* Attribution scores increasingly identify which neuron rows of a language model matter for applications such as pruning, interpretability, and editing for safety, yet whether they identify causally important rows is rarel
* 2311.17249** — On Commutative Penalty Functions in Parent-Hamiltonian Constructions
* There are several known techniques to construct a Hamiltonian with an expected value that is minimized uniquely by a given quantum state. Common approaches include the parent Hamiltonian construction from matrix product 
* 1402.3449** — Quantum Pushdown Automata with a Garbage Tape
* Several kinds of quantum pushdown automaton models have been proposed, and their computational power is investigated intensively. However, for some quantum pushdown automaton models, it is not known whether quantum model
* 1104.3634** — Two-tape finite automata with quantum and classical states
* {\it Two-way finite automata with quantum and classical states} (2QCFA) were introduced by Ambainis and Watrous, and {\it two-way two-tape deterministic finite automata} (2TFA) were introduced by Rabin and Scott. In this

---

**4 needs answered · 0 nothing new · 2 failed.**

A need with no fresh hits is not a dead lane — it is a lane whose answer is already on disk. A need that FAILED is a sensor outage: fix the transport, do not conclude "nothing published".

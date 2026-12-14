# Reversible decoder synthesis — R7 recon, 2026-12-14

**Mandate.** Papers published **after 2026-12-10** on (a) reversible/in-place Reed–Solomon
decoding, (b) in-place EEA / Berlekamp–Massey circuits, (c) low-ancilla finite-field
arithmetic, (d) syndrome extraction with fewer Toffolis at ~900-qubit scale.
**Blocker:** an in-place RS decoder at `Q <= 865` and
`T <= 316115.87*(900/Q)^2` (= **342,215 T @ Q=865**, 332,914 T @ Q=877,
316,116 T @ Q=900), or a materially cheaper Q=900 decoder.
Gate/qubit/asymptotic/optimality number or it is not a result.

## Anti-rediscovery status (read first)

- `work/STATE_DIGEST.md` + `work/LIT_CACHE.md` read. **Rows 91, 100, 110 already closed
  this exact sweep** when the arXiv index ended at `2612.17341 @ 2026-12-10T18:59Z`:
  row 91 = "NEGATIVE — no on-lane number, batch closed" for reversible RS / in-place
  EEA+BM / low-ancilla GF; row 100 = 2026-12-11..13 window sweep, NEGATIVE; row 110 =
  five fresh Dec-11 papers, all off-lane. Those IDs were **not re-downloaded/re-read**.
- `work/recon/mcp_paper_cache.md`: **0 papers** downloaded; `work/recon/mcp_alerts.md`:
  **0 watches** — no paid-for local full texts to mine.
- **NEW this wake (the only thing that changed since rows 91/100/110):** arXiv has now
  ingested **2026-12-11**. Newest addressable paper `2612.19025` @ `2026-12-11T18:58:08Z`;
  a `date_from=2026-12-12` query over all categories returns **0 papers**. So the
  newly-addressable "after 2026-12-10" window is one partial day (Dec 11 until ~19:00Z).
  It was swept exhaustively below.

## Query log

All queries run 2026-12-14 ~08:14–08:40 UTC.

| channel | query | result |
|---|---|---|
| `need_search.py --arxiv -n 12` | `reversible in-place Reed-Solomon decoding quantum circuit Toffoli ancilla` | 4 hits, all pre-2026 (2501.16802, 2407.17966, 1904.01671, 1506.03777); OpenAlex/Crossref fallback |
| `need_search.py --arxiv -n 12` | `in-place Berlekamp-Massey Euclidean algorithm circuit reversible GF(2)` | 9 hits, all 2008–2023 generic reversible synthesis; no decoder |
| `need_search.py --arxiv -n 12` | `low-ancilla finite field arithmetic quantum circuit Toffoli GF(2^n) inversion` | 9 hits, newest 2609.28901 (Sep 2026, pre-window) |
| `need_search.py --arxiv -n 12` | `syndrome extraction fewer Toffolis 900 qubit Reed-Solomon decoder quantum` | 7 hits, all QEC syndrome-extraction 2021–2025 (rows 30/46/53/116 already closed) |
| arXiv MCP, `date_from=2026-12-11`, `sort_by=date` | `abs:"Reed-Solomon"`, `abs:"Berlekamp-Massey"`, `abs:"Euclidean algorithm" AND abs:quantum`, `abs:"finite field" AND abs:ancilla`, `abs:"decoded quantum interferometry"`, `abs:"syndrome extraction" AND abs:Toffoli`, `abs:"in-place" AND abs:decoder AND abs:quantum` | **0 / 0 / 0 / 0 / 0 / 0 / 0** |
| arXiv MCP, same window | `abs:Reed AND abs:Solomon` | 2: 2612.18372 (MRD coding theory), 2612.16305 (LTC, row 91) — no circuit number |
| arXiv MCP, same window | `abs:decoder AND abs:quantum` | 14: QEC/BP/neural decoders, no RS/GF circuit or gate count |
| arXiv MCP, `date_from=2026-12-12` | `quantum`, all categories | **0** — confirms index edge is Dec 11 |
| arXiv MCP, same window | `abs:Toffoli AND abs:field`, `abs:ancilla AND abs:GF`, `abs:Galois AND abs:circuit`, `abs:"Toffoli" AND abs:decoder` | **0 / 0 / 0 / 0** |
| arXiv MCP, same window | `abs:polynomial AND abs:quantum AND abs:circuit` | 6: IQP denoising, SU(2) QFT (row 110), surface-code XOR-SAT (row 110), QAOA, IQP, CFD QLSA — none on-lane |
| `lit_sources.search(..., date_from='2026-12-11', sources=('crossref',))` | 5 GF/RS/BM/DQI phrasings | 0 / 0 / 0 / 0 / 1 (off-lane PQFM preprint, no circuit) |
| `lit_sources.search(..., date_from='2026-12-11')` incl. OpenAlex | 5 phrasings | OpenAlex **429** on 4/5; one future-dated CRQC perspective DOI, off-lane |
| `langsearch.web_search`, `freshness=2026-12-11..2026-12-14` | 3 blocker phrasings | QEC-decoder hardware press + Nov-2026 Shor-sizing (2611.31585, already closed) + QFT-depth blog; **0 on-lane** |
| arXiv MCP `citation_graph` | 2510.10967, 2610.22367, 2504.18334 | **RATE_LIMITED** (Semantic Scholar quota) — not a negative graph; row 90 already records the same block |
| `arxiv.check_alerts` / `list_watches` via cache files | — | 0 watches, 0 alerts (unchanged from rows 91/100) |

## Triage of every after-2026-12-10 paper surfaced

None of these is a full-text read: each is an abstract/snippet triage and each failed
the "number on our lane" gate, so the correct verdict is **ABS / OFF-LANE** and no
download is warranted.

| id | published | title | on-lane number? | verdict |
|---|---|---|---|---|
| 2612.19025 | 12-11 18:58 | Multifractality meets Quantum Designs | no | OFF-LANE, condensed matter |
| 2612.19024 | 12-11 18:57 | Optimal bounds on permutation-invariant QECCs | "optimal bounds" are **code parameters**, not gate/ancilla counts | OFF-LANE |
| 2612.18969 | 12-11 18:31 | Photon-number fluctuations / capacity corrections | no circuit | OFF-LANE |
| 2612.18989 | 12-11 18:44 | Fidelity estimation of T-gate networks | Clifford+T; our gate set has no T | OFF-LANE |
| 2612.18372 | 12-11 11:37 | Random Puncturings of MRD Codes / GM-MRD | coding-theory conjecture, no decoder circuit | OFF-LANE |
| 2612.17800 | 12-11 00:24 | PanDEMonium: parallel perturbed BP decoders | classical wall-clock latency | OFF-LANE (row 116 family) |
| 2612.17727 | 12-10 22:03 | Efficient QFT over SU(2) | polylog **gate count in degree cutoff**; not GF(2^12)/RS | already row 110, off-lane |
| 2612.17631 | 12-10 20:23 | RNN decoders for surface codes on FPGA | hardware latency | OFF-LANE |
| 2612.17638 | 12-10 20:34 | XOR-SAT + BP for correlation surfaces | ZX/surface-code, no RS count | already row 110 |
| 2612.17305 | 12-10 18:54 | Universal local decoders for confined qLDPC | **`O(n)` decode time** (classical), CSS qLDPC | already row 91, off-lane |
| 2612.17210 | 12-10 17:59 | General framework for decoding equivalences | threshold theory, no gate count | already row 91 |
| 2612.17064 | 12-10 16:39 | Robust thermal topological order | no circuit | OFF-LANE |
| 2612.17014 / 16311 | 12-10 | Neural atom-loss / streaming qLDPC decoders | wall-clock + LER | already row 86 |
| 2612.16538 | 12-10 11:04 | Banana codes | code family, no compiled decoder | OFF-LANE |
| 2612.16305 | 12-10 08:04 | Multiplicative LTCs from coset complexes | LTC construction | already row 91 |
| 2612.16042 | 12-10 03:29 | Magic-based black hole decoder | complexity, no circuit | OFF-LANE |
| 2612.16714 / 17940 / 17060 / 18757 | 12-10/11 | CFD QLSA / IQP denoising / IQP BM / medical diffusion | no applicable count | OFF-LANE |

**Need-search hits (all pre-2026-12-10, therefore outside the mandate window, listed so
they are not re-read):** 2501.16802 (ancilla-free sublinear-depth adder — same family as
row 37), 2407.17966 (conditionally clean ancillae), 1904.01671 (generalized Toffoli with
arbitrary ancilla), 1506.03777 / 2302.06074 / 1501.04344 / 1412.2662 / 1110.2574 /
1003.1914 / 0801.0802 / quant-ph/0302002 / quant-ph/0207001 (generic reversible synthesis;
row 119's NP-hardness closure covers these), 2609.28901 (quantum Gaussian elimination over
general fields), 2603.12917 (optimal comparators/incrementers), 2501.16136 / 1209.6348 /
1209.5491 / quant-ph/0301163 / quant-ph/0512016 (GF arithmetic / binary-field inversion,
all pre-window, already priced by rows 26/35/115), 2510.07602 / 2502.14835 / 2411.12553 /
2407.00607 / 2403.10217 / 2310.12682 / 2102.01984 (QEC syndrome extraction / soft
decoders, rows 30/46/53/116).

## Best concrete numbers (all from the existing ledger — none is a new hit)

| source | number | why it misses the blocker |
|---|---|---|
| 2610.22367 (Gu, row 35) | **442,397 Toffoli / 1,837 q** | 2.04× too wide, ≥1.39× costlier than our 316,113 @ 900 |
| 2510.10967 (Khattar, row 33) | **5,717,729 Toffoli / 1,885 q** | 18.1× costlier, 2.09× wider |
| 2604.02311 (EEA over `F_p`, row 115) | `204·n²·log₂n + O(n²)` T; ≈**1.05e5 T at n=12** | prime field, not GF(2^12) modulus `0x1053`; 500× our 204-T inverse |
| 2504.18334 (Gauss–Jordan, row 36) | **46 gates / depth 39 / 30 q** at m=15, ℓ=2 | wrong decoder family and scale; no Toffoli accounting |
| public sub-900 DQI (row 90) | 877 q / 482,543 mean T = 1.436× our Q²T; 889 q / 384,003 = 1.176× | above break-even everywhere |

## Verdict

**NEGATIVE.** The Dec-11 arXiv ingest added **zero** on-lane papers: no reversible/in-place
RS decoder, no in-place EEA/BM circuit, no low-ancilla GF(2^12) arithmetic, and no
fewer-Toffoli syndrome-extraction construction with a gate/qubit/rate/bound number
applicable to `GF(2^12)`, m=4095, b=12, r=2016. The blocker at
`Q<=865 / T<=342,215` (or a materially cheaper Q=900 decoder) is **unchanged**.
Crossref/OpenAlex/langsearch contributed only off-lane or rate-limited noise; the
Semantic Scholar citation graph was quota-blocked, which is not evidence of absence.
Do **not** re-run queries 91/100/110/this file. Reopen only if arXiv ingests Dec 12+,
a Dec 11 paper with a real gate count appears, or a new mechanism (not a new phrasing)
is proposed.

Artifacts: `work/recon/need_search_*.md` (4 query digests), this file, LIT_CACHE row 111.

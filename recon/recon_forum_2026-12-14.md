# R6 forum recon — competition discussion AFTER 2026-12-13 17:00 UTC (2026-12-14)

Mandate: read ALL competition forum topics posted after 2026-12-13 17:00 UTC.
Corpus fixed from `work/recon/topics_seen.json` (198 topics total): exactly **3**
qualify by `postDate` — **767672** (17:34:57Z), **767674** (17:44:24Z),
**767806** (2026-12-14 06:47:28Z). Each has `comments: 0`, so the cached
first message IS the whole topic (no post-cutoff replies to fetch). Bodies read
from `work/recon/topics_cache/`; `work/recon/mcp_topics.md` reports 0 NEW /
0 un-adjudicated, and `work/harvest/TOPICS.tsv` is EMPTY — all 3 are already
in `TOPICS_ADOPTED.tsv` (rows stamped 2026-12-14 00:41:35 and 07:54:11), so
**no `topics_queue.py done` call is made** (would duplicate adopted rows).
Only this file is written; LIT_CACHE.md rows 100–110 were checked first — none
of the paper rows there re-log any number below (forum numbers are board/
component prices, already-closed findings are marked as such, not re-logged).

Verdict vocabulary: `CLOSED` = number already priced in STATE_DIGEST /
adopted-knowledge / prior recon; `NEGATIVE` = a real number that yields no
lever; `RULE-ONLY` = no circuit number. "Leg" = invsqrt / chem / DQI.

## LIT_CACHE-style verdict lines (exact numbers + leg applicability)

| topic | exact number(s) | claim | verdict | leg | x-ref (do not re-log) |
|---|---|---|---|---|---|
| 767672 | top score **36.02735** (Entangled Team); teams ≥35 = **6**, ≥34 = **28**, ≥33 = **2,294**, ≥32 = **2,363**; median **31.67924**; **4,762** teams (13 Dec 17:10 UTC) | observed board state | CLOSED (board context, no circuit) | all (score threshold) | prior recon_forum.md; STATE_DIGEST |
| 767672 | medal lines: gold ≤19 = **34.17439**, silver ≤238 = **33.63299**, bronze ≤476 = **33.63239**; **1** team within one DQI failure of silver | medal lines; tie-break = earlier submission | CLOSED (no mechanism) | all | ADOPTED 767390 (33.63239 v174) |
| 767672 | ties at frontier: **33.63300** ×3, **33.63299** ×59, **33.63287** ×72, **33.63281** ×67, **33.63243** ×3 | observed score plateaus | CLOSED (no mechanism) | all | prior recon_forum.md |
| 767672 | best public invsqrt `316ef8cfe664` = **60,125.51** @ **36 q** (was 60,125.53; −2.2 units in 2 steps) | re-verified frontier component | CLOSED — ours **60,127.7864**, gap ~1e-6; already in STATE_DIGEST | invsqrt | STATE_DIGEST row 18; LIT 5/34/64 |
| 767672 | best public DQI `de246c6aac93` = **3.0501×10^11** at zero failures @ **900 q** (v10 **3.050058**, v9 **3.050048**, prior **3.050122** ×10^11) | re-verified frontier component | CLOSED — ours ~**2.581×10^11** @ 900 q is cheaper; no byte advantage | DQI | STATE_DIGEST; LIT 33/35 |
| 767672 | same DQI file on LOCAL default-salt draw = **3.0760×10^11**, **0.85 %** above its zero-failure cost; **1 DQI failure = 0.153 %** of score; private board uses a different draw (zero public failures ⇒ no upside, only downside) | salt/private-board mechanism | CLOSED — confirms R pinned by bytes, no seed/salt/batch/byte lever; 1 failure ≈ −0.050 GM | DQI | STATE_DIGEST row 13; ADOPTED 767591/767674; prior recon_forum.md rows 28–29 |
| 767672 | best public chemistry `4aef9ea9c0e0` = **244,110,470.21** @ **405 q** (six weight refits, −143.2 units total: −77.5/−14.3/−10.2/−40.4/−0.83/−0.0053) | re-verified frontier component | CLOSED — new floor already adopted; ours **244,111,063.569**; same word table/loaders, no new construction | chem | ADOPTED 767672; STATE_DIGEST row 17; LIT 67/76 |
| 767672 | chemistry relay gain now **5.3×10⁻¹² %** (local prescreen), ~**1e-11 relative**, remaining margin ≈ **0.003** cost units, **1 loader Toffoli ≈ 38,000** cost units; public steps −372 (12 Dec 14:36) → −0.0053 (13 Dec 12:48), ~5 orders in 30 h | chemistry-floor analysis | CLOSED — converged at ~1e-11; further gain needs NEW words/loaders, not weights | chem | ADOPTED 767672; prior recon rows 34–40 (KKT/λ_eff floor) |
| 767672 | headroom: chem few %, DQI **0–2.65 %**, invsqrt ~**1.4 %**; leaders +7 % over public frontier ⇒ needs ~**19 %** one-task cut | headroom estimate | NEGATIVE — consistent with our +0.98849 GM gap; no lever | all | STATE_DIGEST; prior recon_forum.md bottom line |
| 767672 | Lavrentev "DQI Early Measurement & Qubit Reuse" v17–v20 = **87 fewer static Toffolis** than prior pick (stream diff); board outcome "a question of draws, not only Toffolis" | DQI window/early-measurement rewrite | NEGATIVE — concrete T cut but no better score or claimed bytes; draw-dependent | DQI | ADOPTED 767674; STATE_DIGEST row 13 (salt) |
| 767672 | longest-leader-prize window: Entangled Team led **1.7–1.8 days**, cutoff **20 Jan 23:59 UTC** of a **91-day** window | prize timing | OUT-OF-SCOPE (timing, no circuit) | all | — |
| 767674 | DQI: **1–2 value errors per 102,400 shots**; on one failing input **exactly 425 incorrect syndrome bits** and **zero dirty scratch qubits**, identical across decoder variants incl. the original parent decoder | salt/private-board + DQI failure | CLOSED — salt-specific failing inputs; confirms draw model; our DQI 0–1/102,400 already closed; 1–2 errors outweigh any T saving | DQI | ADOPTED 767674 (row 107); STATE_DIGEST row 20; prior recon rows 22/25/29 |
| 767674 | chemistry: best improvement **+1.47×10⁻⁷** in estimated overall score | incremental chemistry gain | CLOSED — noise level; chemistry-floor confirmed | chem | ADOPTED 767672; prior recon row 35 (1e-8 GM) |
| 767674 | DQI tried (no numbers, no bytes): GF(2) subspace projections, **rank-21 resynthesis**, scratch-qubit reuse, wider predicates, measurement-based uncomputation; InvSqrt rotation/phase-margin/decomposition; chem constrained coefficient refit/orthogonal rotations/effective-normalization tuning | "what I tried" | NEGATIVE — no measured (Q,T) or submitted bytes; rank-21 resynthesis is superseded-family | DQI/invsqrt/chem | prior recon row 19 (rank-173/x-family), LIT 16/18 |
| 767806 | rule sections **B.5, B.6, B.7, C.6, C.14(a)**; Apache-2.0 third-party KMB/KMX reuse with attribution + hash-pinned inputs | public-circuit reuse / originality / prize eligibility | RULE-ONLY — no circuit number; confirms our Apache-2.0 attribution discipline (all adopted components credited in V17x/V18x receipts) | all (process) | ADOPTED 767806; prior recon 767351 |

## Focus-topic resolution

- **salt/private-board mechanism:** no NEW lever. 767672 §4b and 767674 both
  reproduce the already-closed finding that the DQI draw is fixed by the file
  bytes + board salt: 3.0760e11 vs 3.0501e11 (0.85 %) on one file, one failure
  = 0.153 % / ≈ −0.050 GM, 425 identical wrong syndrome bits on a salt-specific
  failing input. STATE_DIGEST row 13 ("R is pinned … no seed/salt/batch/byte
  lever") is confirmed, not overturned.
- **public-circuit reuse rules:** 767806 is a question only (no host reply in
  this corpus), no number, no circuit. Closest host answer remains Addison
  Howard in 764973 (submissions subject to input licence terms). Already
  adopted as knowledge; no action.
- **33.63508–33.64 frontier claims:** **NEGATIVE within this corpus.** No topic
  after the cutoff contains any score in 33.63508–33.64. Highest observed is
  36.02735 (leader) and highest re-verified best-per-task GM is **33.63303**;
  the 33.63506 / 33.6350 figures live in our own KERNEL_WATCH (v184/v185
  variant predictions), not in the forum. Score plateaus at 33.63299/33.63287/
  33.63281 are tie clusters, not a frontier jump.
- **DQI window-rewrite / chemistry-floor analysis:** window-rewrite appears
  only as 767672's 87-fewer-static-Toffoli "Early Measurement & Qubit Reuse"
  variants (no better score, draw-dependent) and 767674's byte-less rank-21 /
  subspace / uncompute attempts — both NEGATIVE. Chemistry floor is confirmed
  at 244,110,470.21 with ~1e-11 relative residual and a 38,000-cost-unit price
  per loader Toffoli: converged, no weight lever (ADOPTED 767672).

## Bottom line — NEGATIVE on lever

Every concrete number in the three post-cutoff topics is either already closed
in STATE_DIGEST / adopted-knowledge / prior recon, or a verified negative with
no construction, or a rule-only post. Nothing spans the **+0.98849 GM** gap.
Best forum number is the salt-identification datum (425 identical wrong
syndrome bits on a salt-specific failing input, 1–2 errors/102,400 shots) — a
negative result that confirms the draw model, not a lead. The only gap-spanning
route remains an in-place RS decoder at Q≤865 / T≤~317k, which the forum does
not supply.

Queue: **0 pending** (`work/harvest/TOPICS.tsv` empty); all 3 topics already in
`TOPICS_ADOPTED.tsv` — **no adjudication performed** this wake (no new topics
appeared in the queue).

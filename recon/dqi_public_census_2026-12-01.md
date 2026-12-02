# The DQI public census — 166 public DQI circuits, ranked by the competition's own metric (2026-12-01)

**Source:** `manwithacat/vqcc-apache-public-circuits` (Apache-2.0, 10.5 GB), harvested this
wake; the selection rule is documented in `manwithacat/the-real-150k-was-the-friends-we-made`.
**Metric:** `dqi_zero_failure_cost = R(0 failed shots) × Q² × mean Toffolis` — i.e. the DQI
task cost *free of the draw's luck* (a failed shot raises `R` from 1.1912604648115832 to
1.1967314991687559, i.e. +0.46 % of the leg).

## The headline: the public DQI frontier IS our DQI

| sha12 | Q | zero-failure cost | author | released |
|---|---:|---:|---|---|
| `3fb3bafb43fe` | 900 | **305.022264877 B** | The Loose Goose | 2026-11-30 |
| **`6f292c66cf0b` (OURS)** | 900 | **305.024406163 B** | The Loose Goose | 2026-11-29 |
| `bdf9ad29dc76` | 900 | 305.025 B | 奶龙 | 2026-11-30 |
| `3bfc0146d522` | 900 | 305.028 B | goodpjw2008 | 2026-11-30 |
| `dbb2ada3a4da` | 900 | 305.030 B | Atakan Aldemir | 2026-11-24 |
| `6faebf1cc1f0` / `bb9223cf385f` | 900 | 305.033 B | Arsen Zakaryan / Ruijie Zhao666 | 11-24 / 11-25 |
| `6f78ecdd6360` | 900 | 305.034 B | goodpjw2008 | 2026-11-23 |
| `862ae48ffffb` | 900 | 305.034 B | Ertuğrul Özer | 2026-11-23 |
| `b183c793b6b7` | 900 | 305.035 B | LogicLab | 2026-11-25 |
| `4b5721411adc` | 900 | 305.042 B | Tony Li (Entangled Team) | 2026-11-21 |

**Adopting the single best public DQI (`3fb3bafb`) is worth 1,211,053 cost units =
+0.0000013 GM.** The public DQI frontier and our shipped DQI are the *same circuit* to
within 0.0007 %.

## The width lane is closed a second time, on public data

| sha12 | Q | zero-failure cost | author |
|---|---:|---:|---|
| `47480efbb7b9` | 890 | **309.314 B** | Ertuğrul Özer |
| `5291b30cf5a5` | 890 | 309.449 B | Leo Tang |
| `175a61e31f5a` | 890 | 309.449 B | Rithvik Redrouthu |
| `3c03fa53dd86` | 889 | **313.736 B** | Matt Liston |
| `c4cbeafd7b5c` | 901 | 332.484 B | Almond Labs |
| `0f3c9eb9c091` | 901 | 332.523 B | Ertuğrul Özer |
| `8e0837e5705f` | 901 | 332.637 B | Almond Labs |

At 890 q the Toffoli count grows **+3.56 %** while `Q²` shrinks only **2.3 %** ⇒ net
**+1.41 %**.  Four independent narrow public builds (890 q × 3, 889 q × 1) are all
worse than the 900 q frontier.  This agrees with our own earlier closure
(`work/tools/dqi_wire_liveness.py`: peak simultaneous live wires = **900**, the packing
floor) and with the ACC1 measurement (the 897 q SomeJoint build is 46 % worse on
`Q² × T`).  **⇒ the DQI width lever is closed by public measurement, not by one
experiment.**

## The stage budget of the public frontier (the map)

`structure/cards/*.json` carries a per-stage `stage_toffoli` breakdown for **137 of the
166** public DQI cards.  Mean over the 135 cards that carry every stage:

| stage | mean Toffolis | note |
|---|---:|---|
| `extract:reverse` | 98,311 | continued-fraction query products + divisions |
| `middle:reverse` | 67,624 | Forney quotient `X = N/D' mod D` (convert pair) |
| `extract:forward` | 63,830 | |
| `middle:forward` | 59,805 | |
| `synthesis:reverse` | 46,695 | locator D / evaluator N unrolling |
| `scan:forward` | 46,379 | evaluate at every field point (root test + phase) |
| `synthesis:forward` | 30,937 | |
| `prep` | 0 | classical bookkeeping, no Toffolis |

`structure/stage_status.json` carries the canonical stage ledger (read it before
attacking any stage):

| stage | status | the ledger's own words |
|---|---|---|
| `scan` | **closed-at-floor** | "Never changed in any public edit.  The D2 design study argues **11 Toffolis per point is the floor** for one degree-13 monomial root test (static model)." |
| `extract` | active | "Most-edited stage in recent public files; several scoped closures on holding or caching its words." |
| `middle` | active | "edited often; replacing the convert pair by a cheaper chain was **closed on price** (NR-0083, NR-0199)." |
| `synthesis` | active | "edited in bursts; design alternatives priced and closed in D2 (NR-0265, later qualified: **engineering inside stages kept paying**)." |
| `key_equation_other` | closed-scoped | Berlekamp–Massey line, superseded by the continued-fraction decoders. |
| `prep` | closed-scoped | "Classical bookkeeping, no Toffolis." |

**Our own card (`6f292c66`) has `no-reference` labels** — i.e. the *modern frontier has
no stage labels at all*, so the stage profile of the exact bytes we ship is still
unmeasured.  Labelling them is H62.

## Lineage of our bytes (from the card)

`6f292c66` ← `6f78ecdd` (goodpjw2008) ← … ← `4b572141` (Tony Li / Entangled Team), with
the public rewrites: goodpjw2008's eight zero-test cuts, evgendvorkin's CCZ→CZ, ozertuu's
deleted CCZ (**ten** gate rewrites in total), and The Loose Goose's additive-FFT selector
with three extra anchors.  The card's own `change_summary`: "zero-failure cost 3.050244e11
… **−0.005 %** vs 4b5721411adc; 96-draw expected cost 3.057787e11".

# A Q899 DQI decoder at 301.53B (0/0 errors) — the only public lever that reaches toward #4

2026-12-03 01:3x. `jackvd/dqi-dual-moment-decoder` (3.7 MB, Apache-2.0, version 9) is a
research archive of reversible DQI decoder work: source, generators, receipts and a ledger.
It is not a circuit — the tape is not in the dataset and `jackvd/quantum-ai-bests` (where the
ledger points for v270) is not publicly listed. What it IS is a **measured, published result
with cold-reproduction instructions**, and it is the only DQI result I have seen anywhere that
is better than what we ship.

## The numbers

| circuit | width | stock score | mean paid gates | errors (102,400 shots) |
|---|---|---|---|---|
| **Claude Q899 Gamma, receiver122 + 97-chart** | **899** | **301,530,267,549.80334** | 313,187.774551 | **0 value / 0 phase** |
| Q899 sampled 97-chart decoder | 899 | 301,537,396,083.3555 | 313,195.178682 | 0 / 0 |
| Q899 exact 65-chart decoder | 899 | 301,539,313,468.70416 | 313,197.170195 | 0 / 0 |
| Claude Q899 two-wave (native sha 710960df…) | 899 | 301,529,172,643.80 default | 313,187.146 | 0 / 0 |
| **ours, v161 = 4b572141** | **900** | **305,041,647,011.3978** | 316,131.2216 | 0 / 0 |

Priced on the exact reference cost (REF_DQI = 24,439,463,583,672.93):

    ours   ratio = 24,439,463,583,672.93 / 305,041,647,011.40 = 80.1184
    theirs ratio = 24,439,463,583,672.93 / 301,529,172,643.80 = 81.0370

    GM effect = (81.0370 / 80.1184)^(1/3) - 1 = +0.382 % of GM = **+0.1284 GM**

So the Q899 line is worth **+0.1284 GM**, which is **40 % of the +0.31844 GM gap to #4** —
and unlike the loader lane it needs no new search: the decoder exists, is measured, and is
reproducible from published source.

## Why it wins, mechanically

Two effects multiply: **one qubit narrower** (899 vs 900, and DQI cost is Q^2 * T, worth
+0.223 %) and **fewer mean paid gates** (313,187 vs 316,131, worth +0.93 %). The second
dominates and it comes from the chart/selector work, not from width.

## What it costs to get it

The tape is not public. The source is (Apache-2.0), with a cold-reproduction recipe in
`dqi_q899_public_logic_20261202/README.md`: rebuild the routed arithmetic parent and the
reference selector from the pinned source, check both input digests, extract the pinned A007
tree, compile the native coefficient planner, regenerate the modified selector, enforce the
80M-instruction limit at composition, then run the **unmodified official verifier** at
102,400 shots / batch 256 / log2-delta -128. The README states two parent paths produce
byte-identical complete tapes, so the rebuild is deterministic. This is a **BUILD, not a
PROBE** (the guard budget alone is 5-9 GB and the archive says a stock panel is minutes to
tens of minutes on one worker).

## The two lanes that together reach #4

| lane | value | status |
|---|---|---|
| **Q899 DQI decoder** (this finding) | **+0.1284 GM** | source public, tape must be cold-rebuilt, then officially verified |
| **the five hard chemistry loaders** (k=0,1,5,7,11, 193.5 CCX excess on the v161 words) | **+0.3367 GM** | needs a plan search strictly better than ThemBones C-4 on those five groups |
| **sum** | **+0.4651 GM** | ⇒ predicted GM 34.087, which is **above #4 (33.94019)** |

Neither lane alone is certain. Together they are the only priced route on the board that
clears the gap, and neither depends on a public release: the DQI lane is a rebuild of
published source, and the loader lane is original synthesis work on words we already hold.

## Caveats recorded before anyone spends a day

1. The 301.53B figures are **theirs**, from their repository verifier. Our own receipt for
   the same bytes must be produced with the unmodified Kaggle verifier at the default salt
   before any of this is claimed. Everything above is conditional on that check.
2. The ledger itself records the decoder family sharing **inherited low-weight directed
   failures** (36 directed cases at weights 0-17 return corrupted syndromes on the
   candidate). Those do not affect the stock score but they are a known defect, and the same
   defect may interact with the salt draw.
3. `jackvd` has exactly one public dataset, so nothing else in that lineage is adoptable
   without the rebuild.

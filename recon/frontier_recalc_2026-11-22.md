# Frontier arithmetic recalibration — 2026-11-22

## Why this note exists

The 2026-11-22 00:44 UTC state files claimed that, holding **v139's**
DQI and chemistry legs fixed, the four then-frontier rows implied inverse-sqrt
costs of `58,725.4560 / 59,010.8080 / 59,515.9632 / 59,613.3522`.
That list mixed the v139 chemistry leg with target rows from an earlier
leaderboard snapshot.  The last number is recognizable: `59,613.3522` was
already the target for the earlier **33.34845** leader with **v138's** legs.
The arithmetic is corrected below before it is used for a submission
decision.

A second leaderboard row appeared after that note: **Maciej Sypetkowski,
33.67349** (team id `17210537`, submission `2026-11-22 00:30:44.790000`).
It makes the correction operationally important rather than cosmetic.

## Exact score model and constants

The campaign uses the public score constants:

```text
REF_invsqrt  =  2,076,774.233715282
REF_dqi      = 24,439,463,583,672.93
REF_dfthcsos =  3,355,599,588.3155375

GM = (REF_invsqrt/cost_invsqrt
    * REF_dqi/cost_dqi
    * REF_dfthcsos/cost_dfthcsos)^(1/3)
```

For v139's exact measured legs:

```text
cost_invsqrt  =  60,955.32670759028
cost_dqi      = 305,041,647,011.3978   (0 value / 0 phase errors)
cost_dfthcsos = 251,692,077.714951

ratios = (34.070430688983213855041556057156776388674233179240,
          80.118448818760003430133385140370769447252171582965,
          13.332162135495806048217949943734337214664059028122)
GM     = 33.138810389582340442142847499106504035431325360107
```

This is the same GM as the v139 receipt; the extra digits here only remove
rounding ambiguity.

For a target row `G` with v139's DQI and chemistry held fixed, the implied
inverse-sqrt cost is computed without any approximation:

```text
r_invsqrt(G) = G^3 / (r_dqi * r_dfthcsos)
cost_invsqrt(G) = REF_invsqrt / r_invsqrt(G)
```

## Corrected inverse-sqrt targets

| board row | score | implied inverse-sqrt cost with v139's other legs |
|---|---:|---:|
| Maciej Sypetkowski | **33.67349** | **58,097.5763957674** |
| Schrödinger’s cat lived | 33.51568 | **58,922.1112987226** |
| Syed Asad Ali | 33.46157 | **59,208.4188970649** |
| codebeforework | 33.36663 | **59,715.2657305395** |
| Z³C¹oherence | 33.34845 | **59,812.9808089800** |

These replace the mixed-v138/v139 list in the state files.

## Corrected H24 operating points

The previously quoted H24 GMs (`60,114 -> 33.255613` and
`58,532 -> 33.552564`) were also computed with **v138's chemistry cost**
`252,534,924.8160521`, not v139's Leo-T7421 chemistry cost
`251,692,077.714951`.

With v139's actual DQI and chemistry legs:

| inverse-sqrt physical width / cost | recomputed GM | result against new #1 |
|---|---:|---|
| 38 q / 60,114 | **33.2926930155665** | -0.3807969844335 |
| 37 q / 58,532 | **33.5899750005569** | **-0.0835149994431** |

A 37 q build is still a large and worthwhile mechanism milestone, but the old
claim that it clears the current leader is no longer true.  With the current
public other legs, matching 33.67349 requires an inverse-sqrt cost no greater
than **58,097.5764**.  The nominal 37 q/58,532 build must therefore be
improved by another **434.4236 cost units (0.7424%)**, or paired with a
comparable improvement in DQI or chemistry.  A nominal 36 q allocation would
clear the threshold comfortably, but the exact 37 q physical allocation is
already a difficult prerequisite; it remains the first discriminating build.

## Consequence for release discipline

* v140's one-member Apache inverse-sqrt graft predicts
  **33.1388155155283337620293485875**, only
  **+0.0000051259460037620293485875** over v139.  The complete KMX difference
  is only `INFO_TAG "reroll:b"`; the measured inverse-sqrt improvement is a
  default-salt estimator fluctuation, not a semantic circuit improvement.
  It must not be represented as a mechanism breakthrough.
* The material frontier gap is now
  `33.67349 - 33.13881038958234 = 0.53467961041766` GM.
* Before another substantive submission, either a public exact-byte component
  beats v140, or H24 must yield a semantically exact allocation whose complete
  official receipt clears the corrected threshold.

## Evidence

* `work/receipts/V139_RECEIPT.json`
* `work/receipts/V139_MOAT_RECEIPT.json`
* `work/receipts/V139_LOCAL_CHEM_VERIFY.log`
* `work/sha_tables/sha_table_v139.txt`
* `work/sha_tables/sha_table_v140.txt`
* Kaggle public leaderboard snapshot read 2026-11-22 09:00 local
  (`Maciej Sypetkowski`, team id `17210537`, 33.67349).

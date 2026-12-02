# The ANGLE loader does not scale with the address count — a GF(2) rank theorem

**Date:** 2026-12-01 ~00:40 UTC
**Status:** H56's loader model **FALSIFIED before measurement**. H56 survives with a
different, larger and cleaner lever (heurT + Q), and the address-count lever is
capped at **+0.9 GM**.
**Artifact:** `work/tools/chem_loader_rank_bound.py` → `work/recon/chem_loader_rank.json`
**Supersedes:** §3 and §5 of `work/recon/chem_shape_forward_lane_2026-12-01.md`
(its "+8.65 GM" and "+1.99 GM" columns are wrong — see the CORRECTION appended there).

---

## 1. What H56 claimed

Rank depends only on `R·min(B,C)`; the parameter count on `R·B·C`; and the ANGLE
loader on the **address count** `76 + R·B`. So holding `R=9, C=46` (rank 414,
`tail = 3.506 mHa`) and pruning `B` should cut the loader with zero rank loss.
At our measured **2.7104 Toffolis/address**, `B=46` gives 490 addresses ⇒
`L = 1,325/pass` instead of 3,304 ⇒ chemistry 124.6e6 ⇒ **+8.65 GM**.

The claim has two halves. Half one (rank is unchanged) is **true and proven**.
Half two (the loader is linear in the address count) is **false**, and the next
section proves it.

## 2. The rank theorem

A dfthcsos loader computes each live output bit as

```
out_o(a) = (XOR of products)  XOR  (free GF(2) readout of the features)
```

with the address split `a = 16·bank + low` (1,219 rows = 77 banks × 16 low;
490 rows = 31 banks × 16 low) and each product

```
(u · features) & (v · features)
```

Every feature is one of: the constant 1, a single address bit, a function of the
**low** bits only, or a cached AND of two **bank**-linear forms (a function of
the bank bits only). Hence `u·f = A(bank) ⊕ α(low)` and `v·f = A'(bank) ⊕ α'(low)`,
so the product's value table `M[bank, low]` is

```
A·A'  ⊕  A·α'  ⊕  α·A'  ⊕  α·α'
```

an outer product of two bank vectors, two mixed outer products, and an outer
product of two low vectors. **Therefore `rank_GF(2)(M) ≤ 4` for every product.**

For an output with matrix rank `r_o`:

```
4 · (products)  ≥  Σ_o r_o        ⇒        products ≥ Σ_o r_o / 4
```

and the loader cost is `82 cached ANDs` (one per ancilla wire, fixed by the
128-qubit cap) `+ products`:

```
L  ≥  15 · (82 + Σ_o r_o / 4)      Toffolis per pass, for ANY plan
```

## 3. Measured on our shipped table

| table | `Σ_o rank` per loader | total rank | mean per output | products ≥ | floor/pass |
|---|---|---|---|---|---|
| 1,219 addr (77 banks) | 413…480 | **6,547** | 14.55 / 30 | 109 | **2,867** |
| 490 addr (31 banks) | 409…480 | **6,499** | 14.44 / 30 | 108 | **2,855** |
| 652 addr (41 banks) | 409…480 | 6,499 | 14.44 / 30 | 108 | 2,855 |
| 250 addr (16 banks) | 385…458 | 6,173 | 13.72 / 30 | 103 | 2,773 |

We ship **3,304/pass** with ~136 products, i.e. the public plan is within **25 %**
of the information-theoretic floor. There is almost nothing left in the loader.

## 4. Rank is invariant in the bank count

**77 banks → 31 banks changes the total rank by −0.73 %.** The rank is capped by
the 16 low values, so deleting banks cannot reduce it. Fewer addresses buy
**zero** products. The entire address-count lever is therefore

```
2 · (3,304 − 2,867) = 874 Toffolis of T  out of 13,108 = 6.7 %  ⇒  +0.9 GM
```

and that requires a plan **at the bound**, which does not exist in any harvest.

This is why the (6,127,69) same-parameter re-split is also dead: identical
parameters (52,578), identical `heurT` (6,500), `Q` 404 vs 405 ⇒ **+0.03 GM**.

## 5. Where the shape lever actually is: `heurT` + `Q`

With the loader held at our measured 3,304/pass (address-independent), the
`R·B·C` shrink still pays through the **official** `heuristic_costs`:

| B (R=9, C=46, brot=7) | params | Q | heurT | T | cost | × ours | ΔGM |
|---|---|---|---|---|---|---|---|
| 127 (shipped) | 52,578 | 405 | 6,500 | 13,108 | 249,036,492 | 1.0000 | 0 |
| 112 | 46,368 | 405 | 6,470 | 13,078 | 248,466,528 | 0.9977 | +0.025 |
| 96 | 39,744 | 405 | 6,024 | 12,632 | 239,993,055 | 0.9637 | +0.413 |
| 64 | 26,496 | 389 | 5,115 | 11,723 | 213,924,192 | 0.8590 | +1.732 |
| 48 | 19,872 | 386 | 4,656 | 11,264 | 203,963,042 | 0.8190 | +2.294 |
| **46** | **19,044** | **386** | **4,234** | **10,842** | **196,321,671** | **0.7883** | **+2.750** |

At the rank floor (2,867/pass) `B=46` is worth **+3.775 GM** instead of +2.750.

**Best shapes at `R·C = 414`, `L = 3,304`:** (12,35,35) +2.777, (11,38,38)
+2.770, **(9,46,46) +2.750**, (10,42,42) +2.745. `R ≥ 14` explodes `Q` to 622
⇒ −2.05, so the rank must stay at 414.

## 6. Break-even loader cost

```
L_crit(B=46) = 4,760 Toffolis/pass
```

We ship 3,304 and the floor is 2,867, so the win needs only a plan **at our
current rate** — not a better Toffoli/address ratio. Even a plan 44 % worse than
ours still breaks even. This kills the "the loader must be re-planned for 490
addresses" blocker from H56: the re-plan must merely **not degrade** the rate.

## 7. What this changes

1. **H56's predicted GM is +2.75, not +8.65** (at the shipped loader rate).
   The kernel ladder `112 → 96 → 64 → 48 → 46` is still the right experiment —
   it is the same prune — but its **success criterion moves**: the stage must
   emit a 490-address family priced at **< 4,760/pass**, not at 1,325.
2. **The address-count search is dead.** A faithful product search would have to
   beat 109 products/loader; the public plan is at 136 and no search code
   exists in any harvest. Not worth a GPU-hour.
3. **`work/tools/chem_loader_scaling.py` is retired.** Its greedy over
   single-feature-pair ANDs cannot represent the real plan (`(XOR of up to 13
   features) & (XOR of up to 13 features)`) and stalled at a 6,748-bit residual
   with 600 products on every address count — an artifact of the candidate
   pool, not a measurement.
4. **The corrected priority is the fit, not the compiler.** The only question
   left in H56 is whether the optimiser can hold ≤20 mHa at `B=46` (raw prune
   lands at 2,691.6 mHa ⇒ a 135× recovery).

## 8. The shape lane is now closed at its optimum: **+2.801 GM**

Scan of **14,886 shapes** with `R·min(B,C) ≥ 414` (the proven rank floor), `R·B·C ≤ 52,578`
(no more parameters than we ship) and `76 + R·B ≤ 1,219` (no more addresses),
priced with the official `heuristic_costs` at `brot=7` and `L = 3,304/pass`:

| shape | params | addr | Q | heurT | cost | ΔGM |
|---|---|---|---|---|---|---|
| **(13,33,32)** | 13,728 | 505 | 386 | 4,188 | 195,488,725 | **+2.801** |
| (13,34,32) | 14,144 | 518 | 386 | 4,192 | 195,561,155 | +2.797 |
| (14,33,30) | 13,860 | 538 | 386 | 4,202 | 195,742,231 | +2.785 |
| (12,35,35) | 14,700 | 496 | 386 | 4,210 | 195,887,091 | +2.777 |
| **(9,46,46)** | 19,044 | 490 | 386 | 4,234 | 196,321,671 | **+2.750** |
| (9,127,46) shipped | 52,578 | 1,219 | 405 | 6,500 | 249,036,492 | 0 |

**Read:** the entire shape lane is worth **+2.80 GM** and the best shape is only
**+0.05 GM** above (9,46,46).  Since (9,46,46) needs **no rank construction**
(pure prune at fixed `R=9, C=46`, rank already 414) while every better shape
needs `R` raised from 9 — and the split probe shows `R>9` does not even reach the
rank cap (387/420 at (10,42,42), 354/420 at (12,35,35)) — **(9,46,46) is the
correct target and no further shape search is warranted.**

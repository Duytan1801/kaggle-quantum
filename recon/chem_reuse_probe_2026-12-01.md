# Chemistry loader "reuse" probe — the static construction cannot express the group-start loaders (2026-12-01)

**Tool:** `work/tools/chem_reuse_probe.py` (new this wake).
**Verdict: KILL for the *reuse* variant; the general search variant stays open.**

## The question

Four of the fifteen chemistry loaders (k1, k5, k7, k11) are built by the
*sliding-window* construction `build_window` and cost **240 Toffolis** each
(144 cached ANDs + 96 products).  The other ten are built by the *static*
construction `build_loader` and cost **205–213** (82 cached ANDs + 123–131
products).  If a static plan existed for the four window loaders, each would
drop by ~27–30 Toffolis ⇒ **−108 per pass** ⇒ `T = 2L + 6500` drops by 216 ⇒
the chemistry cost drops ≈1.84 % ⇒ **+0.205 GM with the npz untouched**.

## Why the old probe had to be thrown away first

`work/tools/chem_h48.py` answered "0 products, 35/35 uncovered" for k11 with
its own feature space and "0 products" for all four window loaders with the
wired 82-AND space.  **The control killed it:** `chem_h48.py tree 2 2` —
loader k=2 is a *static* loader with a published 131-product plan — also
reported "0 products, 30/35 uncovered".  Root cause: `chem_h48.py` enumerates
only **pairwise basis** ANDs `f_a AND f_b` and tests whether a *single* one's
image mod F lies in the residual space W; real plans use **general** products
`u AND v` with u,v arbitrary GF(2) combinations of F, whose images are linear
*combinations* of the pairwise images and can land in W even when no single
pairwise image does.  **All of `chem_h48.py`'s negatives are void.**

## The probe that replaces it

A published static plan stores its products **explicitly** — two 99-bit masks
`(U[j], V[j])` per product, with product j = (XOR of the features in `U[j]`)
AND (XOR of the features in `V[j]`).  So no search is needed to ask the exact
question: *does a published static plan's product set span the target
loader's 30 output deltas mod F, and what is the smallest subset that does?*

### CONTROL (run first; the probe is void without it)

| source plan | \|F\| | products | self-check (plan reproduces its own deltas from U,V,M,R) |
|---|---:|---:|---|
| k=2 | 99 | 131 | **OK** |
| k=3 | 99 | 130 | **OK** |
| k=4 | 99 | 130 | **OK** |
| k=6 | 99 | 131 | **OK** |
| k=8 | 99 | 123 | **OK** |
| k=9 | 99 | 130 | **OK** |
| k=10 | 99 | 130 | **OK** |
| k=12 | 99 | 127 | **OK** |
| k=13 | 99 | 124 | **OK** |
| k=14 | 99 | 123 | **OK** |

All ten reproduce their own loader exactly ⇒ the tool's plan algebra is right.

### RESULT

For **every** target in {k1, k5, k7, k11} and **every** one of the ten
published static plans:

* `full-set-spans = no` — even **all** 123–131 products of a plan fail to span
  the target's residual space (dim W = 30 for all four targets);
* `greedy-subset = NONE` — no product's image reduces any residual, so no
  subset exists.

**⇒ KILL: the static construction cannot express the group-start targets by
reusing a published plan's product set.**  The plans are **batch-specific**:
the product set of a plan solves *that* batch and nothing else.  This is the
same table-specificity the literature read found for the loader plans
(`work/LIT_CACHE.md`, 2611.31158: "plans are table-specific ⇒ re-plan all 15
batches against ONE table").

**What this does NOT kill:** finding a *new* product set over the wired 82-AND
feature space for the four group-start batches.  That is the bilinear-rank
search H48 still asks for (add a rank-1 matrix `αβᵀ` that maximises the rank
gain of the joint span, sharing products across outputs).  The reuse variant
of that question — and the "just transplant plan k2" idea — is now closed.

## Pricing of the closed variant

Had it worked, four loaders × −27 Toffolis = −108/pass ⇒ T −216 ⇒ chemistry
cost 249,036,084 → ≈244,527,400 (−1.84 %) ⇒ GM 33.40535 → **≈33.610**
(+0.205).  The lane is worth +0.205 GM and it is now **one search away**
(the bilinear-rank greedy), not one plan away.

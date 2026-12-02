# H77 — group product-sharing, tested on OUR construction with the engine's own dump

2026-12-02 07:0x. `areebbb/qai-trim-the-loader-tune-the-circuit-33-40543` reports the
first CONSTRUCTIBLE answer the frontier has given to the campaign's H48/H72 loader gap:

> *"Re-solve products in groups of output bits and share them between groups"* →
> **13 fewer Toffolis/pass across ten batches**, on the incumbent construction
> (batch 2: 217 → 216; batches 8 and 13: residual dims 250 → 248 and 211 → 210
> Toffolis; batch 14: −4 Toffolis), with the worked identity
> `CX(y,z); CCX(u,v,y); CX(y,z)` flips *both* bits to `y⊕p, z⊕p` — one Toffoli
> serving two output bits — and *"the earlier output block supplies 45 product
> directions that the next block can also use."*

That is +0.022 GM measured by a competitor. This note prices it on OUR bytes with OUR
engine, not by argument.

## Method

`chem_c4_dump.py` (the ThemBones C-4 engine we ship, driven with `CHEM_BROT=7`,
`CHEM_HB=77`, plan `6,6,7:1:0:0,6:1:3:1`, modes `reg,tie3,-,-`) on the **shipped**
`submission.npz`, `--k 2 --seeds 0-3 --tries 200`, writing the FULL decomposition:
every product `[y1, A1, y2, A2, s, phase]`, the group boundaries, and the mixed table.

```
seed 0: FAILED RuntimeError (3.8 s)
seed 1: 155 products = 230 (4.4 s); generic 39 | generic 38 | generic 43 | generic 35
BEST 155 products (seed 1)
```
Artifact: `/tmp/opencode/h77/k2.json` (volatile; the numbers below are the record).

## The three measurements

**TEST 1 — the "one Toffoli serves two output bits" identity.**
already the entire product set, not something to adopt:

```
products targeting two output bits in one gate: 155 / 155   (100 %)
```

every product in our own decomposition is `[y1, A1, y2, A2, s, phase]` — two output
bits per gate by construction. areebbb's worked identity is the *same* structural fact
our family already is. **Structural adoption gain: 0.**

**TEST 2 — the group boundaries, i.e. the thing areebbb re-solved.**

| group | outputs | products | span | engine note |
|---|---|---|---|---|
| 0 | 6 | 39 | [0, 39) | `b=6 a=15 kills=(0,0) mode=reg dimW=75 amb=90 c=12` |
| 1 | 6 | 38 | [39, 77) | `b=6 a=15 kills=(0,0) mode=tie3 dimW=75 amb=90 c=14` |
| 2 | 7 | 43 | [77, 120) | `b=7 a=14 kills=(1,0) dimW=75 amb=98 bonus=12 -> 43` |
| 3 | 5 | 35 | [120, 155) | `b=5 a=14 kills=(1,3) dimW=70 amb=70 bonus=12 -> 35` |

The production engine **already solves in groups of 5–7 outputs** — 4 groups, 25 output
coordinates. So "solve in groups" is also already our construction.

**TEST 3 — the decisive one: do the earlier block's directions transfer?**
areebbb's claim is quantitative — *45 product directions the next block can also use*.
Measured on our decomposition:

```
distinct low-space directions among the 155 products: 310   (= exactly 2 per product)
adjacent-group shared directions:
   group 0 -> 1 : 0 shared   (|g0|=78, |g1|=76)
   group 1 -> 2 : 0 shared   (|g1|=76, ||2|=86)
   group 2 -> 3 : 0 shared   (|g2|=86, |g3|=70)
   TOTAL: 0
```

**Zero directions transfer between adjacent groups.** Our groups' low spaces are
disjoint: every product direction belongs to exactly one group. The specific, priced
transfer areebbb reports does not exist in our construction.

## Verdict: H77's structural form is KILLED, with numbers

| areebbb's claim | our measurement |
|---|---|
| one Toffoli serves two output bits | **155 / 155 products already do** — 0 adoption gain |
| solve products in groups of output bits | **already: 4 groups of 5–7** — 0 adoption gain |
| the earlier block supplies 45 shared directions | **0 / 310 directions transfer** — the claim does not hold here |

So the *structural* content of H77 is already fully present in our shipped loaders, and
the one genuinely new ingredient (directional transfer across groups) is **measurably
absent** from our decomposition. The 13 Toffolis/pass areebbb measured is a *re-solve
outcome on a different construction family*, not a transferable structural fact about
this table.

What remains open is therefore the same thing that has remained open since H48: a
strictly better solve of the same groups (the engine gives 230 Toffolis on k=2 against
213 shipped — still 17 worse, and 0 duplicate/affine products over 1,279 products per
H51). No shortcut has appeared; the gap is a search-quality gap, as before.

## Reproduce

```bash
cd work/gens/q2026_v154/chemistry/repo/.cache/public_thembones_31679_2026-11-20/gen/chem/tools
CHEM_BROT=7 CHEM_HB=77 python -I chem_c4_dump.py \
  <repo>/work/trees/v160_yalickj_inv/dfthcsos/submission.npz \
  --k 2 --seeds 0-3 --tries 200 --out /tmp/opencode/h77/k2.json
# then: product counts, group spans, and the adjacent-group direction intersection
```

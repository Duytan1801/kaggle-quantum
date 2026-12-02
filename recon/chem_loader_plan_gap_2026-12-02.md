# The chemistry loader's 270 CCX, decomposed exactly — and why the "zero-risk re-emit" probe is dead

2026-12-02, wake 2026-12-02T02:4x. Closes the +0.20…0.24 GM probe opened 2026-12-01 04:1x
("re-emit the four sliding-window loaders with the static construction"). Re-states **H72**
as two measurable gaps instead of one.

## 0. Ground truth on the shipped bytes

Per-file CCX in `work/trees/v160_yalickj_inv/dfthcsos/angle_k_*.kmb`
(opcode `0x31`, read from column 1 of each `.kmb` with `work/tools/kmb_cols.py`):

| k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | total |
|---|---|--|--|--|--|--|--|--|--|--|--|--|--|--|--|--|
| CCX | **245** | **240** | 213 | 212 | 212 | **240** | 213 | **240** | 205 | 212 | 212 | **240** | 209 | 206 | 205 | **3,304** |

Five loaders (k0, k1, k5, k7, k11) cost **240–245**; the other ten cost **205–213**.
Splitting the total: 5 × 241 + 10 × 209.9 = 1,205 + 2,099 = 3,304. **The 5-file excess is 155 CCX.**

At the campaign exchange rate 1 CCX = 2 T = 0.0017 GM, the 155 CCX is **+0.2635 GM** and the
full −270 CCX target is +0.459 GM. So the 5-file excess is **57 % of the whole H72 gap**, and
it was the single cheapest-looking probe on the board.

## 1. The 5 expensive loaders are NOT harder in content

For each loader k, take its 5-word block `angle_words[:, 5k:5k+5]` (1,219 addresses × 5 words,
7 bits each) and count distinct patterns:

| k | distinct 5-tuples | distinct values per word column |
|---|---|---|
| 0 | 1,219 | 123 / 125 / 125 / 127 / 124 |
| 1 | 1,219 | 126 / 128 / 125 / 127 / 127 |
| 2 | 1,219 | 126 / 124 / 127 / 125 / 127 |
| 5 | 1,219 | 128 / 123 / 126 / 125 / 125 |
| 7 | 1,219 | 123 / 125 / 128 / 126 / 128 |
| 8 | 1,219 | 126 / 126 / 127 / 126 / 123 |
| 11 | 1,219 | 127 / 125 / 126 / 124 / 124 |
| 14 | 1,219 | 128 / 124 / 128 / 114 / 126 |

**Every loader is injective over the 1,219 addresses and every column has 114–128 distinct
values.** There is no content statistic that separates the 240-CCX group from the 205–213
group. So the excess is **not** forced by the target table; it is a property of the plan /
construction the builder chose.

## 2. The only loader engine we own is worse, and cannot close the 5 hard ones

Engine: team ThemBones' Apache-2.0 `chem/tools/chem_c4_build.py` (placed-kill + TieKill
C-4 closure + `core.emit`), driven through `work/tools/chem_loader_synth.py::patched_engine`
(the four asserted substitutions), `CHEM_BROT=7`, `CHEM_HB=77`, default plan
`6,6,7:1:0:0,6:1:3:1`, default modes `reg,tie3,-,-`.

| k | engine products | engine Toffolis | shipped | delta |
|---|---|---|---|---|
| 2 | 155 | **229** | 213 | **+16 worse** |
| 3 | 155 | **229** | 212 | **+17 worse** |
| 0, 1, 5, 7, 11 | — | **no closing solve** | 240–245 | **cannot build** |

Try budget is not the issue: at `--tries 4000` × seeds {0, 1} the five hard loaders failed
**10 / 10**, each on a *different* generic group index (25, 26, 27, 28, 29 depending on seed).
A closure that moves to a different group as the seed changes and still never closes is a
structural property of those groups, not a search-budget artefact.

## 3. The 270 CCX, decomposed

The engine's own log gives the fixed overhead: 229 Toffolis for 155 products ⇒ **74
non-product Toffolis per loader** (cache/decode).

⇒ the shipped k=2 loader at 213 CCX implies **213 − 74 ≈ 139 products**, i.e. the shipped plan
uses **~16 fewer products (10.3 %) than the best our engine finds on the same target**.

That splits H72's −270 CCX cleanly:

| component | CCX | T | GM |
|---|---|---|---|
| bring the 5 hard loaders to the 205–213 sibling level (1,205 → ~1,050) | 155 | 310 | +0.2635 |
| close the 10.3 % plan-quality gap on all 15 (3,304 → ~3,189) | 115 | 230 | +0.1955 |
| **H72 target** | **270** | **540** | **+0.4590** |

Both components need the same missing capability: **a plan search strictly better than
ThemBones' C-4 closure** — i.e. a lower-rank bilinear factorisation (**H48**), or a
construction that closes the groups on which C-4 has no solve at all.

## 4. Verdict

**CLOSED: "re-emit the 5 expensive loaders with the static construction" (+0.20…0.24 GM).**
It was priced as zero-risk because it "only" changed the emitter. It is not reachable: the
emitter we own is 16–17 CCX *worse* on the loaders it can close and closes **0 of 5** of the
loaders that actually carry the excess, at 4,000 tries × 2 seeds. The 240-CCX construction
is a fallback for groups the closure cannot solve, not a free choice.

**H72 stays OPEN and capability-blocked**, now with two exact sub-targets (155 CCX hard-group
closures, 115 CCX plan-quality) instead of a single −270 CCX number. H48 (lower-rank bilinear
factorisation) is the only lane that addresses either.

## 5. Reproduction

```
work/toolchain/venv/bin/python work/tools/chem_loader_synth.py \
  --table work/trees/v160_yalickj_inv/dfthcsos/submission.npz --out /tmp/opencode/c4 --tries 400
```
and the per-k sweep used here:
`patched_engine()`, `CHEM_BROT=7`, `CHEM_HB=ceil(1219/16)=77`,
`python -I tb_build8.py <table> --k K --seed S --tries N --emit DIR`.
CCX per shipped file: `kmb_cols.Kmb(f).read_col(1)` → count `0x31`.

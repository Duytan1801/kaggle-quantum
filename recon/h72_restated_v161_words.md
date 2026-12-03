# H72 restated on the v161 words — the ONE lane that still spans the gap to #4

2026-12-03 00:3x. After adopting v161 (ref 59275441, +0.21637 GM) the campaign sits at
predicted GM **33.62175** against a #4 of **33.94019** — a gap of **+0.31844 GM**. This note
censuss the NEW chemistry loaders and prices the remaining lever on them.

## The new loader census (read off the shipped bytes)

`work/trees/v161_aaronflouro_3362172/dfthcsos/angle_k_*.kmb`, opcode column 1:

| k | CCX | | k | CCX | | k | CCX |
|---|---|---|---|---|---|---|---|
| 0 | **245** | | 5 | **240** | | 10 | 199 |
| 1 | **240** | | 6 | 205 | | 11 | **239** |
| 2 | 205 | | 7 | **240** | | 12 | 205 |
| 3 | 200 | | 8 | 205 | | 13 | 199 |
| 4 | 205 | | 9 | 199 | | 14 | 199 |

**3,225 CCX/pass** (was 3,304 on the v160 words), angles_toffoli 6,450, heuristic 6,422,
T_total **12,872** (was 13,108), lambda_eff 46.865644404544625, Q 405.

## The split, and why it got BETTER for us

| | v160 words | v161 words |
|---|---|---|
| the 5 expensive loaders (k=0,1,5,7,11) | 1,205 CCX (245/240/240/240/240) | **1,204 CCX (245/240/240/240/239)** |
| the 10 cheap siblings | 205–213, mean 209.9 | **199–205, mean 202.1** |
| **excess over the cheap mean** | **155.5 CCX** | **193.5 CCX** |

The new word table made the *cheap* loaders cheaper (mean 209.9 -> 202.1) while the five
expensive ones stayed put. **So adopting the better table INCREASED the H72 opportunity by
38 CCX**, because the same five groups are now further above their siblings.

## What it is worth, on the new receipt

Exchange rate derived from the v161 receipt (lambda_eff 46.865644404544625, T 12,872, Q 405;
the GM is the cube root of a cost ratio, so this is exact, not linear):

| target | T removed | GM |
|---|---|---|
| 1 loader CCX | 2 | **+0.001742** |
| the 193.5-CCX excess of the 5 expensive loaders over the 202.1 sibling mean | 387 | **+0.3367** |
| the full 358 CCX to the 2,867 rank-theorem floor | 716 | **+0.6476** |
| **the gap to #4** | — | **+0.31844** |

**The 193.5-CCX sub-target alone spans the gap.** No other lane on the board has a target
that does: the public pool's ceiling is 33.62285 (+0.0011 GM above us), so the gap to #4 is
not reachable by adoption at all.

## The blocker is unchanged and now precisely named

The five groups are the same family we already measured (H72/H73 note): our own engine
(ThemBones C-4, driven at our shape) closes the cheap loaders at **230 CCX — 16-17 WORSE than
the 199-205 now shipped** — and **fails to close any of the five** (0/5 at 4,000 tries x 2
seeds, each failing at a different generic group index). So the target is not "re-emit with
our emitter"; it is a plan search strictly better than C-4 on those five groups.

Two structural routes are now closed with numbers (H76 zero-amplitude words: 0/17,066
vanishing transitions on our table; H77 group product-sharing: 0/310 directions transfer), and
two public shortcuts are closed by the frontier's own audits (rank C=45 infeasible for the v50
words; the weight refit is a KKT point for the v50 words). The rank and refit closures were
measured on the OLD words — **re-testing rank C on the v161 words is a cheap, unclosed PROBE**,
because the words changed and the feasible set moves with them.

## Cheapest next tests, in order

1. **Re-test the rank budget C on the v161 words** (`W` shape (9,127,46) -> try 45). jinusun
   found error_2 0.02035 > 0.020 on the v50 words; the v161 words are a different table, so
   the bound must be re-measured. Worth +0.066 LB if it opens (zero circuit risk).
2. **Census the five expensive loaders' product decompositions on the v161 words**
   (`chem_c4_dump.py --k 0/1/5/7/11`) and check whether any product direction from the ten
   cheap siblings' plans can serve them — the cross-group transfer H77 measured as 0/310 on
   the v160 words, and the words have changed.
3. **Re-run the plan search on the five groups at high tries with the new words**; the failure
   mode was structural (a different group each seed), so this is the long shot.

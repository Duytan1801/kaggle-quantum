# CALIBRATION LOG — predicted vs actual (OpenAI deep-research weakness remedy)
# Format: date | submission | predicted GM (model + assumptions) | actual | error
2026-11-16 | v121 (58409216) | 28.06406 (predicted from local receipts) | 28.06404 | -2e-5
2026-11-16 | v122 (58411160) | 28.09092 | 28.09090 | -2e-5
2026-11-18 | v131 (58487983) | 28.18084 clean (P(clean)≈0.54; 1-err case 28.1378) | 28.18084 | 0
2026-11-19 | v132 (58539070) | 28.23163 (atlas receipt + our own 3-leg official verifiers, all exact) | PENDING | —
# Calibration summary: GM point-predictions exact to <1e-4 when receipts are local;
# distributional calls (clean-draw probability) so far 1/1 correct.

## 2026-11-19 — CALIBRATION CORRECTION: the invsqrt width leverage was 2.8× understated

**Prediction (as recorded in the goal files before this correction):** "invsqrt ≈ +0.077 GM per
qubit dropped", derived with the wrong marginal formula.

**Actual (re-derived this wake from the authoritative constants):** maoxin123's public
notebook carries the reference values
`REF = {invsqrt: 2076774.233715, dqi: 24439463583672.93, dfthcsos: 3355599588.3155375}`
and `GM = (Π REF_i/cost_i)^(1/3)`. Our own row reproduces **exactly** from these:
costs `{invsqrt: 74560.90687312803, dqi: 346404203610.11, dfthcsos: 294642299.7630277}`
→ ratios `27.853393 × 70.551868 × 11.388723` → **GM 28.180837** (row = 28.18084 ✓).
The marginal value of a fractional cost cut in one leg is `dGM = GM/3 × d(cost)/cost`,
so one wire off a Q44 tree (a 2.2727% cost cut) is worth
`28.18084/3 × 0.022727 = +0.2135 GM`, and recomputed exactly at the frontier's costs
**+0.2168 GM**.

| width move | old (wrong) | actual | error factor |
|---|---|---|---|
| invsqrt −1 wire @Q44 | +0.077 | **+0.2168** | 2.8× understated |
| invsqrt −1 wire @Q46 | +0.077 | +0.2042 | 2.7× understated |
| DQI −1 wire @Q890 | +0.021 | +0.0211 | correct |
| DQI width → 840 | — | +1.1075 | n/a |

**Consequence:** the invsqrt width lane was de-prioritised because the goal text said a wire
was worth ~1/3 of a DQI wire; the truth is the opposite — **one invsqrt wire is worth TEN
DQI wires**. Any prior ranking that put DQI width above invsqrt width was inverted.
Corrected table is now in `work/GOALS.md`.

**Secondary calibration check — the atlas frontier tree:** predicted GM 28.23163 from the
atlas receipt's own verifier numbers; our own unchanged official verifiers on the exact
bytes reproduced all three legs to the last digit
(invsqrt 74,405.67238374705 · dqi 345,256,821,433.9815 · dfthcsos 294,642,170.565169),
so the local receipt and the moat-lab in-kernel receipt agree exactly.



## 2026-11-19 — v133 adoption and the chem J lever (prediction vs actual)

**v133 (public combo `ghazarosbarseghyan91/vqcc-combo-candidates`):** the publisher's notebook states
invsqrt 74,383.70, dqi 3.45257e11 (zero-error), chem 294,642,169.51, expected GM 28.2344.  OUR OWN runs of
the UNCHANGED official verifiers on the exact bytes:
invsqrt **74,383.69875786705** (200,540,928 shots, PASS, 44 q, 33 rotations, eps 2.005423596e-13,
worst err/tol 0.9994556024791729 at x=231) · dqi **345,256,821,433.9815** (102,400 shots, 0 value / 0 phase
errors) · chem **294,642,169.5116752** (PASS, lambda_eff 46.92156262935824, T 14,706, Q 427) ⇒
GM **28.23440992** (local) vs **28.234409967092166** (moat-lab in-kernel, kernel v50).  The two receipts
agree to 7 decimals; the published numbers were right to their precision.

**Chem J lever (H12) — PREDICTION FALSIFIED.**  marculera's design note claims fewer ANGLE circuits ⇒ fewer
Toffolis.  Measured with the official verifier on our own words:
| J | circuits | angles_toffoli | angles_qubits | Q_total | chem score | vs shipped |
|---|---|---|---|---|---|---|
| 4 (shipped) | 15 | **8,044** | 128 | 427 | **294,642,170.565** | — |
| 5 (marculera) | 15 | 9,864 | 119 | 427 | 331,106,793.88 | +12.4% |
| 6 (marculera) | 13 | 9,722 | 126 | 435 | 334,411,854.92 | +13.5% |
| 7 (marculera) | 11 | — | 133 | — | REJECTED (>128-qubit cap) | — |
| 8 (marculera) | 10 | — | 140 | — | REJECTED (>128-qubit cap) | — |
So a J step buys −1.4% T but costs +1.87% Q, and J≥7 is structurally impossible (the 128-qubit ANGLE cap).

**Leverage constants re-derived (chem leg, score = lambda_eff × T × Q, Q = 427):**
1 chem Toffoli = **+0.000640 GM**; 1 chem qubit = **+0.02204 GM**; chem lambda_eff −1e-7 ≈ +0.0000001 GM.
**invsqrt:** 1 unit of invsqrt cost = **+1.264e-4 GM**; 1 invsqrt Toffoli ≈ 55 cost units ≈ **+0.00695 GM**;
1 invsqrt wire at Q=44 = **+0.2168 GM** (unchanged).  **DQI:** 1 DQI Toffoli ≈ **+2.6e-5 GM**; 1 DQI wire
at Q=890 = +0.0211 GM (unchanged).  **v133's +0.00278 GM decomposes as:** invsqrt cost −21.97 → +0.002778,
chem cost −1.05 → +0.0000004.

**DQI salt fact (H16, CONFIRMED by source):** `verify_submission_dqi.py::_initial_seed(circuit_hash, salt)`
hashes the .kmb bytes; the draw is a property of the DQI circuit alone, not of the 18-file tree.  Same DQI
bytes ⇒ same draw ⇒ the board-clean v132/v133 DQI draw is preserved by any change to the other legs.

## 2026-11-21 — the 2-day frontier jump and v135 (prediction vs actual)

**Why we were 838th.**  The radar was alive but the *adjudicator* was not keeping
pace: 378 rows had been closed and then resurrected by the radar's flush bug
(fixed 2026-11-19), and between 11-19 10:34 and 11-21 01:39 the public board
moved 31.74002 -> 33.34845 and the public tree from 28.23441 to 33.07536.  Two
days of releases (ThemBones' three new circuits on 11-20, then three cheaper
files overnight) went unread.  **The lesson: the queue must be adjudicated every
wake, and a kernel's OUTPUT (submission.zip) is where the tree lives —
`kaggle kernels pull` never fetches it.**

**v133 prediction vs actual:** predicted 28.23441; the board scored
**28.23441** exactly (rank 838).  The verifier-dominated model is exact when the
bytes are exact.

**v135 (public best, adopted 2026-11-21):**
| leg | bytes | our own verifier run | ratio |
|---|---|---|---|
| invsqrt | d2148a7cd7a4d0a0 | PASS 60,955.32670759028 (200,540,928 shots, 37 q, 1406.3123 Toffolis, eps 1.888e-13, worst/tol 0.9994718 @252) | 34.070431 |
| dqi | 4b5721411adc239f | PASS 305,041,647,011.3978 (102,400 shots, **0 value / 0 phase**, 900 q, 316,131.22 T, rep 1.19126) | 80.118449 |
| dfthcsos | npz 6b9903dda33a + loader_k_2 046679fe | PASS 253,143,456.48793402 (405 q, T 13,322, lambda_eff 46.918298421794454) | 13.255723 |
Predicted **33.07535601** (local) = **33.07535601389506** (in-kernel), submitted
as ref 58645864.  **+4.84095 GM over v133.**

**Leverage at the v135 operating point:**
| move | GM | note |
|---|---|---|
| invsqrt -1 qubit @37 q | **+0.30** | 1/37 of the cost; the single biggest lever |
| invsqrt -1 Toffoli-eq | +0.0002 | 1/1647 of the cost |
| dqi -1 qubit @900 q | +0.00074 | cost is proportional to Q^2 (2/900 / 3) |
| dqi -1 Toffoli (of 316,131) | +0.0000011 | needs an algorithmic cut |
| chem -1 qubit @405 q | +0.00082 | cost is proportional to Q |
| chem -1 Toffoli (of 13,322) | +0.000025 | 1/13,322 / 3 |
| chem T -1 % | +0.0033 | the heuristic 6,500 is 51 % of T |

## 2026-11-21 — v135 scored exactly; v136 (multi-block chem splice) submitted

**v135 prediction vs actual.**  Predicted GM 33.07535601389506 from our own three
official-verifier runs; the board scored **33.07531** (33.075356... to the
displayed precision).  Exact, as for v133 (28.23441).  Rank after scoring: 25.

**v136 (boristown's multi-block DAG chemistry splice) — adopted and submitted.**
Public tree = the OUTPUT of `boristown/qcc-gap-3-residue-repair-and-c43-native-compiler`
(kernel outputs are where competitor trees live; `kernels pull` never fetches them).
invsqrt and dqi are byte-identical to v135; 8 of the 15 chemistry loaders change
(k = 2,3,4,8,9,10,12,13,14 from rupam2020 instead of rithvik, spliced only at
matching batch boundaries).

| leg | bytes | our own official run | ratio |
|---|---|---|---|
| invsqrt | d2148a7cd7a4d0a0 | PASS 60,955.32670759028 (200,540,928 shots, local + in-kernel) | 34.070431 |
| dqi | 4b5721411adc239f | PASS 305,041,647,011.3978 (102,400 shots, 0 value / 0 phase, in-kernel) | 80.118449 |
| dfthcsos | npz 6b9903dda33a + 15 loaders | PASS 252,573,399.16210923 (T 13,292, Q 405, lambda 46.918298421794454; local + in-kernel) | 13.285641 |

Predicted **33.10022097**, published receipt 33.100220972901965.  Submitted as
ref **58646682** (+0.02486 over v135).  Our local chem verifier reproduced the
public receipt to the last digit.

**The corrected leverage table (the old one was under-stated by the Q factor).**
At the v136 operating point (GM 33.10022):

| move | dGM | note |
|---|---:|---|
| invsqrt -1 qubit @37 q | **+0.2984** | cost = Q x T_eq |
| invsqrt -1 rotation (29.07 T = 7.27 T_eq) | +0.0487 | 33 rotations cost 959 T = 240 T_eq |
| invsqrt -1 Toffoli-equivalent | +0.00670 | |
| dqi -1 qubit @900 q | **+0.0245** | cost = R x Q^2 x T |
| dqi -1 Toffoli (of 316,131) | +0.0000349 | |
| chem -1 qubit @405 q | **+0.0272** | cost = lambda x T x Q |
| chem -1 Toffoli (of 13,292) | +0.00083 | |
| chem -1 % of T | **+0.110** | |
| chem -1 % of lambda_eff | +0.110 | lambda is at its floor (46.9183 vs 46.9160 best known) |

Gap to #1 (33.34845) = **0.24823**, which is worth any one of:
8.5 chem qubits OR 2.26 % chem T OR 300 chem Toffolis OR 10.1 DQI qubits OR
2.5 % DQI T OR 5.1 invsqrt rotations OR 37 invsqrt Toffolis OR 1 invsqrt qubit.

**H21 salt probe (CONFIRMED).**  The official DQI verifier at five salts on our
exact bytes: clean at the default salt and at salt-v135-d, **one value error at
salt-v135-a/b/c**.  Cost 305,041,647,011.4 -> 306,442,8xx,xxx (+0.459 %).
The per-shot failure probability of this decoder is ~1e-5, so
P(at least one failed shot at the unknown private salt) ~= 64 %, and the expected
private-board penalty is ~ -0.05 GM (bounded, not a zero).
See `work/recon/dqi_salt_probe_2026-11-21.md`.

## 2026-11-21 — v135 / v136 predictions vs actual, and the corrected leverage map

**v135 (ref 58645864):** predicted GM 33.07535601389506 (from our own three
official-verifier runs).  The board scored **33.07531** — exact to the 5
published decimals.  The verifier-dominated model is exact when the bytes are
exact; the 5th decimal is the board's rounding.

**v136 (ref 58646682):** boristown's multi-block chemistry splice, predicted
GM **33.100220972901965**; our own local chemistry run reproduced
252,573,399.16210923 exactly (T 13,292, Q 405, lambda 46.918298421794454) and
the in-kernel moat-lab v52 run agreed.  Board row at adoption time: 33.10018
(public best = 33.1002).

### CORRECTION — the leverage table in earlier notes was 33x too small per Toffoli

GM = (PROD REF_i / cost_i)^(1/3), and cost = Q * (Toffoli-equivalents).  So one
Toffoli removed changes the leg cost by Q/cost = 1/T_eq, and the GM moves by
GM/3 * 1/T_eq.  At the v136 operating point (GM 33.10022):

| move | GM delta (correct) |
|---|---:|
| invsqrt -1 qubit @37 q | **+0.2984** |
| invsqrt -1 rotation (29.07 T = 7.27 T_eq) | **+0.0487** |
| invsqrt -1 Toffoli-equivalent | **+0.00670** |
| invsqrt -1 T gate | +0.00168 |
| dqi -1 qubit @900 q (cost ~ Q^2 T) | **+0.0245** |
| dqi -1 failed-shot penalty (private board only) | up to **+0.0507** expected |
| dqi -1 Toffoli (of 316,131) | +0.0000349 |
| chem -1 qubit @405 q | **+0.0272** |
| chem -1 % of T | **+0.110** |
| chem -1 Toffoli (of 13,292) | +0.00083 |

The earlier notes quoted the *relative* fractions (1/37, 1/405, 2/900) instead
of the GM deltas, which made Toffoli-level moves look worthless.  They are not:
**37 invsqrt Toffolis = 1 invsqrt qubit = 8.5 chem qubits = 300 chem Toffolis
= 2.26 % of chem T = 10.1 DQI qubits = 2.5 % of DQI T.**

Gap to #1 (Z3C1oherence 33.34845) from 33.10022 = **0.24823**, i.e. ONE invsqrt
qubit, or 2.26 % of chem T, or 10.1 DQI qubits, or 5.1 invsqrt rotations.

### Salt probe (H21, CONFIRMED) — see work/recon/dqi_salt_probe_2026-11-21.md

Our DQI (4b572141) drew **1 value error** at 3 of 4 non-default salts.  The
verifier's repetition factor then costs +0.459 % of the DQI leg (-0.051 GM).
Per-shot failure probability ~1e-5, so P(at least one failure at the unknown
private salt) ~ 64 %.  Expected private-board penalty ~ **-0.05 GM**, bounded,
not a zero.

### v136 board row (2026-11-21 12:0x UTC) — prediction vs actual

| | predicted | actual board row | delta |
|---|---:|---:|---:|
| GM | 33.100220972901965 | **33.10018** | -0.00004 (board rounds to 5 decimals) |
| invsqrt | 60,955.3267 @37 q | 60,955.33 (local official run, 200,540,928 shots) | exact |
| dqi | 3.050416470113978e11 @900 q, 0 err | same bytes as v135 | exact |
| chem | 252,573,399.16210923 @405 q, lambda 46.918298421794454 | same | exact |

The prediction was right to the board's precision.  The rank is ~42 because
~40 teams independently published the same boristown tree family (33.10020).

### H26 (invsqrt angle refit) — predicted vs measured

Predicted: "a minimax refit of the 33 priced angles enlarges min_margin; +0.25 GM
needs a x256 margin factor, +0.5 GM needs x65,536."
Measured: the margin factor ceiling is **x16.98** (`min_margin <= min_x tol(x)
= tol(max_x) = 6.21e8 units`), and the LP found **no** improvement at all
(m = 36,584,657.8 = the current optimum).  The prediction was wrong on the
mechanism (the fit was already minimax-optimal) and wrong by 4x on the
ceiling (+0.13 GM, not +0.25).  Lesson: before promising a margin-driven GM
gain, compute the tolerance ceiling `min_x tol(x)` — it bounds the whole lane.

### H25 (extra salt-invariant basis function) — predicted vs measured

**Prediction:** one additional priced `Z_POW` on a scratch wire could enlarge
the phase span. The pre-registered break-even was a margin improvement
greater than **x2.96**, because the added rotation costs about 268 score
units.

**Measured:** the complete legal catalogue contained 495 wire/position
occurrences, 104 distinct functions, and zero mismatches across six
independent HMR outcome streams (four random, all-zero, all-one). The exact
all-input Chebyshev LP for every candidate produced a best margin of
39,585,698.8 versus 36,584,657.8: only **x1.0820**, a factor 2.74 short of
break-even. The best one-rotation circuit scores **61,210.8541**, versus
**60,955.3267** for the baseline, so it is **255.5274 cost units worse**.

**Verdict:** H25 is killed. The prediction overestimated the incremental
phase-span value of a legal scratch-wire basis function by more than 2.7x in
the decisive ratio. The complete catalogue had to be enumerated before this
could be rejected; a sampled search would not have been sufficient evidence.

### Public-release sweep — predicted vs actual

**Prediction:** the two new 37 q kernel releases might contain a better DQI
or chemistry splice, and the Apache catalog's 7,930 files might expose a
width-reduced component hidden outside the release radar.

**Measured:** both 37 q kernel outputs are component-byte-identical to v136
on all 18 files; the older ThomasG tree is worse on every leg; and all 660
scored Apache rows have zero invsqrt, DQI, or chemistry component cheaper
than v136. Actual release-lane gain: **0 GM**. No slot was spent. This is a
successful negative calibration: advertised width labels were not treated as
evidence without component-byte and measured-cost checks.

## 2026-11-22 — v137 through v144 predictions vs actual

| release | predicted GM | board row | displayed error |
|---|---:|---:|---:|
| v137, ref `58658870` | 33.10189299494091 | **33.10185** | -0.000043 (board rounds to 5 decimals) |
| v138, ref `58659698` | 33.10190185550799 | **33.10186** | -0.000042 (board rounds to 5 decimals) |
| v139, ref `58694635` | 33.13881038958233 | **33.13877** | -0.00004039 |
| v140, ref `58697756` | 33.1388155155283337620293485875 | **33.13876** | -0.00005552 |
| v142, ref `58704506` | 33.138896964186566120113950746488050643547143089038 | **33.13885** | -0.00004696 |
| v143, ref `58711337` | 33.1439220823404781609380739820350565305934107352740789700917 | **33.14388** | -0.00004208 |
| v144, ref pending | 33.1439847224675759169083408104802578161029519713326461544372 | PENDING | — |

The v137/v138 predictions came from exact local official-verifier receipts
and again matched the board's five-decimal row.  v139 was the first prediction
in this cycle with a chemistry-only mechanism move: Leo Tang's T7421 tree
changes the chemistry table to `b3683e07` and replaces the loader family,
while invsqrt `d2148a7c` and DQI `4b572141` remain byte-identical.

v139's predicted legs are:

| leg | exact official-verifier result | ratio |
|---|---:|---:|
| invsqrt | 60,955.32670759028 | 34.070430688983215 |
| DQI | 305,041,647,011.3978, 0 value / 0 phase errors | 80.11844881876 |
| dfthcsos | 251,692,077.714951, T=13,244, Q=405 | 13.332162135495805 |

The local unchanged chemistry verifier and moat-lab v53's unchanged in-kernel
verifier agree exactly.  The runner-up Areeb tree predicts 33.138735205848945
at chemistry cost 251,693,790.80323407; Leo is better by 1,713.08828307 cost
units and therefore **+0.0000751837 GM** in predicted composite score.
This is a useful calibration: a very small chemistry-cost margin can decide
between two public releases, but it is too small to survive the board's
five-decimal display or any private-salt perturbation by itself.

v142 then established the new scored best at **33.13885**.  v143 replaced
only the inverse-square-root member with varianceofx's certified three-T
phase compiler (60,927.57739905387 at 37 q), predicting
**33.1439220823404781609380739820350565305934107352740789700917** and
scoring **33.14388**, a new best.  The displayed error of -0.00004208 is
consistent with the -0.00004039 to -0.00005552 errors on the preceding
same-cycle rows; predictions from exact local receipts therefore remain
systematically useful at the five-decimal board precision but should not be
presented as exact public-score matches.

v144 changes only Leo Tang's chemistry factorization NPZ to
`fd02c7f730b024a1`; the unchanged local official chemistry verifier PASSes
at **251,688,794.86073643**, 1,427.03520632 cost units below v143's
251,690,221.89594275.  With the same inverse-square-root and DQI bytes, the
predicted gain is **+0.0000626401270977559702668284452012855095412360585671843455
GM**.  This is a real but deliberately small release gain; it must not be
inflated by presenting the board's five-decimal display as an exact score.

v144 scored **33.14394** on the public board (ref `58713892`), against the
exact-receipt prediction **33.1439847224675759169083408104802578161029519713326461544372**
— a displayed error of **-0.00004472**, inside the established
-0.00004039 to -0.00005552 public-salt band.  It remains the current scored
best.

v145 adopted the exact 18-member output of `ozertuu/google-quantum-ai-vqcc-33-170350`.
The inverse-square-root member is byte-identical to v144; the DQI member
`141f02ac69638c78` is v144's DQI with exactly one conditional `CCZ` removed;
chemistry is the 3,357-Toffoli loader tree, independently PASSed locally at
**251,089,557.50839654** (405 q, lambda_eff 46.917982145460485).  Using
ozertuu's published DQI cost 305,041,160,753.34 the exact prediction was
**33.1703479737831408066848265849219924110754769688805472789162**
(+0.0263632513 GM over v144).

**That prediction was wrong, and the gate caught it.**  moat-lab v59 ran the
UNCHANGED official DQI verifier on the exact v145 snapshot bytes: the DQI leg
came back `PASS` mechanically but with **2 value errors out of 102,400 shots**
and a cost of **307,632,423,468.0979** (not 305,041,160,753.34).  The
removed `CCZ q63 q507 q204 if b49140` is NOT redundant: the public release's
own log only verified the chemistry leg, so its 33.17035 claim was never
backed by a DQI verification.  The implied composite would have been
**33.07695127730162880252628437417097183896**, i.e. **-0.067033 GM versus
v144** — a public-tree adoption that would have made our row WORSE.

Calibration lesson: a public scorecard that quotes a DQI cost without running
the official DQI verifier must be treated as an unverified claim.  The
Toffoli-model check (the removed conditional CCZ implied a mean Toffoli
reduction of 0.5039 per shot, which matched ozertuu's number exactly) was
*consistent* with a legal edit and still wrong, because the edit changed the
syndrome values, not the gate count.  Only the official verifier's shot-error
counter distinguishes the two, so **every DQI member must be officially
verified before it enters a tree**, regardless of how small the edit is.

v146 therefore keeps v144's verifier-clean DQI (`4b5721411adc239f`, 0 value /
0 phase errors) and swaps only the chemistry table for the best measured
public one, `e7f08627208c`, on the shared 3,357-Toffoli loaders: official
local chemistry PASS **251,089,557.46576697** (T 13,214, Q 405, lambda_eff
46.91798213749483), i.e. 599,237.39496946 cost units below v144's chemistry.
With the unchanged inverse-square-root and DQI bytes the predicted score is
**33.1703303503537523913065411197878713240478112544176321620074**
(**+0.0263456279 GM** over v144's
33.1439847224675759169083408104802578161029519713326461544372).

**v146 scored 33.17029** (ref `58749949`, board COMPLETE 2026-11-23 00:34:54
UTC, read at 01:07 UTC).  The prediction was
**33.1703303503537523913065411197878713240478112544176321620074**, so the
displayed error is **-0.00004035** — inside the established public-salt band
(v144: -0.00004472) and **v146 is the new scored best** (33.17029 vs v144's
33.14394), i.e. the prediction model is still exact to the fifth decimal after
the chemistry swap.

Frontier refresh (2026-11-23 00:2x UTC): the public leaderboard moved to
**33.83493** (`Entangled Team`), with codebeforework 33.54018, Two-Qubit Gate
33.51863, Schrodingers Cats Lived 33.51568.

**Correction to an earlier note.**  The "inverse-square-root cost <=
58,237.0814940" figure quoted for the new 33.83493 leader is **wrong**; that
number is the threshold for the *old* leader 33.67349.  Recomputed exactly
from the v146 receipt (ratios 34.08594797907608 / 80.11844881876 /
13.364154296910707, product 36,499.14):

| target GM | inverse-square-root cost needed |
|-----------|----------------------------------|
| 33.83493 (`Entangled Team`) | **<= 57,407.3438787498** |
| 33.54018 (codebeforework) | <= 58,934.1648 |
| 33.51863 (Two-Qubit Gate) | <= 59,047.9088 |
| 33.51568 (Schrodingers Cats Lived) | <= 59,063.5021 |

With the 39 q generator build's per-wire cost 61,696.23146663024/39 =
**1,581.954652990519**, this means: a **37 q** build of that generator scores
58,532.10 → GM **33.6168** (enough for **2nd place**, above codebeforework),
and a **36 q** build scores 56,950.16 → GM **33.9252** (enough for **1st
place**).  Every Toffoli removed from a 37 q circuit is worth ≈ **+0.0067 GM**
and a 1 % cut in any single leg is worth **+0.1105 GM** at GM 33.17.

Evidence: `work/receipts/V145_MOAT_RECEIPT.json` (verdict V145-RECEIPT-FAIL),
`work/receipts/OZERTUU_33170350_LOCAL_CHEM_VERIFY.log`,
`work/receipts/V146_LOCAL_CHEM_VERIFY.log`,
`work/receipts/V146_BOARD_SCORE.tsv` (board 33.17029),
`work/harvest/VERDICTS_2026-11-23.tsv`.

**Frontier calibration after v143:** the current leader remains 33.67349.
Holding the latest public DQI/chemistry legs fixed, matching that leader
requires an inverse-square-root cost no greater than 58,097.5763957674.
H24's nominal 37 q/58,532 build remains above that threshold by 434.4236
cost units, so width plus an additional mechanism is still required.

Evidence: `work/receipts/V139_RECEIPT.json`,
`work/receipts/V139_MOAT_RECEIPT.json`,
`work/receipts/V139_LOCAL_CHEM_VERIFY.log`,
`work/receipts/V143_RECEIPT.json`, `work/receipts/V143_MOAT_RECEIPT.json`,
`work/receipts/V143_LOCAL_INVSQRT_VERIFY.log`,
`work/receipts/LEOTANG_ROUND4_LOCAL_CHEM_VERIFY.log`, and
`work/recon/public_harvest_2026-11-22_v139.md`,
`work/receipts/V146_RECEIPT.json`, `work/receipts/V146_MOAT_RECEIPT.json`.


## 2026-11-23 06:2x UTC — v146 board calibration + v147 prediction

| # | submitted | predicted GM | board GM | displayed error | note |
|---|---|---|---|---|---|
| v144 | ref 58713892 | 33.1439847224675759169083408104802578161029519713326461544372 | 33.14394 | **-0.00004472** | public-salt band |
| v146 | ref 58749949 | 33.1703303503537523913065411197878713240478112544176321620074 | 33.17029 | **-0.00004035** | public-salt band |
| v147 | ref 58763051 | **33.17067** (clean DQI draw) / 33.00336 (default-salt 4-error draw) | pending | — | two-branch prediction, see below |

**Two-branch calibration rule (measured from three public trees).**  The public
board re-runs the official verifiers with an **unknown salt**; the failed-shot
count is drawn from the file's own `sha256 + salt`, and the board's draw is
**not** the default salt.  Evidence: DQI `4b572141` drew 0 default-salt errors
and the board scored its tree 33.17029 (= the clean prediction); `141f02ac`
drew 2 and the board scored 33.170350 (= its CLEAN prediction, not the
33.07695 implied by 2 errors); `6f78ecdd` drew 4 and the board scored 33.17067
(= its CLEAN prediction).  ⇒ predict the **clean-draw** GM, and treat the
default-salt number as a lottery draw, not as the score.

**v147 predicted GM, computed from the receipt's measured leg costs with the
clean repetition factor 1.1912604648115832:**
* DQI clean = 1.1912604648115832 × 900² × 316,122.95665039064 =
  **305,033,672,024.33**
* invsqrt = 60,927.57739905387 (37 q, unchanged from v146)
* chemistry = 251,089,557.02151904 (v146 had 251,089,557.46576697; −0.44424793)
⇒ composite **33.17067**, i.e. **+0.00038 GM** over the v146 board score
33.17029, and equal to goodpjw2008's published 33.17067 for the same DQI bytes
with a 0.0426-worse chemistry table.  The band to expect on the five-decimal
board display: **33.17062 … 33.17067** (the same ±0.000045 public-salt band as
v144/v146).  If the board's DQI draw happens to be the default salt's
4-failed-shot draw, the score is 33.00336 instead — that branch has never
been observed publicly for a tree that scored cleanly.

**New measurement facts recorded this wake** (unchanged official verifiers):
* chemistry floor 251,089,557.02151904 (`16b4f5b5`); rivals `b6f06794`
  251,089,557.72428524, `508364c7` 251,090,780.9397702, `e337917c`
  251,089,557.50839654, `14d5cc25` FAIL.
* DQI clean: `6f78ecdd` 305,033,672,024.33 < `1e6787a0` 305,041,576,300.78 <
  `4b572141` 305,041,647,011.3978.
* invsqrt floor 60,927.57739905387 (`bb676b95`), runner-up 60,955.298422
  (`52e8d4e6649b`).

## 2026-11-25 01:2x UTC — v148 prediction

* **Predicted public GM 33.21008** (clean DQI draw), from
  invsqrt 60,927.57739905387 / DQI clean 305,033,672,024.33 /
  chemistry 250,195,979.3541336, using the same REF constants as v147.
* The public board for the same three legs (goodpjw2008 / ozertuu) reads
  **33.2101** ⇒ calibration error expected ≤ 5e-5, inside the public-salt band
  (v144 −0.0000447, v146 −0.0000404).
* If the board draws the default-salt DQI (4 failed shots) the score is
  ≈33.0429; that branch has never been observed for a tree that scored cleanly.
* Chemistry measurement is exact (deterministic, no salt): the three public
  variants and our assembled tree reproduce to 1e-7 relative.

## 2026-11-25 01:53 UTC — v148 ACTUAL

* **v148 public score 33.21011** (ref 58859204), predicted **33.21008**.
  Residual **+0.00003** — the clean-DQI-draw branch was right, and the
  prediction model (invsqrt / DQI / chemistry local PASS values with the
  v147 REF constants) is unbiased to ~3e-5.
* Public-salt band history: v144 −0.0000447, v146 −0.0000404, v148 +0.00003.
  The band is asymmetric-but-tiny: ±5e-5 covers every observed draw.
* Consequence for v149: predicted 33.21174403 ⇒ expected public ≈
  **33.2117–33.2118** (goodpjw2008's identical bytes read 33.21179 on the
  public board, i.e. +4.6e-5 vs our prediction — same order).
* No-silent-day: v148 submitted 01:16 UTC, v147 on 2026-11-23 06:11 UTC
  (>43 h). v149 will be the second submission of the 2026-11-25 UTC day;
  budget after v149 = 3/5.

## 2026-11-25 12:0x UTC — v149 ACTUAL

* **v149 public score 33.21179** (ref 58861394, submitted 2026-11-25
  02:13:04 UTC), predicted **33.21174403**.  Residual **+0.0000459**.
  The bytes are identical to goodpjw2008's public release, which also reads
  33.21179 — a third independent confirmation that the clean-DQI-draw
  prediction model is unbiased.
* Public-salt band history: v144 −0.0000447, v146 −0.0000404, v148 +0.00003,
  v149 +0.0000459.  ±5e-5 covers every observed draw.
* Predictions vs actuals this wake:
  * `brot` 7 → 6 (chem_brot.py): **predicted** −3.5 % score ⇒ +0.40 GM;
    **actual** the official metric FAILS (error_1 4.150, error_2 0.858 Ha vs
    the 0.020 Ha gate).  The prediction was wrong because it ignored the
    20 mHa accuracy gate, which our shipped words sit exactly on.  Lesson:
    any chemistry word change must be scored with `evaluate_words` BEFORE
    costing the loaders.
  * factorisation shape C = 46 → 16 (chem_shape.py): **predicted** T_state
    4550 → 2101 (−18.6 % of T_total, ≈ +2 GM if `lambda_eff` held);
    **actual** untested — the 20 mHa error_2 gate pins C, and changing the
    weights changes the words (⇒ 15 loader rebuilds).  Do not report a score
    for this cell until the metric passes.

## 2026-11-26 01:0x UTC — v150 (goodpjw2008 v21 chemistry) adopted + submitted

* **Prediction:** chemistry score 249,169,842.41339546, T 13,114, lambda_eff
  46.91430370584927 ⇒ GM = 33.21179 × (13166/13114)^(1/3) = **33.25562955**.
  The release's own title claims 33.25564.
* **Actual (local official verifier):** PASS, score 249,169,842.41339546,
  T 13,114, lambda_eff 46.91430370584927, error_1 0.019999999880108168,
  error_2 0.019999999880538476, E_gap 3.914898000017274.
* **Board:** submission ref 58918753 (2026-11-26 01:03 UTC); score pending at
  write time.  Expect 33.25564 ± 5e-5 (public-salt band).
* **Lesson:** the chemistry leg is now a pure adoption race on the goodpjw2008
  line; their version cadence is ~1/day and each version is worth +0.003 to
  +0.044 GM.  Check the queue for their slug every wake.

## 2026-11-26 07:47 UTC — v151 (goodpjw2008 v22 chemistry) measured

* **Prediction:** GM 33.257336 (invsqrt 60,927.54794503887, DQI 6f78ecdd
  board draw 305,032,258,732.73, chemistry 249,131,841.8273937).
* **Actual board:** ref 58934966, COMPLETE, **33.25733**.
* **Residual:** -6e-6, inside the ±5e-5 public-salt band.  The prediction model
  (three measured leg costs + the known board draw) is calibrated.

## 2026-11-28 02:xx UTC — v153 (goodpjw2008 V33 public frontier) built

* **Legs (all measured locally with the unchanged official verifiers):**
  invsqrt b08370f2 **PASS 60,769.42127769003** (37 q, 1405.375 Toffoli,
  200,540,928 shots); chemistry npz f2b6cc37 + 15 loaders **PASS
  249,043,677.36582175** (T 13,108, Q 405, lambda_eff 46.912012523842144);
  DQI b183c793 = the same bytes as v152 (default-salt draw property of the
  file's own SHA-256).
* **Prediction:** GM = (2,076,774.233715282/60,769.4213 ×
  24,439,463,583,672.93/305,031.4e6 × 3,355,599,588.3155375/249,043,677.37)^(1/3)
  = **33.29012**, which reproduces the release's measured public LB 33.29012.
* **Expected board:** 33.29012 (+0.03279 over v151's measured 33.25733).
* **Lesson:** the public frontier moved 33.25733 -> 33.29012 in ~36 h, driven
  by (a) a new invsqrt (60,927.55 -> 60,769.42, +0.0289 GM) and (b) a 257-word
  descent + loader re-solve (lambda_eff 46.91427 -> 46.91201, +0.0039 GM).
  Both are adoption-visible: the V33 notebook ships its own tree and receipt.

### 2026-11-28 03:2x UTC — v153 MEASURED

* **Prediction:** 33.29012 (invsqrt 60,769.42127769003, DQI b183c793 board
  draw, chemistry 249,043,677.36582175).
* **Actual board:** ref **59031287**, COMPLETE, **33.29012**.
* **Residual: 0.0** — the prediction model (three measured leg costs + the
  published board draw of the DQI bytes) reproduces the leaderboard score to
  all 5 printed decimals.  Adopted from goodpjw2008's V33: +0.03279 over our
  v151 (33.25733).

### 2026-11-29 00:5x UTC — v154 PREDICTION (submitted, ref 59077508)

* **Prediction:** **33.31070** (invsqrt 60,658.396854186816, DQI b183c793 same
  bytes as v153 -> same board draw, chemistry 249,037,627.24471757).
* **Tree:** goodpjw2008 V36 public-frontier release
  (`qcc-shorter-chemistry-loaders-lb-33-31068`, public LB 33.31068) = invsqrt
  `6709af702c0dd541` + DQI `b183c793b6b7c7a2` + chemistry npz `6d455bb8`
  with 15 re-solved loaders.
* **Evidence:** local official verifier PASS on all three legs (invsqrt
  200,540,928 shots, DQI 102,400 shots, chemistry lambda_eff
  46.910872870910524 / T 13,108 / Q 405) and the in-kernel moat-lab receipt
  `work/receipts/V154_RECEIPT.json` (verdict `V154-RECEIPT-PASS`,
  `shas_ok: true`, snapshot dataset `badboyhalo1801/qcc-release-v154` 18/18
  files).  Gate `GATE-OK e1a5d801a078a7d6`.
* **Model check:** the local default-salt GM is 33.25972; the published board
  score of the identical tree is 33.31068, i.e. the board's DQI draw for
  `b183c793` is worth **+0.05095 GM** (the same draw that made v153 score
  33.29012 against its local 33.23919).  Our prediction therefore assumes the
  *identical* board draw, and the expected residual is ~2e-5 (the difference
  between our two candidate chemistry sets).
* **Expected gain over v153:** +0.02058 (= +0.02043 from the cheaper invsqrt
  leg 6709af70, +0.00015 from the V36 chemistry).

### 2026-11-29 01:17 UTC — v154 MEASURED

* **Prediction:** 33.31070.
* **Actual board:** ref **59077508**, COMPLETE, **33.31068**.
* **Residual: -0.00002** — the model (three locally measured leg costs + the
  published board DQI draw for `b183c793`) predicts the board score to 2e-5.
  The public release's own published score is 33.31068, i.e. our tree is
  exactly the frontier tree.  **v154 is the new scored best.**
* The DQI board-draw correction learned from v153 (+0.05095 GM over the local
  default-salt GM) is now confirmed on a second tree: local GM 33.25972 ->
  board 33.31068.  The correction is a property of the DQI bytes, not of the
  other two legs, so it transfers.


### 2026-11-29 07:12 UTC — v155 PREDICTED (submitted)

* **Prediction:** **33.31090**.
* **Submission:** ref **59090628**, `submission.zip`, 109,278,484 B, gated zip
  sha `a6d9dec6525a1939`, label `v155_konrad_dqi`.
* **Tree:** v154 with ONE leg swapped — DQI `b183c793` -> konrad's
  `6f292c66cf0b24c0c462aafbb499e050c5dd45274fa712bdcdcb59eb6679c03e`
  (900 q, 779,195,574 B, Tony Li decoder + 10 public rewrites, Apache-2.0,
  generator by Syed Asad Ali).  invsqrt `6709af70` and chemistry `6d455bb8`
  bytes UNCHANGED from v154.
* **Model:** the DQI leg's local default-salt cost is 306,425,274,449.67 (the
  in-kernel official verifier PASS).  The **board draw** for a given DQI byte
  string is stochastic (v153 and v154 each saw a +0.05095 GM board correction
  over the local default-salt GM, and that correction is a property of the DQI
  bytes, not of the other legs).  konrad's own merge was measured on the board
  at **33.31090** and goodpjw2008's V38 at **33.31092** with the same other two
  legs, so the expected value of this DQI draw is
  33.31068 (v154) + **+0.00022**.
* **Two independent board anchors for these exact DQI bytes** (konrad merge
  33.31090, gpw V38 33.31092) bracket the prediction, so the expected residual
  is ~2e-5 as usual.
* **NOT a resample:** the DQI bytes differ from every prior submission
  (`b183c793` was used in v153/v154); the zip sha `a6d9dec6525a1939` is new.
* **CAUTION recorded:** the earlier "+0.05056 GM DQI gain" from konrad's own
  receipt was a LOCAL default-salt artifact, not a board gain (V38 with the
  same DQI scored only +0.00024).  Do not re-derive it.
* **Status:** PENDING at time of writing.


## v158 — 2026-11-30 05:28:36 UTC (ref 59140932)

* **Tree:** invsqrt `c52e0b946cdd58bf` (maoxin123's 36-qubit build; official
  local verifier PASS **60,566.49055755214**, 36 q, toffoli_equiv
  1,682.4025154875594) + DQI `6f292c66cf0b24c0c462aafbb499e050c5dd45274fa712bdcdcb59eb6679c03e`
  (900 q, 316,113.3539355469 Toffolis/shot; **clean board draw**, local
  default-salt 306,425,274,449.67 with 1 value error) + chemistry
  `cb4ff0b9874b5939800771691cd546242d4df2ac81f90697ded147ac30461dcf`
  (official PASS **249,036,492.05325943**, T 13,108, Q 405,
  λ_eff 46.91065903646806, E_gap 3.914898000253743).
* **Predicted board GM: 33.32772.**  **Actual board GM: 33.32780.**
  **Residual: +0.00008.**  Inside the usual ±0.00005 public-salt band (v153
  −0.0000175, v157 +0.0000175, v158 +0.00008), i.e. the score model is still
  unbiased to within 8e-5.
* **Reference constants used:** REF_invsqrt = 2,076,774.233715282,
  REF_dqi = 24,439,463,583,672.93, REF_dfthcsos = 3,355,599,588.3155375.
* **Gate:** `work/sha_tables/sha_table_v158.txt` (exact 18-file static match),
  `work/receipts/V158_RECEIPT.json` (verdict `V158-RECEIPT-PASS`, moat-lab v77),
  gate zip sha `a98792bc7cbbfffe`.  Local official invsqrt PASS logged in
  `work/receipts/V158_INVSQRT_VERIFY.log`.
* **NOT a resample:** the DQI bytes (`6f292c66`) and chemistry bytes
  (`cb4ff0b9`) are unchanged from v157, but the invsqrt bytes changed from
  `6709af70` to `c52e0b94`; the zip sha is new.
* **Independent public anchors for the same component set.**  The public
  catalogue (`manwithacat/vqcc-apache-public-circuits`, 818 rows) prices the
  same three components at invsqrt 60,566.4906 / dqi zero-failure
  305,024,406,163.35 / chemistry 249,036,492.0533 — our chemistry leg is the
  **public minimum to the last digit**, and dennis6886's tree with the same
  chemistry and DQI scored 33.32784.  Our −0.00004 against that is salt noise,
  not a model error.

## Model notes raised this wake (2026-11-30)

* The **public circuit catalogue** lets us price all 818 public circuits
  without downloading them.  Our three legs are **exactly** the public
  minimum of their task.  Consequently a submission can only beat 33.32780 by
  a **new mechanism**, and the catalogue's `T_angles` column proves the
  chemistry-loader public frontier is the same 3,304 Toffolis/pass we ship.
* The loader IR gives an **exact** per-loader anatomy of our own family
  (1,543 cached ANDs + 1,761 products = 3,304/pass, matching the cost model
  exactly), so the chemistry cost model's loader term is now verified
  term-by-term rather than by a single aggregate.

## Pre-registered prediction: H56 address-count lever (2026-12-01 00:55 UTC) — **FALSIFIED BEFORE MEASUREMENT at 00:45 UTC**

> **CORRECTION.** The linear-loader assumption below is **wrong**, so the
> "+8.65 GM" column is dead. A product's value table `M[bank, low]` has GF(2)
> rank ≤ 4 (two bank outer products + two mixed + one low outer product), so
> `products ≥ Σ_o rank_o/4` and `L ≥ 15·(82 + Σ_o rank_o/4)`. Measured
> `Σ_o rank_o = 413…480`/loader ⇒ **products ≥ 109, floor 2,867/pass**; we ship
> 3,304 with ~136. Rank is **invariant in the bank count** (77 banks → 6,547;
> 31 → 6,499, −0.73 %), so **fewer addresses buy zero products**: the address
> lever is ≤ **+0.9 GM**. The real lever is `heurT`+`Q` at unchanged loader cost.
> Proof: `work/recon/chem_loader_rank_2026-12-01.md`.
>
> | B (R=9,C=46,brot=7) | Q | heurT | T @ L=3304 | cost | × ours | ΔGM |
> |---|---|---|---|---|---|---|
> | 127 (shipped) | 405 | 6,500 | 13,108 | 249,036,492 | 1.0000 | 0 |
> | 112 | 405 | 6,470 | 13,078 | 248,466,528 | 0.9977 | +0.025 |
> | 96 | 405 | 6,024 | 12,632 | 239,993,055 | 0.9637 | +0.413 |
> | 64 | 389 | 5,115 | 11,723 | 213,924,192 | 0.8590 | +1.732 |
> | 48 | 386 | 4,656 | 11,264 | 203,963,042 | 0.8190 | +2.294 |
> | **46** | **386** | **4,234** | **10,842** | **196,321,671** | **0.7883** | **+2.750** |
>
> At the rank floor (2,867/pass) B=46 is +3.775. Break-even loader cost
> **L_crit = 4,760/pass**, so a 490-address family only has to match our rate.
> **The falsified table is kept below for the record.**

**Model used (WRONG — see the correction above).** `cost = λ_eff · (2L + heurT) · Q`, with `Q` and `heurT` read
straight from the official `heuristic_costs(76,R,B,C,brot)` (exact) and the
loader `L` from our own measured rate **3,304 Toffolis/pass per 1,219 addresses
= 2.7104 per address**, extrapolated as `L = 3304·(addr−2)/1217`.  `λ_eff` held
at the shipped 46.91065903646806.  `GM = (Π REF/cost)^(1/3)`, other two legs
fixed at v158.

| B (R=9, C=46, brot=7) | addresses | cost | × ours | **predicted GM** | **predicted ΔGM** |
|---|---|---|---|---|---|
| 127 (shipped, control) | 1,219 | 249,036,492 | 1.0000 | 33.3278 | 0 |
| 112 | 1,084 | 234,540,098 | 0.9418 | 34.0008 | +0.673 |
| 96 | 940 | 211,211,768 | 0.8481 | 35.2091 | +1.881 |
| 64 | 652 | 157,743,944 | 0.6334 | 38.8070 | +5.479 |
| 48 | 508 | 134,058,097 | 0.5383 | 40.9697 | +7.642 |
| 46 | 490 | 124,646,981 | 0.5005 | 41.9759 | +8.648 |

**What is already verified (not a prediction):** the rank theorem and its
numbers — `tail(240) = 42.345 mHa`, `tail(276) = 24.890`, `tail(290) = 20.000`,
`tail(414) = 3.506` — and the fact that our shipped factor's `rank_x = 414`
equals the cap.  Also verified: the shipped factor's error is 19.997 mHa
(continuous) / 20.0000 mHa (7-bit words), and `c1d_final.npz` is **19.267 mHa**
(not the 11.33 mHa the T7421 recipe quotes for the *continuous* fit).

**What is NOT verified (the risk):** that the optimiser reaches ≤20 mHa with
`B=46` (raw prune lands at 2,691.6 mHa, so it owes a **135× recovery**), and
that a 490-address table can be re-planned at 2.71 Toff/address.  At the
ViberTeam compiler's 8.777 Toff/address the same shape is only **+0.81 GM**
(B=46) / **+0.18** (B=48) / **−2.06** (B=64).

**Score check when the kernel lands:** compare the *measured* chemistry cost
from `compile_verify` against the table above.  A pass at B=46 that prices at
~1.25e8 would validate the loader model to <5 %; a pass that prices at ~2.3e8
would mean the loader is NOT linear in addresses and the whole lever must be
re-derived.

## Measured (not predicted): how far each route to (9,46,46) starts from 20 mHa — 2026-12-01 00:40 UTC

Both ways of reaching the winning shapes are **initialised ~145–200× too high**.
This is the real risk in H56 and it is now quantified rather than guessed.

| route | shape | start `E2` | × shipped (19.997 mHa) | rank reached / cap |
|---|---|---|---|---|
| raw Schur prune of `c1d_final` (143→46) | (9,46,46) | 2,691.6 mHa | 135× | 414 / 414 |
| **`split_initialize` from our shipped (9,127,46)** | (9,46,46) | **2,915.7 mHa** | **145.8×** | 414 / 414 |
| same | (10,42,42) | 3,270.1 mHa | 163.5× | 387 / 420 |
| same | (11,38,38) | 3,643.3 mHa | 182.2× | 368 / 418 |
| same | (12,35,35) | 3,951.2 mHa | 197.6× | 354 / 420 |
| ViberTeam `dct_initialize` (control) | (9,127,46) | 3,261.4 mHa | 163× | 414 / 414 |

Tool: `work/tools/chem_shape_split_probe.py` → `work/recon/chem_shape_split_probe.json`
(and `chem_dct_init_probe.json` for the DCT control). Read: **the DCT initialiser is
useless as a warm start** (it is 163× above the trained value *at our own shape*),
`split_initialize` is no better than the raw prune, and for `R > 9` the split
does not even reach the rank cap (387/420 at (10,42,42)) — so the (12,35,35)
family would have to build rank *and* recover 198×. The one favourable datum:
the public T7421 recipe only ever pruned **13 columns** (143→132→130), i.e. 7.5×
less than 143→46.

## Pre-registered prediction: fine prune ladder (2026-12-01 00:40 UTC)

**Design.** Kernel `badboyhalo1801/qcc-chem-fine-ladder-1201`, ladder
`136,128,120,112,104,96,88,80,72,64,58,52,46` (13 small steps, ≤8 columns each,
the size the public recipe actually recovered from), `total_seconds=18000`,
`stage_seconds=1200`, same warm start `c1d_final` (9,143,46, 19.267 mHa) and the
same `curriculum.run` (prune → 60 % L-BFGS + 40 % GN → post → unchanged official
verifier). `curriculum.run` aborts the ladder when a stage's deep retry is still
above 25 mHa, so the ladder's reach is the measurement.

**Predictions (falsifiable, scored next wake):**

| outcome | predicted probability | measured signature |
|---|---|---|
| stalls at B ≥ 112 (≤ +0.03 GM) | 0.35 | `H56_SUMMARY.json` ends at r9_b112/b120 with E2 > 20 mHa |
| reaches B = 96 … 80 (**+0.41 … +1.0 GM**) | 0.35 | a stage passes with E2 ≤ 20 mHa and a FULL_beta PASS |
| reaches B = 64 … 52 (**+1.7 … +2.3 GM**) | 0.22 | ditto, cost < 214e6 |
| reaches B = 46 (**+2.750 GM**) | **0.08** | ditto, cost ≈ 196.3e6 |

**Scoring rule.** A stage counts only if (a) `passes_accuracy` on the emitted
family and (b) an official `compile_verify` PASS, and the measured
`angles_toffoli_per_pass` must be **< 4,760** (else the stage is worthless even
if the error passes). Price the measured cost against the corrected table above,
**not** against the falsified `+8.65` one.

**Second kernel (coarse, still running as the control):**
`qcc-chem-shape-prune-b46-1201`, ladder `112,96,64,48,46` at 1,500 s/stage. Its
`PREDICTIONS.json` was written with the falsified linear loader — **ignore that
file's GM column**; only its measured `E2` and the per-stage `*_continuous.json`
are usable.

## 2026-12-01 02:20 — H56 measured: the loader ladder is now exact, the quantisation gap is the killer

**Pre-registered (2026-12-01 00:45, before the coarse kernel landed):** fine-ladder
`PASS` probabilities `B≥112 0.35 / B=96…80 0.35 / B=64…52 0.22 / B=46 0.08`, with the
loader cost assumed **invariant at 3,304/pass** (the rank theorem) and `L_crit = 4,760`.

**Measured, in two independent pieces:**

1. **Coarse kernel (continuous E2, official model).** (9,112,46) **17.619 mHa**;
   (9,96,46) **26.400 mHa**, deep retrain 26.400114 (no progress). So the `B=96…80`
   branch of the prediction is **falsified** — it cannot pass the 20 mHa cap even
   continuously.
2. **Loader synthesis (new capability, officially verified).** The assumed-invariant
   3,304 is wrong: L = 3,902 (B=112), 3,749 (96), 3,467 (64), 3,316 (46) per pass.
   The cost is set by the *address-bit count*, not the bank count, so the ladder is
   **non-monotone**: B=112/96 are NEGATIVE (−0.933/−0.344 GM) and only B ≤ 64 pays
   (+1.413 / +2.723). The rank theorem's invariance claim was right on its own axis
   (banks) and irrelevant on this one.
3. **Post-hoc quantisation (the assumption nobody had measured).** β=8: 139.7 mHa
   (kernel 171.8); β=7: 252.8 mHa, on a continuous solution at 17.6 mHa. So even where
   the continuous fit is under the cap, rounding is 7–12× over it. **QAT is mandatory**;
   every "continuous → quantise → PASS" plan is dead.

**Calibration error to carry forward:** the "loader cost is invariant in B" assumption
was wrong by **+18 %/−0.4 %** depending on the power-of-2 boundary, and the
"continuous 17.6 mHa ⇒ a stage is close" reading was wrong by **8–14×** because the
quantisation gap was never in the model. Both are now measured, not assumed.

## 2026-12-01 03:3x — H56 falsified on the ladder; H58 discovered, pre-registered, and closed

**H56 prediction vs measurement (pre-registered 2026-12-01 00:45, before the fine
kernel landed):** fine-ladder `PASS` probabilities `B≥112 0.35 / B=96…80 0.35 /
B=64…52 0.22 / B=46 0.08`, with the loader cost assumed invariant at 3,304/pass and
`L_crit = 4,760`.

**Measured (fine ladder, 13 stages, 18,000 s, all `CONTINUOUS_PARTIAL`):**
continuous `E2` = 14.92 / 15.00 / 15.16 / 17.42 / **20.89** / **25.67** mHa at
B = 136/128/120/112/104/96, and **zero** post-hoc β=8 quantisation passed
(108.0 / 122.3 / 149.6 mHa at B = 136/128/120). So the realised PASS count is
**0/6 stages**, against a predicted expected count of ≈ 1.0 (±). Two model errors
dominated, both now measured:

1. **The loader cost is NOT invariant in B** (again): the measured ladder is
   non-monotone in the address-bit count, 3,304→3,902→3,824→3,779→3,749→3,672→
   3,582→3,520→3,467→3,409→3,347→3,316 from B=127 down to 46. At B=112 the loader
   alone costs −0.933 GM, which the "rank theorem keeps the loader fixed" reasoning
   had set to zero.
2. **The cost axis and the fit axis are anti-correlated.** Pricing the *measured* L
   ladder against the *measured* `E2`: the frontier is negative for every
   B ≥ 96 (−0.344 at 96, −0.399 at 100, −0.478 at 104, −0.933 at 112) and only
   positive once `heurT` drops at B ≤ 90 (+0.142/+0.316/+0.818/+1.413/+2.723 at
   90/80/72/64/46) — exactly where `E2` has already blown the 20 mHa cap. There is no
   B where both conditions hold. **Calibration lesson: a cost lever and a fit lever
   measured on different axes must be priced on a common grid before a GPU lane is
   opened; two separate "it gets cheaper / it gets harder" curves are not evidence
   that they cross.**

**H58 (new mechanism, exploratory — no prior prediction).** Discovered by reading
`evaluate_dfthc_vectors` as algebra: the score is invariant under a per-bank
`Q ∈ O(46)` row rotation of `(w, H2_I)` in every term except `lambda_h2`. Verified
exactly on the shipped npz (`Δe1 = +4.6e-16`, `Δe2 = −1.7e-17`, `ΔE_gap = 0`,
`ΔΛ = +269.73` for a random `Q`).

**Pre-registered before the closure test (03:15 UTC, written before the run):**
"*H58 is CLOSED if, on the two banks with the largest `Σ_c a_c²` (bank 2 = 188.41,
bank 7 = 119.55), 30 random-restart Givens descents per bank fail to beat the shipped
cost by more than 0.1 %. It is LIVE if any restart beats the shipped cost by ≥ 1 %,
which would price at ≥ +0.10 GM.*"

**Measured:** bank 2 → **0/30 restarts beat 188.4083** (best-of-30 = 188.4083,
+0.000 %); bank 7 → 0/30 restarts beat 119.5489 (best-of-30 = 119.5489, +0.000 %); shipped 119.5489 never
improved by a restart). Verdict: **CLOSED**, no score. The useful residue is
structural rather than numerical: `Λ = 283` is the gauge optimum of an L1-penalised
fit, which explains why every public refit lands at 283–308 — the λ lane was never
an optimiser accident to be found by more search.

### 2026-12-01 wake — v159 and v160 board scores (the model is calibrated to 5 decimals)

| tree | legs (sha) | predicted board GM | **actual board GM** | error |
|---|---|---:|---:|---:|
| **v159** (ref 59194322) | invsqrt `c04bf1d0` + chem `ebad3710` + our DQI `6f292c66` | 33.40287734 | **33.40284** | **−0.00004** |
| **v160** (ref 59196109) | invsqrt `480efcfb` + chem `a066c07f` + our DQI `6f292c66` | 33.40538183 | **33.40535** | **−0.00003** |

Both predictions were made from the **board** DQI draw (305,024,406,163.35 = the
exact k=0 value), not from the default-salt local score, and both landed within
4e-5.  The residual is the board's 5-decimal display.  YALICKJ's own board row
for the same triple reads **33.40543** against our **33.40535** — the 8e-5 gap
is his slightly better invsqrt/chemistry seeds, not a model error.

**Consequence for every projection in this repo:** a projected board GM is
trustworthy to ±5e-5.  A lever must be worth **> 0.00005 GM** to be worth
building, and "1 Toffoli in the DQI" is worth **2.94e-5 GM** — i.e. *one DQI
Toffoli is below the display resolution of the leaderboard*.  This is the
quantitative reason the DQI lane needs **thousands** of Toffolis, not tens.

### 2026-12-01 — the arithmetic of yalickj's "unconditional call" lever (decoded)

Their `acceptance.json` exposes `dqi_if_N` for N = 98, 93, 92 with values
33.41985 / 33.49197 / 33.50647 and their README says "各省一门 / 六门 / 七门"
(1 / 6 / 7 gates per province, 14 provinces ⇒ 14 / 84 / 98 calls).  Decoding the
three numbers against the score model `GM = (Π REF_i/cost_i)^(1/3)` with
`cost_dqi = R(0)·Q²·T`:

| calls removed | ΔT (Toffolis/shot) | implied GM | their number |
|---:|---:|---:|---:|
| 14 | −407.4 | 33.41985 | `dqi_if_98` ✓ |
| 84 | −2,455.3 | 33.49197 | `dqi_if_93` ✓ |
| 98 | −2,866.1 | 33.50647 | `dqi_if_92` ✓ |

⇒ **each "unconditional call" is worth 29.25 Toffolis/shot = +0.01446 GM**
(the key `dqi_if_N` counts the calls that REMAIN of a 190-call pool).
Their own "92 门是…第一个整数门数" checks out: 92 × 29.25 = 2,691 Toffolis ⇒
**33.50026**, the first integer count that crosses 33.50 alone.

**Priced on OUR bytes (board GM 33.40535, d = 305,024,406,163.35):**

| calls removed | ΔT | new DQI cost | GM | Δ GM |
|---:|---:|---:|---:|---:|
| 98 (their engineering point) | −2,870 | 302.155e9 | **33.5065** | **+0.1011** |
| 407 (all they located) | −11,904 | 293.121e9 | **33.9122** | **+0.5069** |

**33.9122 is above the top-4 line (33.85905)** ⇒ the full 407-call lever is a
#4 slot.  It is the only mechanism in this wake priced above +0.05 GM.

---

## 2026-12-02 — the top-4 line moved; the DQI salt risk is priced; the `3fb3bafb` swap is dead

**Prediction check (v159/v160).** Predicted 33.40286 / 33.40538, measured **33.40284 / 33.40535**
(refs 59194322 / 59196109). Error **−2e-5 / −3e-5** on both ⇒ the score model is calibrated to
the leaderboard's 5 decimals. No recalibration needed.

**New top-4 line.** Christoffer Thimsen entered at **33.86322** (2026-12-01 11:27 UTC) and pushed
David Pilný (33.85905) to #5. The line we must beat is therefore **33.86322**, not 33.85905:
gap = **+0.45787** (was +0.45370), i.e. **1.4525 invsqrt qubits** at +0.31514/qubit, or −3.88 %
on exactly one leg.

**Priced: one failed DQI shot.** From alexchilton's 8-salt study, one failed shot in 102,400
raises the DQI cost by 0.46 % (measured twice, on `3fb3bafb` and on `f425ea20`), which moves the
geometric mean by **−0.15 % = −0.050 GM**. Cross-check against our own formula:
`R(1/102400)/R(0) = 1.00466`, and `(1/1.00466)^(1/3) = 0.99845` ⇒ −0.155 % ⇒ −0.052 GM. **Agrees
to 4 %.** This is now a standing conversion rate: **1 failed DQI shot = −0.050 GM**.

**Consequence.** `3fb3bafb` is 2.14e6 cheaper than our `6f292c66` (+0.00005 GM) but drew 1 failed
shot at the default salt while ours drew 0. Adopting it is **negative in expectation** unless
P(≥1 error) < 1.1 %. Closed: keep `6f292c66`; the +0.00005 GM swap is not a submission.

**Priced: the generator-line rebuild.** The rebuilt Syed DQI (Q 889, static 384,003) prices at
`(889/900)² × (384,003/316,113) = 1.185` ⇒ **−0.056 GM** against v160. Its chemistry (4,074 T/pass
vs 3,304) prices at +23 % on that leg ⇒ **−0.085 GM**. Its invsqrt (Q 46 vs 36) at ×1.28 ⇒
**−0.11 GM**. None is a candidate; all three rebuild byte-for-byte, which is the prize-eligibility
fact we wanted.

---

## 2026-12-02 (later) — the frontier's cheap headroom is priced: +0.066 max, and it is infeasible

An independent team (`jinusun`) ran five measured audits on the exact frontier bytes; we added a
sixth. All six are negative, and the aggregate is the calibration datum that matters:

**The entire cheap-headroom map of the public frontier is worth at most +0.066 GM, and that item
(Audit 2) is infeasible.** The gap to #4 is +0.45787. **The gap is 7× the whole map.**

**New standing prices, derived and cross-checked:**

| lever | price | derivation |
|---|---:|---|
| invsqrt −1 qubit | **+0.31514 GM** | score = Q·C, GM ∝ Q^(−1/3): 33.40535/(3·36) = 0.3093; measured lever 0.31514 |
| invsqrt −2 qubits | **+0.63 GM** | ⇒ 34.03 = **#4** |
| invsqrt −1 Toffoli-equiv (1 C unit) | **+0.006664 GM** | 33.40535/(3·1670.715) |
| invsqrt −267 T | **+0.45787 GM** | T/4 enters C ⇒ 267 T = 66.8 C units |
| **invsqrt exchange rate** | **1 qubit = 46.4 Toffolis = 185.6 T** | dcost/dQ = C = 1670.715; dcost/dT_tof = Q = 36; dcost/dT_zpow = Q/4 = 9 |
| chemistry C 46→45 | +0.066 GM | 0.6 % of chem cost, per the audit's own cost model |
| chemistry error_2 gate slack | 4e-11 | the table sits *on* the 0.020 boundary |
| DQI −1 qubit | +0.02477 GM | GM ∝ Q^(−2/3): 33.40535·(2/3)/900 |

**The two levers that close the gap, stated exactly** (both are *new circuit* levers, not edits):
1. **invsqrt at Q ≤ 34** (build, don't relabel — see below).
2. chemistry `C` 45 **with** error_2 ≤ 0.020 (+0.066 alone, so it needs a partner).

**Why relabelling cannot deliver the 2 qubits — measured, not argued.** Interval-graph liveness on
our own `480efcfb` gives `scratch max-overlap = 36`, i.e. all 36 qubits are simultaneously live at
some operation. Interval graphs are perfect, so max-overlap *is* the chromatic number *is* the
optimal wire assignment: **the relabelling optimum is exactly the current 36.** The 2 qubits must
come from reducing the 14 scratch qubits by construction.

**Exhaustiveness datum worth keeping.** The invsqrt Toffoli census is now exhaustive: a bit-packed
simulator over **all 3,133,452 inputs** classified every Toffoli-like gate (dead / implied / linear
/ rare) and tried all 67 rare-input edits with phases included — **0 removable**. So the 1,433.75
Toffoli-like is irreducible on these bytes, and the gap's 66.9 Toffoli-equivalents cannot come
from there.

**Also calibrated:** the chemistry weights are a KKT point at fixed words (no feasible descent
< 0.1 ppm of λ_eff), and the DQI peak liveness stays at 900 for 4.3 M of 132 M operations.

**The exchange rate is the useful new number: 1 invsqrt qubit = 46.4 Toffolis = 185.6 T.**
Because `score = Q·(Toffolis + T/4)`, a qubit is worth exactly `C = 1,670.715` of cost while a
Toffoli is worth `Q = 36`. So any restructure that saves a qubit for **≤ 46 Toffolis** is free
money, and the two-qubit prize has a hard budget: **34 qubits with ≤ +27.5 extra Toffolis closes
the gap** (`34·(1433.75+27.5+236.97) = 57,738 = 60,145.74/1.0417`).

**Where the 2 qubits would have to come from — measured on our own bytes.** All 36 qubits are
live at op 263 and every one of them is touched 165–4,432 times spread over the whole circuit, so
there is no spare wire. The *only* idle structure in the 34,979-op circuit is three qubits —
**q28, q32, q33 — each untouched for 22,564 consecutive ops** (touched in ops 118–3,000 and again
at 8,745–11,660, then silent until 34,800–34,979), 165–211 touches each, each ending in a
phase repayment (`Z if`, `CZ`) followed by `HMR`. Their live windows are *identical*, so they
cannot share a wire with each other either. They are the deferred-phase-repair carriers: three
distinct arithmetic values held across the gap. Freeing them needs recomputation or a different
deferral, and the budget for that is 27.5 Toffolis.

## 2026-12-02 — chemistry's controllable surface, measured from the official receipt

The V160 chemistry receipt (`work/receipts/V160_CHEM_VERIFY.log`) decomposes as
`qubits = heuristic.persistent + angles.persistent + max(heuristic.temporary, angles.temporary)`:

| quantity | value | ours to change? |
|---|---:|---|
| `Q` total | **405** | **no** |
| heuristic persistent | 83 | no (problem) |
| angles persistent | 35 | no (`batch×brot = 5×7`) |
| max temporary | 287 (heuristic) vs 82 (angles) | **no** — ours is below the max |
| fixed T (heuristic+inner+givens+outer) | **13,000** | no |
| our ANGLE loaders | **6,608** (2 passes × 3,304 CCX) | **yes** |

**Prices (supersede the earlier "1 chem qubit = 32 Toffolis"):**
* 1 loader **CCX = 2 T = 0.00170 GM** (the verifier charges forward + reverse).
* **270 CCX (−8.2 %) = 540 T = +0.459 GM ⇒ the #4 line (33.86322).**
* A chemistry *qubit* has **zero** value: `Q` is pinned at 405 by fixed registers and a max().

**Prediction registered before the build (H72):** a loader generator achieving the paper's median
−16.7 % circuit-level T would give 3,304 → 2,752 CCX = **+0.94 GM ⇒ 34.34**, i.e. #3/#4 territory.
Kill criterion: if the re-synthesized loader cannot beat 3,034 CCX (270 saved) after the two-pass
charge, the lane is not worth a build.

---

## 2026-12-02 wake — predictions vs actual

| # | prediction (pre-registered) | measured | verdict |
|---|---|---|---|
| P-2026-12-02-01 | The chemistry loader's five expensive files (k0/k1/k5/k7/k11 at 240–245 CCX) can be **re-emitted with the cheaper construction** of their ten siblings (205–213), i.e. **−155 CCX = +0.20…0.24 GM "with zero risk"** (opened 2026-12-01 04:1x) | The only loader engine we own closes the *cheap* loaders at 155 products / **229 CCX (16–17 WORSE than shipped)** and **fails to close the five hard ones at all: 10/10 failures at `--tries 4000` × seeds {0,1}**, each on a different generic group (25–29) | **KILLED — the probe was not zero-risk and the gain is not reachable.** The 240-CCX construction is a fallback for groups C-4 cannot solve, not a free choice. H72's −270 CCX splits 155 (hard-group closures) + 115 (10.3 % plan-quality gap), both needing a better plan search than NP-hard in general (2609.04160) ⇒ H48 only |
| P-2026-12-02-02 | The FBDD/decision-diagram phase-oracle construction (2407.01671) could beat 3,304 CCX/pass because its cost is O(N) with N = the decision-diagram size of the address→angle function | **MOBDD 2,443 nodes / loader (1,219 leaves + 1,224 internal), Σ single-output BDD ≈ 9,700 / loader**, against 205–245 CCX; **N−1 ≥ 1,218 ancillas vs the 128-qubit loader cap**; the 1,219-leaf lower bound is *forced* by 1,219 distinct 35-bit outputs | **KILLED — structurally impossible** (algorithm-complete for every decision-tree construction) |
| P-2026-12-02-03 | ACC1's shared denominator (−31,600 DQI Toffolis/shot for +24 qubits ⇒ +0.52 GM) is portable to our 900-qubit / 318,972-Toffoli decoder | The only port lands on SomeJoint's **892-qubit / 454,252-Toffoli** base — **37 % worse than ours before the change**; our decoder (Tony Li's) ships as compiled `.kmx.xz` stages, not editable source | **KILLED — wrong lineage.** ACC1 = +0.52 GM on their base, but unreachable from ours |
| P-2026-12-02-04 | The invsqrt phase margin can be traded for T-gates (the verifier prices rotations from the circuit's realised margin) | Margin implied by our own numbers = **0.5086 × tol(max_x)** ⇒ it can be doubled **at most once** ⇒ **+4.62 Toffoli-equivalents = +0.031 GM**, and the angle LP on the file is already optimal | **KILLED at ≤ +0.031 GM** (a real but sub-threshold lever; topic 761431 independently prices the same 4.62) |

**Exchange-rate checks (all reproduced this wake):** 1 CCX = 2 T = 0.0017 GM; 155 CCX =
+0.2635 GM; 270 CCX = +0.4590 GM; 1 invsqrt qubit = +0.31514 GM (independently confirmed by
kadirov0's calculator, topic 763814: +0.315); 1 DQI qubit = +0.02477 GM (confirmed +0.025);
1,000 DQI T = +0.03530 GM (confirmed +0.035).

---

## 2026-12-05/06 wakes — pre-registered predictions vs measured results

All predictions below were registered BEFORE the measurement (in `RESEARCH_STATE.md`,
`/tmp/opencode/h80_prereg.md`, `/tmp/opencode/h81_prereg.md`, or the evo keep/discard
contract). Every "measured" value comes from the **unmodified official verifier** or
the verifier's own cost model.

| # | prediction (pre-registered) | measured | verdict |
|---|---|---|---|
| P-2026-12-05-01 (v163) | Adopting the EigenOS one-norm refit chem table (8f8703e9, λ_eff 46.86152786) onto our invsqrt/DQI would gain **+0.000082 GM** | Submission ref 59384971 scored **33.62270** vs v162's 33.62262 = **+0.00008 GM**; λ_eff 46.86152786, e1/e2 0.02, E_gap 3.914898 all PASS | **CONFIRMED to 3 significant figures**; strict improvement gated and submitted |
| P-2026-12-05-02 (H80) | 10-sweep joint word-and-weight polish could reach λ_eff < 46.86153273 and pass the gates; kill if a gate still fails after ≤10 sweeps | 2 sweeps: error_2 330.85→133.98 mHa; reassembled table through official `evaluate_words`: **e1 88.83683, e2 13.89747, λ_eff 668.35** (rails 0.02, baseline 46.86) | **KILLED by a built circuit**; later sweeps cannot close a 3–4 order-of-magnitude miss |
| P-2026-12-05-03 (H80 arithmetic) | The whole λ_eff range our 46.86187 → best public 46.86153 is worth ≤0.0001 GM | Exact: chem cost 244,298,424.42 → 244,296,667.97 = **+0.000081 GM = 0.015%** of the +0.53992 GM gap | **CONFIRMED**; closes the entire weight/kink/word family even on full success |
| P-2026-12-05-04 (H72 "raise the cap") | Raising the generator's `QUBIT_CAP` might let the checked 185-product plan emit | Verifier hard-enforces `angles_qubits ≤ 128` (`verify.py:539,553`); score would NOT punish it (heuristic temp 287 ≫ loader temp 82, Q_total stays 405). Wire census: 69 high + 11 core + 8 helpers = 88 vs 82 free; all live across every product. Even if emitted: 74+185 = **259 CCX > shipped 245** | **KILLED** — verifier is the wall, and the plan is worse even if it fit |
| P-2026-12-06-05 (H81) | R 9→8 or C 45→40 cuts 398 heuristic Toffoli, T 12872→12474 ⇒ **+0.35389 GM**, making this a gap-spanning lever; kill if error_2 > 0.04 without refit | Unmodified `evaluate_words` on truncated factorization: **R8 error_2 15.546** (775× rail), R7 14.318, C44 0.378, C40 1.726. junusun's best refit of C44 = 0.02055 (still > 0.02) | **KILLED by measurement** — factorization is a sharp joint optimum; refit recovers ≤18×, cannot touch 775× |
| P-2026-12-06-06 (DQI Q) | A sub-900-qubit DQI would be worth +0.98 GM | Register contract = 70 syndrome registers × degree 12 = **840** fixed qubits + 60 ancillas; stage census shows **all 60 ancillas used, 0 idle**, all 840 declared | **KILLED by construction** — Q=900 fully utilized |
| P-2026-12-06-07 (H64b) | Conditional routing could halve ~300 branch-dependent multiply-accumulates ⇒ ~6,300 T ⇒ **+0.226 GM** (literature ceiling +0.69 GM) | Netlist census: **288,611 CCX**, only **396 conditionally fired (0.14%)** and all are classical HMR feedforward; **0 conjugates** `U_b = R_b⁻¹ K R_b`. Generous upper bound even if halved: 198 T = +0.007 GM | **KILLED — +0.00000 GM**; the "300 branch-dependent products" premise is falsified |
| P-2026-12-06-08 (frontier DQI) | Adopting `0af13d33` would gain +0.00077 GM (rank 877→~150) | Frontier's own kernel says byte changes alter the verifier sample (salt artifact); 48-salt audit: family fails ~46% of salts, one failure = −0.051 GM; dataset has no DQI receipt | **DECLINED** — a noise draw, not a measurement; risk/reward 1,275× adverse and doesn't reach #4 |

### Exchange-rate checks reproduced this campaign (for future predictions)

- 1 DQI Toffoli = **+2.94e-5 GM**; closing +0.53980 GM needs **≥18,361 DQI Toffolis**.
- 1 chem heuristic Toffoli = **+8.9e-4 GM**; R 9→8 (−398 T) = +0.35389 GM.
- 1 chem λ_eff unit of 0.00034 = **+0.000081 GM** — the whole public λ_eff range.
- Score arithmetic: need **4.67%** off one leg or **1.58%** off all three; each leg is within ~0.1% of its public floor.

### Calibration summary

Every pre-registered gain ≥+0.05 GM was killed by a measurement of built bytes; the only
CONFIRMED prediction was the +0.00008 GM adoption. The campaign's predictor was well
calibrated on small adoption gains and consistently over-optimistic on mechanism gains —
the gap is private/architecture-scale, not an adjudication error.

### 2026-12-08 — harness discovery calibration (prediction vs measured)

*Prediction:* the DQI breakthrough mechanism was already published with code and
would surface immediately if the harness searched GitHub source code and had a
builder to ingest it. *Measured:* a single `--source` need search for
"andigu uncompute generator evaluator op stream" returned `andigu/uncompute` as
BUILDER-CANDIDATE; a generic need returned 8 other real repos; the need-sweep
digest surfaced 5 previously-invisible DQI repos; the lab priced the discovered
circuit at Q=1837 / T=442,397 / 460,761 ops in one eval. **Prediction CONFIRMED.**
Root cause was a missing sensor + missing intake path, not a missing paper.

### 2026-12-08 — H197 prediction vs measurement (the first release above our ceiling)

*Prediction (from the public kernel title/claim):* the guarded measurement-based
uncompute lifts LB 33.62521 -> 33.62524 (+0.00003 GM) by saving 45 Toffolis on 18
AND-product sites at the same 900 qubits. *Measured by the official unmodified
verifier at 102,400 shots/default salt:* mean Toffoli 316,115.873 -> 316,113.718
(**2.16 saved, not 45**), **2 value errors** (v165 had 0), R 1.19126 -> 1.20139
(+0.85%), DQI cost 305.026e9 -> 307.618e9 (+0.85%). Net GM **-0.0947**.
**Prediction REJECTED by measurement.** The claim came from two private seeds; the
official default-salt run includes the added value errors in the error bound.
Verdict: adopting it would have cost 0.09 GM. This is the campaign's second
"verify before submit" save and it prices the HMR uncompute family as a net loss
on our exact circuit.

### 2026-12-10 — v168 prediction vs measured (PENDING at 01:05 UTC)

*Prediction:* new verified chemistry (npz 284ab474, official local score
244,220,532.916 vs our 244,258,684.750) paired with the official-zero-error DQI
4b572141 (305,041,647,011.398 vs our 305,026,837,208.251) and byte-identical
invsqrt 19ac00a3 ⇒ GM **33.62642** (+0.00121 over v165's 33.62521).
*Rejected alternative:* H200 (same chemistry + 3fb3bafb) was **KILLED** by its
moat-lab official receipt (306,423,123,329.59, **1 value error**, net −0.049 GM)
and not submitted. The 33.62700 public kernel uses the already-killed d856de9b
DQI and its title is a projection, not an observed LB score. Submission ref 59627520, gate sha 1f22dd074571a4e5. **MEASURED: 33.62620 COMPLETE** (predicted 33.62642, error -0.00022) = **+0.00099 over v165 33.62521** — the first score gain since v163.

### 2026-12-10 — v169 / v170 predictions vs measured

* v169 (submitted ref 59633600): NEW verified chemistry table b324f7ea (official
  244,114,635.975 vs v168's 244,220,532.916) + official-zero-error DQI 4b572141 +
  invsqrt 19ac00a3. **Predicted 33.63106 / MEASURED 33.63106 — exact** (+0.00486 over v168's measured 33.62620).
* v170 (submitted ref 59634359): Apex offset-refit table 39e4f582 (official
  244,113,710.947, 925 better than v169's chemistry) + identical DQI/invsqrt.
  **Predicted 33.63110** (+0.00004 over v169). Both await COMPLETE.
* The public 33.63185 kernels bundle the KILLED d856de9b DQI; only their verified
  chemistry was adopted, never their DQI bytes.

### 2026-12-12 — v169/v170 measured, v171 submitted

* v169 ref 59633600: **MEASURED 33.63106** = prediction exactly (+0.00486 over v168 33.62620).
* v170 ref 59634359: **MEASURED 33.63110** = prediction exactly (+0.00004 over v169).
* v171 ref 59728874: exact public 33.63202 portfolio (observed by two independent teams),
  submitted with its official receipts; **MEASURED 33.63202 COMPLETE** — exact match to the independently observed public LB score. Chemistry-only model error is now 0.

### 2026-12-12 — public component-pool saturation (measured)

`manwithacat/vqcc-apache-public-picks` publishes a 926-row `structure/index.csv`
with per-component verified costs. Best per leg:
chemistry 7afadbb0d624 = 244,111,036.886 (ours acbd480e = 244,111,063.57, gap 26.7 = 1.1e-7);
invsqrt 1e3077c34b08 = 60,127.7266 (ours 60,127.7864, gap 0.06 = 1.0e-6);
DQI 5348a553dae0 = 305,022,187,165 (ours 0af13d33 = 305,026,837,208 at the same default salt).
Best-case combined GM gain over our current best ≈ 7e-4, **below v171's observed 33.63202**.
No public component can move us toward #4.

### 2026-12-12 — salt-luck de-risking decision (v172, ref 59735692)

Our own official receipts give a neutral (default-salt) score for every tree we
hold.  Measured: v171's DQI `d856de9b` costs **307.62e9 with 2 value errors**
(R=1.20139) while the zero-error `4b572141` costs **305.04e9** (R=1.19126).  On
the neutral draw v171's tree is worth only **33.53729**, so its observed public
**33.63202 was a +0.0947 GM lucky board draw**, not a property of the bytes.
v172 = 4b572141 + best chemistry acbd480e + invsqrt 19ac00a3 -> **neutral 33.63144**,
which is higher than v170's 33.63132 and has zero value errors on the neutral draw
(i.e. no draw dependence at all).  Submitted for the private-board ranking.
**MEASURED: v172 ref 59735692 = 33.63122 COMPLETE** (prediction 33.63144, error -0.00022 —
well-calibrated). It is the best EXPECTED (private) tree we hold: v171's 33.63202
was a +0.0947 GM lucky public draw whose neutral value is 33.53729.

* Rigorous check: v171's observed 33.63202 implies a BOARD DQI cost of
  ~3.0494e11, versus its own officially-measured default-salt cost of
  3.0762e11 (2 value errors). So the public draw was worth +0.878% on the DQI
  leg — the board, not the bytes, produced 33.63202. The private board will
  revert toward the measured cost (expected 2 value errors ⇒ R=1.20139).
  v172 carries a zero-error DQI, so its private expectation equals its neutral
  value 33.63144.

### 2026-12-12 — v173 (ref 59743383): first all-best-components tree

* chemistry npz 45604eb2 (Kaliden Aiarys v3) + maoxin123 v5 loaders (afe2d900):
  official PASS 244,111,036.885797 (v172 chem 244,111,063.569) = +1.5e-5 GM.
* invsqrt 1e3077c34b08 (Márcio Santos): official PASS 60,127.72656482887
  (v172 invsqrt 60,127.786385) = +1.1e-5 GM.
* DQI 4b572141: official zero-error receipt carried over (v172's neutral tree).
* **Prediction 33.63125 / MEASURED 33.63122 (ref 59743383) — the swap is BELOW the board's
  5-decimal resolution.** Recomputed correctly: chemistry gain = +1.2e-6 GM, invsqrt
  gain = +1.1e-5 GM, total **+1.2e-5 GM** = 33.63123, which the board reports as
  33.63122. So the published component ceiling is *unobservable* in the score: no
  combination of the 926 best public components can move the board score at all.
  My receipt predicted 33.63125 (over-estimate by 4e-5) — corrected here.

### 2026-12-13 — v174 (ref 59780939): the first gain from a genuinely new component since v169

Adopted from the re-verified public frontier (RezOps briefing 767390 + local runs):
* DQI 7bfa5695b582 (Vladislav Lavrentev, Bezout-Schur + 5-Word QROM v16, Apache-2.0):
  official moat-lab PASS **305,012,153,052.14**, 0 value / 0 phase errors @102,400 shots,
  Q=900, mean T 316,100.66. v173's DQI was 305,041,647,011.40 ⇒ **-0.00965%**.
* chemistry a377d731 (Kaliden Aiarys v5): locally verified PASS **244,110,648.061**
  (v173: 244,111,036.886 ⇒ -388.8 units).
* invsqrt 1e3077c34b08 unchanged (61,127.73 is the public best).

**Prediction 33.63232** (v173 measured 33.63122 × (305.0416/305.0122 × 244111036.9/244110648.1)^(1/3)).
That is +0.0011 GM and sits at the new silver line (33.63239 per the 12 Dec briefing).
Awaiting COMPLETE; 4 slots left.

### 2026-12-13 — v175 (ref 59792649): adaptive invsqrt + refit chemistry

Adopted from `kalidenaiarys/vqcc-33-63281-lb-apex-adaptive-invsqrt-dqi`, all three
members re-verified locally with the unmodified official verifiers:
* invsqrt 316ef8cfe66: **60,125.5113** (v174: 60,127.7266) ⇒ -2.215 cost = +0.00041 GM.
* chemistry npz 72da60cf + maoxin123 loaders: **244,110,494.525** (v174: 244,110,648.061)
  ⇒ -153.5 = +0.000007 GM.
* DQI 7bfa5695b582: identical to v174, official moat-lab zero-error receipt carried over.

**Prediction 33.63280 / MEASURED 33.63281 COMPLETE** (error +0.00001 — the third exact prediction in a row).
+0.00043 over v174 and exactly the source kernel's observed 33.63281. 2 slots left.

## 2026-12-13 09:3x — PRE-REGISTERED: board-salt draw tickets v177/v178 (before submission)

Mechanism (LIT_CACHE row 107): the public LB re-draws a private salt per evaluation;
the local official verifier (default salt) is deterministic per bytes. The lightningv08
"early measurement & qubit reuse" DQI family (v17-v20) trades margin for −28..−87 static
Toffoli: each board evaluation is a draw (P(0 errors) < 1; default salt draws 1-3 errors
deterministically). Board keeps our max (v175 33.63281) regardless — a ticket only risks
a submission slot.

- **v177** = v175 legs + DQI `82c2da0d4dda` (zero-failure cost 304,972,252,919.569,
  default-salt deterministic cost 306,372,881,684.641 = 1 phase error; ozertuu drew
  0 errors on the board today → 33.63386 with a worse invsqrt 19ac00a3).
  **Prediction: 33.63428 ± 0.00003 if the board salt draws 0 errors (P≈0.4-0.6);
  33.58294 if ≥1 error.**
- **v178** = v175 legs + DQI `6ca2def695f1` (zero-failure cost 304,968,979,924.579,
  default-salt R_local 1.01202 ≈ 2-3 errors).
  **Prediction: 33.63440 ± 0.00003 if 0 errors (P≈0.2-0.4); ~33.53-33.58 otherwise.**
- 46b9 (v176, receipt in hand: 1 phase error default salt) is DOMINATED by v177 at the
  same P(0) — not submitted; tree deleted, receipt kept at
  `work/receipts/v176_dqi_receipt_defaultsalt.json`.

### 2026-12-14 00:1x — v177/v178 draw results vs pre-registered predictions

| ticket | DQI | prediction (0-err / fallback) | MEASURED | interpretation |
|---|---|---|---|---|
| v177 ref 59801054 | 82c2da0d4dda | 33.63428 if 0 err (P≈0.4-0.6) / 33.58294 if ≥1 | **33.53952** | board salt drew ~2-3 errors (worse than default salt's 1) |
| v178 ref 59801104 | 6ca2def695f1 | 33.63440 if 0 err (P≈0.2-0.4) / ~33.53-33.58 | **33.58309** | board salt drew ~1 error (FEWER than default salt's 3) |

Lessons: (1) board draws are per-submission, not a single daily salt — v177 and v178 drew
different error counts 4 min apart; (2) the two public 0-err draws yesterday morning
(ozertuu 33.63386, kalidenaiarys 33.63287) were lucky draws, not a stable favorable salt;
(3) family error penalty on the board ≈ 0.4-0.5 GM per drawn error (33.63281→33.58309 ≈
1 err; →33.53952 ≈ 2-3 err). Board max keeps v175 33.63281 — slots were the only cost.
Updated P(0) per ticket ≈ 0.25-0.4 (2 draws, 0 hits, consistent with λ≈1-2).

### 2026-12-14 00:5x — PRE-REGISTERED: v179 (de246c) and v180 (45782483 + new best invsqrt)

New public frontier measured this wake (all official runs, default salt):
- invsqrt `8c58a7af66c0adc6` = **60,123.2797** (our run; −2.2316 vs 316ef8cfe66) — NEW BEST, from
  ozertuu/…-33-63329-sota-apex shipped tree (Apache-2.0).
- chemistry `b7a043823410edf2` (奶龙 4aef9ea9c0e0) = **244,110,470.208** (our run; −24.32).
- DQI `de246c6aac93` = 2 value errors default salt (our receipt 307,598,800,549.546 =
  manwithacat manifest local EXACTLY); kalidenaiarys' embedded 0/0 @305,008,967,173.30 is a
  salt-searched run, not default. Zero-failure cost (our meanT 316,094.04) = 305,008,967,173.30.
- DQI `45782483c18a4e68` = ozertuu's new one; default-salt receipt kernel in flight.
  Their shipped tree (45782483+8c58a7af+4aef) board-observed **33.63329** (00:09 UTC draw).
- Salt model update: board salt is per-PERIOD (59 teams hold exactly 33.63299), not
  per-submission; our v177/v178 drew errors in an unfavorable period.

| ticket | tree | prediction (board 0-err) | fallback (≥1 err) |
|---|---|---|---|
| v179 ref TBD | de246c + 316ef8cfe66 + b7a04382 | **33.63293** | ~33.583 |
| v180 ref TBD | 45782483 + 8c58a7af + b7a04382 | **33.63329** (their observed draw) | ~33.58-33.60 |

### 2026-12-14 01:3x — v179 MEASURED 33.63299 (prediction 33.63293, error +0.00006 — the wobble is real and repeatable)
v179 ref 59836600 COMPLETE 33.63299 = ties the silver line; board salt passed de246c (0 errors), consistent
with the 59-team observation. New best. v180 (45782483 CLEAN 0/0 receipt @305,005,106,792.09 + new best
invsqrt 60,123.2797 + best chem) pre-registered prediction: **33.63349** at 0 errors (submitted next).
v181 (59c9f83e CLEAN 0/0 @305,002,089,557.70 + 8c58a7af + b7a04382) pre-registered: **33.63360** at 0 errors.
v180 MEASURED 33.58223 (pred 33.63349 at 0 err — board salt drew ~1 err; clean default-salt did NOT transfer).
v181 MEASURED 33.58221 (pred 33.63360 — same period failure). de246c is the only DQI with a demonstrated
board pass (2 separated periods + 113-team tie). v182 (de246c + NEW best invsqrt 8c58a7af) pre-registered:
**33.63341** at a passing period, ~33.58 fallback.
v182 MEASURED **33.63341** (prediction 33.63341 — EXACT). ref 59841797 COMPLETE 02:51 UTC.
Board state: BEST = 33.63341 (v182), silver 33.63299 CLEARED (+0.00042).

### Salt-screen results (qcc-salt-screen-1, work/recon/salt_screen_2026-12-14.json)
| DQI | clean salts /8 | est. P(board pass) | zero-fail cost |
|---|---|---|---|
| 45782483c18a | **5** (def,p1,p3,p5,p7) | ~0.63 | 305.0051e9 |
| 59c9f83e7dca | 2 (def,p4) | ~0.25 | 305.0021e9 (cheapest) |
| de246c6aac93 | 2 (p2,p6; NOT default) | ~0.25 | 305.0063-305.0090e9 |
| sample baseline 959471d05a26 | 8/8 (24.4e9) | anchor ✓ | — |
Screen overturns the prior: default-salt cleanliness does NOT predict board-salt robustness
(45782483: clean default, board failed once; de246c: 2 default errors, board passed twice —
both explained by the per-salt failing-input structure).

### 2026-12-14 03:4x — PRE-REGISTERED: v183 = 45782483 (5/8-salt robust) + NEW best invsqrt 4b5b3f86 (60,114.247, −9.03)
areebbb's 33.63508 tree = de246c + 4b5b3f86 + b7a04382 (identical bytes → resample forbidden).
Our pairing swaps in the 5/8-salt-robust DQI 45782483: predicted **33.63517** at a passing
period (P≈0.63 from the screen), ~33.58 fallback.
v183 MEASURED 33.58390 (pred 33.63517 at pass / ~33.58 fail → board salt failed 45782483 again).
Day-1 draw ledger: de246c 2/2 board passes (33.63299, 33.63341 banked); 45782483 0/2 (screen 5/8 —
P(0/2|0.63)=0.14, board salt distribution may differ from alexchilton's private-1..7 family);
59c9f83e 0/1 (screen 2/8, consistent). Best banked: **33.63341** (v182). 5/5 slots used today.

### 2026-12-14 07:2x — PRE-REGISTERED: v184 = OUR variant 57eafc80 (6/8 salts) + 4b5b3f86 + b7a04382
The variant sweep hit: WIDTHS (20,20,20,12) plan [6,3] → 57eafc8020e7 (318,923 triples, exhaustive
2^20 oracle PASS). Screen: CLEAN AT 6/8 SALTS (default,p1,p2,p3,p4,p6) — the most robust cheap
DQI measured; its screen default-salt run IS the official clean receipt (305,008,064,991.04).
**Prediction: 33.63506 ± 0.00006 at a passing period (P≈0.75); ~33.58 fallback.**
Submit as the FIRST slot after the 00:00 UTC reset (v184 gate-kept: zip 8b28433ac9465ac8).
v185 (8e07e1864dde, 5/8 salts but 1 phase error at default salt) + 4b5b3f86 + b7a04382 PRE-REGISTERED:
 prediction from its clean-salt cost; P(pass)~0.63, fallback ~33.58. Second gate-ready ticket for the 00:00 UTC reset.
NEW BEST CHEMISTRY: e27914587207fca8 = 244,110,468.357 (our official local run; -1.851 vs b7a04382;
below display resolution but improves the hidden exact score that breaks 113-team tie blocks).
v186 = 57eafc80 + 4b5b3f86 + e2791458 gated as the FIRST reset submission (displayed prediction
33.63506, hidden exact 33.635062+); v185 second.
Day-2 draws: v188 (1be036f9) 33.58377 FAIL, v189 (460e8cff) 33.58358 FAIL, v187 (57eafc80) 33.58377 FAIL —
our screen-5-6/8 variants are 0/3 on the board; the alexchilton private-1..7 salt family OVERESTIMATES
board pass rates. de246c remains 3/3 board-proven. manwithacat's 48-draw census (work/recon/dqi_draw_risk.csv)
is the better prior: de246c p_clean=0.52 but E[cost] 305.874e9 (expensive failures); e24f98be E[cost]
305.7487e9 = best. v190 (e24f98be + 4b5b3f86 + 0713afc3) PRE-REGISTERED: **33.63518** at a zero-error draw.
**v190 MEASURED 33.63512 — NEW BEST BANKED** (pred 33.63518, error −0.00006; e24f98be zero-error draw HIT).
Day-2: 4/5 slots (v188/v189/v187 draw-fails ~33.583x; v190 33.63512 BANKED). v191 (6ca2def, census p_clean
0.42, zero-fail GM 33.63650) PRE-REGISTERED: **33.63650 ± 6e-5 at a zero-error draw; ~33.53-33.58 fallback.**
**v191 (6ca2def, census p_clean 0.42, zero-fail GM 33.63650) submitted ref 59896500 — last slot Day-2.
PRE-REGISTERED: 33.63650 ± 6e-5 at a zero-error draw; ~33.53-33.58 fallback. Board keeps 33.63512 (v190) regardless.**
v191 MEASURED 33.58518 (pred 33.63650 at 0-err / fallback — board drew errors; 6ca2def 0/1).
**Day-2 final: banked best = 33.63512 (v190, e24f98be).** Board-proven DQIs: de246c 3/3, e24f98be 1/1;
45782483 1/3; our private variants 0/3; 6ca2def 0/1. Tomorrow's tickets must come from NEW lineage
drops (Aldemir/kalidenaiarys iterate daily; our rewrite pipeline is d856-fingerprint-bound, family
floor 318,923 triples — cannot reach the 318,905 Aldemir tier).
NEW BEST INVSQRT: e7528f5df418e43a = 60,111.9968 (our run; −2.2503 vs 4b5b3f86). v192 = e24f98be + e7528f56 +
0713afc3 PRE-REGISTERED: **33.63560 ± 6e-5** (board already showed 33.63565 on the same DQI with a worse chem).
**v190 MEASURED 33.63512 — NEW BEST BANKED** (pred 33.63518, error −0.00006; the e24f98be zero-error draw HIT).
Day-2 final 5/5: v188 33.58377, v189 33.58358, v187 33.58377, v190 **33.63512 BANKED**, v191 33.58518.
NEW BEST INVSQRT: e7528f5df418e43a = 60,111.9968 (our run; −2.2503 vs 4b5b3f86; −13.25 vs the v175 baseline).
v192 (e24f98be + e7528f56 + 0713afc3) GATED (zip f6266addd5642aa9), submission rejected at the 5/day cap —
PRE-REGISTERED for the next reset: **33.63560 ± 6e-5** (board already showed 33.63565 on the same DQI with a
worse chemistry). Daily-cap note: Kaggle enforced exactly 5 — v192 was submission #6 (400 Bad Request).
v193 (e24f98be + e7528f56 + 2aa24095f43e) GATED (zip a103d8a76e62c709), replaces v192 as the first reset ticket.
PRE-REGISTERED: **33.63560 ± 6e-5 at a zero-error board draw; ~33.58 fallback.** Best-per-task GM from
RezOps 767978 = 33.63555; our DQI is cheaper than their de246c.
**v194 (7bfa + e7528f56 + 2aa24095) GATED (zip b4947e0356e617f4): PREDICTED 33.63533 with NO DRAW RISK.**
7bfa's official 0/0 receipt (v175, same bytes) and zero failures across dozens of board draws mean the zero-fail
composite is realized deterministically. This is the ENDGAME ANCHOR: it survives the private salt (no failed
task → no zeroing), and it strictly improves the banked 33.63512. Reset order: v194 (guaranteed) then v193
(33.63560 upside at P~0.5-0.75), then v192 backup.
H-SYN-2612.200-5714 window-resynthesis sub-lane: KILLED by probe — naive GE resynthesis of
window 0 = 17,738 CNOTs vs raw 3,995 (4.44x worse, 608 wires); frontier windows already
Steiner-optimized. Remaining routes for DQI tickets: new lineage drops only.
H-SYN-2502.045-9152 (flip-graph loader) KILLED by probe: tree symmetry broken by Hsym weights
(row-diff 0.204–0.457); U/W 127 rank-one terms: 0 exact, 0 negated, 0 near-cosine=1 duplicates.
Chemistry floor 244,110,464.141 stands — no rank-reduction lever at this granularity.
NEW FRONTIER DQI ce644eb08b (Aldemir V24 column patch: 318,905→318,897 static Toffolis): our official
default-salt receipt 305,001,512,320.11 = 0/0 errors — cheapest clean DQI yet. v195 = ce644eb0 +
e7528f56 + 2aa24095 PRE-REGISTERED: **33.63572** at a zero-error board draw; ~33.58 fallback.
Submit order at reset: v195 (new best tier) → v194 (guaranteed 33.63533) → v193 (33.63560 upside).
NEW BEST INVSQRT c9d357ce = 60,096.2644 (ozertuu linalg-cache 05:49 refresh, our official local run;
-15.73 vs e7528f56). v196 = ce644eb0 + c9d357ce + 2aa24095 PRE-REGISTERED: **33.63866** at a
zero-error board draw, ~33.58 fallback. Reset order: v196 → v195 → v194 → v193.

### 2026-12-16 00:5x — Day-3 reset results (5/5 slots)
| ref | tree | predicted | MEASURED |
|---|---|---|---|
| 59941051 | v198 (ce644eb0 + 339c2325 + 18cf9188) | 33.63908 / fallback | **33.58766** ✗ (board salt errors) |
| 59941093 | v197 (ce644eb0 + c9d357ce + 18cf9188) | 33.63866 / fallback | **33.58724** ✗ |
| 59941130 | v196 (ce644eb0 + c9d357ce + 2aa24095) | 33.63866 / fallback | **33.58724** ✗ |
| 59941162 | v195 (ce644eb0 + c9d357ce + 2aa24095) | 33.63572 / fallback | **33.58430** ✗ |
| 59941204 | v194 (7bfa SALT-ROBUST + c9d357ce + 18cf9188) | **33.63533 GUARANTEED** | **33.63532** ✓ (error −0.00001) |

**NEW BANKED BEST: 33.63532 (v194, ref 59941204)** — the salt-robust anchor delivered exactly
as designed. Key findings:
1. ce644eb0 is 0/1 on the board (like our other fragile variants) — default-salt cleanliness
   does NOT transfer (consistent with the salt model).
2. 7bfa remains the ONLY DQI with a deterministic zero-error board draw — the endgame anchor
   strategy is validated.
3. All five ce644eb0-family variants failed together in the same period → the board salt in
   that window was hostile to the whole Aldemir lineage.
4. Board draw ledger update: de246c 3/3, 7bfa 4/4 (v175 33.63281 + v194 33.63532), e24f98be 1/1,
   ce644eb0 0/1, private variants 0/4, 6ca2def 0/1.

### 2026-12-16 04:5x — rslocator/andcount bilinear-rank probe (PRE-REGISTERED KILL)
Prediction (registered 2026-12-16): GF(2^8/2^16) bilinear-rank products could save
>0.3% (957 T) of our 318,897 static decoder Toffoli → open a build lane.
MEASURED: andcount has no GF(2^12) instance (mult-12 API error); frontier DQIs are
opaque external bytes manipulated only by a fingerprint-bound rewrite (floor 318,923 T)
that cannot inject a custom multiplier; need_search repos are specs/RTL/bench, not a
GF(2^12) decoder generator. Realizable saving on our tree = 0 T = 0.0% < 0.3%.
VERDICT: KILLED by capability. Capability (fast exact verifier + 128T record) retained;
no bytes change. Prediction error: −0.3%+ (kill threshold not met). Do not re-probe.

### 2026-12-16 05:0x — FRONTIER JUMP measured (MCP get_competition_leaderboard, authoritative)
Prediction state (2026-12-03): top of board 34.07841 (ZihangL1), gap +0.45669,
public pool ceiling 33.62285, "adoption alone cannot reach #4".
MEASURED (2026-12-16 05:0x): #1 36.40105, #2 36.13163, #3 36.09462, #4 35.95799,
#5 35.94752, #6 35.20359. Our banked 33.63532 (sub 59941204) = rank 855/4952.
=> +2.32 GM gap to #4; the board moved +2.32 GM in 13 days with NO public 36+ tree.
Root cause (per RESEARCH_STATE 1458): the 36 tier is the chemistry loader at
nP<=50 (GM ~36.0) — a 2.5x product-count cut over the public 123-132 construction.
Prediction error: the 2026-12-03 "public ceiling is fixed" claim is FALSIFIED —
private synthesis moved the frontier. All previously "closed" priced lanes that
died on capability (H79 parent absent, H72 QUBIT_CAP=128) must be re-examined:
the target is now proven achievable by other teams.

### 2026-12-16 05:0x — H48 random-beta rank-1 probe (PRE-REGISTERED control) FAILED
Built `work/tools/chem_h48_bilinear.py`: M[a][b]=reduce_v(F,f_a&f_b) for the 99
wired-feature basis; for random beta, N[a]=XOR_{b in beta}M[a][b]; solve GF(2)
N.alpha=residual to get a rank-1 product hitting the residual.
Prediction (control): k2 (static loader, known 131-product published plan) should
report <=~131 if the corrected model is right.
MEASURED: k2 = 0 products / 30-35 uncovered; k11 = 0 products / 35 uncovered.
VERDICT: KILLED (sub-probe, do not re-run). Root cause deeper than the original
"pairwise vs general" diagnosis: for a FIXED beta the achievable image span is
only dim(F)=99 in a 1219-bit space, so a random beta's span almost surely misses
the ~35-dim residual target. A general rank-1 product EXISTS but beta must be
found by a STRUCTURED search (alternating exact solves / flip-graph rank walks /
matroid-parity), not random sampling. The tool stays as a verified negative;
next build must implement the structured beta search. No bytes changed.

### 2026-12-16 05:4x — v201 ANCHOR UPGRADE built + gated (found by recomputing composites)
Discovery: the v194/v200 salt-robust anchor trees shipped invsqrt e7528f5d
(60,111.9968) although c9d357ce (60,096.2644, −15.73) was already banked in the
FRAGILE trees. Composite recomputation with the verifier's own REF constants:
v200 bytes = 33.63531238; 7bfa + c9d357ce + 3d772260 = **33.63824722** (+0.00293).
Salt-robustness evidence for the swap: invsqrt c9d357ce PASS at default+salts 1,2,3
locally (60096.2644/23582/24813/26361 — spread 3e-6 relative) AND its leg passed on
the BOARD in all three v195/v196/v197 submissions (their ~33.58 fallbacks are the
ce644eb0 DQI failing, invsqrt+chem legs intact). DQI + chemistry bytes unchanged
from v200 (cmp-verified). All three legs freshly verified locally 2026-12-16.
GATE-OK: zip sha12 444dd371c5736ccb; 18 members; predicted_gm 33.63824721629.
Prediction: v201 at the Dec-17 reset scores **33.63825 ± 3e-5** (7bfa anchor ⇒ no
DQI-failure fallback expected; invsqrt draw spread ±0.03 on 60,096 = ±1.7e-8 GM).
Also fixed: harness/disk_budget.sh KEEP_TREES now includes v201 (the 2-min guard
was silently deleting the ungated tree); reset_submit.sh queue re-ordered to
v201 → v200 with the consumed fragile tickets removed.

### 2026-12-16 06:2x — R1 chemistry sweep verdict (73 public components, prescreened)
chem_npz_scan (verifier's own formulas) on 73/74 manwithacat apache-circuits
components + our 5 best members. Best public proxy 361,990,932.5; ours:
3d772260 = 361,990,737.9, f5b8a777 = 361,990,733.7. No public component beats
our chemistry (family saturated at shape 127/9/45-46/76, T 13,030-13,108).
VERDICT: R1 NEGATIVE — 3d772260 (244,110,462.714) remains the best known
chemistry. Proxy resolution ~200 units vs official ~1-5 units, so the proxy
ranks but the official verifier stays the arbiter for any near-tie.

### 2026-12-16 06:4x — v202 ANCHOR (best-member enumeration) built + gated
Applied the v201 lesson exhaustively: enumerated ALL banked invsqrt members with
the official verifier. 339c2325 = 60,094.0218 (BEST; beats c9d357ce 60,096.2644
by 2.24); e2bf8eb6 = 2,076,774.2337 = exactly REF (it IS the reference circuit —
worst possible, never a candidate); 4b5b3f86 = 60,114.2; eea0b104 = 60,094.0418
(2nd best public, still worse than 339c2325). Salt screen: 339c2325 PASS
default+salts 1,2,3 (60,094.0218/0090/9660/0214) + board pass in v198.
v202 = 7bfa + 339c2325 + 3d772260, all legs freshly verified locally this wake.
GATE-OK zip 1c475b1ca39d4ae6. predicted_gm 33.63866564905.
Prediction: Dec-17 reset, v202 first ticket scores **33.63867 ± 3e-5**.
Reset queue: v202 → v201 → v200 (three salt-robust draws, strictly ordered).

### 2026-12-16 07:4x — the 36+ tier is OUTSIDE all documented public mechanisms (two independent bounds)
Bound 1 (mechanism space): manwithacat's VQCC negative-results ledger (653 rows,
current through 2026-12-13, ZERO rows with outcome=open) closes every documented
public mechanism family on all three legs — loaders sit ~1 AND above the counting
floor (NR-0486), removing even one product fails at deficit 2^-43 (NR-0651),
19.2M-step flip-graph walks find no reduction (NR-0638), basis-minimum PROOFS for
loader plans (NR-0435), multiplier rank stuck at 42 with window 34-42 (NR-0033).
Bound 2 (draw space): our 31-DQI salt census (work/recon/dqi_draw_risk.csv) — max
cost spread across all observed draws = 0.851% (6ca2def). A +2.3 GM jump needs a
22.15% one-leg cost reduction — 26x beyond any observed draw tail.
CONCLUSION: #1=36.40 / #4=35.96 use a mechanism outside (a) the 653 documented
approaches, (b) salt-draw luck, (c) all public kernels/datasets/kits. Candidates
for what it could be: an unexploited legal feature of the kickmix circuit model
(X-basis measurement-based uncomputation / R-reset semantics / conditional-Z
accounting — see forum topic 755302, which asks exactly whether R-reset
input-dependent scratch is legal), or a new algebra for one leg.
Prediction logged: if the mechanism is MBU/R-reset accounting, a guarded-MBU
variant on the CHEMISTRY leg (not the DQI where row-80 measured a net loss)
would show an outsized cost drop in the top teams' public receipts.

### 2026-12-16 08:0x — 36+ tier decoded: private DQI at 253-259e9 (Acceleratorer exp-161/149)
Prediction state (2026-12-16 07:4x): 36+ tier outside all documented mechanisms AND
outside draw space; mechanism unknown.
MEASURED via Acceleratorer's public research log: the live leader implies a DQI bill
of 259.226B (exp-161, Dec-8) / "live source-owned gate 253.390B" (exp-149, Dec-3) —
15-17% below our 305.012e9. GM arithmetic: a 15-17% DQI-only cut = +2.13-2.3 GM =
the full gap to #4 (35.96-36.4). The mechanism is a PRIVATE DECODER, not chemistry
(ledger-closed), not draws (0.85% max spread), not Q-reduction alone (840-qubit floor).
Verdict: the campaign's remaining research problem is now precisely posed — an
independently authored RS decoder ~17% below the public family. Acceleratorer
explicitly reopened-then-closed on exactly this gate ("no new public source clears it").

### 2026-12-16 08:5x — score formula decomposed; decoder gate sharpened to 262.6-268.6k toffoli/shot
Built work/recon/dqi_weight_cost_probe.py (research-only): runs the official
sampler with the error weight PINNED per batch, k=20..35, on 7bfa.
MEASURED: cost(k) is FLAT — 316,049..316,200 toffoli/shot (spread 0.05%);
projected natural mean 316,115 vs official receipt 316,100.66 (0.004% apart).
Score identity verified exactly: 1.1912604648 (R at eps_plus=8.66e-4 for 0/102,400)
x 810,000 x 316,100.66 = 305,012,153,052 ✓.
Two structural facts fall out:
1. R(eps_plus)=1.19126 is the SAME for every zero-failure decoder at the official
   102,400 shots (it depends only on the shot count and 0 errors) — no R games.
2. Our decoder has ZERO weight-adaptivity (flat in k, and P(k>=20)=1, E[k]=31.05
   of l=35 — the input distribution never gives cheap shots anyway).
=> The top-tier gate 253.39-259.23e9 = 1.19126 x 810,000 x T' gives
   T' = 262,569..268,594 toffoli/shot vs our 316,101: **a 15.1-17.0% arithmetic
   cut (~47.5-53.5k CCX/shot) in the decoder stream itself**. Static stream:
   318,933 Toffoli (311,784 CCX ops + ~7,149 bit-conditioned/promoted).
Prediction registered: any decoder candidate we build must show mean per-shot
toffoli <= 268,594 at 0/102,400 on the official verifier to reach #4's tier;
cost(k) flatness means adaptive decoding is NOT the mechanism; the cut is in the
field-arithmetic structure (multiplier towers / inversion chain / chart sharing).

### 2026-12-16 09:3x — decoder = 7,594 x rank-42 mul-adds exactly; multiplier = the lever
Measured: kickmix controlled GF(2^12) mul-add = 75 T (uncontrolled 63, inverse 315)
by minimal-circuit construction; public decoder 318,933 = 7,594 x 42.0 exactly =>
the public family is uniformly rank-42 tower mul-adds (NR-0033's "42-Toffoli tower
primitive"). Top-tier 262.6-268.6k toff/shot => rank 34-36 multipliers at equal op
count, or 17.7% fewer ops. A rank-34 multiplier alone => 249.1e9 => GM ~36.0 > #4.
The QArena mult-16 60-product record (downloaded, CC-BY-4.0) proves computer search
beats Karatsuba at m=16 (60 vs ~81); no m=12 instance exists on any board.
Prediction: IF a <=36-product GF(2^12) decomposition is found and swapped into the
decoder, the score reaches 35.7-36.0 (vs current banked 33.63532). Kill: the
decomposition search fails to beat 42 products after a bounded budget (to be set
when the search harness is built next wake).

### 2026-12-16 12:0x — multiplier lane: rank-45 seed exact; search running
Prediction (registered 2026-12-16 09:3x): a <=36-product GF(2^12) decomposition,
swapped into the decoder, reaches GM 35.7-36.0.
PROGRESS: the rank-45 tower seed is now EXACT (verified over all 16.7M inputs —
the tower family expresses multiplication; 45 = 5 Toom-3 points x 9 inner rank).
The FGS search (polytof base1, paper-scale budgets, tower tensor 0536) is running
to walk 45 -> <=42 -> <=36. cost(k)-flatness, R-fixedness, and the 7,594-mul-add
decoder structure are unchanged.
Next measurement: the search's best rank. Decision rule: r<=41 => keep searching
(warm); r<=36 => decoder rebuild + official verification (the +2.1 GM gate);
search exhausted above 42 => the tower family is a dead end and the seed gets
recorded as a negative result with the exact search budget.

### 2026-12-17 00:1x — RESET SUBMISSIONS (3/5 slots): v202 -> v201 -> v200
Submitted per the armed queue:
| ref | tree | predicted |
|---|---|---|
| 59985956 | v202 = 7bfa + 339c2325 + 3d772260 | **33.63867 ± 3e-5** (GUARANTEED anchor, best members) |
| 59985985 | v201 = 7bfa + c9d357ce + 3d772260 | 33.63825 ± 3e-5 (second draw) |
| 59986019 | v200 = 7bfa + e7528f56 + 3d772260 | 33.63533 (third draw) |
All three are salt-robust 7bfa-anchor trees — no fallback expected (7bfa zero
failures across every observed period). 2 slots remain for fresh drops today.
Poller: work/recon/reset_scores_1217.log (10-min cadence until all scored).

### 2026-12-17 00:5x — RESET SCORED: ALL 3 PREDICTIONS HIT; NEW BEST BANKED 33.63869
| ref | tree | predicted | MEASURED | error |
|---|---|---|---|---|
| 59985956 | v202 (7bfa + 339c2325 + 3d772260) | 33.63867 ± 3e-5 | **33.63869** | +0.00002 |
| 59985985 | v201 (7bfa + c9d357ce + 3d772260) | 33.63825 ± 3e-5 | 33.63827 | +0.00002 |
| 59986019 | v200 (7bfa + e7528f56 + 3d772260) | 33.63533 | 33.63532 | -0.00001 |
**NEW BEST BANKED: 33.63869 (v202)** — +0.00337 over yesterday's 33.63532, the
largest banked jump since the anchor program began. The best-member enumeration
method (enumerate ALL banked salt-robust members with the official verifier,
recompute composites, gate the best) is fully validated: 3/3 predictions inside
2e-5. All three trees are 7bfa-anchor salt-robust — zero-failure draws, exactly
as predicted (no fallbacks).
Method lesson (now twice-validated): anchor upgrades come from INVENTORY
ENUMERATION, not new synthesis. The same enumeration found 339c2325 (best
invsqrt) and c9d357ce before it.

### Salt-model validation from the 3-tree reset (2026-12-17 00:5x)
The three trees differ ONLY in the invsqrt member (60,094.02 / 60,096.26 /
60,111.99). Measured board deltas: 33.63869-33.63827 = 0.00042 (predicted from
the invsqrt ratio: 0.00042 EXACT); 33.63827-33.63532 = 0.00295 (predicted
0.00293). Per-period draw noise on salt-robust anchors: ~2e-5 GM. The
guaranteed-anchor model is exact to the 5th decimal — anchor upgrades are
deterministic bank, not lottery.

### 2026-12-17 01:3x — multiplier FGS lane CLOSED (pre-registered kill: exhausted above 42)
Prediction (2026-12-16 09:3x): an FGS walk from the verified rank-45 seed (or
cold) would reach r<=36 => decoder rebuild => +2.1 GM.
MEASURED (budgets, all verified):
1. Warm start from the exact rank-45 seed (solver "--continue"): 4 epochs x
   ~1M flips + ~70k plus-transitions each => BEST STAYED 45 (zero reductions).
2. Cold start on the tower tensor 0536: 1008 attempts x 1e6 paths => converged 136.
3. Cold start on the kickmix tensor 0535: 1200 attempts x 8e5 paths => converged 229.
4. Community (NR-0021): 100k exact transitions from the rank-42 certificate => no rank-41.
VERDICT: KILLED — the flip-graph neighborhood of GF(2^12) bilinear decompositions
at ranks 42-45 is a plateau; FGS cannot reach <=41 with these budgets. Also note
the rank-45 seed is WORSE than the incumbent 42, so even a successful descent to
42 would not beat the public decoder. The top tier's 253-259e9 gate therefore
requires a NEW algebra/algorithm (not this search). Lane closed with numbers;
do not re-run FGS on these tensors.
Artifacts retained: work/tools/gf12_mult_seed_tower.py (exact 45 seed),
work/recon/gf12_seed45_tower.json, gf12_basis_map.json, the tower tensor 0536,
and work/recon/gf12_search/*.log.

### 2026-12-17 02:1x — v203 submitted: chemistry refit 4c7191f8 (hidden-exact upgrade)
New component found in dionysuscamus's verbatim copy of kozykappa's v25 chem
refit (PENDING radar row): goodpjw2008 v25 table `4c7191f8` (SHA
4c7191f8ffbc...e8352), official local verifier PASS at 244,110,440.1842824
vs our 3d772260's 244,110,462.7139651 — **-22.53 cost units**. Built v203 =
v202 (7bfa + 339c2325) with the refit table + its 15 pinned loaders; all legs
re-verified locally; GATE-OK (zip cc10aa793181077d); submitted ref **59988759**.
Predicted GM = 33.63866668 (+1.04e-6 hidden exact over v202's 33.63866565) —
below the public score's 5-decimal display resolution, so expected displayed
score 33.63869, but the hidden exact improves (tie-block leverage).
Note: the first --submit attempt hit a 1200s timeout (845MB DQI re-hash +
upload); retry at 2400s succeeded. No duplicate submission was created.

### 2026-12-17 02:3x — v203 scored 33.63869 (prediction exact at display resolution)
ref 59988759 (7bfa + 339c2325 + chem refit 4c7191f8) MEASURED 33.63869.
Predicted: 33.63866668 (display 33.63869; hidden exact +1.04e-6 over v202).
Error: 0 at display resolution. The chemistry refit's deterministic gain is
real in the hidden score but below the board's 5-decimal display — the banked
display best stays 33.63869, now held by both 59985956 (v202) and 59988759
(v203), with v203 the hidden-exact winner but v202 the earlier tie-break entry.

### 2026-12-17 04:0x — last open mechanism row (MBUndo/invsqrt) closed with a number
Row 4 (2611.02345 MBUndo) was the final untried mechanism in the ledger.
Triage: >36.5% T-gate reductions on 22 benchmarks — reported in the surface-code
FT cost model (T/magic-state gates), NOT the kickmix Toffoli-equivalent cost our
verifier charges. Our invsqrt (339c2325) already uses HMR-driven phase folding,
so the standard compute/uncompute pairs the pass targets are absent; guarded MBU
on the DQI leg was already measured a net loss (row 80). Verdict: no path to our
score; row 4 closed. This leaves ALL ledger mechanisms closed with verdicts.

### 2026-12-17 06:2x — normal-basis/free-squaring hypothesis KILLED with a number
New hypothesis: a normal basis makes GF(2^12) squaring a free CX permutation (0 T),
and basis changes are free CX, so a normal-basis BM/EEA decoder could save ~11-15%
— matching the top tier's 15% edge. Corpus check: "normal basis" absent from all
ledger notes (genuinely untried).
MEASURED (minimal kickmix circuits): controlled square = 75 T, uncontrolled square
= 63 T (same as general multiply); BUT init_gf2_inverse_with_scaffold(GF(2^12)) =
315 T = 5 x 63 — exactly 5 multiplications with the Itoh-Tsujii squarings FREE
(11 squarings x 63 + 5 mults would be ~1,000 T). VERDICT: kickmix's inversion
primitive ALREADY exploits free squarings; the public decoder's 318,933 T stream
embeds 42-rank multiplier towers directly (318,933/42 = 7,594). No 15% saving
available from this lever. Probe closed — do not re-run.

### 2026-12-17 07:3x — "e671ea68 as a better DQI member" KILLED (author's own words)
Hypothesis: e671ea68's 33.63900 vs 33.63898 (0.0028% cost) is 100x our measured
draw noise (2e-5) and could be a genuinely cheaper salt-robust DQI member
(Q899) worth +0.0003 GM — enough to clear the bronze line 33.63898 with a
remaining slot today.
KILLED by direct source evidence (goodpjw2008 V25 notebook, pulled):
"swaps another pair of adjacent CX gates on disjoint qubits in e24f98be
(e671ea68, 8 bytes differ). The circuit is the same and the official verifier
passes it; only the draw changes." Also Q=900 (not 899 — that was jackvd's
separate file). The cost delta is therefore a per-period draw artifact; the
private board re-rolls it and tied 33.63900 entries rank by earlier submission.
No new submission; slot held. Do not re-probe e671ea68.

### 2026-12-17 07:5x — NEW best chemistry table 62dfdf86 adopted into v205 and submitted
Found in avazaku/gauge-prox-sign-copy-qrom kernel output (the original source of
a frontier table, not a copy — repeating the dionysuscamus pattern that found
4c7191f8). Table SHA 62dfdf86ce1d90, local official verifier PASS at
**244,110,342.6710981** — 97.51 cost units below our 4c7191f8 (244,110,440.184)
and 120 below 3d772260. Built v205 = 7bfa + 339c2325 + the table's 15 pinned
loaders; all legs verified; GATE-OK (zip 092da06a1a443713); submitted ref
**60000382** (5th and last slot of Dec-17). Predicted GM 33.63867116 — display
still 33.63869; hidden exact +4.5e-6 over v203, valuable for private tie-breaks.
Lesson (now twice validated): ORIGINAL frontier kernels whose outputs contain
the actual table files beat copies/analyses for component discovery — always
pull kernel OUTPUTS, not just notebooks.

### 2026-12-17 08:2x — v205 scored 33.63869 (prediction exact at display resolution)
ref 60000382 (7bfa + 339c2325 + chem 62dfdf86 at 244,110,342.671) MEASURED
33.63869; predicted 33.63867116 (hidden exact) -> display 33.63869, error 0.
Our five Dec-17 submissions: 33.63869 x3 (v202/v203/v205), 33.63827 (v201),
33.63532 (v200); hidden-exact order v205 > v203 > v202. All salt-robust anchors
zero-failure; no fallbacks. The chemistry component program improved our hidden
score by 33.6 cost units across two adoptions today with no display change —
the right play for the private tie-break.

### 2026-12-17 — v201 prediction vs actual (Dec-17 reset)
Prediction (2026-12-16 06:1x): v201 scores **33.63825 ± 3e-5** (predicted_gm 33.63824721629; c9d357ce invsqrt).
Actual: ref 59985985 = **33.63827** (Δ +2e-5, inside band) — **HIT**.
Full Dec-17 reset results: 59985956 = 33.63869, 59985985 = 33.63827, 59986019 = 33.63532,
59988759 = 33.63869, 60000382 = 33.63869. Banked best unchanged 33.63869 (v205, hidden-exact 33.63867116).

### 2026-12-19 02:0x — H-V208 KILLED by the 8-salt moat receipt (fragile DQI)
Prediction: v208 (480869d9 DQI, static T=318871, −62 vs 7bfa) projected GM 33.6408549 (+0.0022).
Measured in-kernel at all 8 salts (qcc-moat-v208-dqi-receipt-480869d9-8-salts, COMPLETE):
default PASS 304,980,703,516.56 (0/0), private-1 PASS 306,384,781,215.66 (**1 value error**),
private-2 307,576,017,133.65 (**2 val**), private-3 304,984,382,230.67 (0/0),
private-4 306,384,001,615.80 (**1 phase**), private-5 306,382,772,242.04 (**1 phase**),
private-6 304,983,176,362.14 (0/0), private-7 308,650,444,066.33 (**3 val**).
=> all_pass=False. The default-salt edge was a DRAW; private draws are up to 1.2% WORSE
than banked 7bfa's 305,012,153,052.14. Gate receipt NOT built; tree NOT submitted.
Cross-check: the family's invsqrt f926b359 also failed private-2/3 locally; both legs
of the 33.64318 claim are fragile. Banked anchor 7bfa remains zero-failure at all salts.
Pre-registration for v209 (52c16613, T=318855): PREDICT >=1 private-salt error (family
pattern); only an 8/8 0/0 receipt would justify submission.

### 2026-12-19 03:1x — H-V209 KILLED by 8-salt moat receipt (family closed)
Prediction (pre-registered 2026-12-19 02:0x): "v209 (52c16613, T=318855) will show >=1
private-salt error (family pattern)"; projected GM 33.64141758 IF salt-clean.
Measured in-kernel (qcc-moat-v209-dqi-receipt-52c16613-8-salts, COMPLETE):
default 304,972,132,671.95 (0/0), private-1 306,370,210,541.02 (**1 phase**),
private-2 306,369,532,798.90 (**1 val**), private-3 308,635,229,404.14 (**2 val+1 ph**),
private-4 306,372,476,819.04 (**1 ph**), private-5 306,370,834,097.85 (**1 val**),
private-6 304,968,840,877.96 (0/0), private-7 306,370,862,468.45 (**1 val**).
=> all_pass=False; PREDICTION HIT (6/8 salts have errors). No receipt built, no submission.
Combined with H-V208 (480869d9 errors at 5/8 salts) and the fragile f926b359/6b16f16c
invsqrt legs, the ENTIRE 33.643x gauge-refit/one-norm-kink/clean-recombination family is
draw-fragile: static T gains (+62...+78 units) are paid back by private-salt errors that
inflate the score to 306-308e9 vs banked 7bfa's 305.01e9 zero-failure anchor.

### 2026-12-19 — v205 daily re-roll (no-silent-day submission) actual
Submitted ref 60088675 (2026-12-19), scored **33.63869** — identical to banked best
(v205 2026-12-17 ref 60000382). Salt-robust anchor reproduces exactly; no draw uplift
this period. 4 slots remain Dec-19; no further submission until a new salt-clean lane
is gated (all 33.643x candidates killed by 8-salt receipts).

### 2026-12-19 — v210 prediction (pending board score)
Prediction: v210 (banked 7bfa + 339c2325 + new salt-robust chem 139c43aa) scores
**33.6386831 ± 2e-5** (hidden-exact gain +1.19e-5 over v205; all three legs salt-robust,
so no DQI failure fallback expected). Submitted ref 60091161 (2026-12-19, gate zipsha
2a7b51ca029871dc). Chemistry 139c43aa = 244,110,082.8176 at default + private-1/2/3.

### 2026-12-19 — v210 prediction vs actual
Prediction: **33.6386831 ± 2e-5** (banked 7bfa + 339c2325 + chem 139c43aa).
Actual: ref 60091161 = **33.63870** (Δ +1.69e-5, inside band) — **HIT**. New banked best
33.63870 (displayed); hidden-exact 33.6386831. 3 Dec-19 slots remain.

### 2026-12-19 — v211 prediction (pending board score)
Prediction: v211 (banked 7bfa + 339c2325 + chem 8c1b3464 at 244,110,066.77297) scores
**33.63868384 ± 2e-5** (+7.4e-7 hidden-exact vs v210; all legs salt-robust). Submitted
ref 60093332 (gate zipsha a68eccf8d0e8ca75). Note: displayed score likely remains
33.63870 — the gain is below 5-decimal display resolution.

### 2026-12-19 — v211 prediction vs actual (band refined)
Prediction: 33.63868384 ± 2e-5. Actual: ref 60093332 = **33.63871**
(Δ +2.62e-5 — marginal miss of the ±2e-5 band, within ±3e-5). New banked best 33.63871.
Lesson: even zero-failure salt-robust DQI legs show ~2-3e-5 GM period-to-period variation
(eps_plus estimate shifts R slightly); future salt-robust predictions use ±3e-5.

### 2026-12-19 — v212 prediction (pending board score)
Prediction: v212 (banked 7bfa + 339c2325 + chem 38fd6649 at 244,110,052.71268) scores
**33.63868448 ± 3e-5** (+6.4e-7 hidden-exact vs v211; all legs salt-robust). Submitted
ref 60096926 (gate zipsha d712f6c9aa96b92c). Displayed score likely 33.63871.

### 2026-12-19 — v212 prediction vs actual
Prediction: 33.63868448 ± 3e-5. Actual: ref 60096926 = **33.63871**
(Δ +2.56e-5, inside the refined ±3e-5 band) — **HIT**. The +6.4e-7 hidden-exact
chemistry gain is below the 5-decimal display, so the displayed banked best stays
33.63871 (tied with v211). Hidden-exact best tree is v212 (chem 38fd6649).

### 2026-12-19 — PRE-REGISTERED: Dream-RSI replay policy (harness change)
Replay predicts V=**0.93330885** for order=source_first + stagnation=3 vs
V=0.907514 for the old policy (+0.0258 replay units; 3 worlds x 5 rho values).
Measured outcome to check in 24 h: scored-candidate yield per 100 worker calls
over the next 24 h vs the prior 24 h baseline; and candidate mean cost trend in
work/evo/results.tsv. Deployment order is unchanged (source_first), so any
difference is attributable to the replay-level stop rule / policy machinery.
If yield does not improve, the replay objective needs re-tuning (lambda, rho
budget) — do NOT claim the paper's TB2.1 gain transfers automatically.

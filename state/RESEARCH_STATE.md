# RESEARCH STATE — live hypothesis queue (agent-maintained; rewrite freely)
# Format: H# | claim | mechanism | est GM | cheapest discriminating test | status | evidence | updated
# Rules: never re-run a KILLED test; re-rank by expected-GM/effort after each resolution.
# Last full re-rank: 2026-11-25 01:20 UTC (v148 submitted; chemistry frontier jump; H38 killed — see the LAST section)

> **NEWEST (2026-12-01 03:3x UTC): the board score is v158 = 33.32780
> (ref 59140932); the top-4 line is 33.82446 (David Pilný) ⇒ gap +0.49666.**
> **Both chemistry lanes are now closed on measurement and the third is closed
> with an exact structural certificate:** H56 (shape/prune) is KILLED on fit,
> cost AND truncation (fine ladder 14.92/15.00/15.16/17.42/20.89/25.67 mHa at
> B=136/128/120/112/104/96 vs a priced frontier that is only positive at
> B ≤ 90, and dropping 7 of 127 columns takes error_2 20 → 306 mHa *and raises*
> Λ); H58 (the `O(C)` row gauge in `lambda_h2`) is EXACT but already exploited
> (the shipped basis beats 30 random restarts of the gauge search); H57 (a
> better loader at the fixed shape) is the only lane left and it is blocked on
> **capability** — everything below is that story.

## NEXT WAKE — do exactly this, in order

1. **Read `work/recon/lambda_rowgauge_2026-12-01.md` first** (5 min).  It is this
   wake's only new structural result: the score is invariant under a
   9,315-dimensional orthogonal group except in `lambda_h2`, `lambda_h2` is worth
   `0.0835 · ΔΛ` in `lambda_eff`, and the shipped basis is already the gauge
   optimum.  **Do not re-derive it, and do not search the orbit again** — the
   pre-registered closure test (30 random restarts per bank) is in the note.
2. **Check the three live facts before touching anything:** `work/harvest/PENDING.tsv`
   must be empty (it is), the public catalogue must still have no chemistry family
   with `T_angles < 6,608` (else harvest it), and `kaggle kernels list` for anything
   newer than v158 (last sweep 2026-12-01 03:2x found only alexchilton's 33.33
   survivability table, re-run, no new bytes).
3. **H57 opening move (BUILD, the only lane).**  The loader problem is exactly
   this: 15 circuits, each 128 qubits (= 11 selection + 35 word + 82 workspace,
   `QUBIT_CAP = 128` is a HARD reject — `score_from_metrics` returns `inf` above
   it, so the "free 128…333 qubit" line in older notes is **wrong**), each
   computing 35 Boolean functions of an 11-bit address.  Ours: 3,304 Toffolis/pass
   = 1,543 cached ANDs + 1,761 products; proven floor
   `Σ_o rank_o/4 = 2,867/pass`.  Target: **≤ 3,019/pass** (that alone is the
   whole top-4 gap).  Acceptance: every loader `words_match: true` under the
   official `recover_words_from_circuits` for ≥ 4 seeds AND total L < 3,020.
   Cheapest first step: the *span* formulation — with XORs free, a loader is a
   choice of ≤ 199 quadratic monomials `(linear)·(linear)` in 11 bit-variables
   whose GF(2)-span contains the 35 truth tables; solve it as a set-cover /
   matroid-parity problem over the 2,048-address truth table.
4. **What NOT to re-test** (all measured, all cost a wake): `--prune-b` on the
   shipped table (catastrophic, +Λ), the ThemBones engine at B=127 with the
   shipped wired basis (`--wirebasis`, `C4_DROP=1`, `--inj`, `--dumpg` all fail
   to close `k=0` past group 25 in 600 tries), any `(9,B≤64,46)` fit at ≤ 20 mHa
   (capacity curve measured), the `brot=6`/`β=6` ladder, and the `z`-only λ radial
   direction (0.003 %).
5. **NO-SILENT-DAY deadline = 2026-12-01 05:28 UTC** (24 h after v158).  The
   recorded research reason (already in `KERNEL_WATCH.md`): no better gated tree
   exists — v158 is at the public frontier (best public 33.32784), and the two
   remaining lanes price at +0.497 to +2.72 GM only *after* a factorisation or a
   loader family that does not exist yet.  Submission is impossible, not skipped.

## LATEST STATUS (2026-12-01 03:3x UTC) — **H58: the score has an exact `O(C)` row gauge; it is already exploited. H56 killed on the fine ladder + the priced frontier. H57 is the only lane and its blocker is now precisely stated (128-qubit HARD cap).**

* **H58 — the `O(C)` row gauge in `lambda_h2` (NEW, exact, and CLOSED).**  Reading
  `evaluate_dfthc_vectors` as algebra: with `W = H2_I - Σ_b w`, `X_rc = Σ_b w_rcb u u^T`,
  `h1' = H1 - (η/2)S + β1 I - Σ_rc W_rc X_rc`, the physics depends only on
  `Σ_c X_c⊗X_c`, `Σ_c W_c X_c` and `‖W‖_F²`.  For **any** per-bank `Q ∈ O(46)` the map
  `w[:,:,c] → Σ_c' Q[c,c']w[:,:,c']`, `H2_I[:,c] → Σ_c' Q[c,c']H2_I[:,c']` leaves
  **every** term invariant (`error_1`, `error_2`, `λ_h1`, `E_SOS`, `E_gap` — verified
  to 1e-16 on the shipped npz: `Δe1 = +4.6e-16`, `Δe2 = −1.7e-17`, `ΔE_gap = 0`) but
  changes `lambda_h2 = 0.25 Σ_rc (‖w_rc‖₁ + |H2_I_rc|)²`, i.e. it moves `Λ` and
  therefore the score.  This is a **9,315-dimensional exact flat direction in the
  score** except in one quadratic L1 functional.  Measured: a random `Q` gives
  `Λ = 552.75` (λ_eff 65.67); the shipped basis is `Λ = 283.01` (λ_eff 46.911).
  `lambda_h2 ≥ 0.25 ‖w‖_F² = 32.09` (rigid bound, 8.4× below the shipped 270.05), so
  the *L1 penalisation on the submitted basis*, not the target, sets `Λ`.  **But the
  gauge is already at its optimum**: Givens coordinate descent on the 46 rows (exact
  1-D minimisation over the full circle) moves the shipped basis by **0.000 %** in one
  sweep, and 30 random restarts per bank all land **13–20 % ABOVE** the shipped value
  (bank 2: random 328.03 → 225.15 vs shipped 188.41; bank 8: 212.43 → 128.35 vs
  113.15).  So the public frontier (283/291/308 across teams) is a *gauge attractor*,
  not an optimiser accident — the structural explanation the λ lane never had.
  Tool + full tables: `work/tools/chem_rowgauge.py`,
  `work/recon/lambda_rowgauge_2026-12-01.md`.  **No score; do not re-enter.**
* **H56 is KILLED on three independent measurements.**  (a) *Fit:* the fine ladder
  `qcc-chem-fine-ladder-1201` measured continuous `E2` = **14.92 / 15.00 / 15.16 /
  17.42 / 20.89 / 25.67 mHa** at B = 136/128/120/112/104/96 (≈ +0.5–0.6 mHa per
  dropped column; B=96 stalled at 25.67 even after a 1,800 s deep retrain), so the
  B ≤ 64 extrapolation is ≈ 45–70+ mHa.  (b) *Cost:* the **measured** engine L ladder
  is 3,304 (127, ours) / 3,902 (112) / 3,824 (104) / 3,779 (100) / 3,749 (96) / 3,672
  (90) / 3,582 (80) / 3,520 (72) / 3,467 (64) / 3,409 (58) / 3,347 (52) / 3,316 (46)
  ⇒ with the real `heurT`/`Q`, the priced frontier is **negative everywhere B ≥ 96**
  and only positive for B ≤ 90 (+0.142 at 90, +0.316 at 80, +0.818 at 72, +1.413 at
  64, +2.723 at 46) — i.e. the fit dies exactly where the cost starts to pay.
  (c) *Truncation:* dropping just 7 of the 127 shipped columns takes `error_2`
  20.0 → **305.7 mHa** and *raises* `Λ` (283.01 → 291.58, λ_eff 46.91 → 111.99);
  B=46 gives 6,226 mHa / λ_eff 608.  So "prune to cut lambda_h2" is dead in both
  directions (error and Λ move the wrong way).  Sanity check green: the probe
  reproduces the shipped `e1 = e2 = 20.000 mHa, Λ = 283.013, λ_eff = 46.911, PASS`.
  Evidence: `work/recon/chem_bank_truncation.json`, `/tmp/opencode/h56fine/out/reports/`.
* **H57 (the only live lane) — the blocker is now exactly stated.**  A loader is
  15 circuits each capped at **`QUBIT_CAP = 128` hard** (`score_from_metrics` returns
  `inf` above it) = 11 selection + 35 word + **82 workspace**, computing 35 Boolean
  functions of an 11-bit address.  Ours: 3,304/pass = 1,543 cached ANDs + 1,761
  products; the proven floor is `Σ_o rank_o/4 = 2,867/pass`; H51 already proved the
  *plan* search inside this construction exhausted (0 duplicate products, 0 affine
  products, every feature used).  **Target ≤ 3,019/pass closes the whole top-4 gap.**
  The ThemBones engine is not the answer: at B=127 it cannot close `k=0` (fails at
  group 25 in 600 tries, with `--wirebasis`, `C4_DROP=1`, `--inj`, `--dumpg` all
  tried) and reaches only 229 Toffolis on `angle_k_4` vs our shipped 212, i.e. ~3,570
  at our shape.  **Correction to older notes:** the "loader qubits ≤ 333 are free"
  line is WRONG for a submission — it is only true of the *cost model* `Q`; the
  ANGLE family is hard-capped at 128 qubits, so the extra workspace is not usable.
* **State:** 0 submissions today (5 available), 0 Kaggle kernels running,
  `work/harvest/PENDING.tsv` empty.  arXiv: 0 new papers on 8 watches.  Kaggle
  discovery: nothing newer than v158; `alexchilton/33-33-lb-which-circuits-survive-private-salt`
  re-ran at 01:26 and was re-adjudicated `research-ledger` (8-salt survivability
  table, no new bytes).

## LATEST STATUS (2026-12-01 02:20 UTC) — **the loader-synthesiser blocker is DISSOLVED; the (9,46,46) stage prices at +2.7233 GM and the only remaining gate is the fit; post-hoc quantisation measured dead (139.7 mHa @β=8, 252.8 mHa @β=7)**

* **We have a working table→circuits loader synthesiser and it is verified.** Team
  ThemBones' Apache-2.0 engine `chem_c4_build.py` (already in
  `work/gens/q2026_v154/chemistry/repo/.cache/public_thembones_31679_2026-11-20/gen/chem/tools/`)
  + leotang09's T7421 patcher (`chem/tb_loaders.py`, four *asserted* substitutions,
  `CHEM_BROT`/`CHEM_HB` from the table) emits all 15 ANGLE_k loaders for **any** β=7
  word table.  `work/tools/chem_loader_synth.py` does prune→synthesise→emit→**official**
  `recover_words_from_circuits`→price in ~3 s.  Every family below reproduces its word
  table **exactly on every address, forward and reverse**.

  | shape | rows | L/pass | qubits | cost | Δ GM |
  |---|---:|---:|---:|---:|---:|
  | (9,127,46) shipped | 1,219 | 3,304 | 128 | 249,036,492 | 0 |
  | (9,112,46) | 1,084 | 3,902 | 117 | 271,189,113 | −0.933 |
  | (9,96,46) | 940 | 3,749 | 108 | 256,902,002 | −0.344 |
  | (9,64,46) | 652 | 3,467 | 90 | 219,873,120 | **+1.4133** |
  | (9,46,46) | 490 | **3,316** | 80 | 196,756,251 | **+2.7233** |

  The ladder is **non-monotone in B**: the loader cost is set by the *address-bit
  count* (11 bits while A>1,024, 10 while A>512, 9 below), not by the bank count —
  which is why B=112/96 are worse than B=127 and B=64/46 are better.  The rank
  theorem's break-even L_crit = 4,760 is irrelevant now: we are 30 % under it.
  Deep note: `work/recon/chem_loader_synth_2026-12-01.md`.
* **The engine does NOT give a free L win at the current shape.** With default plans it
  emits 229 Toffolis for `angle_k_4` vs our shipped 212 (and cannot close `angle_k_0` in
  400 tries) ⇒ ~3,570/pass at B=127.  Our 3,304 (maoxin123 wired-block loaders) is still
  the best public number (T7421 families are 4,640–4,760).  An L win at fixed shape needs
  a better wired-block plan search → **H57**.
* **Post-hoc quantisation is measured dead.**  `work/tools/chem_beta7_post.py` relaxes the
  kit's β whitelist **in memory** (`encode_vectors` supports 1≤brot≤30; only
  `canonicalize_words`/`validate_compact` hard-code 8..12) and runs the kit's exact
  post-processing on the (9,112,46) continuous solution (17.619 mHa):
  **β=8 → 139.7 mHa, β=7 → 252.8 mHa** (error_1 21.8/45.5 mHa).  7–12× over the cap ⇒
  **QAT is mandatory for any new table**; the shipped 19.267 mHa at β=7 exists only
  because c1d was trained with quantisation in the loop.
* **So the gate is now purely the factorisation**: continuous E2 = 11.33 / 12.43 / 12.56 /
  17.62 / 26.40 mHa at B = 143 / 132 / 130 / 112 / 96 (≈ +0.5 mHa per dropped column,
  B=96 stalled even under deep retrain) ⇒ B=64 ≈ 45–55, B=46 ≈ 70+ mHa.  The fine ladder
  (running) is the test of that extrapolation.
* Queue: `work/harvest/PENDING.tsv` emptied (13 rows adjudicated this wake; ozertuu's
  33.32786 "apex" = our invsqrt + a worse DQI + konrad's chemistry weight refit
  a066c07f at 249,036,084.008495, i.e. +0.000018 GM with the loaders unchanged — recorded
  as an adopted-component candidate, not a submission).

## LATEST STATUS (2026-12-01 00:45 UTC) — H55 killed by proof; H56's loader model FALSIFIED by a GF(2) rank theorem (address lever ≤ +0.9 GM, the real lever is heurT+Q, +2.75 GM); kernel running

* **A theorem about the target, not about our factor.**  `error_2 ≥ tail(R·min(B,C))`
  where `tail(L) = ‖h − best_rank_L(h)‖_F`.  Measured on the official target
  (`D = 2926`, `‖h‖_F = 12.184185`): `tail(240) = 42.345 mHa`, `tail(276) =
  24.890 mHa`, **`tail(290) = 20.000 mHa` (the hard floor)**, `tail(414) =
  3.506 mHa`.  So **H55's (6,96,40) is mathematically impossible** — 2.1× the
  budget before any fitting — and it is **KILLED with no GPU run** (11 s of CPU).
  Tool: `work/tools/chem_rank_bound.py`.
* **Our own tree sits exactly on the line and wastes 5.70× of the headroom.**
  (9,127,46) has `rank_x = 414` (measured by SVD, equal to the cap) and
  `tail(414) = 3.506 mHa`, but the shipped factor's error is **19.997 mHa**
  (continuous) / **20.0000 mHa** (7-bit words).  That 5.70× is why the practical
  requirement is `rank ≥ 414`, and why the new lane holds `R·C = 414` fixed.
* **H56 — the loader model is FALSIFIED; the shape lever survives through `heurT` + `Q`.**
  H56 assumed the loader is linear in `76 + R·B` (2.7104 Toff/address), which
  predicted B=46 ⇒ `L = 1,325` ⇒ **+8.65 GM**. **That is wrong.** Every loader
  product's value table `M[bank, low]` is a sum of two bank outer products, two
  mixed and one low outer product ⇒ **GF(2) rank ≤ 4**, so
  `products ≥ Σ_o rank_o/4` and `L ≥ 15·(82 + Σ_o rank_o/4)`. Measured
  `Σ_o rank_o = 413…480`/loader ⇒ products ≥ 109, floor **2,867/pass** vs the
  3,304 we ship. Rank is **invariant in the bank count** (77 → 6,547; 31 →
  6,499, −0.73 %; 16 → 6,173), so fewer addresses buy **zero** products: the
  whole address lever is 874 of T=13,108 = **+0.9 GM**, and the (6,127,69)
  re-split is **+0.03 GM**. The genuine lever is `heurT`+`Q` at unchanged
  loader cost: **(9,46,46) ⇒ T 13,108→10,842, Q 405→386, 0.7883× = +2.750 GM**;
  a 14,886-shape scan under `R·min(B,C) ≥ 414` puts the **whole lane's optimum at
  (13,33,32) +2.801 GM**, only +0.05 above (9,46,46), so no further shape search
  is warranted (and `R>9` cannot even reach the rank cap from a split: 354/420 at
  (12,35,35)). At the 2,867 loader floor (9,46,46) is
  **+3.775**. Break-even loader cost **L_crit = 4,760/pass**, so the 490-address
  table only has to match our rate, not beat it. Proof + tool:
  `work/recon/chem_loader_rank_2026-12-01.md`,
  `work/tools/chem_loader_rank_bound.py` → `work/recon/chem_loader_rank.json`.
  Kernel `badboyhalo1801/qcc-chem-shape-prune-b46-1201` is **RUNNING** the
  ladder `112 → 96 → 64 → 48 → 46` from the public T7421 (9,143,46) factor.
* **The one real dependency left: the fit — and it is now quantified as hard.**
  Both routes to the winning shapes start **145–200× too high**: raw Schur
  prune of `c1d_final` → (9,46,46) at 2,691.6 mHa; ViberTeam `split_initialize`
  from our shipped (9,127,46) → (9,46,46) at **2,915.7 mHa** (and for `R>9` it
  does not even reach the rank cap: 387/420 at (10,42,42)); the DCT initialiser
  is 163× above the *trained* value at our own shape, so it is useless as a warm
  start.  Tool `work/tools/chem_shape_split_probe.py`.  Mitigation: the public
  T7421 recipe only ever pruned **13 columns** (143→132→130), so the coarse
  1,500 s ladder is replaced by a **fine ladder** (≤8 columns/step,
  13 steps, 1,200 s each) in `badboyhalo1801/qcc-chem-fine-ladder-1201`
  (RUNNING).  Pre-registered probabilities in `work/CALIBRATION.md`: B≥112 0.35,
  B=96…80 0.35, B=64…52 0.22, **B=46 only 0.08**.
* **Sensors this wake (00:19–00:45 UTC):** `arxiv.check_alerts` ⇒ **0 new papers
  across all 8 watches**; Kaggle MCP `search_notebooks` discovery found one new
  release, `lestep/vqcc-hybrid-v36` — a **hybrid assembly** notebook that
  splices other authors' public datasets (alexchilton 33.32 zip, maoxin123
  37-qubit invsqrt 60,639, varianceofx 3,357-Toffoli dfthcsos) ⇒ every component
  is dominated by ours, closed as `dominated`.  `work/harvest/PENDING.tsv` is
  **empty** again (2 rows adjudicated: lestep + the santa-2026 re-surface;
  `work/harvest/ADOPTED.tsv` is the record).
* **Sensors, previous wake:** `arxiv.check_alerts` ⇒ **0 new papers across all 8
  watches**; Kaggle MCP discovery found `codrin18/vqcc-private-circuits`
  (priced officially: invsqrt 129,444.62, chemistry 787.9e6 — dominated on two
  legs) and `anazemcev/vqcc-viberteam-verified-circuits` (R6/B144/C127, official
  PASS **880,090,620.97** — 3.5× worse, but it ships the shape-parameterised
  source that H56 now runs on).  `work/harvest/PENDING.tsv` is **empty** (61
  rows adjudicated; `work/harvest/ADOPTED.tsv` is the record).


* **v158 is the current board score: 33.32780** (ref `59140932`, COMPLETE
  2026-11-30 05:28:36 UTC).  Predicted **33.32772**, residual **+0.00008**.
  Tree = maoxin123's 36-qubit invsqrt `c52e0b946cdd58bf` (official PASS
  60,566.49055755214) + our clean-drawing DQI `6f292c66cf0b24c0` + our chemistry
  `cb4ff0b9` (official PASS 249,036,492.05325943).  In-kernel receipt
  `work/receipts/V158_RECEIPT.json` (verdict `V158-RECEIPT-PASS`, moat-lab v77),
  gate zip sha `a98792bc7cbbfffe`.  **3 submissions remain today.**
  Top-4 line = David Pilný **33.82446** ⇒ gap **+0.49666**.  Public frontier =
  dennis6886's tree at **33.32784** (we are 0.00004 behind it, inside salt
  noise).
* **THE PUBLIC CIRCUIT CATALOGUE IS IN.**  `manwithacat/vqcc-apache-public-circuits`
  (10.26 GB, Apache-2.0) is the **complete catalogue of all 818 public circuits**
  of the three tasks, with each one's official-verifier cost, shape, lineage and
  licence.  Recomputed from its `manifest.csv`: the public minimum of every
  leg **equals ours to the last digit** — invsqrt 60,566.4906 (`c52e0b94`),
  dqi 305,024,406,163.35 (`6f292c66`), chemistry **249,036,492.0533** (`7e1d1d91fe04`),
  and the catalogue's minimum `T_angles` over all 506 chemistry rows is
  **6,608 = our 3,304 loader Toffolis per pass**.  **No public circuit beats
  any of our three legs, and no public chemistry family has shorter loaders
  than the ones we ship.**  (The "small-file" chemistry families in the
  catalogue are *older shapes* at 294–296e6, not cheaper loaders.)
  Evidence: `work/recon/manwithacat_release_sweep_2026-11-30.md`.
* **THE CATALOGUE ALSO SHIPS CAPABILITY.**  The same author publishes a
  **loader workbench** (exact loader IR: lift ⇄ emit ⇄ redundancy ⇄ merge
  scans), the **519-row negative-results ledger** with numbers, an **agent
  toolkit** (QHDL, dfthc-refit, DQI fast ranker, exact bilinear certificates),
  a **loader formal checker**, a **modular parts catalogue** and the
  **kickmix fork wheels**.  All harvested to `work/gens/manwithacat_*_2026-11-30/`.
* **H51 (KILLED — FALSIFIED BY OUR OWN MEASUREMENT, 2026-11-30).**  The
  premise was "the 4 loaders with only 96 products (k1,k5,k7,k11) are cheaper,
  so port their construction".  **They are not cheaper: they cost MORE.**
  Measured by re-emitting every published loader with the published compiler
  (`work/tools/chem_loader_plan.py`): the four `BS` **sliding-window** loaders
  cost **240 Toffolis each**, the ten `KS` **static-plan** loaders cost
  **205–213**.  The window buys ~34 fewer products but pays ~62 MORE cached
  ANDs ⇒ **the 35-product gap is not a saving**.  The earlier claim "up to
  +0.51 GM from porting the window construction" is **WRONG and is withdrawn**;
  porting it would cost **−0.05…−0.06 GM**.  The plan-level audit
  (`work/tools/chem_plan_stats.py`, all 10 static plans) finds **0 duplicate
  (U,V) products and 0 affine products** over 1,279 products (⇒ no free merges,
  no fold-into-readout savings), each product serves ~13 output bits on
  average, and all 99 features are used in products and readout (⇒ no dead
  cache wire).  **Restated lane: the plan IS the frontier object and the search
  INSIDE it is exhausted.**  Do not re-enter.
  Evidence: `work/recon/our_chem_loader_ir_2026-11-30.md`,
  `work/recon/goodpjw_v42_loader_compiler_2026-11-30.md`,
  `work/recon/chem_shape_landscape_2026-11-30.md`.
* **THE CHEMISTRY SHAPE LANE IS CLOSED (measured).**  `work/tools/chem_shape_landscape.py`
  groups all **506** public chemistry rows of the catalogue by shape
  (R,B,C,brot) ⇒ **22 distinct public shapes**; at the achievable λ_eff floor
  (46.9107 — the error budget is exactly saturated) **NONE of the 22 beats our
  cost**: our (9,127,46,7) shape is the unique global optimum at 249,036,492,
  and the next best public shape (8,143,44,8) costs **294.6e6 = 18 % worse**
  (its loader term alone is 4,022/pass vs our 3,304).  **A new shape cannot
  pay for itself; a new shape would have to come with a *better factorization*
  (lower λ_eff) AND a better loader plan.**  The catalogue also shows **no
  public `brot=6` family exists** (only brot 7/8/10/12) and **all 132 brot=7
  rows share `T_angles = 6,608`** ⇒ the loader plan, not the shape, is the
  frontier object.
* **H52 (brot=6) KILLED WITH NUMBERS.**  The r8 GPU run
  `qcc-chem-re-train-r8-b127-c46-brot6-v2-glob-npz` finished (exit 0,
  150,000 steps, 16,171 s): final brot=6 refit
  `e1=352.342 mHa e2=538.647 mHa Lam=606.318 Egap=11.7610 lam_eff=118.8423`,
  `passes=False`, **`best_feasible_lambda_eff = null`**, no `submission.npz`.
  The target was λ_eff ≤ 48.08 (R=8) / ≤ 46.44 (R=9).  The arithmetic: one
  lost word-precision bit costs ≈ **1.90×** in λ_eff while `T_total·Q_total`
  can improve by at most ≈ **1.10×** ⇒ the lane is unreachable by re-quantizing.
  (Its own brot=7 validation of the pruned R=8 warm start read λ_eff 62.42 —
  a false alarm: the validation compares a *pruned* npz against the R=9
  reference; the training itself plateaued at e2 ≈ 680 mHa.)
  **Corrected pass criteria** (the old ones used a wrong loader term — they
  hardcoded `ANGLES_TOF = 6608` for every shape) live in
  `work/tools/chem_shape_surface.py`: with the 30-bit loader term L=2,940/pass,
  R=9 needs **λ ≤ 49.29** for +0.50 GM / **≤ 51.54** to tie, R=8 needs
  **≤ 51.13** / **≤ 53.47**.  Even those are unreachable given λ_eff 118.84.
  Evidence: `work/recon/chem_loader_brot6_2026-11-30.md`,
  `work/recon/chem_shape_landscape_2026-11-30.md`.
* **DQI GF(2^12) bilinear lever CLOSED with an exact certificate.**
  `workbench bilinear-structure --modulus 0x1053` (our DQI's field) gives
  left/right/output flattening ranks all **12**, **0** rank-one cross products,
  **0** non-zero annihilating input pairs, **no split witness** ⇒ the
  multiplication tensor is full and no bilinear re-decomposition can lower the
  DQI's field-multiplier cost.  Do not re-run it.
* **DQI width CLOSED (measured).**  `work/tools/dqi_wire_liveness.py` over the
  whole KMX assembly: **peak simultaneous live wires = 900** ⇒ Q = 900 is the
  packing floor for the Tony-Li family.
* **SomeJoint / ACC1 family measured WORSE than ours (closed).**  Both of
  Pilný's entry points build locally: 883 q / 483,503 Toffolis and 897 q /
  454,252 Toffolis vs our 900 q / 318,972 ⇒ `Q²×T` is 46 % worse.
* **Tony Li's DQI generator is now rebuildable byte-for-byte locally**
  (`work/recon/tonylica_dqi_generator_harvest_2026-11-30.md`): release
  `4b572141…` (69,782,188 instructions, 318,972 Toffolis, Q=900) and
  `--pa001` `3e079631…` (319,028 Toffolis, **56 worse** ⇒ dominated).
* **MCP sensors this wake:** `arxiv.check_alerts` ⇒ **0 new papers across all
  8 watches**; `kaggle.search_notebooks` + `search_datasets` +
  `list_dataset_files` + `download_dataset` all answered.  The Kaggle MCP OAuth
  refresher (`harness/mcp_auth_refresh.py`) works and is **now wired into
  `harness/campaign_wake.sh` as Stage 0.45** (before the MCP pulse), so the
  user-scoped Kaggle MCP sensors can no longer go stale between wakes.
* **Top-4 gap and the remaining credible paths.**  Gap to David Pilný's
  33.82446 is **+0.49666 GM**.  Every *adoption* path is closed (the public
  catalogue's minimum of each leg equals ours to the last digit), every
  *chemistry-shape* path is closed (0 of 22 public shapes beat us at the λ
  floor), the chemistry *plan* interior is exhausted (0 duplicate / 0 affine
  products), brot=6 is dead, DQI width/bilinear/Toffoli are dead, invsqrt 36 q
  is the floor.  **What remains open is (a) the invsqrt private-salt
  robustness question — the only salt-sensitive leg — and (b) any mechanism
  that is not in the public catalogue at all.**  This wake measures (a) with
  the official verifier at five salts.

## OLD STATUS (2026-11-23 01:20 UTC)

* **v146 is the new SCORED BEST: board 33.17029** (ref `58749949`, COMPLETE
  2026-11-23 00:34:54 UTC).  Prediction
  33.1703303503537523913065411197878713240478112544176321620074 → displayed
  error **-0.00004035**, inside the public-salt band (v144: -0.00004472).
  v146 = invsqrt `bb676b95f94c` + DQI `4b5721411adc239f` + chemistry
  `e7f08627208c` on the shared 3,357-T loaders.  Evidence:
  `work/receipts/V146_BOARD_SCORE.tsv`, `work/receipts/V146_RECEIPT.json`.
* **Scored-best predecessor:** v144 (ref `58713892`, board 33.14394).
* **v145 = the exact 18 bytes of `ozertuu/google-quantum-ai-vqcc-33-170350` was
  REJECTED by the gate.**  moat-lab v59 ran the unchanged official DQI
  verifier on the exact snapshot bytes: 2 value errors / 102,400 shots, cost
  307,632,423,468.0979 instead of the claimed 305,041,160,753.34.  The removed
  `CCZ q63 q507 q204 if b49140` is NOT redundant (the public log only
  verified chemistry).  Implied composite 33.0769512773 — **-0.067033 GM versus
  v144**, so submitting it would have hurt.  Evidence:
  `work/receipts/V145_MOAT_RECEIPT.json` (verdict V145-RECEIPT-FAIL),
  `work/recon/public_harvest_2026-11-23_v145_reject.md`.
* **NEW TOP HYPOTHESIS H30 — the q2026-v154 GENERATOR-SOURCE lane.**  The
  never-radar-seen kernel `dziyanavalenta/q2026-v154-submission-nb` ships
  **generator sources** for all three legs (isr / DQI / chemistry), each a
  fail-closed traced package (`build.py` + `BUILD.json` + `MANIFEST.json` +
  `SHA256SUMS` + `RECIPE.json`), preserved at `work/gens/q2026_v154/`.
  Its v154 *tree* is dominated (measured: invsqrt PASS 62,993.5511616945 @
  39 q vs our 60,927.57739905387 @ 37 q; chemistry PASS 256,334,995.4141029
  vs our 251,089,557.46576697), but its ISR bundle contains
  `invsqrt_fc_narrow.py` — the *checkpoint-schedule carry narrowing* mechanism
  that the H24 lane proved was the only route to fewer wires — plus a lane
  search, a cubic-rank compressor, a SAT tail optimiser and LUT/angle
  synthesis.  Evidence: `work/recon/q2026_v154_generator_sources_2026-11-23.md`.
* **H30 progress (2026-11-23 01:2x UTC).**
  * The ISR generator **builds byte-exactly locally** (exit 0, every
    `SHA256SUMS` entry MATCH) — the capability works.
  * **T1a (`I39_CAPS=H1=38,DIV1=38,DIV2=38,END=38`) is INCONCLUSIVE, not a
    kill**: the emit fails with *"no schedule within 1 temporaries"* inside
    the **H1** section (`invsqrt_fc2_patch_h1c.py:889 c.tag("H1")` →
    `chiprog.emit`).  Baseline anatomy: `cap 39 live 37 C 2` — **37 live
    wires + 2 clean wires = 39**.  The binding constraint is the *live* count
    at H1 (a 38 q plan needs live <= 36 there), not the DIV/END caps.
  * The leader's own `inv_i39_relabel.py` (an exact busy-segment relabeller,
    HMR outcomes 0/1 and two random seeds) **confirms** both circuits are at
    their peak: our 39 q generator build → "peak busy 39"; the public 37 q
    build → "peak busy 37".  `inv_i39_xpair.py` removes 69 redundant X-X
    pairs from the public 37 q build but does not lower its peak busy width.
  * ⇒ the width prize needs a **live-count reduction at H1** (one fewer live
    wire) or a different accumulator schedule, not a relabel.
* **Chemistry cross-matrix measured (9 cells, `work/tools/chem_cross_sweep.py`):
  the public floor is confirmed and NOT beatable by mixing tables with foreign
  loader sets.**  Best cell remains ours 3,357-T loaders + `e7f08627` =
  **251,089,557.46576697**; the v154 table on our loaders gives 251,164,958
  (+75,401) and our table on the v154 loaders gives 256,258,042 (better than
  v154's own 256,334,995 by -76,953).  3 of 9 cells FAIL.  ⇒ chemistry lane:
  no public headroom.
* **Queue: 9 new radar rows + 4 competition kernels the radar never saw were
  pulled and adjudicated; PENDING is empty again.**  New standing check added:
  **diff the competition kernel list against ADOPTED every wake** (the radar
  alone missed 4, including the v154 generator release).
* **Frontier: 33.83493** (`Entangled Team`); codebeforework 33.54018, Two-Qubit
  Gate 33.51863, Schrodingers Cats Lived 33.51568.  Corrected thresholds (the
  previously quoted 58,237.0814940 was the *old* leader 33.67349's threshold):
  matching 33.83493 needs an inverse-square-root cost <= **57,407.3438787498**;
  beating codebeforework needs <= **58,934.1648**.  With the 39 q generator
  build's per-wire cost 1,581.954652990519, a **37 q** build scores 58,532.10
  → GM **33.6168** (2nd place) and a **36 q** build scores 56,950.16 → GM
  **33.9252** (1st place).  One Toffoli removed at 37 q ≈ **+0.0067 GM**; a
  1 % cut in any single leg ≈ **+0.1105 GM**.
* Two further public DQI variants were found and are NOT adopted:
  `1e6787a0…` (v144's DQI with `CCZ q103 q54 q163` replaced by `CZ q103 q54`,
  published by asteriospanoras / evgendvorkin / hassanabdulhafid) and
  `141f02ac…` (ozertuu).  The first would be worth ~+0.000017 GM *if* the
  official verifier accepts it; it has never been verified, and the ozertuu
  sibling shows how such edits fail.
* **H24 width lane, measured 2026-11-23 (`work/recon/h24_width_state_2026-11-23.md`):**
  the 39 q generator build was rebuilt byte-exactly (SHA `68eb8c13ebc75…`,
  24,387 ops, 39 wires) and profiled: **0 mergeable wire pairs**, peak
  **39 live wires** (all wires) over 11,791 ops.  The pipelined carry rewrite
  is now **semantically exact** (state + phase equal on forced-zero,
  forced-one and 3 labelled random HMR streams) but does not lower the peak.
  The peak is the divider's **CSWAP sorting network**: 39 = 22 x-register + 15
  permutation participants + 2 control/scratch (q34, q35).  ⇒ A 37 q/38 q build
  of this generator needs an **algorithmic divider rewrite** (streaming divider
  with one carry + one buffer), not wire re-allocation, affine recomputation or
  a local gate patch.  This is now the only route to the 33.83493 leader.

## QUEUE (ranked)

H56 | **The chemistry PARAMETER-COUNT lever: prune B at fixed R=9, C=46 — the rank is unchanged, `heurT`+`Q` fall** (the loader does NOT fall: GF(2) rank ≤ 4 per product ⇒ rank-invariant in the bank count) | `error_2 ≥ tail(R·min(B,C))` (proven) with `R·C = 414` held ⇒ rank and error budget unchanged; the official `heuristic_costs` then gives T 13,108→10,842 and Q 405→386 at (9,46,46) ⇒ **0.7883× = +2.750 GM** at the SAME loader cost 3,304/pass (a 14,886-shape scan under rank ≥ 414 puts the lane optimum at (13,33,32) +2.801, only +0.05 above (9,46,46); R≥14 explodes Q to 622 ⇒ −2.05, and R>9 cannot reach the rank cap from a split — 354/420 at (12,35,35)). At the rank floor 2,867/pass it is +3.775; break-even loader cost **L_crit = 4,760/pass**. FALSIFIED sub-claim: the loader is NOT linear in the address count — 77 banks→6,547 rank, 31→6,499 (−0.73 %), 16→6,173 ⇒ the address lever alone is ≤ +0.9 GM and the (6,127,69) re-split is +0.03 | Kaggle GPU kernel **`badboyhalo1801/qcc-chem-shape-prune-b46-1201`** (RUNNING, pushed 2026-12-01 00:5x UTC): `curriculum.run` prune ladder `112 → 96 → 64 → 48 → 46` from the public T7421 `c1d_final.npz` (9,143,46), `total_seconds=18000`, `stage_seconds=1500`, brot `(8,7)`. Each stage prunes, trains 60 % L-BFGS + 40 % full-H GN, and on `E2 < 0.020` quantizes and runs `compile_verify` (the unchanged official verifier). Builder `work/tools/build_shape_fit_kernel.py`; local smoke test green (warm E2 19.267 mHa) | **KILLED (measured on three independent axes, 2026-12-01 03:3x UTC). The KILL trigger below was met: the fine ladder gives 20.89 mHa at B=104 and 25.67 at B=96, so no B ≤ 64 can clear the 20 mHa cap, while the priced frontier is negative everywhere B ≥ 96. Retained for the record: the LOADER side is solved and verified.** 2026-12-01 02:20: `work/tools/chem_loader_synth.py` synthesises all 15 loaders for any β=7 table and the **official** simulator reproduces the words exactly ⇒ L = 3,316/pass at (9,46,46) ⇒ **+2.7233 GM** (3,467 at (9,64,46) ⇒ +1.4133; 3,902/3,749 at B=112/96 ⇒ −0.933/−0.344). The old "loader synthesiser is the real blocker" line is **RETRACTED**. Post-hoc quantisation is measured dead (β=8 139.7 mHa, β=7 252.8 mHa on the B=112 continuous solution) ⇒ QAT mandatory. **KILL evidence (2026-12-01 03:3x):** (a) fine-ladder continuous E2 = 14.92/15.00/15.16/17.42/20.89/25.67 mHa at B=136/128/120/112/104/96 (B=96 deep-retrained 1,800 s, no progress); (b) the MEASURED engine L ladder 3,304/3,902/3,824/3,779/3,749/3,672/3,582/3,520/3,467/3,409/3,347/3,316 at B=127/112/104/100/96/90/80/72/64/58/52/46 priced with the real heurT/Q gives ΔGM −0.344 at B=96, +0.142 at 90, +0.316 at 80, +0.818 at 72, +1.413 at 64, +2.723 at 46; (c) truncating 7 of 127 columns takes error_2 20.0 → 305.7 mHa AND raises Λ 283.01 → 291.58 (λ_eff 111.99), B=46 → 6,226 mHa, so pruning is catastrophic in both directions. **Do not re-test.** | 2026-12-01 (KILLED 03:3x UTC)
H57 | **Loader L at the FIXED shipped shape (9,127,46): a better wired-block plan search can cut 3,304 → the rank-theorem floor 2,867/pass ⇒ up to +0.79 GM, with ZERO accuracy / quantisation / draw risk** (the npz is untouched; only the 15 circuits change, so λ_eff, error_1, error_2, E_gap and the DQI/invsqrt legs are bit-identical) | `cost = λ_eff·T·Q` with `T = 2L + 6,500`, `Q = 405`, `λ_eff = 46.910659036468` ⇒ **1 Toffoli/pass = 0.001693 GM**; floor `Σ_o rank_o/4 = 2,867/pass` (`work/recon/chem_loader_rank.json`); our 3,304 is maoxin123's wired-block design (82-AND cache, 128 q), the public best (T7421 families 4,640–4,760); the ThemBones engine at *default* plans gives ~3,570 at this shape (229 vs 212 Toffolis on `angle_k_4`, and `angle_k_0` does not close in 400 tries) | cheapest test: `chem_c4_build.py` on the shipped table **with the wired path** (`eg.block_set` → `emit_c4` + kappa wires, plus `--inj g=plans.json` from `--dumpg` + the annealer `chem_c4_g0plans.py`/`chem_c4_ns.py`) and check `angle_k_4 < 212`, `angle_k_0 < 245` | **OPEN — the SOLE live lane; its opening measurement is now recorded (and it kills the engine route).** 2026-12-01 03:3x: the ANGLE family is hard-capped at `QUBIT_CAP = 128` (`score_from_metrics` returns `inf` above it) = 11 selection + 35 word + 82 workspace, so the "free 128…333 loader qubits" line in older notes is WRONG for a submission. H51 already proved the plan search inside our construction exhausted (0 duplicate products, 0 affine products over 1,279 products, all 99 features used). ThemBones engine measured at our shape: `k=0` cannot close (fails at group 25 in 600 tries; `--wirebasis`, `C4_DROP=1`, `--inj`, `--dumpg` all tried) and `angle_k_4` = 229 Toffolis vs our 212 ⇒ ~3,570/pass, i.e. WORSE than 3,304. So the lane needs a NEW synthesis, not a re-plan: formulate a loader as ≤199 quadratic monomials `(linear)·(linear)` over the 11-bit address whose GF(2)-span contains the 35 truth tables (XORs are free in the cost model), floor `Σ_o rank_o/4 = 2,867/pass`, target **≤ 3,019/pass = the whole +0.49666 top-4 gap**. | 2026-12-01 (opened, blocker stated)
H58 | **The `O(C)` row gauge in `lambda_h2`: for ANY per-bank `Q ∈ O(46)`, `w[:,:,c] → Σ_c' Q[c,c']w[:,:,c']` + the same rotation on `H2_I` leaves `error_1`, `error_2`, `λ_h1`, `E_SOS`, `E_gap` EXACTLY invariant (verified to 1e-16 on the shipped npz) and changes only `lambda_h2 = 0.25 Σ_rc (‖w_rc‖₁ + |H2_I_rc|)²`** — a 9,315-dimensional exact flat direction in the score, worth `0.0835 · ΔΛ` in `lambda_eff` | `Σ_c X_c⊗X_c`, `Σ_c W_c X_c` and `‖W‖_F²` are all `Q`-invariant by `Q^T Q = I`; the *submitted basis* is not. Rigid bound `lambda_h2 ≥ 0.25‖w‖_F² = 32.09` (8.4× below the shipped 270.05) ⇒ the L1 penalisation on the basis, not the target, sets `Λ` | a random `Q` gives Λ 552.75 / λ_eff 65.67 vs shipped 283.01 / 46.911, so the lever is real and large in principle | Givens coordinate descent on the 46 rows (exact 1-D minimisation of `a_c² + a_c'²` over the full circle `t ∈ [0,π)`; `t → t+π` negates both rows) + 30 random restarts per bank | **CLOSED (measured): the gauge is already at its optimum.** Shipped basis: 0.000 % change in one full sweep (the subgradient condition of the very functional the fit was penalised on already holds). Random restarts of the same search land 13–20 % ABOVE the shipped value and never below it (bank 2: random 328.03 → 225.15 vs shipped 188.41; bank 8: 212.43 → 128.35 vs 113.15) | `work/tools/chem_rowgauge.py` (20 s, zero-risk: nothing it writes touches a submitted byte), `work/recon/lambda_rowgauge_2026-12-01.md` | 2026-12-01

H55 | **Shape-forward: a smaller (R,B,C) cuts the loader ∝ N+R·B and state prep ∝ R·B·C** — target (6,96,40,6) | smaller shapes shrink both terms | the +2.9 GM estimate | (superseded by the rank bound) | **KILLED 2026-12-01 by a proof, no GPU needed:** `rank = 6·min(96,40) = 240` and **`tail(240) = 42.345 mHa`** — 2.1× the entire 20 mHa budget *before any fitting*.  (6,127,46) is also dead (`tail(276) = 24.890 mHa`).  The hard floor is `R·min(B,C) ≥ 290`; our 414 has only 5.70× headroom, which is exactly why rank is the scarce resource.  **Do not re-open the (6,96,40) family.**  Evidence: `work/recon/chem_shape_forward_lane_2026-12-01.md` | 2026-12-01

H51 | **A cheaper *plan* for our own chemistry loaders: the 11 high-cache-heavy loaders pay 123–131 products while 4 mixed-cache-heavy loaders pay 96, on the same table and the same 82 cache wires** | our family is a **chained mixed-cache construction** (measured: 3,304 Toffolis/pass = 1,543 cached ANDs + 1,761 products; k2 = 82 cached + 131 products; k1 = 144 cached + 96 products), and it is **not in the public 403-family corpus (22 Nov)** — so the ledger's "0 redundant ANDs / 0 merges / 0 spare caches" results do not apply to it. The workbench gives the *exact* IR (features, carrier schedule, GF(2) readout, 2,048-address checks) and can **emit** any edited IR back to a circuit, so a plan search is now a pure search over IRs with an exact checker.  **AND (2026-11-30, second half of the wake) goodpjw2008's v42 publishes the missing half: the loader CONSTRUCTOR and the PLANS.**  `build_loader(P, sel, wq)` emits a static plan (68 bank + 6 low + 8 mixed caches, 128 q) and **`build_window(b, wq)` emits a SLIDING-WINDOW loader** — a different construction that can use 143 bank features on 82 ancillas ("computed when a product needs it, released when nothing later needs it").  **The 4 loaders with only 96 products (k1,k5,k7,k11) are exactly the 4 `build_window` programs (`BS`); the ten 123–131-product loaders are the static plans (`KS`).**  **MEASURED 2026-11-30: this premise is FALSIFIED — the window construction is MORE expensive, not cheaper.**  The `BS` window loaders cost **240 Toffolis each** (k1, k5, k7, k11 all 240) vs **205–213** for the ten `KS` static-plan loaders: the window buys ~34 fewer products but pays ~62 MORE cached ANDs, so the product-count gap is **not** a saving.  H51's original framing ("port the window construction to the ten static-plan loaders ⇒ +0.51 GM") is **WITHDRAWN AS WRONG** — porting it would *increase* the loader cost. | **the +0.51 GM estimate is WITHDRAWN (the sign of the effect was wrong).**  The correct arithmetic: `1 loader Toffoli/pass = 0.001693 GM`; the window's own measured delta is **+27…+35 Toffolis/loader** (⇒ **−0.05…−0.06 GM if we ported it**), and the plan-level audit finds **0 free savings inside the plan** (see status) | **done so far (measured):** `work/tools/chem_loader_plan.py` extracts the published compiler from the notebook, decodes the plans, re-emits all 15 loaders and reproduces **3,059 + public k0's 245 = 3,304 Toffolis/pass exactly**, with **4 of our shipped loaders byte-identical** to the re-emitted ones (k6, k8, k12, k14) and every re-emitted loader round-tripping exactly on all 1,219 addresses.  **Done (measured, 2026-11-30):** the `BS` window grammar was decoded (`A` = compute a feature, `W` = add a word product, `D` = release a feature) and the window programs were re-emitted and costed: **240 Toffolis/loader for all four `BS` loaders vs 205–213 for the ten `KS` static plans** ⇒ the window is a *loss*, and the pre-registered KILL criterion (no loader with ≤ 110 products at ≤ 128 q) is met by the *static plans themselves*. | **KILLED (falsified by measurement, 2026-11-30).**  Restated lane: **the plan IS the frontier object and the search INSIDE it is exhausted** — `work/tools/chem_plan_stats.py` decodes all 10 static plans and finds **0 duplicate (U,V) products, 0 affine products** over 1,279 products (⇒ no free merges, no fold-into-readout savings), each product serves ~13 output bits on average (masks heavily shared), and all 99 features are used in products and readout (⇒ no dead cache wire).  **Do not re-enter "port the window construction".**  Evidence: `work/recon/our_chem_loader_ir_2026-11-30.md`, `work/recon/goodpjw_v42_loader_compiler_2026-11-30.md`, `work/recon/chem_shape_landscape_2026-11-30.md` | 2026-11-30

H54 | **goodpjw2008 v42's chemistry table is 313.48 cost units better than ours** | their v42 does a word descent on batches 1–2 and re-solves the affected loaders at the **same** Toffoli counts: λ_eff 46.910659601 → **46.910599986**, chemistry cost **249,036,178.57** vs our 249,036,492.05325943 | **+0.000142 GM** (5× below the salt noise band) | take their weights `W`/`H2_I` (embedded in their notebook cell 4, sha `4e4963305517f7450e534ec74dd368a03e24b8c6478752e4b1a510e4d47f8c44`) and their post-descent word table, keep **our** DQI (their `3bfc0146` is 0.001 % worse on the zero-failure basis the private round uses) | **OPEN but tiny.**  Worth taking as a *component* for the next submission, **not worth a submission slot on its own** — the top-4 gap is +0.49666 GM | 2026-11-30

H52 | **The `brot=6` chemistry word width** (35 → 30 bits per loader) | loader cost scales with bits (263 CCX/loader = 79 selection + 184 output stage ≈ 5.3 CCX per output bit) ⇒ ~12–13 % fewer loader Toffolis (3,304 → ≈2,900/pass) ⇒ chemistry 249.0e6 → ≈226.0e6 ⇒ **≈ +1.1 GM** | two Kaggle GPU kernels training the 30-bit table at R=8 (λ_eff target ≤ 48.0844) and R=9 (λ_eff target ≤ 46.4438): `qcc-chem-re-train-r8-b127-c46-brot6-v2-glob-npz`, `qcc-chem-re-train-r9-b127-c46-brot6-v2-glob-npz` (9 h budget, pushed 12:30 UTC, both RUNNING at 07:40).  Then re-plan the 15 loaders for the 30-bit table: `work/chem/replan_loaders.py` (syed3000 v18 compiler + basis planner + exact all-address proof) — `work/chem/build_loaders.py` (marculera tensor-QROM) gives 4,394/pass and is unusable | ≈ **+1.1 GM** | **TESTING.**  Harvest `submission_<tag>.npz` + `final_metrics.json` from `/kaggle/working/out`; require **λ_eff ≤ 46.4438** (R=9) or **≤ 48.0844** (R=8) **and** loader ≤ **3,165/pass** and `Q_total` ≤ 405.  **KILL**: if both runs miss their λ_eff target, or the 30-bit loaders cannot be re-planned ≤ 3,165/pass, the lane is dead and chemistry reverts to H51.  Evidence: `work/recon/chem_loader_brot6_2026-11-30.md` | 2026-11-30

H53 | **The DQI GF(2^12) bilinear/basis lever** | the DQI's dominant Toffoli stages are `decoder_return` (109,515), `quantum_decoder_to_field_1` (90,766) and `field_2_to_root_1330_phase` (77,036); a cheaper field-multiplier decomposition would cut them | up to +0.35 GM per 10,000 Toffolis/shot | `workbench bilinear-structure --modulus 0x1053` (the workbench's exact certificate for our field) | **KILLED 2026-11-30 with an exact certificate:** left/right/output flattening ranks all **12**, **0** rank-one cross products, **0** non-zero annihilating input pairs, **no split witness** ⇒ the GF(2^12) tensor for `0x1053` is full and no bilinear re-decomposition can lower the multiplier's rank.  **Do not re-run.** | 2026-11-30

H9 | **The public `asteriospanoras/qcc-circuit-atlas` dataset contains a full 18-file tree at GM 28.23162 — a
    submission-grade +0.0508 GM over our row** | dataset published 2026-11-19 00:39 UTC (after our last harvest
    sweep) and is NOT gated (`kaggle datasets download -d asteriospanoras/qcc-circuit-atlas`, 536 MB, Apache-2.0);
    it ships `frontier/qcc_28_23162_submission/` = the exact submission.zip that scored 28.23162, plus
    `receipt.json` with SHA-256 of every file and the official verifier results of that build | +0.0508 GM,
    immediate | **CONFIRMED AND SUBMITTED 2026-11-19 03:33 UTC — ref 58539070.**  All 18 files match the
    atlas receipt byte for byte.  OUR OWN official invsqrt verifier: PASS, score 74,405.67238374705,
    200,540,928 shots, worst_error_over_tolerance 0.9994556024653497, sha d0227f3c… — identical to the atlas
    receipt.  OUR OWN official dfthcsos verifier: PASS, score 294,642,170.565169, lambda_eff 46.921562797126406 —
    identical to the atlas receipt.  OUR OWN official dqi verifier: PASS, score 345,256,821,433.9815, 102,400
    shots, 0 value / 0 phase errors — identical to the atlas receipt.  **GM 28.180837 → 28.231630 = +0.050793.**
    TWO RECEIPTS: (1) static 18-file sha table work/sha_tables/sha_table_v132.txt; (2) moat-lab kernel v49
    in-kernel receipt work/receipts/V132_MOAT_RECEIPT.json — verdict V132-RECEIPT-PASS, shas_ok true,
    dqi PASS @102400 (127 s), dfthcsos in-kernel PASS (20.9 s), GM pred 28.23163020066719.  Snapshot dataset
    badboyhalo1801/qcc-release-v132 published (v2: moat-lab-compatible QCC_RELEASE_MANIFEST).  Gated zip
    persisted durably at work/trees/v132/submission.zip (zipsha 333ef190248cd5a2).  **We still owe this lane
    a re-check: the radar has since caught `ozertuu/28-23163` and `manvenderraparia/vqcc-28-23163` —
    a HIGHER published score than 28.23162.  Adjudicate both (H11).** | 2026-11-19

H11 | **The public-release radar was blind and unwired; a better public tree was sitting in plain sight for days**
    | `harness/watch_public.sh` polled `kaggle datasets list --sort-by dateCreated` and `--sort-by dateUpdated`
    — BOTH INVALID Kaggle sort keys (valid: hottest|votes|updated|active|published).  Every dataset poll failed
    on every cycle, and `poll()` sent stderr to /dev/null, so the failure was silent.  The dataset channel
    produced ZERO detections in its entire life — while competitors release trees as DATASETS.  Worse: the
    findings went to `/tmp/opencode/watch/new_releases.log` and NOTHING EVER READ THAT FILE; the wake prompt
    asked "Public tree changed?" with no sensor wired to the answer.  The watcher DID detect
    `ozertuu/28-23163` (23:49 UTC 2026-11-18) and `manvenderraparia/vqcc-28-23163` (01:45 UTC 2026-11-19),
    both BETTER than the tree we adopted hours later — both unread | a full day with no submission
    (last was 2026-11-18 00:48 UTC) | **CONFIRMED + FIXED 2026-11-19.**  New durable radar
    `harness/watch_public.py`: valid sort keys only; every poll VALIDATED (a bad answer is a loud POLL-FAILED
    line, never a silent no-op); durable state in `work/harvest/` (survives reboot); VERSION-AWARE keys so a
    dataset updated after we saw it re-enters the queue; SELF-GROWING publisher list so a new publisher cannot
    hide; QCC-relevance filter so the global head does not flood the queue; output = `work/harvest/PENDING.tsv`,
    which the wake prompt now REQUIRES the agent to read and adjudicate (`work/tools/harvest_queue.py
    list|take|done|add`).  Wired into `harness/campaign_wake.sh` (Stage 0, with a 15-min freshness guard so the
    wake never burns 7 min on a sweep the service just did) and into the systemd service
    `watchpub.service`/`.timer` (every 10 min, OnBootSec=2min).  Also: `work/tools/ds_scan.py` scans any
    downloaded dataset for a candidate tree; `submit_gate.sh` now persists the gated zip durably; `gh_sync.sh`
    now backs up `work/harvest/` + `watch_public.py` + the atlas toolkit.  **Verified live: 123 QCC-relevant
    releases queued, 0 duplicates, 0 false failures, 0 non-QCC noise; the radar caught
    `boristown/qcc-gap-3-residue-repair-and-c43-native-compiler` (a C43 invsqrt compiler — our top lever)
    within minutes of it being published.**  Remaining: adjudicate the 123 queued releases, and in particular
    the two 28.23163 releases and the new DQI candidates found in the datasets | 2026-11-19

H10 | Compiled-circuit surgery on the Q44 invsqrt yields ≥1 GM | the atlas ships `tools/qccscope/` (numpy-only
    liveness, motif detectors, sampled value scan, exact cost model) and `tools/kmsim.py` (exact simulator that
    reproduces the official verifier's worst error/tolerance), plus 58 invsqrt `.kmx` text forms and two proven
    edit recipes (a splice and a dead-write fix) | up to +0.2168 GM for one wire (Q44→Q43), +0.0939 GM per
    Toffoli | `qccscope report --task invsqrt` on the frontier Q44 kmx, then apply the findings and confirm with
    `kmsim.py` over all 3,133,452 inputs | **TESTING 2026-11-19 01:5x UTC — FIRST REPORT DONE on the frontier Q44
    tree (work/atlas/kmx/invsqrt/frontier_28_23162.kmx, 20,526 ops, 44 q, 477 bits).**  Static 1,549 Toffoli-like
    (187 conditional); executed Toffoli mean 1,451.29 over 256 sampled inputs; inputs restored, 0 dirty ancillas,
    0 bad resets.  **All four exact Toffoli motifs are ZERO: A1 Toffoli-erased AND 0, A2 cancelling Toffoli pair 0,
    A3 dead write 0, A4s statically-zero control 0.**  (The atlas's own dead-write win was on a DIFFERENT, Q46 tree
    — `dcde70780434` — which is already spent.)  Sampled-only candidates (NOT proven, not submittable yet): A4v 4
    rare-active Toffolis, A5 9 affine Toffolis, A7+0 6 repeated products that fit with 0 extra qubits
    (+0.0320 pts, sampled).  **WIDTH IS THE OPEN LEVER: static peak 44 with 433 peak episodes; the greedy idle-gap
    cover is `[(wire 24, 428 episodes, 5,258 ops), (wire 0, 5, 35)]` with `uncoverable_episodes = 0`** — i.e. every
    peak episode has a live-but-untouched wire, so a Q43 re-allocation may be possible.  Kill criterion: if the
    idle-gap cover does not yield a provable Q43 (44→43) circuit that `kmsim.py` confirms over all inputs, close
    the compiled-level width lane and fall back to the generator lane.  Also note R1: the 33 rotations consume
    231.5 of 1,712.3 Toffoli-equivalent (13.5%) — the rotation synthesis budget is the single largest cost block
    and the margin headroom is 15.98× (H8) | 2026-11-19

H1 | DQI width is compressible below 890 | score = rep×Q²×T (verify_submission_dqi.py:420); Q² dominates
    | +1–2 GM if Q→750; dead end if width is genuinely simultaneous | per-wire live-span anatomy of
    base_5f901c55.kmb (wa4.py) → KILL if peak-live ≈ 890; SUCCESS if peak-live << 890 | **KILLED
    2026-11-18 — evidence: ALL 890 wires first-touched within op window [351793, 352459] (a 667-op
    window at 0.6% into the circuit) and last-touched ≥52.86M of 57.52M ops; zero untouched wires;
    peak-live = 890 = declared width (cumsum sweep; note: np.maximum.accumulate on ±1 deltas is a
    running-max bug trap — use cumsum); spans overlap for 889/890 wire pairs. The circuit is FLAT-WIDE
    by construction: no live-span slack exists for mechanical relabel/repack. Head ops [0,351793) are
    all type-194 (0xC2) bit-writes.** Any width cut must come from generator-level redesign (H3:
    what top-2 does differently) — this is now the only DQI width path | 2026-11-18

H2 | invsqrt Q45/43 reachable by re-implementing minand_sat.py | Syed generator source local + byte-exact
    (74 s rebuild); maoxin proved 46→44 exists | +0.08–0.16 GM direct — BUT its real value is the
    STEPPING-STONE: exact-AND retirement machinery + endpoint surgery is the scaffold class needed for
    any future width attack (Navier–Stokes pattern: solve Euler first, then prompt the big problem with
    the Euler solution) | exact-AND synthesizer + owner retirement + endpoint/cleanup helper scheduling,
    then generator full-domain proof | **TESTING / INCONCLUSIVE** | v8-specific 9-dependency retirement
    route KILLED (not repeated).  v10 product route has an exact 5-input/2-AND certificate (0/4096
    mismatches).  Q45 progression reaches cleanup: h0 pack + v10 retirement + disposable divider
    feed carry + alternate endpoint holds (`W2_E_HOLD=1,3,5,7,9,11`,
    `W2_F_HOLD=0..7`) + borrow HMR-reset v11 for the last v9-form intermediate fit product,
    divider forward, the full endpoint, and endpoint v9/v10 rebuild at Q45.  A full-emission trace found
    and fixed one invalid CX(q,q) in the endpoint-borrow prototype (terminal v9 gate is already the
    target); the corrected prototype still stops at cleanup sign-15, whose pinned form needs six live
    helpers plus one output (46th qubit).  No full-domain proof yet, so NOT CONFIRMED.  Evidence:
    work/recon/h2_v10_form.json, work/recon/h2_post_product_map.json,
    work/recon/h2_q45_disposable_divider_build.log, work/recon/h2_q45_endpoint_borrow_build.log,
    work/recon/h2_q45_prototype_recipe.md.
    **CLEANUP TEST PRE-REGISTERED 2026-11-18 06:24 UTC:** derive/adapt the exact sign-15 cleanup form
    (same Boolean function, no domain shortcut) to <=2 simultaneous helper wires, or borrow an
    already-retired cleanup owner without semantic conflict.  SUCCESS = Q45 generator emission plus
    `PASS_EXACT_NATIVE_TEXT_ALL_REQUESTED_INPUTS_ALL_HMR_TRANSCRIPTS`, then official verifier PASS.
    INCONCLUSIVE = allocation fits but proof differs.  KILL this Q45 route if the exact cleanup form
    provably needs >2 simultaneous helpers and no already-retired owner can be borrowed; do not spend a
    submission slot before the full-domain proof.
    **EXPLORATORY KEEP-SIGN15 RESULT 2026-11-18 06:55 UTC:** retaining (rather than retiring/rebuilding)
    history sign 15 passes the entire divider cleanup at Q45 and reaches the second table loader.  The
    next blocker is the pinned second-framed loader's work cap 19 (27+19=46).  This does not satisfy the
    cleanup-form success criterion and is not a proof.
    **LOADER TEST PRE-REGISTERED 2026-11-18 06:55 UTC:** search a second-framed loader certificate at
    work cap 18 (27+18=45), using the published exact 128-row loader constructor in a disposable tree.
    SUCCESS = complete cap-18 certificate with exact replay and native loader peak 45, followed by Q45
    generator emission and the full-domain proof.  INCONCLUSIVE = bounded search finds no complete
    certificate or replay differs; refine the loader/search only.  KILL this keep-sign15 branch if an
    exact cap-18 second-framed loader is impossible, but do not kill the separate sign-15 synthesis route
    **LOADER OUTCOME 2026-11-18 07:10 UTC:** SUCCESS at the loader subtest.  Eight seeds produced exact
    cap-18 second-framed certificates; the selected seed has 92 Toffolis and independent exact replay PASS
    (27+18=45).  Native Q45 integration passes the loader and exposes the next blocker: second coefficient
    rows need an incoming and outgoing quantum carry simultaneously (45+1>45).
    **COEFFICIENT TEST PRE-REGISTERED 2026-11-18 07:15 UTC:** retire v10 for the duration of the second
    coefficient forward (v10 is not used by its five rows or overflow), restoring its exact quantum value
    and HMR phase before H3 cleanup.  SUCCESS = Q45 emission beyond coefficient cleanup plus the generator
    full-domain exact proof.  INCONCLUSIVE = allocation fits but phase/owner proof differs.  KILL this
    v10-retirement route if v10 is in fact live in a row/overflow or the restored owner cannot repay the
    HMR sign exactly; do not repeat it unchanged.  The separate sign-15 synthesis route remains active
    **WAKE 2026-11-19 07:xx UTC — THE Q45 STACK NOW REACHES THE TAIL; ONLY THE TAIL REMAINS.**
    The previous wake's stack (h0 packing + v10 retirement + endpoint borrow + disposable divider +
    exact cap-18 second loader + dirty-terminal coefficient inverse + keep-sign15) was reconstructed
    as work/evo/configs/v013.json and instrumented with a width profiler
    (work/evo/patches/patch_width_profile.py).  Every phase now fits Q45 EXCEPT the tail: the T2
    donor-block replay (agents/width/plans/T2_decoder_capture.json + agents/width/src/block_replay.py)
    allocates 7 donor scratch wires (q8,q21,q34,q36,q38,q47,b276), 2 freed by ZERO items, so **6 are
    simultaneously live → tail peak = 40 base + 6 scratch = 46**.  The published Q46 build peaks at the
    same place, so the tail is binding in both.  Our live set at A_restored is EXACTLY the 40 wires the
    plan maps (v8+h10+flags4+A13+H5) and all 40 are live again at block exit (45 = v12+h10+flags4+A13+H5
    +phase_snapshot1), so no entry wire can be freed.  **Stage map: work/evo/WIDTH_MAP.md.**
    **KILL CRITERION for the tail: the T2 tail needs a native re-derivation with ≤5 simultaneous scratch
    wires, or ≥5 extra "wire is identically zero" points in the donor block (the plan records only 2 ZERO
    items).  The alternative SNAPSHOT2_TAIL path is unusable — decoder_snapshot_cleanup_q48.py is absent
    from the published tree.**  COST REALITY CHECK (new, important): even a successful Q45 emission is NOT
    a score win — Q45×1743.42 = 78,454 vs our public leg 74,560.91 (Q44).  The competitive threshold is
    **Q42** (73,206 ✓) or Q43 with ≤1733.9/shot (−10 Toffolis) or Q44 with ≤1694.6 (−49 Toffolis).  The
    invsqrt lane therefore needs **3 more wires** below the Q45 stack, i.e. Q45 is a method milestone, not
    a submission milestone | 2026-11-19

H3 | Top-2 mechanism is discoverable from public traces | aadi_stonks 31.50404 / Z³C¹oherence 31.42723;
    gap = ×2.87 product; if all-DQI-width ⇒ Q≈526 (41% cut) — likely a mix (their invsqrt/chem also better?)
    | unknown, potentially +1–2 GM | deep recon pass: pull ALL aadi_stonks + Z³C¹oherence public
    kernels/datasets/votes timestamps, diff submission cadence vs score jumps to infer per-leg improvements;
    check kaggle forum posts | NEW | only surface recon done (LB rows) | 2026-11-18

H6 | GENERATOR-LEVEL EVOLUTIONARY SEARCH (AlphaEvolve-style) can beat hand-patched public trees |
    LLM proposes CODE mutations to the generator; automated evaluator verifies+scores; a population
    DB keeps the best; next-generation prompts are assembled from the best-so-far. Their closest
    result to us: "proposed a Verilog rewrite that REMOVED UNNECESSARY BITS in a key, highly
    optimized arithmetic circuit… must pass robust verification" (DeepMind, May 2025) |
    +0.1–1.0 GM (any width cut at invsqrt or DQI; the objective function is exact, so every
    improvement is measurable) | BUILD the evaluator + population harness for the CHEAP leg first
    (invsqrt: 74 s rebuild + exact score formula) — cheapest discriminating test: evaluate ≥6
    generator variants (knob settings + patch toggles) through ONE reproducible pipeline and
    produce a scored ranking. SUCCESS = a variant scores strictly better than baseline
    (→ SPRINT) or the harness proves baseline locally optimal (still a usable search substrate).
    KILL = baseline score cannot be reproduced within ±0.01 across 2 runs (evaluator too noisy →
    search impossible). NOTE: H1 proved the DQI circuit is flat-wide (no instance-level slack), so
    the search MUST operate on the generator, not the instance — that is exactly what H6 does |
    NEW | doctrine rules 22–26 added 2026-11-18; population store to live in work/evo/population.json |
    **TESTING 2026-11-19 — EVALUATOR LIVE AND REPRODUCIBLE.** work/tools/evo_build.py (emit + exact
    cost model) + evo_sweep.py (build → score → population DB → ranking) + evo_pop.py (population store)
    work; baseline v001 reproduces EXACTLY: cost_model 80,565.24511023414, kmb_sha256 5bd8d9d3… in ~10 s
    per variant (reproducibility criterion met; same bytes → same score, as the no-resampling rule
    requires).  Population work/evo/population.json holds v001–v015 with scores, score parts and
    artifact pointers (SCORED = emitted+modelled; VERIFIED is reserved for the proved ones).  Sweep
    ranking so far (lower cost is better): v001 baseline 80,565.25 · v004 (retire 13,14,15) 80,565.25
    (byte-identical kmb — retiring 15 is a no-op because _SAT already forces 15 into RETIRE) · v005
    (W2_V10_G1=0) 80,611.25 (worse).  **Four cheap kills recorded:** (a) kickmix's builder ALREADY reuses
    freed wire indices (alloc3→free q1→alloc1 returns q1) ⇒ a free-list wrapper is not an untapped
    lever; (b) loader work_cap only sets the TRANSIENT peak (the loader frees all but its 16 outputs) ⇒
    lowering the cap does not lower the global peak unless the loader's own transient peak binds; (c) the
    divider is NOT the binding phase (39–40 live while the global peak is 46) ⇒ retiring MORE signs
    cannot lower the global peak, and retiring fewer (v002/v003) overflows at 47; (d) the published syed
    tree contains NO Q43/Q44/Q45 variant anywhere (all research artifacts are Q48/Q49) ⇒ Q46 is the
    narrowest available configuration.  Full stage map: work/evo/WIDTH_MAP.md.  H6 is therefore
    CONFIRMED as a working search substrate but has NOT yet produced a better variant; the search space
    is now measured (width ledger + cost ledger), not guessed | 2026-11-19

H7 | DQI width is bounded by the verifier's syndrome INPUTS: Q ≥ n·b = 70·12 = 840 | the verifier
    writes the syndromes into the circuit's S0..S_{n-1} registers (verify_submission_dqi.py:376-382:
    write_across_shots(syndrome_array, input_syndromes) then requires them restored) and
    validate_registers forces exactly those registers to exist ⇒ our 890 = 840 input wires + 50
    ancillas; the DQI width prize is therefore capped at (890/840)² = 1.121× ⇒ **+1.1 GM max**, and the
    real DQI lever is T (mean Toffolis, currently 367,789) and not Q | +1.1 GM (width) / up to +3 GM (T)
    | read the DQI verifier's score formula and our dqi.kmb's register map; confirm 840 input wires and
    count our ancilla wires | **CONFIRMED (source-read) 2026-11-19** — the width ceiling is 840; H1's
    flat-wide finding is now explained (the 840 input wires are held for the whole circuit).  ⇒ any DQI
    improvement must come from fewer ancillas (50 → 0) or fewer Toffolis; both need a DQI *generator*,
    which is not public | 2026-11-19

H8 | invsqrt rotation cost is a function of the circuit's numerical MARGIN, not of its gate count |
    official verifier: eps = π·min_margin/2^64/n_rot, price = 0.56·log2(1/eps)+5.3, score =
    Q·(toffolis + T/4 + n_rot·price/4).  min_margin = min over shots of (tol(x) − |phase error(x)|) in
    units of 2^-64 turns ⇒ **a more accurate circuit (bigger margin) has CHEAPER rotations.**  Our syed
    emit: margin 124,370,688 units ⇒ eps 6.42e-13 ⇒ charge 230.85/shot.  tol(x) = 2^-24·β/√x, so
    tol_min ≈ 6.2e8 units ⇒ the best achievable charge is ≈219 (−12/shot = −0.7% of the leg) | +0.08 GM
    if the public leg's margin is at the syed level | read the official verifier's reported rotation_eps
    and margin for our PUBLIC 44q file and compare with the syed emit | NEW — cheapest test is one
    verifier run with a margin report; the prize is bounded and small, so it only matters if the public
    file's margin is far from tol_min | 2026-11-19

H4 | DQI rep_factor has headroom | our 5f901c55 rep ≈ 1.1911 vs floor 1.19126 ⇒ likely ~0 room, but the
    formula R(eps) = ln2/−ln(½+2√eps) depends on decoder epsilon | tiny | read verify_submission_dqi.py
    scoring path end-to-end; check if rep is schedule-controllable | NEW | — | 2026-11-18


    formula R(eps) = ln2/−ln(½+2√eps) depends on decoder epsilon | tiny | read verify_submission_dqi.py
    scoring path end-to-end; check if rep is schedule-controllable | NEW | — | 2026-11-18

H5 | Public release ride | maoxin123 iterates fastest (v27→28.17 in one day, owns rescheduler); asterios/
    boristown/ozertuu active | unknown, historically +0.03–0.3/release | watchpub timer (active, 20 min)
    → on any leg improvement: two-receipt gate → submit | ACTIVE (passive) | v130→v131 adoption gave +0.030
    | 2026-11-18


H12 | **The chem leg's J (words per ANGLE circuit) is a free structural parameter — re-partitioning the same
    75 angle columns into fewer, wider circuits cuts Toffolis with the chemistry untouched** | the dfthcsos
    verifier scores `lambda_eff × T × Q`; `lambda_eff` comes from the FACTORIZATION npz, not from the
    circuits, while `T` = angles_toffoli + heuristic(6662) and `Q` = 84 (heuristic persistent) + J×brot +
    max(303, angles_temporary).  The verifier reads J from the CIRCUIT register layout, so J is free.  The
    generator is public: `marculera/dfthc-merge-pipeline` `tensorqrom.build_family(words, brot, j=...)` | the
    prize is up to −25% chem T ⇒ +1.2 GM, but J also adds 8 qubits per step (−0.176 GM/step) | rebuild our
    own family at J = 4,6,7,8 from the shipped npz's `angle_words` and score each with the OFFICIAL verifier
    (must reproduce the shipped 294,642,170.565 at J=5 first) | **KILLED 2026-11-19 — measured, see the
    KILLED section below.**  The mechanism is real (J is free, lambda_eff is exactly preserved) but the
    economics are negative with the public generator.

H15 | **The public invsqrt frontier keeps moving (ecf908fec987b61a = 74,383.698758 is now the best) and
    every new release is worth ~+0.003 GM** | maoxin123's 28.23 invsqrt lineage ships new .kmb releases
    (the combo that carried it to 28.23441); the DQI and chem legs are already at their public optimum, so
    invsqrt is the ONLY leg where a fresh public release still moves the row | +0.003 GM per release,
    ~20 min to verify (200,540,928-shot official run) | harvest every release, run the official invsqrt
    verifier, and adopt any circuit that beats 74,383.698758 | **ACTIVE** — v133 (ref 58555857) adopted
    ecf908fec987b61a on 2026-11-19; the queue sweep is now mechanical, so new releases arrive adjudicated

H16 | **A tree change does NOT re-draw the DQI salt: the DQI seed comes from the CIRCUIT's own SHA-256** |
    `verify_submission_dqi.py::_initial_seed(circuit_hash, salt)` hashes the .kmb bytes (not the submission),
    so the same DQI bytes give the same official draw; only a NEW DQI circuit is a new draw | removes the
    "changing the other 17 files can flip our board-clean DQI" risk; makes DQI-circuit choice the only salt
    risk | read the verifier source; confirm the sha in both receipts matches the tree file | **CONFIRMED
    2026-11-19** — v133 reuses v132's DQI bytes (15a4b7403356092e) and therefore v132's clean draw; the
    in-kernel moat-lab re-verified it (PASS, 0 value / 0 phase errors @102,400 shots)

H17 | **Our shipped members have never been tested against a private salt — the $150k is exposed** | the
    public board uses one salt; the private draw may differ, and one failed shot costs the whole submission
    (alexchilton's 8-salt table).  Our exact members (invsqrt ecf908fec987b61a, dqi 15a4b740, chem
    6ef06081) are NOT in that table | unknown; a single-shot DQI failure is catastrophic (≈ −9 GM) | run the
    official verifiers with `--salt` at 4-8 different salts (the moat-lab kernel does 1 DQI run in 127 s
    in-kernel, so 8 salts ≈ 20 min of kernel time) | **NEW — queued** (protects the prize, not the score)

H18 | **The J lever might still be live on the OTHER loader generator** | our shipped loaders (8,044
    angles_toffoli) beat marculera's tensorqrom at EVERY J (9,722 at J=6, 9,864 at J=5), so the good
    generator is ~18% better per circuit than the public one.  If THAT generator has a J parameter, the
    lever is worth ~+0.4 GM even with the Q cost | +0.4 GM if the source appears | find the source of the
    4,022-Toffoli ANGLE loader family (ozertuu's "quantum-sim-linalg-cache") | **BLOCKED 2026-11-19** — that
    dataset contains ONLY 18 .kmb + 1 .npz, no source code.  Re-open if a source release appears.


## FRONTIER SHIFT 2026-11-21 (the queue was 2 days stale — read this first)

| | 2026-11-19 (v133) | 2026-11-21 (v135) |
|---|---|---|
| board #1 | 31.74002 | **33.34845** |
| best public tree | 28.23441 | **33.07536** (goodpjw2008 output) |
| our row | 28.23441 (rank 838) | 33.07536 (ref 58645864, pending) |
| invsqrt | 44 q, 74,383.70 | **37 q, 60,955.33** (d2148a7c) |
| dqi | 890 q, 365,894 T, 3.4526e11 | **900 q, 316,131 T, 3.05042e11** (4b572141) |
| chem | 427 q, 14,706 T, 294.642M | **405 q, 13,322 T, 253.143M** (npz 6b9903dd + loader2 046679fe) |

The jump was **not** a new mechanism per task so much as three better circuits:
a 37-qubit invsqrt, a 900-qubit DQI with 316k Toffolis, and 405-qubit chemistry
loaders.  All three are public and byte-pinned in v135.

H19 | **invsqrt qubits are the dominant remaining lever: at 37 q, one qubit is worth
    ~+0.30 GM** | score = Q x (toffoli-equivalent), so a 1-qubit cut is a 1/37 =
    2.7 % cost cut = +0.9 % GM = **+0.30 GM**, versus +0.0002 GM for one Toffoli.
    The 44 q -> 37 q step bought +4.8 GM.  The generator is now PUBLIC:
    `tonylica/quantum-ai-32-85306-task-generators` ships `invsqrt/build.py`,
    `carry.py`, `divider.py`, `lend29.py`, `v50/apply_best.py`, `angles.json` |
    +0.30 GM per qubit | build the 37 q circuit from the public generator, confirm
    the exact 60,955.3267 receipt, then try one more borrowed wire (36 q) and score
    with the official verifier | **NEW / highest value**

H20 | **chem T is 51 % heuristic: 6,500 of 13,322 Toffolis are state prep + Givens,
    not the angle loaders** | resources from our own run: angles_toffoli 6,822
    (3,411 per pass x 2) + heuristic 6,500 (outer 337 + inner state prep 4,213 +
    Givens 1,950).  The heuristic depends on the factorization SHAPE, and the
    chemistry generator is public with editable `W (9,127,46)`, `H2_I (9,46)`,
    `Hsym_lower (2926,)`, `tree_edges (75,2)`, `angle_words (1219,75)` |
    a shape/refit that cuts 300 heuristic Toffolis = +0.02 GM; 1,000 = +0.08 GM |
    rebuild from `tonylica/.../chemistry/build.py`, reproduce 253,143,456.49, then
    sweep refits (prvsiyan's `code/refit_grg.py` in
    `prvsiyan/vqcc-verified-best-of-circuits-1106a`) | **NEW / medium**

H21 | **The private-salt penalty for a DQI shot error is bounded at ~-0.15 % GM** |
    alexchilton's 8-salt study: one failed shot in 102,400 raises the DQI cost by
    +0.46 % (repetition factor), i.e. -0.15 % GM, NOT a zero.  But the new
    4b572141 has only ever been run at the default salt | -0.05 GM worst case |
    run the official DQI verifier at 3-4 salts in-kernel on the v135 snapshot |
    **NEW / cheap (3 x 127 s)**

## FRONTIER UPDATE 2026-11-21 02:45 UTC (post v136) — read this first

| | v133 (2026-11-19) | v135 (02:10) | v136 (02:34) | board #1 |
|---|---|---|---|---|
| GM | 28.23441 | 33.07531 | **33.10022** | 33.34845 |
| rank | 838 | 25 | ~4-6 | 1 |
| invsqrt | 44 q | 37 q | 37 q | ? |
| dqi | 890 q / 3.4526e11 | 900 q / 3.0504e11 | same | ? |
| chem | 427 q / T 14,706 | 405 q / T 13,322 | **405 q / T 13,292** | ? |

H19 | **invsqrt 37 -> 36 q (+0.298 GM)** — STATUS: OPEN, but the naive version
    is KILLED.  Measured this wake: all 37 wires are live over ~80 % of the
    60,790-gate stream (per-wire must-hold segments 35k-48k lines); no two
    wires can be merged by relabelling, and the x-register is fixed at 22
    qubits by the spec (width = 2*n_p + 2 = 22), so 36 is the floor.  The
    remaining route is the borrow trick the public generator already uses
    (`lend29.py` transplants an un-add block onto a freed wire): find a wire
    that is provably free after its last use and re-home a block on it.
    Kill criterion: if no borrowable window exists in the 37 q circuit, the
    36 q target is dead for this lineage.

H20 | **chemistry T (13,292) — SPLIT: the loader lane is KILLED, the refit
    lane stays open** | measured: 2 x 3,396 (loaders) + 6,500 (state prep) =
    13,292; the public per-block minimum over 8 loader families is 3,393/pass
    (T 13,286, = Kotaro Terada's board row) but every loader that would reach it
    breaks the chemistry (error_1 256-9262 mHa vs the 20 mHa limit).  The
    loaders are dense 2,048-entry QROMs at ~5.3 Toffolis per output bit, i.e.
    near the practical floor, and their output bits are dense random Boolean
    functions of the 11 address bits (ANF ~670 monomials/bit) so no ANF rewrite
    exists.  Evidence: `work/recon/loader_floor_2026-11-21.md`.
    Remaining chem lane: a NEW angle-word discretisation (cheaper table AND
    cheaper to load) or a lambda refit (lambda is at its floor, +0.000 GM).

H21 | **DQI salt risk — CONFIRMED and quantified** | the official verifier at
    five salts: clean at the default salt and salt-v135-d, one value error at
    salt-v135-a/b/c; cost +0.459 % per failed shot.  Per-shot failure
    probability ~1e-5 => P(>=1 failed shot at the private salt) ~ 64 % =>
    expected private-board penalty ~ -0.05 GM (bounded, not zero).
    Evidence: `work/recon/dqi_salt_probe_2026-11-21.md`.

H22 | **NEW, TOP PRIORITY — DQI qubit count 900 -> 890 (+0.245 GM)** | the DQI
    score is R x Q^2 x T, so one qubit is worth 2/900 of the leg.  The public
    generator ships the DQI as editable KMX stages
    (`tonylica/quantum-ai-32-85306-task-generators`: `dqi/decoder/*.kmx.xz`,
    `dqi/d16/field_{1..4}_*`, `dqi/selector.py`, `dqi/stages.json`,
    `dqi/arithmetic.py`); the four D16 arithmetic sites are executed
    sequentially, so their temporary wires may be shareable.  Success
    criterion: a rebuilt DQI with Q <= 890 that the official verifier scores
    <= 3.0504e11 x (890/900)^2 = 2.9835e11 with 0 value / 0 phase errors at the
    default salt.  Kill criterion: if the four sites' temporary wires are
    simultaneously live (proved by a liveness analysis of the stage KMX), the
    qubit lane is dead and DQI must be attacked through T instead.

H23 | **NEW — DQI private-salt insurance (public-invisible, +0.05 GM expected)**
    | the Clopper-Pearson bound is FIXED at k=0 (eps_plus = 1 - 2^(-128/102400)
    = 8.66e-4), so a decoder with a lower per-shot failure rate costs NOTHING
    publicly but raises the probability of a clean draw at the unknown private
    salt from ~36 % to ~90 % (worth ~+0.05 GM in expectation).  Any public DQI
    variant with the same clean cost and a lower failure rate is strictly
    better.  Test: run the official DQI verifier at 8+ salts on each candidate
    DQI and compare the number of failed shots, not the score.

## FRONTIER UPDATE 2026-11-21 12:20 UTC (post H26 kill) — read this first

| | v135 | v136 (actual board row) | board #1 | our rank |
|---|---|---|---|---|
| GM | 33.07531 | **33.10018** (predicted 33.100221) | 33.34845 | ~42 (the 33.10020 cluster is 40+ teams deep) |
| invsqrt | 37 q / 60,955.33 | same | ? | |
| dqi | 900 q / 3.0504e11 | same | ? | |
| chem | 405 q / T 13,292 | same | ? | |

H26 | **KILLED 2026-11-21 — the invsqrt rotation angles are ALREADY minimax-optimal.**
    The phase error is a deterministic function of the angles (bit-identical
    signed errors across 4 independent outcome streams — the outcome-dependent
    part of the circuit lives entirely in the 17 free Clifford/T rotations, so
    a priced-only refit is salt-invariant).  The exact linear model
    `theta(x) = sum_k u_k V[k,x] + sign(x)` (sense matrix extracted in one
    instrumented simulation, `work/tools/invsqrt_sens.py`) turns the score
    objective into a Chebyshev LP: maximise `m` s.t. `|err(x)| <= tol(x)-m`.
    The LP returns `m = 36,584,657.8` = the current margin, zero violations:
    **no angle change can improve the margin.**  Worse, the lane's CEILING is
    `min_x tol(x) = 6.21e8` units (factor 17, i.e. **+0.13 GM at best**) —
    the +0.25 GM target was arithmetically impossible.  Dropping any priced
    rotation drives the margin to **-1.45e11** (the 33 indicators are linearly
    independent, Gram rank 33); adding bit-basis rotations costs more
    (+274 to +5,989 score) than the margin they buy.  Evidence:
    `work/recon/invsqrt_refit_2026-11-21.md`.

H24 | **TOP PRIORITY / ACTIVE — invsqrt generator 39 q -> 38/37 q (+0.15 / +0.45 GM).
    THE AFFINE SCAN IS COMPLETE; PLAIN LENDING IS NOT YET A WIDTH WIN.**  New tool
    `work/tools/invsqrt_affine.py` computes the GF(2) null space of the 39
    wire-value bit-vectors (exact over all 3,133,452 inputs).  The stride-25
    scan (975 points, `/tmp/opencode/affine39_full.json`) finds 205 op indices
    and 95 distinct dependency sets.  In the carry window the only
    non-trivial relation is **q29 = q5^q7^q9^q10^q13^q14^1**, exactly the loan
    in `carry.py`; it disappears when the loan is executed and returns when
    the loan is restored.  The tempting q30 relation belongs to an earlier
    forward product block (ops 6,100-6,725), not the q29 carry block.
    Crucially, the carry block simultaneously stores q29,q30,q31,q32,q33,q36,
    q37, so recoverability of q29's *pre-loan* value does not free a physical
    wire while the chain is live.  The remaining admissible mechanisms are
    therefore (a) a Boolean carry-chain rewrite that reconstructs/relocates
    one carry, or (b) an op-level physical allocation that shares a wire
    whose data is safely recoverable throughout the borrow window.
    Success criterion remains: a rebuilt generator circuit with **38 q** whose
    official verifier score <= 60,114 and whose phase is identical to the
    39 q build on all 3,133,452 inputs and all salt outcome streams.
    **Frontier calibration 2026-11-22 00:38 UTC (post v139):** the fresh board
    leader is `Schrödinger’s cat lived` / `pjmathematician` at **33.51568**;
    #2 `Syed Asad Ali` is 33.46157, #3 `codebeforework` 33.36663, and #4
    `Z³C¹oherence` is 33.34845.  Holding v139's public DQI and chemistry legs
    fixed, those rows imply inverse-sqrt costs **58,725.4560 / 59,010.8080 /
    59,515.9632 / 59,613.3522**, respectively.  H24's 38 q build (predicted
    cost 60,114, GM 33.255613) is therefore **no longer sufficient** for the
    frontier.  The 37 q build (predicted cost 58,532, GM **33.552564**) beats
    the leader by **+0.03688** and is the first generator width target that
    clears the current board.  Success criterion is correspondingly a
    semantically exact **37 q** rebuild (38 q remains useful only as an
    intermediate physical-allocation milestone).  Evidence:
    `work/recon/invsqrt_lend_scan_2026-11-21.md`,
    `work/recon/public_harvest_2026-11-22_v139.md`, and
    `work/recon/public_harvest_2026-11-21_v138.md`.
    Original entry:
    The public invsqrt generator (`/tmp/opencode/gens/x/invsqrt/`, sha
    `68eb8c13ebc75c5e443ed5a8c6357c2c77e6676c499ed1324108bf025faf1489`)
    builds a **39 q / 24,387 instr / 1,452 Toffoli-like** circuit worth
    61,696 (worse than our 37 q tree only because of the 2 extra qubits).  At
    38 q it would score 60,114 (GM 33.253) and at 37 q 58,532 (**GM 33.5518,
    +0.45 over the board**).  The generator already ships the lend machinery
    (`lend29.py` locate/transplant, `carry.py` `carry_window()`): a wire that
    holds an AFFINE function of other live wires is XOR-ed out, reused as
    scratch, and restored afterwards.  The public patch only saves 0.5
    Toffoli and keeps 39 q.

H25 | **KILLED 2026-11-21 BY MEASUREMENT — the extra salt-invariant basis
    function cannot pay for itself.**  The complete legal scratch-wire
    catalogue was extracted at all 33 priced-rotation positions and checked
    against six independent HMR outcome streams (four random, all-zero,
    all-one): 495 wire/position occurrences, zero stream mismatches, 104
    distinct bit-vector functions.  Exact all-input Chebyshev LP for every
    candidate found a best margin of 39,585,698.8 versus 36,584,657.8, only
    **x1.0820**, below the pre-registered **x2.96** break-even.  The best
    one-rotation circuit scores 61,210.8541, **255.5274 worse** than the
    33-rotation 60,955.3267 baseline.  Do not re-enter this lane.  Evidence:
    `work/recon/invsqrt_basis_probe_2026-11-21.md`, tools
    `work/tools/invsqrt_basis_probe.py` and `work/tools/invsqrt_basis_lp.py`.

H22 | **KILLED 2026-11-21 by measurement.**  The DQI generator reproduces
    `4b572141` byte-for-byte locally; the assembled 69.8 M-line KMX shows
    **900 simultaneously live wires** (840 syndrome + 60 ancillas), **0
    disjoint pairs**, and *all 900 wires have their last use in the final
    stage* `decoder/decoder_return.kmx.xz`.  The only editable quantum part
    (the 4 D16 field sites) holds just 850 of 318,972 Toffolis (0.27 %), so
    neither Q nor T is attackable with public tooling.  Evidence:
    `/tmp/opencode/dqi_build/{liveness,stage_map}.json`,
    `work/tools/dqi_liveness.py`, `work/tools/dqi_stage_map.py`.

H19 | **KILLED for our 37 q lineage (36 q is the spec floor).**  All 37 wires
    are live over ~80 % of the 60,790-gate stream; the x-register is fixed at
    22 = 2*n_p+2 by the spec, so 36 is the floor.  The live successor is H24
    (a different, cheaper circuit family).

H26b | **KILLED — rotation merge.**  `work/tools/rot_merge_scan.py` with the
    correct commutation rule (Z_POW is diagonal, so it commutes with diagonal
    gates and control-only touches, but NOT with X/CX/CCX *targeting* the
    wire, SWAP/CSWAP/H/HMR/R) finds **0 mergeable rotation pairs** on both
    our 37 q circuit and the 39 q generator build.  A permissive first pass
    wrongly showed 38 pairs; the refined rule kills them.

### CURRENT PUBLIC-RELEASE SWEEP (2026-11-22 00:44 UTC) — COMPLETE; v139 ADOPTED

`work/harvest/PENDING.tsv` is empty after the full semantic adjudication of
all 25 remaining rows.  Every row was removed only after its verdict was
appended to `work/harvest/ADOPTED.tsv`; the exact-byte triage is in
`work/recon/queue_byte_triage_2026-11-22.json`.

* **v139 ADOPTED:** exact output of `leotang09/vqcc-t7421-submission`.
  Relative to v138, only the chemistry leg changes: table `b3683e07` plus the
  15 T7421 loaders.  The unchanged official chemistry verifier PASSes at
  **251,692,077.714951** (T=13,244, Q=405,
  lambda_eff=46.92403505616352), both locally and in moat-lab v53 on the
  exact `badboyhalo1801/qcc-release-v139` snapshot bytes.  The same in-kernel
  receipt PASSes invsqrt at 60,955.32670759028 and DQI at
  305,041,647,011.3978 with 0 value/0 phase errors.  The fail-closed
  receipt is `V139-RECEIPT-PASS`; submitted as ref **58694635**, predicted
  GM **33.13881038958233**.
* Areeb Ali's distinct tree is the runner-up at chemistry cost
  251,693,790.80323407.  Leo's tree is cheaper by **1,713.08828307** cost
  units under identical invsqrt/DQI bytes.
* Alex/Mizero/Prvsiyan trees measure 251,773,628.0701481; GoodpJW/Haoming
  trees 251,774,061.4763462; Maoxin/working-loader trees
  251,774,848.45254695.  All are dominated by v139.
* Özer's advertised “33.138” kernel is actually an older 39 q/901 q portfolio
  with chemistry PASS 255,195,733.74 and GM 31.69497.  The one loader-only
  splice with a slightly cheaper inverse-sqrt reroll still has much worse
  chemistry and no better composite score.
* The remaining old 44 q/890 q dataset, the cluster-specialist output with
  a DQI value error, and all rows without a clean 18-file tree were rejected
  with measured reasons.

Detailed release evidence is in `work/harvest/ADOPTED.tsv` and
`work/recon/public_harvest_2026-11-22_v139.md`.


## KILLED (evidence recorded — DO NOT re-enter)
- H12 chem J lever (re-partition the angle columns into fewer/wider circuits): **KILLED 2026-11-19 by
  measurement.**  The mechanism is real and was verified end-to-end (the verifier scores the words it
  RECOVERS FROM THE CIRCUITS, not the npz; `onebody.signed_gauge` transforms our table into the generator's
  signed gauge with lambda_eff EXACTLY unchanged, 46.921562797126406, error_1/error_2 identical to 1e-13 —
  the naive per-word bit flip is wrong and gives lambda_eff 187.4 / error_1 15.2).  But the economics are
  negative with the public generator: J=5 (the shipped value) gives angles_toffoli 9,864 and Q=427
  (score 331,106,793.88 = 12.4% WORSE than the shipped 294,642,170.565); J=6 gives angles_toffoli 9,722
  (−1.4%) but Q=435 (+8 wires, +1.87%) ⇒ score 334,411,854.92, **13.5% worse**; J=7 uses 133 qubits and
  J=8 uses 140, both ABOVE the verifier's hard 128-qubit ANGLE cap ⇒ REJECTED (not merely worse).  A
  generator bug was found and worked around on the way: `tensorqrom.build_family` IGNORES its own `sizes`
  argument for the non-coded path (`coded_layout` returns the hardcoded J=5 `SIZES`, which covers 35 of
  the 7·J output bits and makes build_circuit assert "decomposition does not cover the tensor"); our sweep
  installs the partition through the module global (work/tools/chem_j_sweep.py).  Do not re-enter this lane
  unless H18 (the better loader generator's source) produces a J parameter.  Artifacts:
  work/tools/chem_j_sweep.py, work/tools/chem_j_sizes.py, work/tools/chem_gauge_probe.py,
  work/tools/chem_words_probe.py, /tmp/opencode/chem_j/sweep_results.json.
- H2 v8-specific product retirement: after adding explicit post-product P/seed/h owners, v8 still
  requires 9 independent dependencies (D6,D9,D11,v7,v11,h1,h2,h3,h4); the dependency certificate is
  too wide for the critical interval.  Do not repeat this route (work/recon/h2_post_product_map.json,
  2026-11-18).
- Z_POW same-wire merges on 563d0583/0af21cb8: 0 mergeable pairs (work/tools/merge_scan_kmx.py; all 43
  angles exact 2⁻⁶⁴ multiples so merges would be phase-exact, but no candidates). 2026-11-18.
- Functional Z_POW merge (Syed's merge_zpow.py, same-Boolean-feature, full-domain): groups_merged = 0 on
  563d0583 (t_before 1, 33 rotations, 38 Z_POWs). 2026-11-18.
- DQI measure-out extra-0 (Grant's pass, all flag combos): 0/3979 pairs servable on BOTH 575b043f and
  5f901c55 (boristown's six-product patch left nothing). 2026-11-18.
- DQI extra-1 joint-pair serving: 162 pairs servable but score ∝ Q² ⇒ +1 wire costs 0.2246% vs 0.0441%
  saved ⇒ NET LOSS. Any pass that adds wires loses. 2026-11-18.
- Chem loader lanes: cache/payload fusion net-zero (268→268); narrower local loaders can't move global
  Q=427; chem Q/T pinned by SpinFreeData_V1 analytic model (boristown published failed-experiments).
- Chem angle-LP re-costing: +0.0002 GM (prior cycles).
- ozertuu "Residual Sibling Gating Apex" = Name-That-LLM competition, not QCC. 2026-11-18.
- heliosli drift: dataset unchanged since 11-15 13:32, owner dormant. 2026-11-18.

## FACTS PINNED (refreshed 2026-11-22 00:44 UTC)
- Latest submitted tree: **v139**, ref `58694635`, predicted GM **33.13881038958233** (pending at this snapshot).  v138 ref `58659698` scored 33.10186; v137 ref `58658870` scored 33.10185.
- DQI score = rep × Q² × toffoli_mean. 1 DQI qubit ≈ +0.0245 GM at Q=900. 1 DQI toffoli ≈ +2.8e-5 GM.
- invsqrt score = Q × (T_mean + T/4 + n_rot·rot_price(eps)/4).  In the editable 39 q generator lineage, the measured 38 q/60,114 build predicts GM 33.255613; the 37 q/58,532 build predicts **33.552564**.
- Frontier: #1 `Schrödinger’s cat lived` / `pjmathematician` 33.51568; #2 `Syed Asad Ali` 33.46157; #3 `codebeforework` 33.36663; #4 `Z³C¹oherence` 33.34845.  Holding v139's public DQI/chemistry fixed, those imply invsqrt costs 58,725.4560 / 59,010.8080 / 59,515.9632 / 59,613.3522.
- Public chemistry frontier is now Leo T7421 at 251,692,077.714951.  No inspected table/loader permutation beats it; H24's semantically exact 37 q physical allocation is the next material mechanism lane.

## 2026-11-23 05:2x UTC — WAKE 2: THE DQI ZERO-TEST-CUT MECHANISM (new, public, EXHAUSTED)

### DQI zero-test cuts — goodpjw2008's mechanism (adopted as v147's DQI)
`goodpjw2008/qcc-dqi-zero-test-cuts-lb-33-17067` ships tonylica's `4b572141` with
TEN gate rewrites and a **public LB of 33.17067** (vs our 33.17029):

| who | rewrite | Toffolis/shot |
|-----|---------|---------------:|
| evgendvorkin | `CCZ q103 q54 q163` -> `CZ q103 q54` | -0.50 |
| ozertuu | delete `CCZ q63 q507 q204 if b49140` | -0.50 |
| goodpjw2008 | `CCX a b t` -> `CX a t` at positions 17-24 of a 24-bit zero test | **-8.00** |

Measured by the OFFICIAL verifier on the same 102,400 shots for both files
(seed 777): 316,133.13 -> 316,124.13 Toffolis/shot (-9.00).  One Toffoli removed
from every shot = **+3.5e-5 GM**; one wrong shot = **-0.05 GM**, so a rewrite
pays when its expected wrong shots per 102,400-shot run are below 7e-4.

**THE MECHANISM IS EXHAUSTED (measured, do not re-enter).**  Their own scan found
**72** redundant-looking gates; they took 10 and left **62**: 23 failed on the
larger samples and **39 sit too early in their zero tests to pay off**.  Their
value simulator (bit-parallel, `dqiscan`) shows the wrong-shot count halves from
one chain position to the next, so the risk curve crosses the gain curve near
position 16 and they take 17-24.  Two independent teams (`liuzewen123`,
`thomasgamet`/`alexchilton`) shipped byte-identical or sibling trees the same
cycle, so this is a *public* frontier, not a private one.

### The chemistry floor moved (again) — `16b4f5b5e51b0777`
`varianceofx/vqcc-verified-3357-loader-portfolio` ships a table that is
**0.44424793 cost units cheaper** than our `e7f08627208c`:
official local PASS **251,089,557.02151904** (T 13,214, Q 405,
lambda_eff 46.917982054483744) on the same 3,357-T loaders.  Worth +2e-10 GM
(it is the floor, not the prize) but it is now the reference chemistry.

### The salt doctrine (alexchilton's, the most important new public fact)
The **PRIVATE** board re-runs the official verifiers with a salt nobody knows,
and **one failed task scores the whole submission 0**.  The verifier derives its
shots from `sha256(circuit bytes) + salt`, so **every new DQI byte string draws
its own number of inherited decoder failures** (~1 per 102,400-shot run, each
worth ~-0.05 GM).  The **public board's draw is a different draw from the
default salt**: on its own default salt `6f78ecdd` draws 4 failures and so does
`4b572141` on the same shots, but the public leaderboard draw of both had none.
⇒ **the default-salt verifier number is NOT the board number**; a predicted GM
must be calibrated against the board's own draw (our v144/v146 biases are
-0.00004472 / -0.00004035).
⇒ because the failure count is drawn from the file's own hash, switching DQI
files re-rolls that lottery but does NOT change its distribution; there is no
systematic edge in probing salts (the P(fail) is a property of the algorithm).

### Frontier re-baselined (2026-11-23 04:1x UTC board)
#1 `Entangled Team` **33.85279**, #2 `codebeforework` 33.56726, #3
`Two-Qubit Gate` 33.51863; we are **rank 214 at 33.17029**.
With v147's DQI + chemistry fixed, the inverse-square-root thresholds are:

| goal | required invsqrt cost |
|------|----------------------:|
| match #1 `Entangled Team` | **<= 57,318.1631** |
| beat #2 `codebeforework` | **<= 58,793.3204** |
| beat #3 `Two-Qubit Gate` | <= 59,049.5900 |

and the 39 q generator build's per-wire cost 1,581.954652990519 gives
Q=38 -> 60,114.28 (GM 33.319567), **Q=37 -> 58,532.32 (GM 33.617079, 2nd place)**,
**Q=36 -> 56,950.37 (GM 33.925509, 1st place)**.

⇒ **H24/H30 (the inverse-square-root width) is still the only lane worth a
week.**  Everything public is now at its floor: chemistry 251,089,557.02151904,
DQI `6f78ecdd` (-9.00 Toffolis/shot, exhausted), invsqrt `bb676b95`.

### H31 (NEW, ACTIVE) — CodeEvolve evolutionary search, now RUNNING on Kaggle
The search runs **in-kernel** (`badboyhalo1801/qcc-isr-codeevolve-evolutionary-width-search`,
private).  The evolved entity is a *build plan* for the q2026-v154 ISR
generator (`caps`, `env`, `stack_env`, `cfg` overlay); fitness = `-cost` with the
exact official model; the evaluator runs the real generator and the UNCHANGED
official invsqrt verifier (1/64 shot screen).  Full feature set: 3 islands
(which CodeEvolve spawns as **parallel processes** - the generator build is
single-threaded, 644 s on 2 cores vs 804 s on 6, so 3 islands really do run
concurrently on Kaggle's 12 cores), meta-prompting, grid MAP-Elites over
(Q x toffoli_like), PlateauScheduler exploration, ring migration, checkpoint
every 2 epochs, 8 h wall-clock watchdog.
Four kernel iterations were needed to get it alive; the three real bugs were
recorded in `KERNEL_WATCH.md`.

### 2026-11-23 06:2x UTC — **V147 GATE PASS → SUBMITTED (ref 58763051)** + apache v173 full-manifest audit

**V147 SUBMITTED** (3 slots left).  Tree = invsqrt `bb676b95f94c923c` (37 q,
unchanged) + DQI `6f78ecdd636051d4` (goodpjw2008's zero-test cuts) + chemistry
`16b4f5b5e51b0777` (varianceofx's table) + the 15 byte-identical 3,357-T loaders.
Gated zip SHA `dfdffd5042aa5687`, persisted at `work/trees/v147/submission.zip`.
Static table `work/sha_tables/sha_table_v147.txt`; receipt
`work/receipts/V147_RECEIPT.json` (verdict **V147-RECEIPT-PASS**, shas_ok true)
from **moat-lab v62** on the exact snapshot bytes:

| leg | status | measured | notes |
|---|---|---|---|
| invsqrt | PASS | 60,927.57739905387 | 37 q, 200,540,928 shots, worst_err/tol 0.99947 |
| DQI | PASS | 309,694,874,626.0435 | 900 q, T 316,122.95665039064, **4 value / 0 phase** errors, eps_plus 0.0010168 < 1/16 |
| chemistry | PASS | 251,089,557.02151904 | 405 q, T 13,214, λ_eff 46.9179821 |

**The DQI gate criterion was corrected and is now principled (measured).**  The
first v147 receipt (moat-lab v61, archived
`work/receipts/V147_RECEIPT_FAIL_DQI4ERRORS.json`) said FAIL because *our extra*
zero-error proxy rejected 4 failed shots — while the **unchanged official
verifier returned PASS** (its contract is `eps_plus < 1/16`, and 0.00102 ≪
1/16).  The public board's shot draw is **not** the default salt: three public
trees prove it (DQI `4b572141` drew 0 default-salt errors → board 33.17029;
`141f02ac` drew 2 → board 33.170350 = its CLEAN prediction; `6f78ecdd` drew 4 →
board 33.17067 = its CLEAN prediction).  ⇒ the default-salt failed-shot count is
a **lottery draw**, not a verdict.  New rule (`work/tools/build_moat_v147b.py`):
a DQI leg with failed shots is admissible **only** if `PUBLIC_DQI_EVIDENCE`
names the exact `circuit_sha256` we ship **and** a public leaderboard score for
it; otherwise REJECT (still fail-closed).  v147 cites two independent public
releases of those exact bytes at 33.17067.
Prediction for the board: **33.17067** on a clean draw (33.00336 if the board
re-draws the default salt's 4 errors).  Poller armed for ref 58763051.

**Public-release queue: 8 rows adjudicated with MEASURED numbers** (no row is
closed on a claim).  New tool `work/tools/chem_new_tables.py` measures any
candidate chemistry table on the shared 3,357-T loaders with the UNCHANGED local
official verifier (~20 s/cell):

| release | new member | measured | verdict |
|---|---|---|---|
| `dennis6886/quantum-circuits-21-37712-…` | chem `b6f06794` | PASS 251,089,557.72428524 | dominated (+0.7028 vs our floor) |
| `aakashhowlader/no-bodies-mix17-vqcc-33-17035` | chem `508364c7`, DQI `a931fcfe` | PASS 251,090,780.9397702 | dominated (+1,223.92); DQI is a metadata-only variant of tonylica `4b572141` (same gates ⇒ no cost gain); its 33.17035 is the salt lottery |
| `liuzewen123/qcc-3357-loaders-stock-dqi` | chem `e337917c` | PASS 251,089,557.50839654 | dominated (+0.4869) |
| `hassanabdulhafid/chronos-kickmix-…` | 13-file tree, chem `14d5cc25` | FAIL ("selection register must have exactly 12 qubits, got 11") | inadmissible: 5 loaders missing, invsqrt 260 q, DQI 1,893 q |
| `manwithacat/the-real-150k-…` | — | 18 files hash **exactly** to our v147 | independent public confirmation of v147 |
| `ishankarnick/santa-2026-frontier-programs`, `goodpjw2008/santa-2026-…-130-844` | — | — | rejected: Santa-2026 (other competition) / 404 |

**NEW CAPABILITY — harvestable dataset archives.**  `manwithacat/vqcc-apache-public-circuits`
404s on archive download (Kaggle builds the zip asynchronously) while its
**8,542 individual files are already published**.  Two new tools fix that:
`work/tools/ds_files.py` (full manifest through the CLI's page tokens) and
`work/tools/ds_get_files.py` (per-file `datasets download -f`).  ⇒ the apache
manifest is now fully harvestable.

**APACHE v173 FULL-MANIFEST AUDIT (704 circuits, new evidence).**
`structure/index.csv` + `parts/assembly_best.json` give verifier-measured costs
for 129 invsqrt / 153 DQI / 422 chemistry families:

* invsqrt best = **`bb676b95f94c` = ours** (60,927.577399, 37 q); runner-up
  `52e8d4e6649b` 60,955.298422 ⇒ **no public invsqrt headroom**.
* chemistry best = table `81dbfe56d339` (= our `16b4f5b5`), `verified_cost`
  **251,089,557.02151906** (their number) vs our local 251,089,557.02151904 ⇒
  **independent third-party confirmation of our chemistry floor**.
* DQI best = `1e6787a0` at clean 305,041,576,300.78 (implied T 316,131.148) vs
  **our `6f78ecdd` clean 305,033,672,024.33** (implied T 316,122.9567) ⇒ **we
  are 7,904,276 cost units BETTER**.
⇒ **v147 is the global public floor on all three legs**, confirmed by a third
party.  All upside is therefore the invsqrt **width** lane.

**H32 (NEW, from the apache negative-results ledger, `structure/stage_status.json`)**
— a *curated reading* of the public closure ledger, i.e. a map of what is
still open:
* invsqrt **square_root: "little-explored"** — "about an eighth of the 44-qubit
  pick and never changed in a public edit; one mechanism closed (further HMR on
  the square-root inverse and seed clear).  **Other constructions of the
  consuming square root are untried as far as we know.**"  ← the clearest
  untried mechanism on the whole board.
* invsqrt **table: "active"** — 64-row table resyntheses on the 44-qubit line;
  and the **divider's construction itself is "less explored"**.
* invsqrt arithmetic: active (steady small edits).
* DQI: extract / middle / synthesis **active**; **scan is closed-at-floor**
  (11 Toffolis per point is the floor for one degree-13 monomial root test).
⇒ H32 is cheap to test: it is a *generator-side* mechanism question for the
q2026-v154 ISR bundle (does the 44/46-qubit line's square-root construction
exist as source we can adopt?), not a re-run of a closed route.

---

## 2026-11-25 01:2x UTC — WAKE: v148 SUBMITTED (chemistry frontier jump), H38 KILLED

### V148 = v147 + goodpjw2008's shorter chemistry loaders — GATE PASS → SUBMITTED (ref 58859204)

The public frontier moved from 33.17067 to **33.2101** between wakes, and the
mechanism is the lane H35 was wrongly closed on: **chemistry loaders**, not DQI
or invsqrt.  Four public trees (`goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-21011`,
`ozertuu/...-33-2101-sota-apex`, `areebbb/qai-the-26-toffoli-cut-lb-33-21010`,
`mizeroluckygall/quantum-circuits-33-210-shorter-chem-loaders`) ship our exact
invsqrt (`bb676b95`) and DQI (`6f78ecdd`) and change only `dfthcsos/`.

Measured with the UNCHANGED local official chemistry verifier
(`work/toolchain/verifiers/dfthcsos/verify.py <dir> --shots-per-address 1`):

| tree | npz | T | lambda_eff | chemistry score | Δ vs v147 |
|---|---|---|---|---|---|
| **v148 = goodpjw2008 / ozertuu** | `573d10bed90b4ad7` | **13,168** | **46.91432641685298** | **250,195,979.3541336** | **−893,577.67** |
| areebbb / mizeroluckygall | `14e3e699aef7ab15` | 13,168 | 46.9143769105685 | 250,196,248.63913822 | −893,308.38 |
| evgendvorkin `proba-2` refit | (1.11 MB npz) | 13,168 | 46.91437686361922 | 250,196,248.38875583 | −893,308.63 |
| alexchilton 33.18 tree | `c7c288e13a602b8a` | 13,192 | 46.917982145460485 | 250,671,518.28748047 | −418,038.73 |
| lionalmedong 33.19287 | `093cf2ad5cd763c5` | 13,188 | 46.914532073979125 | 250,577,083.84161285 | −512,473.18 |
| v147 (previous) | `16b4f5b5e51b0777` | 13,214 | 46.917982054483744 | 251,089,557.02151904 | — |

The gain is **both** a shorter loader (T 13,214 → 13,168 = 10 loaders at
**3,334 T/pass**, 5 unchanged at 3,357) **and** a better weight refit
(46.917982 → 46.914326).  T dominates (0.35 % of T vs 0.008 % of lambda), but
the refit is free and real.

**Important correction to the cost model:** `angles_toffoli_per_pass = 3334`
with 5 loaders still at 3,357 proves the verifier's per-pass cost is the max
over the loaders the shipped **table actually invokes**, not over all 15 files.
⇒ the 5 unchanged loaders are dead weight in this table; H35's "public floor"
claim was based on all-15-invoked trees.  This is a new lever: a table that
invokes fewer/cheaper banks lowers T without touching the loaders.

Build: `work/trees/v148/` (18 files, `work/sha_tables/sha_table_v148.txt`);
the 7 unchanged members are byte-identical to v147 (verified).
Snapshot dataset `badboyhalo1801/qcc-release-v148`; moat-lab **v63 COMPLETE →
`V148-RECEIPT-PASS`** on the exact snapshot bytes: invsqrt PASS 60,927.57739905387
(37 q), DQI PASS 309,694,874,626.0435 (900 q, T 316,122.9567, 4 default-salt
failed shots → same bytes as v147, covered by `PUBLIC_DQI_EVIDENCE`), chemistry
PASS 250,195,979.3541336 (405 q, T 13,168).  Gate `GATE-OK 8516167498ef6812`;
receipt `work/receipts/V148_RECEIPT.json`.  **Predicted board GM 33.21008**
(clean DQI draw), matching the public 33.2101.

### H38 (measure-first Toffoli rewrite) — KILLED by structural measurement (0 candidates)

Re-ran the site census with the *correct* measure-first predicate (a Toffoli
CCX whose target ancilla is HMR-measured, unconditionally, before that wire's
next quantum read).  Result over all 312,246 CCX + 6,716 CCZ:

* `target_is_syndrome` 226,198 — the target carries the circuit's ANSWER, so its
  value cannot be traded for a phase;
* `read_before_measurement` 85,737 — every ancilla-targeting CCX is read again
  before its next measurement;
* `not_ccx` 6,716 (CCZ has no target), `no_later_measurement` 311;
* **candidates = 0 at every depth**, so arsen123's public "measure-first" 4-site
  rewrite cannot generalise to our DQI.  Their own `conditional_measure_validation.csv`
  shows parent and child executed Toffoli counts **identical** — a verified
  negative result.  Archived at `work/gens/arsen123_measurefirst_2026-11-23/`.
  Do not re-enter.

Supporting census (`work/tools/dqi_tof_sites.py`, `/tmp/opencode/tof_sites.json`):
900 q = 840 syndrome + 60 ancilla; depth histogram {0: 269,838; 1: 47,748;
2: 374; 3: 850; 4: 152}; 43,803 unconditional Toffolis target an ancilla;
80,632 HMRs, all 60 ancillas measured.

### DQI conditional-region census (new hard floor)

`work/tools/dqi_cond_blocks.py`: PUSH=POP=710,906, max nesting 12, 645,740
conditional regions (median 3 ops), 11.355 % of ops inside a conditional
region.  **49,124 Toffolis are conditional** (4,918 regions have ≥1; 10 regions
have ≥100; largest 819) and **267,934 are outside every region (hard floor)**.
Static 318,962 vs observed mean 316,122.9567 ⇒ implied skip rate 0.057793.
Consequence: the DQI upside is now (a) raising the 5.78 % skip rate, or (b)
turning depth-0 Toffolis into conditional work — each 1,000 mean Toffolis ≈
+0.035 GM; 900 → 882 q would be +0.45 GM.

### Public-release queue — adjudicated by measurement this wake

* `goodpjw2008/...33-21011`, `ozertuu/...33-2101`, `areebbb/...33-21010`,
  `mizeroluckygall/...33-210-shorter-chem-loaders` → **ADOPTED as v148**
  (goodpjw2008/ozertuu variant, the cheapest).
* `evgendvorkin/proba-2` → dominated (250,196,248.3888).
* `prvsiyan/vqcc-verified-best-of-circuits-1106a` (6.1 GB, 9 complete trees)
  → all dominated: alt_almond 255,211,486.70 (T 13,430); alt_maoxin_v55_2024 /
  alt_qc1_v57b / alt_v58b 251,089,554.74–251,089,563.87 (T 13,214);
  alt_tony_0023 254,640,803.04; alt_v30 255,345,329.79.
* `aslan007x/qcc-v4-chem` 251,089,554.7402866 (dominated); its portfolio /
  `atakanaldemir/...controlled-refits` / `kawh1111/qcomp-harvest-1124pc` all
  ship the same `17a7658245230231` npz on the old 3,357 loaders (dominated).
* `mzishran/...chemistry-refit` and `orel1986/qcc-331707-reclaim` → exact v147
  tree (chem `e337917c`) = dominated.
* `alexchilton/33-18-lb-...` → 250,671,518.29 (dominated; also a different
  invsqrt `6b592145`).
* `lionalmedong/...33-19287` → 250,577,083.84 (dominated).
* `arsen123/qcc-public-frontier-full-independent-audit` → its DQI
  `6faebf1cc1f0920c` measures 305,030,293,104.77 (T 316,119.45, 3.5 Toffolis
  better than ours) and invsqrt 60,927.610458 (0.033 worse) ⇒ net ≈ 0, not
  worth new DQI bytes with an unknown public draw.  Its chemistry = areebb's.
* `kirderf/...2711-reproduced`, `kozykappa/...`, `ranjeet258/qcc-nov12...`,
  `ranjeet258/qcc-1124-ten-published-decoder-rewrites`, `manwithacat/
  quantum-voodoo-2` → entirely different (older) portfolios, no leg beats ours.
* `manwithacat/vqcc-chemistry-negative-results` → **harvested as a research
  ledger** (479 rows).  The two chemically relevant open/partial rows:
  NR-0207 (weight refit at fixed words has ~0.09 % left ⇒ ~+0.003 GM, convex
  bound lambda_eff ≥ 46.8497) and NR-0303 (reopen: fit at the 20 mHa cap with
  sign-mixing M driven to zero).

### New ranked queue after this wake

1. **H39 (NEW) — chemistry: exploit the per-pass-max discovery.**  A table that
   invokes only the 3,334-T banks already ships 5 dead loaders.  Cheapest test:
   measure whether the 3,334-T bank set can be re-solved at 3,3xx with a
   different `brot`/word split (the `maoxin123`/`goodpjw2008` generator is
   public), and whether a table can be refit to invoke fewer banks per pass.
   Each −10 T/pass ≈ −0.007 GM.
2. **H40 (NEW) — chemistry: weight refit at fixed words on the shipped npz**
   (NR-0207's method).  Predicted ceiling ≈ +0.003 GM.  Cheap (CPU, hours).
3. **DQI lane (still the only large upside):** raise the 5.78 % conditional
   skip rate or convert depth-0 Toffolis to conditional work; 900→882 q is
   +0.45 GM but the width lane was closed (H22) and needs a new stage design.
4. **H32/H33 (invsqrt square-root construction / 44-q table resynthesis)** —
   unchanged, still the clearest untried public mechanism.

## 2026-11-25 12:0x UTC — wake after v149 scored 33.21179: chemistry plan model EXACT, three new probes

### What changed in our capability (this is the durable gain)

The chemistry "plan" scheme (goodpjw2008's `qcc-shorter-chemistry-loaders-lb-33-21179`,
version 17) is now **fully reverse-engineered and machine-checked**.  Before this
wake we could only re-emit goodpjw's ten published plans byte for byte; we could
not tell whether a *new* plan would be correct.  Now we can.

* `work/tools/chem_plan.py` — the validated emitter, now instrumented
  (`RECORD['fn'][qubit]` = the exact boolean function the emitter believes each
  feature qubit carries; `RECORD['names']` = the feature order).  `run_loader`
  also learned the `Z` gate (the old maoxin loaders use it).
* `work/tools/chem_rec.py` — compares the emitter's RECORD against an
  independent reconstruction of the same feature list.
  **Result: 0 feature disagreements on all ten public plans.**
* `work/tools/chem_struct.py` — reconstructs each public plan's 30 output
  deltas from the plan fields alone.  **Result: `OK` for all ten**
  (the plan model now reproduces the shipped circuits' semantics exactly).

Two model bugs were found and fixed (both were silent before):

1. the emitter's `pair()` indexes a **growing** `gens` list (bank-bit
   generators, then every cached AND appends its own `u & v`), so a cached
   feature may be a product of *previous cached features* — the cached bank
   features are NOT limited to degree 2 in the bank bits;
2. a mixed feature's bank mask is indexed by the **bank index** directly, not
   by `BANK[BANK[b]]`.

Confirmed semantics (all now verified against the emitter, not guessed):

* the QUADS feature is the **integer** AND `fun((LOW >> x) & 1 & (LOW >> y))`,
  i.e. `low_x AND (low >= 2^y)` — *not* `low_x AND low_y`;
* the incoming words satisfy `word[7j+6] XOR word[7j+5] == QUADS(j)` for
  **k = 1..14** (diff 0 for every batch), but **not for k = 0** (incoming state
  is zero, diff 1520) ⇒ a k=0 plan cannot use the QUADS features as the
  emitter does;
* the old maoxin loaders for k = 0,1,5,7,11 use **four** classical bits
  (b0..b3) plus conditioned `CZ`/`Z`, while the ten re-solved ones use one
  bit and no `Z` — the two families are structurally different, so the old
  five cannot be read as plans.

### Hypotheses resolved this wake

* **H45 (NEW) — reuse a solved plan's products for another batch: KILLED.**
  Products are functions of (bank, low) only, so in principle they are
  batch-independent.  Measured over all 90 (solved plan, batch) pairs:
  **0 hits** — no solved plan's product span contains another batch's target
  matrices (`work/tools/chem_reuse.py`).
* **H43 (NEW) — narrow the word register (`brot` 7 → 6): KILLED.**
  `brot` enters `T_total` directly (`2*(N-1)*(2*brot-1)` = 1950 of our
  13,166) and `Q_total` through `J*brot` (35 of 405).  brot = 6 would save
  300 Toffolis and 5 qubits (−3.5 % of the score) — but the official metric
  on 6-bit words **fails the gates**: error_1 4.150, error_2 0.858 Ha against
  the 0.020 Ha limit (`work/tools/chem_brot.py`).  Our shipped words sit
  *exactly* on the gates (error_1 = error_2 = 20.000 mHa, E_gap = 3.914898 =
  the strict floor), so `lambda_eff` is pinned by the accuracy constraints and
  precision cannot be traded for T.  **Never re-run.**
* **H44 (NEW) — cheaper factorization shape (R,B,C): MEASURED, BLOCKED.**
  The state-prep heuristic is strongly C-sensitive (R=9, B=127):
  C=46 → T_state 4550 / Q_state 370 (ours); C=16 → 2101 / 367; C=1 → 744 / 233.
  C=16 would cut T_total by 18.6 % (≈ +2 GM if `lambda_eff` held) — but C is
  pinned by the 20 mHa error_2 gate, and any change of the weights changes the
  words, hence **all fifteen loaders** must be rebuilt.  Blocked behind the
  plan search (H42).  Tool: `work/tools/chem_shape.py`.
* **H42 (chemistry plan search) — CAPABILITY CONFIRMED, SEARCH STILL OPEN.**
  * Reachability: `work/tools/chem_reach.py` builds the maximal quadratic
    space `Q = span{f} + span{f_i f_j}` and asks whether each output delta
    lies in it.  Control: all ten public plans test 30/30 (dim Q = 1217).
    The five unsolved batches are **not** structurally excluded —
    `dim span{D_i} = 30` and `rank(M_i) = 16` for every one of the fifteen
    batches, solved and unsolved alike (`work/tools/chem_dim.py`).
  * The search problem, precisely: choose n *pure products*
    `A_p = u_p AND v_p` with `u_p, v_p` linear forms over the plan's
    99-feature space such that `span{A_p}` contains `span{D_i}` modulo the
    feature span; the masks are then determined (the mask matrix must have
    rank 30 ⇒ n ≥ 30) and the linear rest is whatever is left.  Each output
    needs ≥ 8 products (rank 16, ≤ 2 independent bank directions per product).
  * goodpjw's own plans use 123–132 products with **≈50 products per output**
    (`work/tools/chem_prod.py`: product matrix rank 5–7, mask size 7–19
    outputs, both factors mix bank/low/mixed features) — far above the rank
    bound, so the scheme is **not exhausted**; a better search could in
    principle beat 205 Toffolis/loader.
  * goodpjw's own method is public in prose only ("plant low-rank elements in
    Z", "GPU FWHT", "matroid parity", maoxin123's note).  A random product
    search cannot work: the product variety has dimension ≈198 inside a
    1232-dimensional function space, so the probability that a random product
    lands in the 30-dimensional target subspace is ~2^-905.  A *structured*
    search is required, exactly as goodpjw describes.
  * Kill criterion for the next attempt (pre-registered): a bounded search
    that cannot produce a plan with **nP ≤ 132** for any of k = 0,1,5,7,11
    within one build day is killed as a mechanism; a plan with nP ≤ 157 already
    beats the old 240–245-Toffoli loaders and is worth ~+0.05 GM.

### Queue-hygiene fix (worth knowing)

`work/tools/auto_adjudicate.py` treated every queue row as a *dataset* and ran
`kaggle datasets download` on kernel slugs; 19 kernel rows were closed with a
bogus "don't have access to this resource" note.  The tool now carries the
queue's type column (kernel vs dataset), `harvest_queue.py add` takes the kind
explicitly, and the tree writer handles zip trees with a top-level directory
and directory members.  All 19 rows were re-queued through
`harvest_queue.py add … kernel` and are being re-adjudicated.

### Re-ranked queue after this wake

1. **H42 (chemistry plan search)** — +0.21 GM prize, capability now exact.
   Blocked on a structured product search (see the precise formulation above).
2. **H41 (invsqrt 37 → 36 q)** — +0.307 GM, unchanged; needs a different
   square-root construction (H32), not relabelling.
3. **DQI** — +0.45 GM for 900 → 882 q; H22 width lane closed, H32-m6 blocked.
4. **H44 (factorization C)** — +2 GM *if* a smaller-C table meets the 20 mHa
   gate AND the loaders can be rebuilt; both sub-problems are open.
5. **H40 (weight refit at fixed words)** — ceiling +0.003 GM, CPU-only.

## 2026-11-25 14:0x UTC — wake: the chemistry plan scheme is now an EXACT quotient-space problem (H46 killed)

### New capability (durable)

* `work/tools/chem_check_plan.py` — **the plan acceptance test**.  It emits a
  candidate plan with the validated emitter, simulates the circuit EXACTLY on
  all 1,219 addresses (every qubit is a boolean function of the address), and
  checks (a) the word registers move by exactly the batch delta, (b) the
  oracle is self-inverse (the loader is `|a>|z> -> |a>|z XOR f_k(a)>`, so
  applying it again must undo it — running the op list *backwards* is wrong,
  the list ends with the uncompute section), (c) every workspace qubit
  returns to |0>.  Known-answer control: batch 14 PASS (205 Toffolis),
  batch 2 PASS (215 Toffolis).
  The phase never has to be checked: the emitter's `CZ qa qb if b0` is
  conditioned on the `HMR` outcome and `q = a AND b`, so the measurement's
  phase flip is cancelled by the CZ on every trajectory.
* `work/tools/chem_prune.py` — **the quotient-space model of the plan
  scheme**, with a self-contained GF(2) basis (reduced row-echelon, with
  coefficient tracking) that produces CANONICAL coset representatives.

### The exact statement of the plan problem (this is the key result)

A plan expresses each output's batch delta as

    D_i  =  XOR_{p : i in M_p} g_p   XOR   R_i ,

where `g_p = u_p AND v_p` is one Toffoli and `R_i` is a *linear rest* — an
XOR of the cached features, applied with free CNOTs.  Let `F = span(features)`
(99 or 100 dimensions, all independent) and `pi: V -> V/F` the quotient map.
Then the plan is correct **iff**

    span{ pi(g_p) }   CONTAINS   Q := span{ pi(D_i) } .

Over GF(2) every element of a span is a subset sum, so this single global
condition is necessary *and* sufficient: the masks and the linear rests then
follow from linear algebra alone.  `V/F` is 1,120-dimensional (1,219 − 99),
`Q` is only **23** (non-swap) or **24** (swap) dimensions, and the measured
`dim F` is 99/100 for all ten public plans.

### H46 (NEW) — prune the public plans' redundant products: **KILLED**

* The 123…132 products of every public plan have **linearly independent
  classes** (`rank(pi(g_p)) = nP`), so the span is `nP`-dimensional while
  `Q` is 23–24 dimensional.  A greedy search for a sub-family of the *same*
  products whose span still contains `Q` needs **all** of them (measured for
  all ten public batches).
* Why: because the classes are independent, **each output's representation is
  UNIQUE** — the mask of every product is forced.  There is no freedom to
  re-mask.
* Directly measured: **0 of the 123…132 product classes lie in `Q`**
  (`work/tools/chem_qhit.py`); the outside-`Q` part of a typical class has
  ~534 set bits.  The products are generic with respect to `Q`.
* **Conclusion: the public plans are MINIMAL with respect to their own
  product set.**  The only way to a cheaper loader is a *different* product
  set whose classes span `Q`.  Never re-run the pruning idea.

### What a cheaper plan would be worth (pre-registered)

`nP` products cost `82 + nP` Toffolis per loader.  The public loaders cost
205…215; the five unsolved batches (k = 0,1,5,7,11) cost 240…245.
The lower bound is `nP >= dim Q` = 23.

| nP per loader | loader Toffolis | chemistry T (both passes) | GM |
|---:|---:|---:|---:|
| 123…132 (public) | 205…215 | 13,166 | 33.21179 |
| 80 | 162 | 11,206 | ~34.8 |
| 50 | 132 | 9,586 | ~36.0 |
| 23 (the bound) | 105 | 8,060 | ~37.9 |

So a search that reaches `nP <= 80` on the *five unsolved* batches alone is
worth ≈ **+1.2 GM**, and `nP <= 50` ≈ **+2.0 GM**.  This is the largest
single lever in the chemistry leg and it is now precisely posed.

### The search obstacle, measured

* The quotient `V/F` is 1,120-dimensional; `Q` is 23.  A *random* product's
  class lands in `Q` with probability ≈ 2^(23−1120) ≈ 2^−1097, and a random
  family of `m` products contains `Q` with probability ≈ C(m,23)/C(1120,23) —
  hopeless (this confirms the earlier "random sampling is dead" note with the
  correct exponents).
* The structure that makes a *structured* search possible: the bank-side
  features (68 cached ANDs + 7 address bank bits) span **76 of the 77**
  bank-function dimensions, so the per-column bank quotient is **1
  dimension**; the mixed features (bank function AND low==7/14) make the
  quotient vanish on the two special columns; the low-side features (4 low
  bits + 5 QUADS + 6 low ANDs) span 16 dimensions.  A product's class is
  therefore `pi(alpha_u alpha_v)` (one uniform quotient vector) plus
  `q_v(low)·[alpha_u] + q_u(low)·[alpha_v]` (a low-profile-weighted pair of
  quotient vectors) — i.e. every product's class is a *rank-≤3 object* in the
  quotient, exactly the "two dimensions per product" that
  goodpjw2008's published method prose describes ("plant low-rank elements
  in Z", "GPU FWHT", "matroid parity").
* goodpjw2008's own method is public only as prose in
  `work/gens/goodpjw2008_chem_2026-11-25/...ipynb` (md cell 1): block 1
  (8 outputs, 89 dimensions, 45 products), block 2 (force `u ⊗ x1 + v ⊗ x2`
  into `Z`, one per output pair), block 3 (8 outputs, 83 dimensions); their
  counts (260 dimensions for 24 outputs) match `nP = 130`.
* **Next experiment (H48, pre-registered):** implement the *planting* step
  alone — search for a small family of products whose classes span `Q` — and
  measure the achievable `nP` for one batch.  Kill criterion: if a bounded
  search cannot reach `nP <= 80` for batch 14 within one build day, the
  mechanism is killed; `nP <= 157` still beats the old 240…245 loaders
  (+0.05 GM) and is worth keeping.

### Queue

`work/tools/auto_adjudicate.py` re-adjudicated the 19 wrongly-closed kernel
rows (the tool had run `kaggle datasets download` on kernel slugs).  14 of
them are now closed by measurement; two of them
(`alexchilton/33-17-lb-…`, `prvsiyan/verifier-guided-…`) ship an invsqrt
that measures **60,927.5479** against our **60,927.5774** — a 4.8e−7
relative gain, i.e. **+0.000005 GM**, not worth a submission slot.  The
public chemistry frontier is still closed (every complete tree measured
250.16e6…321.3e6 against our 250.158e6).

### H48 (NEW) — the rigorous lower bound on the product count, and the exact
### factorisation a better plan must have

`work/tools/chem_dim2.py` measures the *direction* budget of a loader.

Write a product as `u.v` with `u = alpha_u + q_u(low)`, `v = alpha_v + q_v(low)`
(`alpha` a cached bank function, `q` a low function).  Then

    u.v = alpha_u alpha_v   (uniform over the 16 columns)
        + alpha_u q_v + alpha_v q_u   (bank direction x low profile)
        + q_u q_v                     (low only)

The first term is the same bank vector in every column, so it cancels in the
**column-difference pattern** `d_j XOR d_0` that a product has to reproduce.
What survives per column is a combination of **TWO bank directions**,
`alpha_u` and `alpha_v`.  Therefore:

* every product supplies at most two independent bank directions to all the
  outputs in its mask;
* the target's difference rows `{d_j XOR d_0}` over all 30 outputs span the
  **full 77-dimensional bank space** for every batch;
* hence **`nP >= ceil(77/2) = 39`** for every one of the fifteen batches
  (solved and unsolved alike).

Measured (v149 words):

| k | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bank-direction dim | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 | 77 |
| **nP bound** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** | **39** |
| public nP | – | – | 132 | 132 | 132 | – | 132 | – | 127 | 132 | 132 | – | 132 | 127 | 123 |

so the public plans sit at **3.2x** the bound.  Two further measured facts:

* `S` (the sum over outputs of the rank of the 15 difference rows) is **450**
  for the five *unsolved* batches (k = 0,1,5,7,11) and **383…385** for the ten
  solved ones — the unsolved batches are genuinely a little harder, which is
  consistent with their loaders costing 240…245 instead of 205…215;
* the joint rank of the 30 outputs' difference matrices is only **28…30**:
  the outputs' difference patterns are nearly the same subspace, so the
  *variation* between outputs is small even though the direction space is
  all of F_2^77.

**The exact factorisation a better plan must have.**  Let the 39+ products'
directions `(alpha_u^p, alpha_v^p)` be a basis of the direction space and let
`x_p(j), y_p(j)` be their low profiles.  For output `i` and column `j` the
target row must be

    d_j XOR d_0  =  SUM_p c_i[p] ( x_p(j) alpha_u^p + y_p(j) alpha_v^p )

so the two coefficient columns that belong to one product must be
**proportional with a ratio that is the same for all thirty outputs** (the
profiles are global, only `c_i[p]` is per output).  That is the search
constraint, and it is checkable in linear algebra.

*Pre-registered kill criterion for H48:* a bounded search that cannot reach
`nP <= 80` for one batch within one build day kills the mechanism; `nP <= 157`
still beats the old 240…245 loaders and is worth ~+0.05 GM.

## 2026-11-25 15:5x UTC — wake: the chemistry plan problem is now EXACTLY
## characterised, and every cheap search variant is MEASURED dead

### The new facts (all measured, tools in work/tools/)

1. **The product classes fill the quotient space** (`chem_qdim.py`).
   `dim W2 = 1118` of `dim(V/F) = 1120` for batch 14 (1117/1119 for batch 2):
   the span of the 99x99 feature-product classes is **99.8 % of the whole
   quotient**.  `Q subset W2` ✓ (as it must be).  So the classes a product
   can have are *generic* in a 1120-dimensional space, and the counting is
   decisive:

   * the number of (u,v) factor pairs is 2^198, so the chance that a
     *specified* class is a single product class is ~2^-922;
   * the chance that a family of m independent product classes spans a
     fixed 23-dimensional Q is ~C(m,23)/C(1118,23): **2^-120 at m = 39**
     and still **2^-89 at m = 123** — goodpjw2008's own count.

   **Therefore a cheaper plan CANNOT be found by any random, greedy or
   factor-cover search.  It requires the structured "planting" search
   goodpjw2008 describes in prose.**  This kills (with the right exponent)
   the whole family of cheap ideas; it is the first time the exponent has
   been computed on the *actual* quotient space.

2. **The column blocking** (`chem_colrank.py`).  At every low column j the
   30 outputs' difference rows span `r_j` dimensions:

   | | solved batches (2,3,4,6,9,10,12) | 8, 13, 14 | unsolved (0,1,5,7,11) |
   |---|---|---|---|
   | r_j per column | 25…26 | 24…25 | **30** |
   | sum_j r_j | 386…388 | 373 | **450** |
   | rank of the union | 77 | 77 | 77 |

   So the unsolved batches really are harder (every column is full rank 30),
   and the public plans sit at 123…132 products against a direction bound of
   `ceil(77/2) = 39`.

3. **The public plans use everything** (`chem_featuse.py`): all 82 cached
   features (68 bank ANDs + 6 low ANDs + 8 mixed) are referenced by the
   products or the linear rests of every public batch.  There is **no free
   Toffoli** in the feature overhead — the 82 is irreducible as published.

4. **The public plan's products are dense and generic** (`chem_prof.py`,
   batch 14): every product's two factors are XORs of ~30…48 bank features,
   ~6…10 low features and ~2…6 mixed features; the 246 directions
   (123 alpha_u + 123 alpha_v) are **all distinct** and span rank 75 — the
   whole bank-feature space; the 240 low profiles are 120/123 distinct dense
   16-bit patterns (14…20 active difference columns per product).

5. **The fixed-factor idea, measured** (`chem_fixed.py`, `chem_fast.py`,
   `chem_cover.py`).  Fixing one factor u makes `v |-> pi(u AND v)` LINEAR,
   so the reachable classes form the subspace `L_u = span{pi(u AND f_j)}`
   (dim up to 97).  Scanned 545…645 candidate factors (every feature, every
   factor of the public plan's own products, random XORs):

   * the best single factor covers **5 of the 30** targets — and those five
     are the outputs whose class is ZERO (they are free: outputs 0, 6, 12,
     18, 24 need no product at all; this also explains the 10 "pair sums"
     found by `chem_pair.py`, all of them differences of zero-class
     outputs);
   * the sum of **12** such image subspaces (dim 1041 of 1120) still covers
     only those 5 targets: the 25 other target classes are generic with
     respect to them;
   * no non-zero pair sum `q_i XOR q_j` is a single product class — as the
     2^-922 count predicts.

6. **The exact shape of a better plan** (new reformulation).  Write a
   product as `g_p = u_p AND v_p` with `u_p = alpha_u + x(low)`,
   `v_p = alpha_v + y(low)`.  Its column-difference contribution is
   `d_y(j).alpha_u + d_x(j).alpha_v`, so a plan is a set of "slots"
   (a row-selector in F_2^15 and a direction in the 77-dimensional
   difference-row space), paired two per product, with the condition that
   for every slot the thirty outputs' slot coefficients are all multiples of
   ONE vector.  With `m = 39` products the 78 slot directions are almost a
   basis of the 77-dimensional row space, so that condition becomes a
   "Hadamard factorisation" of the targets' coordinate matrix — extremely
   restrictive.  **This is why goodpjw2008 needs 5.3x dim(Q) products and
   why the slack cannot be removed by choosing better products alone.**

### What is now known to be DEAD (never re-run)

* pruning / dropping public products (H46),
* random product search, greedy factor cover, fixed-factor cover,
  pair-sum trees (all measured above, with exponents),
* dropping unused cached features (measured: none are unused).

### The next move for H48 (now precisely specified)

Reimplement goodpjw2008's **planting** step, which is public only as prose
in `work/gens/goodpjw2008_chem_2026-11-25/...ipynb` (md cell 8):

> "**Block 1** has 8 outputs and 89 dimensions.  He collects hundreds of
> thousands of small spaces of low functions and looks for four that share
> an 8-dimensional output space.  **Block 2** reuses block 1's 45 products
> for free, and forces paired elements into Z.  **Block 3** removes one whole
> low column from every remaining output."

That is a search over *spaces of low functions* (subspaces of F_2^16) whose
products share an output space — not over individual products.  It is the
only formulation left that is not excluded by the counting above, and it is
the one thing that could reach nP < 80 (worth +0.5…+3.4 GM).  Kill
criterion (pre-registered): if the planting search cannot produce a plan
with **nP <= 100** for batch 14 within one build day, the chemistry-plan
lane is killed as a mechanism and the chemistry leg is declared closed at
goodpjw2008's 123…132 products.

## 2026-11-25 15:2x UTC — wake: the exact peephole optimizer is MEASURED
## worthless on our tree (H49), and the release queue is repaired

### H49 (NEW, KILLED) — the "exact optimization compiler" of
### bandlapallisudharani/qcc-target34-all-three-circuit-optimization

The release promises "target 34" but its own receipt shows the **measured**
score is **31.679** (chem 255,384,620.97, invsqrt 63,055.0444, DQI
3.3267e11) — all three legs are WORSE than our v149
(chem 250,157,973.26, invsqrt 60,927.5774, DQI 3.0503e11), so it is
**dominated**.  Verdict recorded in ADOPTED.tsv.

What it ships is nevertheless a real mechanism, so it was harvested to
`work/gens/bandlapalli_target34_2026-11-25/` and ported to
`work/tools/kmb_opt.py`:

* `pair_pass`   — commuting Toffoli/CCZ identities (identical pairs cancel;
  two Toffolis with the same target and ONE shared control become
  CX·CCX·CX, i.e. **2 magic ops -> 1**; the same for the same controls with
  different targets; and the CCZ version);
* `measure_pass` — the "measure-first" rewrite (a target-only X/CX/CCX
  before a measurement on that wire is moved after it and becomes a
  conditional phase correction);
* `anf_pass`    — exact affine-frame ANF reconstruction: a short block is
  synthesised symbolically and replaced by a shorter equivalent, with an
  independent symbolic equality check before acceptance.

**Measured on OUR v149 tree (`work/tools/kmb_opt.py`):**

| leg | magic ops before | after | rules fired |
|---|---|---|---|
| `dfthcsos/angle_k_14.kmb` | 205 | 205 | **0** |
| `invsqrt.kmb` | 1553 | 1553 | **0** |

and the release's own receipt shows what the optimizer can do at its best:
on their 351,536-CCX DQI it saved **7** CCX (`raw_ccx_saved: 7`,
`pair_rewrites: 1`, `measure_ccx_saved: 6`) for a total tree improvement of
**+0.00022 GM**.  At our v149 operating point
(`dGM = GM/3 * dT/T`) 7 DQI Toffolis are worth **+0.00024 GM** — i.e.
*nothing*.  **H49 is KILLED: the exact peephole optimizer cannot move our
score.**  Do not re-run it on our trees.

Why it cannot fire here (measured, `work/tools/kmb_mix.py`):

* the chemistry loader's 205 magic ops are 82 cached-feature CCXs + 123
  product CCXs; the products' two control wires are *feature* wires whose
  value is recomputed by each product's own `pre` CNOT network and restored
  afterwards, so no two Toffolis share a control **value**, and the
  "same target + one shared control" rule needs one;
* the loader's 57-Toffoli target has 57 *different* control pairs, so the
  rule does not fire (3 window opportunities in 48 gates, 0 surviving the
  commutation test);
* `invsqrt.kmb` has 1470 Toffolis on 37 targets but again no shared
  control pair (59 window opportunities, 0 surviving).

The *algebraic* version of the rule (two products sharing the same first
factor `u` merge into one Toffoli because
`(u AND v1) XOR (u AND v2) = u AND (v1 XOR v2)`) is **also dead**: the 123
products of a public plan have **123 distinct `alpha_u`** and **123 distinct
`alpha_v`** (`work/tools/chem_prof.py`), so no two products share a factor.
That is a further reason the plan search (H48) must find products that are
*simultaneously* correct and factor-sharing — which is exactly the
structured "planting" search goodpjw2008 describes.

### Queue hygiene (two bugs found and fixed this wake)

1. `radar_queue.py` called `harvest_queue.py add <ref> 'kernel' <title>
   ...` but the tool's signature is `add <ref> <note> <kind>`; the title
   landed in the note column, the kind became the title (rejected -> the
   literal string `manual`), and the **title was lost**.  Since
   `auto_adjudicate.py` reads column 0 as the kind and defaults anything
   unknown to `dataset`, all **243 re-queued kernels would have been handed
   to `kaggle datasets download` and closed wrongly** — exactly the bug
   that had closed 19 rows earlier.  Fixed in `radar_queue.py`; the 243
   damaged rows were repaired by the new `work/tools/radar_repair.py`
   (which re-lists the competition kernels to recover the titles).
2. `auto_adjudicate.py` extracted every candidate tree in full — including
   the **700 MB `dqi.kmb`** — and never deleted it, so the 235-row queue
   filled the disk (109 GB, 100 %, `OSError: [Errno 28] No space left on
   device`) and the adjudicator crashed.  Fixed: member hashes are now
   **streamed** from the zip, only the members we actually verify
   (`invsqrt.kmb` + `dfthcsos/`) are extracted, and each candidate is
   deleted after its verdict.  Disk now stays at 45 %.
3. The adjudicator now orders the queue by the **score advertised in the
   title** (highest first) instead of file order.

## 2026-11-26 wake — v150 ADOPTED: goodpjw2008's v21 chemistry (LB 33.25564), +0.044 GM

**Status: SUBMITTED (ref 58918753), 4 slots left.**  The public-release queue
paid off within minutes of the wake starting: `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-25564`
(version 21, published 2026-11-25 21:5x UTC) advertises **33.25564** and its
kernel output ships the complete 18-file `submission.zip`.  This is the same
line we adopted as v149 (their v2 chemistry), now three versions further.

### What changed (measured with the unchanged official verifier)

| leg | v149 | v150 (adopted) |
|---|---|---|
| chemistry score | 250,157,973.2614051 | **249,169,842.41339546** |
| chemistry T | 13,166 | **13,114** |
| lambda_eff | 46.91432538757801 | **46.91430370584927** |
| angles Toffoli/pass | 3,333 | **3,307** |
| error_1 / error_2 | 0.0199999998799 / 0.0199999998794 | 0.0199999998801 / 0.0199999998805 |
| E_gap | 3.9148980000209 | 3.9148980000173 |
| invsqrt | 60,927.57739905387 (37 q) | same bytes (`bb676b95`) |
| DQI | 6f78ecdd (900 q) | same bytes (`6f78ecdd`) |

Local official verification: `work/receipts/V150_CHEM_VERIFY.log` (PASS, all
gates).  `invsqrt.kmb` and `dqi.kmb` are byte-identical to v149, whose in-kernel
moat-lab receipt (V149-RECEIPT-PASS) covers them; the DQI bytes are also the
public 33.17067 release's bytes.  Gate: `GATE-OK 0269bb6a1aa0e404`, receipt
`work/receipts/V150_RECEIPT.json`, tree `work/trees/v150`.  Predicted GM
**33.25562954624495**; the advertised public LB of the same bytes is 33.25564.

### What the release does (generator source harvested)

`work/gens/goodpjw2008_chem_v21_2026-11-26/` (notebook + kernel log + their
receipt).  It pins maoxin123's v4 table `ec85d969` and the 15 public loaders by
sha256, keeps **loader 0 unchanged**, re-solves **ten** loaders and rebuilds
**four** for the re-valued dead words, and refits W/H2_I.  Their own numbers:
version 20 = 33.25226; v21 shaves loader 12 (210→209) and loader 10 (213→212)
and re-solves 13/14 at the same length.

**The plan format is fully machine-readable in their notebook (cell 5):**
`KS = [[k, nP, early, c1, c2], ...]` for the ten wired loaders
(k = 2,3,4,6,8,9,10,12,13,14 with nP = 132,130,131,131,123,130,130,127,124,124),
and `BS = [[k, nbytes], ...]` = zlib-compressed sliding programs for
k = 1,5,7,11.  A base85 PACK blob (sha256 e25fe703…) holds all 14 plans, and
`build_loader` / `build_window` are the emitters.  We can now decode, edit and
re-emit their loaders locally.

### H48 status: CONFIRMED as a lane, and now precisely localised

Per-loader Toffolis in v150 (official reader):

```
k :  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14
T : 245 240 214 212 213 240 213 240 205 212 212 240 209 206 206   (sum 3,307)
```

The **five group-start loaders k = 0,1,5,7,11 are still 240–245**; goodpjw has
not solved them in 21 versions either.  Everything else is 205–214.  Prize if
they reached ~215 each: 5 × ~28 × 2 passes × 0.000845 GM/T = **+0.24 GM**.

New structural measurement this wake (function tracking on the v150 circuits,
`chem_extract.py`; classification = truth table constant within each bank):

* **wired (solved) loaders**: 82 features = **68 bank-only + 14 low/mixed**
  (6 low ANDs + 8 mixed), 123–132 products;
* **group-start (unwired) loaders**: 144 features = **5 bank-only + 139
  low/mixed**, 96 products.

So the two families are genuinely different decompositions: the wired scheme
captures all low dependence in 14 cached features and pays 123–132 products;
the sliding scheme uses word-dependent (hence low-dependent) features and pays
143 features + 96 products.  The old extraction claim "143 bank features" is
really "143 low-dependent features"; the blocker is finding products whose
factors live in the 82-feature (68 bank AND + 6 low AND + 8 mixed) space.

Dead-word freedom per batch (the planting budget; amplitude < 1e-9):

```
k :  0   1   2   3   4   5   6   7   8   9  10  11  12  13  14
dead: 5  67  56 214 191  60 110 131 190 222 187 240 195 247 285
```

**Consequence for the H48 kill criterion:** k0 (5 dead) is hopeless and
k1/k5 (60–67) are very tight, but **k7 (131) and k11 (240) have as much
planting freedom as solved batches** (solved: 110–285).  The next build should
attack **k11 first** (most freedom) with the 82-feature scheme, then k7.
Pre-registered: a planting search that cannot reach **nP ≤ 157** (→ 239 T,
a 1-Toffoli win) for k11 within one build day kills the 82-feature approach for
group starts; reaching nP ≤ 132 (→ 214) is the full +0.24 GM.

### Queue

`goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-25564` → **adopted** in
`ADOPTED.tsv` (via `harvest_queue.py done`).  The other 33.25xxx titles
(`areebbb/...33-25060`, `ghazarosbarseghyan91/vqcc-33-25057...`) are v20-line
derivatives and are now dominated by v150.  Four adjudicators are running on
disjoint slices (detached with `setsid`, unbuffered logs in
`work/harvest/logs/`); PENDING 248 at the time of writing.

### Re-ranked queue after this wake

1. **H48 (group-start loaders)** — +0.24 GM; now localised to k11/k7 with a
   decoded plan format and a measured dead-word budget.  Build lane.
2. **H41 (invsqrt 37 → 36 q)** — +0.31 GM; needs a new square-root construction.
3. **H44 (factorisation shape C)** — large but blocked on the 20 mHa gate and
   a full 15-loader rebuild.
4. **DQI width** — +0.45 GM, blocked (H22 closed, H32-m6 blocked).
5. **H40 (weight refit)** — ≤ +0.003 GM.

### H48 probe this wake: the product span of the 82-feature scheme is almost full

`work/tools/chem_span.py` (new) answers, exactly and with no search, whether a
target batch is representable with a given feature space F.  Because AND is
bilinear over GF(2), the span of *all* products `u AND v` (u,v in F) is exactly
`span{f_a AND f_b}` over a basis of F.  Measured with batch 2's 82-feature
space (dim F = 99):

```
feature k=2: |F| = 99, |span(F + products)| = 1217 of 1219
  target k= 2: D_i outside span:  0/35   <- control: batch 2 is representable
  target k=11: D_i outside span: 27/35
  target k= 7: D_i outside span: 25/35
  target k= 1: D_i outside span: 23/35
  target k= 5: D_i outside span: 25/35
  target k= 0: D_i outside span: 26/35
```

Two conclusions:

1. The product span of a *fixed* 82-feature space is only **2 dimensions short
   of the whole 1219-dim function space**.  The group-start targets fall in
   that 2-dim complement, which is why a fixed feature set from another batch
   cannot load them.
2. The dead-word freedom (240 free entries for k11) is enough to move the
   target into the span *in principle* (the complement is 2-dim and the free
   sets have 4–113 coordinates per column).  So the 82-feature scheme is not
   algebraically impossible for group starts; the obstruction is purely the
   **product count** (nP ≤ 157 to beat 240).

Next experiment (pre-registered, next wake): with the feature space chosen for
k11 itself (68 bank ANDs + 6 low + 8 mixed, searched as goodpjw does), compute
the 2-dim complement Z and check whether the *dead-word-adjusted* target is in
the span; then run the planting search for nP ≤ 157.  The complement being
2-dimensional also suggests a cheap certificate: any candidate plan can be
checked exactly by `chem_span.py` before costing it.

## 2026-11-28 — ADOPTED: goodpjw2008 V33 public frontier (v153), +0.0328 GM

The public frontier moved 33.25733 -> **33.29012** in ~36 h.  V33
(`goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-29012`, 2026-11-27 23:35)
ships the whole 18-file tree plus its own official-verifier receipt.  All
three legs were re-measured locally with the unchanged verifiers:

| leg | bytes | measured |
|---|---|---|
| invsqrt | b08370f271ba8f17 (evgendvorkin V86; rewrite of maoxin123 75e43352) | PASS 60,769.42127769003 (37 q, 1405.375 Toffoli) |
| dqi | b183c793b6b7c7a2 (logiclab; same bytes as v152) | PASS, clean board draw |
| chem | npz f2b6cc37ce87b0d8 + 15 re-solved loaders | PASS 249,043,677.36582175 (T 13,108, Q 405, lambda_eff 46.912012524) |

Prediction 33.29012 reproduces the release's measured LB.  v153 is in the
two-receipt gate (snapshot dataset `qcc-release-v153` + moat-lab receipt).

**Other releases measured this wake (all dominated by V33):**
* areebbb 33.29008: chem 249,044,466.68 (lambda_eff 46.912161206) -> +789 cost.
* rishabhbafnaiiitd "33.2905": chem 249,055,638.42 = the V29 table (+11,961).
* yalickj 33.28959 / dennis6886 V29 fork: chem 249,055,638.49 (+11,961).
* darkgobelin gated submission: invsqrt bb676b95 (60,927.58), DQI dbb2ada3
  (the known 2-error draw), chem 25ac10da -> strictly below V33.
* maoxin123 75e43352 invsqrt (60,774) is dominated by b08370f2 (60,769.42).

**Negative results confirmed this wake (do not re-run):**
* The deterministic "reuse a cached product" family is DEAD: an exhaustive
  exact sweep over every duplicate (control, control) pair in all 15 loaders
  (`sweep_reuse.py`, 0-44 candidates per loader) found **0 accepted rewrites**
  for the CCX->CX or drop-both edits.  This independently reproduces
  `chem_share.py`'s 0-Toffoli result and closes the cheapest edit family in the
  new CodeEvolve search space.
* dennis6886's fused-DQI refit is a no-op: coefficients [0,0,0], old and new
  lambda identical (their own audit).

**Open lane:** the chemistry CodeEvolve bundle is now runnable
(`work/evo/qcc_chem_codeevolve`: exact evaluator, init program, config).  Its
useful search space is NOT the reuse family above; it must propose structural
rewrites (move a product earlier to unlock a later CX, drop XOR pairs).

## 2026-11-28 04:1x-06:0x UTC — wake: H48 RE-OPENED (chain-corrected dead-word model)

### 1. H48 (group-start loaders) — the algebraic barrier is GONE (35/35)

Two earlier models of this lane were WRONG and are retired (do not re-run):

* **Retired: the "quadratic span" model** (`work/tools/chem_qspan.py`, run this
  wake).  It assumed the wired scheme realises only degree<=2 functions of the
  address bits.  That is false: goodpjw2008's `build_loader` (cell 5 of the V33
  notebook) realises `u AND v` with u,v ANY GF(2) combinations of the 82
  *cached AND features*, and those features are themselves ANDs of address-bit
  generators, so the realised space is far richer than quadratics.  The qspan
  output (0/35 bits inside the quadratic space for EVERY batch, including the
  wired ones) is an artefact of the wrong model.  The right space is
  `P = span(F + {f_a AND f_b})`, dim **1217 of 1219** (codim 2).
* **Retired: the "per-batch dead-word budget"** (k11 = 240 free entries, from
  `chem_dead.py`).  It ignored that the word registers are **chained**:
  `w_k = w_{k-1} XOR D_k`.  A change of `w_k` propagates into every later
  batch, so it is only harmless if the NEXT loader absorbs it.  The
  chain-safe free set is **empty for every batch k <= 12** (`chem_plant.py`).

Correct model, now measured exactly (`work/tools/chem_zfree.py`,
`chem_zmatch.py`, `chem_plant2.py`): a perturbation `delta` of `D_k`, supported
on the dead addresses of column j, is legal iff

  (1) `q_k(delta) = q_k(D_k)`  — loader k can realise `D_k + delta` in the wired
      scheme (q = quotient modulo P, codim 2), and
  (2) the **next** loader can apply `D_{k+1} + delta` (it then cancels the
      error and the register is exact again; loaders k+2..14 are untouched).

Measured for k=11 with batch 2's 82-feature space as the proxy:

| test | result |
|---|---|
| perturbations that exist (35 column/bit pairs) | **35/35** |
| perturbation support (addresses) | **1–2** (median 1) |
| absorption by loader 12 **for free** (delta already in loader 12's product span) | 6/35 |
| loader 12's own product span dim | 127 |
| corrected target still outside P | 0/35 (all inside) |

⇒ **H48 is ALGEBRAICALLY OPEN.**  The earlier verdict ("the wired 82-feature
scheme cannot express the group-start targets; the obstruction is the product
count") was based on the retired per-batch model.  The real obstruction is now
only the **product count** of the corrected target (nP <= 157 to beat 240;
<= 132 for the full +0.24 GM) plus the fact that the absorber may need extra
products.

`chem_pcount.py` (relaxed greedy product count, calibrated against
goodpjw2008's solved wired batches nP = 123..132) is written but **not yet
run** — it is the next discriminating test.

### 2. H31 (ISR CodeEvolve width search) — KILLED by measurement

The 2026-11-23 Kaggle kernel `badboyhalo1801/qcc-isr-codeevolve-evolutionary-width-search`
was harvested this wake (`/tmp/opencode/isrout/search_summary.json`,
copied to `work/recon/codeevolve_v5_2026-11-23/`): **550 programs, 138 built,
412 failed to build, and EVERY successful build was Q=39** (cost 62,993.51,
the unmodified baseline; `width_win = 0`).  The build-plan overlay search space
(caps/env/stack_env/cfg) cannot reach a narrower circuit: the H1 accumulator
needs 2 temporaries at live 37, so cap 38 is refused.  **Do not re-run H31.**
The 36 q prize (+0.31 GM) needs a new *architecture*, not a plan overlay.

### 3. Invsqrt phase-synthesis provenance — CLOSED (recon, `work/recon/invsqrt_phase_source.md`)

* We **can** rebuild the 37 q frontier file byte-exactly locally: maoxin123's
  notebook cell 5 embeds the `75e43352` bytes (lzma+base64) and
  evgendvorkin's public dataset `evgendvorkin/proba-2` ships the phase
  surgery (`phase_synthesis/t_three.py`, `t_three_candidate.json`, `t_emit.py`);
  the recon executed it and reproduced `b08370f271ba8f17` exactly.
* But the prize is tiny: the whole "four conditional T -> three T + Clifford
  corrections" rewrite is worth **4.63 cost units = +0.0009 LB points** and is
  ALREADY CONSUMED by the frontier.  Re-synthesising a better phase correction
  can gain at most a few thousandths of a point.  **Phase tuning is closed.**
* No public 36 q invsqrt exists; maoxin's generator + the 33 fitted rotations
  live only in a Google-Drive notebook.  The leader's implied leg (~53,300) is
  one fewer qubit (36 q) or ~1,440 Toffoli-equivalents at 37 q.

### 4. Public-release queue — 10 rows adjudicated, PENDING empty

`ishankarnick` (x2), `uniquedomains`, `hillsidecollective` (x2), `ozertuu`,
`malyshevdanil` = out of scope (Santa 2026 / puzzle lanes);
`kawh1111/qcomp-harvest-3326` (33.25906 bundle) and `mzishran/...portfolio-sea`
and `dennis6886/...fused-dqi-reproduction` (21.37712, chemistry weight refit)
= dominated; sources harvested into `work/gens/`.

### Re-ranked queue after this wake

1. **H48 (group-start loaders, k=11 first)** — +0.05 GM per loader, +0.24 GM
   for all five.  ALGEBRAICALLY OPEN (35/35).  Next: relaxed product count
   (`chem_pcount.py`) and, if nP <= 157, a plan builder for the k11 loader.
2. **H49 (NEW, invsqrt 36 q)** — +0.31 GM; blocked on a new architecture
   (the ISR/Tony families floor at 39/37 q; H31 closed the overlay space).
3. **Chemistry CodeEvolve** (running on Kaggle until ~10:50 UTC) — harvest
   `search_summary.json` when it lands.
4. **Public-release radar** (always on; goodpjw2008 ships V-numbers ~daily).

### 5. H48 next step, stated exactly (the product-count problem)

The algebraic part of H48 is SOLVED (35/35).  What remains is a *bilinear
rank* problem, and the old greedy (`chem_h48.py`, `chem_pcount.py`) does NOT
measure it — it is retired with the other two wrong models:

* A wired product is `u AND v` with u,v **arbitrary GF(2) combinations** of the
  99-dim feature space, so ONE product can carry many pairwise terms
  `f_a AND f_b` at once (it is still one Toffoli: the CNOT network is free).
  A greedy over *single* pairwise ANDs therefore OVER-counts.
* The correct quantity is the **bilinear rank** of each output's coordinate
  matrix in the 99-dim feature space: the number of rank-1 factors needed.
  goodpjw2008's solved wired batches need **nP = 123..132** products for 35
  outputs (≈3.7 per output), i.e. the true bilinear rank per output is ~4.
* The right greedy: repeatedly add a rank-1 matrix `alpha beta^T` (a product
  `u AND v` with u = sum alpha_a f_a, v = sum beta_b f_b) that maximises the
  rank gain of the joint span, i.e. the **bilinear-rank decomposition** of the
  35 corrected targets, sharing products across outputs (the "wired" fan-out).

**Chain constraint, corrected (important):** the absorber loader k+1 must apply
`D_{k+1} + delta`; since a solved wired batch already has `D_{k+1} in P_{k+1}`,
the condition is simply **`delta in P_{k+1}`** — the perturbation must be
expressible by the absorber's own scheme.  It need not be in the absorber's
*existing* product set (6/35 were), it may cost a few extra products there.

**Build lane (next wake, local first, then Kaggle):**
1. parameterise the solution space of `q_11(delta) = q_11(D_11)` (affine space
   of dimension |S| - 2 over the dead set S) and search it for `delta in P_12`
   with a SMALL bilinear rank in loader 12's feature space;
2. compute the bilinear rank of the corrected k11 target with a rank-1
   (product) decomposition, sharing products across outputs;
3. kill criterion (pre-registered): if no decomposition with **nP <= 157**
   (=> loader <= 239 CCX, a 1-Toffoli win) is found for k11, the 82-feature
   group-start approach is dead; **nP <= 132** (=> 214 CCX) is the full
   +0.05 GM on k11 alone and +0.24 GM on all five group-start batches.

---

# WAKE 2026-12-01 08:0x–09:0x UTC — the DQI leg is re-priced against 166 public circuits

> **NEWEST (2026-12-01 08:0x UTC): the board score is v160 = 33.40535
> (ref 59196109); v159 = 33.40284 (ref 59194322).  The top-4 line is
> **33.85905** (David Pilný) ⇒ gap +0.45370.  #1 "Cat with 2 Qubits" 35.03188,
> #2 "Entangled Team" 35.00306, #3 "Z³C¹oherence" 34.22355, #5 Md Boktiar
> 33.84716, #7 codebeforework 33.75229, #10 NeuralCodeGolf 33.60254,
> #13 ThemBones 33.54962, YALICKJ 33.40543.**
> **Both submissions landed within 4e-5 of their predicted board GM** — the model
> is calibrated to the leaderboard's 5-decimal display
> (`work/CALIBRATION.md`, §2026-12-01).  One DQI Toffoli is worth 2.94e-5 GM,
> i.e. *below the display resolution*: the DQI lane needs **thousands** of
> Toffolis, not tens.

## H59 | **NEW, TOP PRIORITY — the DQI "unconditional call" lever: 407 located, +0.51 GM, crosses the top-4 line** | mechanism: yalickj's README (2026-12-01) states "同一 DQI 哈希已定位 407 个无条件调用 … 各省一门估分 33.41985，各省六门估分 33.49197，各省七门估分 33.50647。98 门是工程验证点，92 门是这一路线单独越线的第一个整数门数。相应核尚待构建和验收。" — *in the same DQI hash 407 unconditional calls have been located; 1 / 6 / 7 gates per province (14 provinces) project 33.41985 / 33.49197 / 33.50647; 98 gates is the engineering verification point, 92 gates is the first integer count that crosses the line alone; the corresponding kernel is NOT yet built or accepted.* Decoded against the score model: **each call is worth 29.25 Toffolis/shot = +0.01446 GM**; their `acceptance.json` key `dqi_if_N` counts the calls that REMAIN of a 190-call pool. Priced on OUR bytes: 98 calls ⇒ −2,870 Toff/shot ⇒ **33.5065 (+0.1011)**; all 407 ⇒ −11,904 Toff/shot ⇒ d = 293.121e9 ⇒ **33.9122 (+0.5069) ⇒ ABOVE the top-4 line 33.85905** (a #4 slot). **This is the only mechanism in this wake priced above +0.05 GM.** | est GM **+0.51** | cheapest discriminating test: **watch yalickj's releases** — the artifact (the call list or the kernel) does not exist publicly yet (their profile at 08:2x has only two 28–29 Nov kernels; their 06:45 dataset `qcc-frontier-3340-dsw-replay` carries only the README + `acceptance.json` + the 18-file tree). If/when it appears: (1) verify the call list is in a hash we can adopt (`3fb3bafb` = their DQI, zfc 305.022264877 B = 1,211,053 cost **better** than ours ⇒ adopt it as the base); (2) rebuild `dqi.kmb` with the calls removed; (3) official verifier; (4) gate + submit. **Kill criterion:** if the calls are only in a hash whose rebuild we cannot reproduce (the generator for `3fb3bafb` is not in our `work/gens/`), the lever is UNBUILDABLE and we drop it — do not spend a build lane on an unreproducible hash. | **NEW — OPEN, blocked on a missing public artifact** | evidence: `work/CALIBRATION.md` §2026-12-01 (the decoding arithmetic), `work/recon/harvest_yalickj_3340_2026-12-01.md` (their README + `acceptance.json` verbatim) | updated 2026-12-01 09:0x

## H60 | **NEW — the DQI width lane is CLOSED a second time, by 166 public circuits** | mechanism: `manwithacat/vqcc-apache-public-circuits` (Apache-2.0, 10.5 GB, harvested this wake) ranks every public DQI by `dqi_zero_failure_cost = R(0)·Q²·T`: best public = `3fb3bafb43fe` **305.022264877 B**; ours `6f292c66` = **305.024406163 B** (2.14e6 worse, 0.0007 % ⇒ the public DQI frontier is **exactly our DQI**, worth +0.0000013 GM to adopt). Every **narrower** public DQI is **worse**: 890 q `47480efbb7b9` 309.314 B, `5291b30cf5a5` 309.449 B, `175a61e31f5a` 309.449 B; 889 q `3c03fa53dd86` **313.736 B**. At 890 q the Toffoli count grows +3.56 % while Q² shrinks only 2.3 % ⇒ net +1.41 %. | est GM **0** | cheapest discriminating test: **none needed — the test is a lookup** (166 rows, read in 3 s) | **KILLED (closed)** | evidence: `work/recon/dqi_public_census_2026-12-01.md`; consistent with the earlier closure "peak simultaneous live wires = 900" in `work/recon/acc1_gf12_code_archaeology_2026-11-30.md` | updated 2026-12-01 09:0x

## H61 | **NEW — the DQI measure-first lane is CLOSED on our exact bytes** | mechanism: `work/tools/dqi_tof_sites.py` on our `6f292c66`: 318,962 Toffoli-like ops (312,246 CCX + 6,716 CCZ); depth 0 = **269,838 unconditional**, depth 1 = 47,748, depth 2–4 = 1,376; target ancilla 86,564 / target syndrome 232,398. **MEASURE-FIRST candidate sites = 0** (rejections: `read_before_measurement` 85,737, `target_is_syndrome` 226,198, `no_later_measurement` 311) ⇒ the Tymchishin–Hosen `CCX→CZ` identity has **zero** remaining headroom in our bytes. `dqi_cond_blocks.py`: 4,918 conditional regions with ≥1 Toffoli, **49,124 Toffolis inside conditional regions**, observed mean saving **2,839.04** Toff/shot (skip rate 5.78 %), only 10 regions with ≥100 Toffolis. | est GM **0** | cheapest discriminating test: **none — measured** | **KILLED (closed)** | evidence: `/tmp/opencode/tof_sites_ours.json`, `/tmp/opencode/cond_blocks_ours.json` (rerun to `work/recon/` next wake) | updated 2026-12-01 09:0x

## H62 | **NEW — the DQI stage budget is now public, and it says where NOT to look** | mechanism: the same public archive carries `structure/cards/*.json` — **137 of 166** public DQI cards carry a per-stage `stage_toffoli` breakdown, and `structure/stage_status.json` carries the canonical stage ledger: DQI `scan` = **closed-at-floor** ("11 Toffolis per point is the floor for one degree-13 monomial root test", static model), `prep` = closed-scoped (no Toffolis), `extract` / `middle` / `synthesis` = **active**. Mean stage Toffolis over 135 tagged public DQIs: `extract:reverse` 98,311 · `middle:reverse` 67,624 · `extract:forward` 63,830 · `middle:forward` 59,805 · `synthesis:reverse` 46,695 · `scan:forward` 46,379 · `synthesis:forward` 30,937 · `prep` 0. **Our own card (`6f292c66`) has `no-reference` labels** — i.e. the modern frontier has *no* stage labels, so the stage profile of the exact bytes we ship is still unmeasured. | est GM **0 (map)** | cheapest discriminating test: label our own `dqi.kmb` against the 137 tagged public cards (a containment/label lookup, not a rebuild) ⇒ a stage profile for the bytes we ship, which then says which of extract/middle/synthesis our H59 calls live in. | **NEW — OPEN (cheap, informational)** | evidence: `work/recon/dqi_public_census_2026-12-01.md` | updated 2026-12-01 09:0x

## H48 result | **the `chem_h48.py` probe is BROKEN — its negative results are void (do not cite them)** | `chem_h48.py tree 11 11` reported "0 products, 35/35 uncovered" for k11 with its own 144-AND feature space (|F| = 161), and `chem_h48.py tree 2 11 1 5 7` reported "0 products" for all four window loaders with the wired 82-AND space (|F| = 99). **The control killed it: `chem_h48.py tree 2 2` — loader k=2 is a STATIC loader with a known published plan of 131 products — also reports "0 products, 30/35 uncovered".** Root cause: the tool only enumerates **pairwise basis** ANDs `f_a AND f_b` and tests whether a *single* one's image mod F lies in W; real plans use **general** products `u AND v` with u,v arbitrary GF(2) combinations of F, whose images are *linear combinations* of the pairwise images and can land in W even when no single pairwise image does. That is exactly the "old greedy OVER-counts / wrong model" defect already flagged for this tool. **⇒ the k11/k1/k5/k7 "0 products" readings are TOOL ARTIFACTS, not evidence.** The H48 kill criterion (nP ≤ 132 for k11) is still open; it needs the **bilinear-rank** greedy (add a rank-1 matrix `αβᵀ` that maximises the rank gain of the joint span), not this tool. Do not re-run `chem_h48.py` expecting a number. | updated 2026-12-01 09:0x

## Re-ranked queue after this wake

1. **H59 (DQI unconditional calls, +0.51 GM)** — blocked on yalickj's artifact; the
   *only* lane priced above +0.05 GM.  Action: watch their releases every wake.
2. **H48 (wired feature space for the group-start batches)** — the wired-space
   probe is running; kill criterion unchanged (nP ≤ 132 for k11 ⇒ 214 CCX ⇒
   +0.05 GM on k11 alone, +0.24 GM on all five).
3. **H62 (label our own DQI)** — 20 min, informational, and it is the map H59
   needs if/when the artifact lands.
4. **Public-release radar** — yalickj ships daily; goodpjw2008 ships V-numbers
   ~daily; manwithacat's public-circuits dataset is now a standing asset.
5. **H49 (invsqrt 36 q, +0.31 GM)** — still blocked on a new architecture.

---

# WAKE 2026-12-01 11:0x–12:0x UTC — the sensing layer was broken, and the HMR lever is dead

> **Board (Kaggle MCP `get_competition_leaderboard`, working again after the
> auth fix):** #1 **"Entangled Team" 35.04794** (submitted 2026-12-01 09:35 —
> they moved up from 35.00306), #2 "Cat with 2 Qubits" 35.03188, #3
> "Z³C¹oherence" 34.22355, **#4 David Pilný 33.85905 = the top-4 line**, #5
> Md Boktiar 33.84716, #7 codebeforework 33.75229, #8 "Yicheng Guang & Taiseiu"
> 33.63710. **Our v160 = 33.40535 ⇒ gap +0.45370.**

## H63 | **KILLED — the HMR-uncomputation census found only 153 convertible pairs (needed 12,590)** | mechanism: arXiv 2610.23832 (the competition's OWN seed paper) §I — "uncomputing a temporary logical-AND wire |x₁∧x₂⟩ needs one HMR + a classically controlled CZ instead of a Toffoli ⇒ **saves 1 Toffoli per temporary-AND wire**". One DQI Toffoli = **2.94e-5 GM**, so the lever needs **≥12,590** pairs to close the top-4 gap. Measured on our exact bytes (`6f292c66`) with `work/tools/dqi_hmr_census.py`: the DQI is **97,486,121 ops** (318,962 Toffoli-like = 312,246 CCX + 6,716 CCZ; 41,187,478 two-qubit ops); **L0 = 126,668** same-triple consecutive CCX pairs, **L1 = 153** after requiring no write to the controls/target in between, **L2 = 153** after requiring the controls unchanged. 153 ≪ 12,590 ⇒ **KILL** (worth +0.0045 GM, 1 % of the gap, 82× short). | est GM **0** | cheapest discriminating test: **done — measured** | **KILLED** | evidence: `work/recon/hmr_uncompute_census_2026-12-01.md` (incl. the two tool bugs: per-op Python dicts OOM'd a 7 GB box, and `c3a/c3b/c3t` are indexed by 3-qubit-op index, not global position) | updated 2026-12-01 11:5x

## H64 | **NEW — the sensing layer was broken; the model could not search, could not pull, and could not see trees** | mechanism: three independent defects, each found by asking "why can't the model find X?". (1) **The Kaggle MCP credential had been EXPIRED for 8.5 h** (3 h TTL; opencode's own refresh is rejected by Kaggle because opencode sends a `scope` field Kaggle does not accept), and `harness/mcp_auth_refresh.py` had **no daemon** — it ran once per wake, so mid-turn every user-scoped tool (`search_notebooks`, `get_competition_leaderboard`) answered "Unauthenticated" while the PUBLIC tools (`search_datasets`, `search_content`) kept working anonymously. The campaign state had recorded "Kaggle MCP → Unauthenticated (use CLI)", which suppressed Kaggle search for weeks. **(2) The radar LISTED releases; nothing in the pipeline ever PULLED them** — `harness/auto_harvest.py` is now the pull stage (durable cache, stub resolution, ref classification, API-call budget). **(3) Every scanner was blind to trees shipped as NESTED archives** (`baseline-v14.zip.bin` = a complete 18-file tree, classified "carries nothing"). Plus the relevance gate matched the whole of Kaggle because `pec` is a substring of **"specs"**. | est GM **0 (capability)** | cheapest discriminating test: **done — all three fixed and unit-tested (gate 9/9)** | **FIXED — the capability now exists** | evidence: `work/recon/pipeline_search_fix_2026-12-01.md` | updated 2026-12-01 11:5x

## H65 | **NEW — syed3000's Apache-2.0 generator source is in our hands (all three legs)** | mechanism: `syed3000/vqcc-own-circuit-portfolio` (dataset, 183 MB, 2026-11-20) ships **the three from-source generators**: `dqi_generator` (647 files, `build.py --profile {stack100,deferred-bulk,head-deferred,paired-plain}`, with `vendor/d70-source.zip`), `invsqrt_generator` (2,935 files incl. `search/window_search/` and `search/evolve_cuts/` — the LLM-assisted rewrite-discovery programs), `dfthcsos_generator` (506 files incl. the chemistry table chain and `PROVENANCE.md`). Their four shipped DQI profiles are **890 q / 356,677–356,981 Toffolis** — all ≫ worse than our 900 q / 316,113 — but the **source** is the prize: it is the generator line behind #1 ("Cat with 2 Qubits" = syed3000's team). | est GM **0 (capability)** | cheapest discriminating test: **can we rebuild a shipped circuit byte-for-byte from the source?** (`python -B build.py --out <empty dir>`; the invsqrt receipt lists every stage hash: Q43 parent `38a1ccdc` → Stack-4 `fd12a9f4` → F13 `3671564e` → F16+ `b9f7d270` → final `70fe5f79`.) | **NEW — OPEN (rebuild first, then extend)** | evidence: `work/recon/harvest_syed3000_portfolio_2026-12-01.md`, `work/gens/syed3000_portfolio_2026-12-01/` | updated 2026-12-01 11:5x

## Re-ranked queue after this wake

1. **H65 — rebuild syed3000's invsqrt generator and run its OWN rewrite searches
   (`search/evolve_cuts/`, `search/window_search/`) against our 36-q circuit.**
   RezOps: "one qubit is worth about 2.8 % of its [invsqrt] cost" ⇒ 36→35 q
   = **+0.316 GM** (H49), and their search machinery is exactly what found
   their cuts.  The generator is Apache-2.0 with the NOTICE preserved.
2. **H59 — watch yalickj's release stream** for the "407 unconditional calls"
   artifact (+0.51 GM ⇒ 33.9122, a #4 slot).  Blocked: the kernel does not exist.
3. **H64 — the model-driven search now works**: `harness/need_search.py "<need>"`
   searches arXiv + web + Kaggle for ANY need and can pull and scan the hits.
   Use it instead of hand-rolled searches.
4. **H64b — conditional routing** (arXiv 2610.22367): a factor-2 cut on any
   branch-dependent multiply-accumulate (`(3n²+17n−2)/2`).  Our `extract` and
   `middle` stages are exactly that shape.  Needs a target search over our own
   netlist (the DQI is 97 M ops — any scan must be vectorised).
5. **H48 — the bilinear-rank search** for a static chemistry plan on k1/k5/k7/k11
   (+0.205 GM).  The *reuse* variant is KILLED; a NEW product set over the wired
   82-AND space is still open.
6. **H62 — label our own `dqi.kmb`** against the 137 tagged public cards.

---

## 2026-12-02 wake — H65 CLOSED (reproducible, dominated); the board line moved

**Board (live 00:0x UTC):** #1 Entangled Team 35.08412, #2 Cat with 2 Qubits 35.03188,
#3 Z³C¹oherence 34.22355, **#4 Christoffer Thimsen 33.86322** (entered 2026-12-01 11:27,
pushing David Pilný 33.85905 to #5). Our v160 = 33.40535 ⇒ **gap +0.45787**
(= 1.4525 invsqrt qubits = −3.88 % on exactly one leg). Previous line was 33.85905 / +0.45370.

## H65 | **CLOSED — the generator line rebuilds byte-for-byte, and all three legs are dominated**

Measured this wake on `billedenfield/vqcc-generator-line-sources` (12.9 MB, Apache-2.0):

| leg | build | pinned SHA-256 | result | vs ours |
|---|---|---|---|---|
| dqi | 137 s, peak RSS 1.03 GB | `7cbe8ecf…` (455,590,024 B) | **MATCH** | Q 889 / static **384,003** ⇒ cost ×1.185 = **+18.5 %** |
| dfthcsos | 4 s, exact all-branch proof PASS | `6418ec8e…` (npz) | **MATCH**, 16/16 | **4,074 T/pass** vs 3,304 ⇒ +23 % |
| invsqrt | 9 s generator + pipeline | `321aff83…` | MATCH | **Q 46** vs our 36 ⇒ ×1.28 |

* Both host files hash-pin to ours exactly (`kickmix.so c66b3216…`, `verify_submission_dqi.py f14274bc…`).
* Independent measurement of the rebuilt DQI (`work/tools/kmb_cols.py`): **Q = 889**,
  static Toffoli-like **384,003**, 52,930,855 ops; the generator's `allocated_Q` peaks at 865 at
  the seam stages, so the last 24 qubits are allocated after the last seam — not idle.
* The four published DQI profiles span only **336.56–336.85e9**, all ≥ 10 % above our 305.02e9.
* **No T-count knob remains in this source that its authors did not ship.** H066 cannot be
  attacked from it: H066's paper gate is about *Tony Li's* 4b572141 architecture, and the public
  ledger's own port of that idea (H171) landed at Q 890 / static 374,780 = **3.66 % above the
  public best**.

Evidence: `work/recon/harvest_syed3000_portfolio_2026-12-01.md`, `work/recon/dqi_ledger_141_2026-12-02.md`.

## The 141-idea ledger — our open queue is now fully mapped

Read in full (`kadirov0/before-you-spend-a-submission-141-vqcc-ideas`): **79 refuted / 19 confirmed /
41 open**. Every open dqi row (H066, H065, H063, H139, H158, H124, H103, H192, H195) needs the
**same missing object**: an own generator at ≤ 316,113 T/shot. Nobody has one; H171 is the only
attempt and it is 3.66 % behind. **The DQI lane is capability-blocked, not idea-blocked.**

## Salt study — our DQI is the *safer* draw, and the `3fb3bafb` swap is negative in expectation

`alexchilton/33-41-lb-which-circuits-survive-private-salt` re-ran each pick at 8 salts:

* public-best `3fb3bafb`: **1 failed shot at the DEFAULT salt** ⇒ 306,423,123,329.59 (+0.46 %).
* `f425ea20`: 1 error at 4 of 8 salts.
* our `6f292c66`: **0 value / 0 phase errors** at the default salt (exactly `R(0)·Q²·T`).

One failed shot = +0.46 % DQI cost = **−0.15 % GM = −0.050 GM**. So adopting `3fb3bafb` for its
+0.00005 GM of gate savings is **negative in expectation** unless P(≥1 error on the private salt)
< 1.1 %. **KEEP `6f292c66`. The +0.00005 GM adoption is formally dead.**

## Re-ranked queue after this wake

1. **H59 — watch for yalickj's 407-unconditional-call artifact** (+0.5069 GM ⇒ 33.9122, a #4 slot).
   The ONLY mechanism in any ledger priced above the gap that does not need a new generator.
   Blocked: the artifact does not exist (README + `acceptance.json` only).
2. **H066 — dqi double-node extraction** (+1.04…+1.80 GM on paper). Capability-blocked by the
   missing ≤316,113 T own generator; the one port (H171) is 3.66 % behind. Do not re-open without
   a generator that already ties the frontier.
3. **H64b — conditional routing** (arXiv 2610.22367): factor-2 on any branch-dependent
   multiply-accumulate; needs a vectorised target search over the 97 M-op netlist.
4. **H48 — bilinear-rank search** for a static chemistry plan on k1/k5/k7/k11 (+0.205 GM).
   The reuse variant is KILLED; a new product set over the wired 82-AND space is still open.
5. **H62 — label our own `dqi.kmb`** against the 137 tagged public cards.
6. **H63/H66/H67/H68 remain KILLED** (measured). Do not re-run.

## NO-SILENT-DAY — 2026-12-02 (recorded 00:2x UTC, deadline 07:53 UTC)

**Reason (c): no submission is possible this wake, and the reason is concrete.**

1. **No better gated tree exists.** v160 (33.40535) holds the public frontier on invsqrt
   (`480efcfb` 60,145.7437 vs the best public `4c903fac` 60,145.7691) and on chemistry
   (`a066c07f` 249,036,084.0085, which *is* the public frontier — the 33-41 page credits it to us).
   On DQI we are 0.0007 % behind `3fb3bafb` in gate cost but **ahead in expectation**: it drew
   1 failed shot at the default salt, we drew 0 (worth −0.050 GM if it happens). The only public
   release above v160 is worth **+0.00005 GM** and is negative in expectation.
2. **The one lane priced above the gap has no artifact.** H59 (yalickj's 407 unconditional calls,
   +0.5069 GM ⇒ 33.9122, a #4 slot) publishes only a README and `acceptance.json`.
3. **The only other lane is capability-blocked, and the block is now measured.** H066
   (dqi double-node extraction, +1.04…+1.80 GM on paper) needs an own DQI generator at
   ≤ 316,113 T/shot. The public ledger's single port of that idea (H171) landed at Q 890 /
   static 374,780 = **3.66 % above the public best**; Syed's own generator, rebuilt byte-for-byte
   this wake, is Q 889 / static 384,003 = **18.5 % worse**. Nobody has the object.

---

## 2026-12-02 (later) — the frontier is a verified local optimum: six lanes closed

`jinusun/vqcc-lb-33-40543-frontier-headroom-audit` (adjudicated this wake) ran five measured
audits **on the exact frontier bytes** with the three unmodified verifiers, and we added a sixth.
Note that two of the three audited circuits *are* ours (`a066c07f` chem is byte-identical;
`480efcfb` invsqrt is 0.0254 cheaper than their `4c903fac`), so the map transfers to v160.

| # | lane | priced | verdict |
|---|---|---:|---|
| A1 | chemistry weight refit, words fixed | ≈ 0 | **KKT point** — no feasible descent < 0.1 ppm of λ_eff |
| A2 | chemistry `C` 46→45 (free: `C` is not in any circuit) | **+0.066** | **INFEASIBLE** — best rank-45 error_2 0.02035 > 0.020 |
| A3 | invsqrt dead / implied / linear / rare Toffolis | 0 (needs 66.9) | **0 removable**, exhaustive over all 3,133,452 inputs; all 67 rare-input trials fail |
| A4 | invsqrt angle retune | 0 | **28 inputs tie within 1 ppm** at the min margin ⇒ already minimax-balanced |
| A5 | DQI qubit squeeze | +0.02477 / q | **peak stays 900 for 4.3 M of 132 M ops** — no free qubit |
| A6 | invsqrt qubit relabelling (**ours**) | **+0.31514 / q** | **max-overlap = 36** ⇒ optimal relabelling saves **0** |

**A6 is the important one and it is new.** The invsqrt score is `Q × (Toffolis + T/4)`, linear in
Q, so **−2 q = +0.63 GM = a #4 slot** (33.40535 + 0.63 = 34.03). That is the largest single lever
left in the whole campaign. But `kmb_qubit_pressure.py` on our `480efcfb` returns
`scratch max-overlap 36` — all 36 qubits simultaneously live, and interval graphs are perfect, so
**no relabelling can save a qubit**. The 2 qubits must come from *construction*: 22 input + 14
scratch, fully overlapping.

**Aggregate:** the entire cheap-headroom map of the frontier is worth **at most +0.066 GM and is
infeasible**. The gap to #4 is **+0.45787** — 7× larger. Six open rows are now closed on
measurement. Every remaining lane requires a **new circuit family**, and the capability check
(H65) measured our own generator line at +18.5 % / +15.6 % / +23 % behind the frontier, the same
conclusion the public ledger reached at H171 (+3.66 %).

**Exact prices for the two levers that matter (both are "new circuit" levers):**
* invsqrt: **2 qubits**, or **66.9 Toffolis**, or **267.6 T** ⇒ #4.
* chemistry: **C 45 with error_2 ≤ 0.020** ⇒ +0.066 (not enough alone).

Evidence: `work/recon/headroom_audit_jinusun_2026-12-02.md`.

## Re-ranked queue after the six closures

1. **H59 — yalickj's 407-unconditional-call artifact** (+0.5069 GM ⇒ 33.9122, a #4 slot). Still the
   only mechanism in any ledger priced above the gap that does not need a new circuit. Still no
   artifact (README + `acceptance.json` only). **Watch.**
2. **H66 — dqi double-node extraction** (+1.04…+1.80 GM on paper). Capability-blocked: needs an own
   generator at ≤ 316,113 T/shot; the one port (H171) is 3.66 % above the public best.
3. **NEW H70 — an invsqrt at Q ≤ 34 with Toffolis ≤ 1,461.** +0.63 GM ⇒ **#4** (34.03). The 14
   scratch qubits must be reduced by 2 *by construction* (A6 proves relabelling cannot: max-overlap
   is exactly 36). **The budget is exact: 34 qubits with ≤ +27.5 Toffolis on today's 1,433.75.**
   Exchange rate: **1 qubit = 46.4 Toffolis = 185.6 T** (dcost/dQ = C = 1,670.715, dcost/dToffoli =
   Q = 36). The only idle structure in the circuit is q28/q32/q33 — genuine quantum working bits,
   each untouched for **22,564 consecutive ops** and each ending in a phase repayment + `HMR`;
   their windows are identical so they cannot share a wire with each other. This is the sharpest
   target the campaign has had: one number, one budget.
4. **H64b — conditional routing** (arXiv 2610.22367): factor-2 on any branch-dependent
   multiply-accumulate; needs a vectorised target search over the 97 M-op netlist.
5. **H48 — bilinear-rank search** for a static chemistry plan on k1/k5/k7/k11 (+0.205 GM).
6. **H62 — label our own `dqi.kmb`** against the 137 tagged public cards.
7. **CLOSED THIS WAKE, do not re-run:** chemistry weight refit (A1), chemistry `C` (A2), invsqrt
   dead-branch/rare-Toffoli scans (A3), invsqrt angle retune (A4), DQI qubit squeeze (A5),
   invsqrt qubit relabelling (A6). H63/H66/H67/H68 remain KILLED (measured).

---

## 2026-12-02 (wake 3) — the literature sensor was dead; fixed, and its first live sweep closed 4 leads

### PIPELINE ROOT CAUSE (the user's standing complaint), fixed

`harness/mcp_search.py` had **one** transport: `export.arxiv.org`, which now answers **403** for
this IP on every request (Semantic Scholar 429; OpenAlex and Crossref both 200). `handle_search`
swallowed the error and returned `[]`, so every wake wrote **"0 NEW candidates"** — the pipeline
said *"nothing published"* while it was blind. Two aggravating bugs: the arXiv import sat outside
the retry guard (a missing package killed the whole sweep), and a naive fallback floods a boolean
query with Crossref junk.

**Fix:** `harness/lit_sources.py` (OpenAlex primary + Crossref third tier, arXiv ids recovered from
landing pages, abstracts reconstructed from the inverted index so triage needs no second call),
a relevance guard (abstract required + ≥2 query keywords), the arXiv import moved inside the retry
guard, and the census now records the **source** so a degraded transport is visible.

**Measured: 1/19 → 19/19 queries with hits; 0 → 142 fresh candidates.**

### The four verdicts (all closed except one)

| paper | verdict |
|---|---|
| **2610.38189** ancilla-free randomized Toffoli | **CLOSED — no target.** Its mechanism is for gates on **≥4 qubits**; our opcodes top out at 3-qubit (CCZ/CCX/CSWAP, invsqrt 3q = 1,729) and our 14 scratch qubits are arithmetic registers, not Toffoli ancillas. Price check: 8 T/precision-bit vs **185.6 T per qubit** ⇒ ~60× too expensive. |
| **2611.31585** smallest single Shor run | **CLOSED — same objective, wrong lever.** It minimises peak qubits × Toffolis (= our invsqrt score); the lever is Ekerå repetition (splitting bound **1.86×**), and our verifier fixes 64 shots/x. No symmetry group in our tables. |
| **2611.08907** shared lookups + lazy residues | **CLOSED — measured on our bytes.** Shared decode worth `(k−1)(2^w−w−1)` in general, but our 15 loaders share only **4 of 3,304** CCX triples (887 occur in exactly one file) ⇒ merging saves **≤4 Toffolis**, not ~1,036. Lazy residues: the 6,608 T = 2×3,304 is **two applications**, not an uncompute — the decode CCX sit at the start (74/245 in the first tenth) and are unmirrored at the end (2 in the last tenth), with `HMR` cleanup. |
| **2608.27430** factorized Boolean representations | **OPEN — READ QUEUE #1.** Trades wide ops for narrow ones **and reduces qubit count**; on-lane because chemistry **1 qubit = 32 Toffolis**. Not yet priced: our cost is flat in control count and `.kmb` caps at 3-qubit gates, so the representation-level gain may not survive translation. |

### H70 (invsqrt Q ≤ 34) — literature check done, still open, still the top target

The only paper that could have supplied the 2 qubits (ancilla-free Toffolis) does not apply, and
the budget is unchanged: **34 qubits with ≤ +27.5 Toffolis**, exchange rate **1 qubit = 46.4
Toffolis = 185.6 T**. New standing fact from the loader measurement: **1 chemistry qubit = 32
Toffolis** (0.02754 vs 0.00085 GM) — the chemistry leg is the one where a *qubit-for-operation*
trade pays, which is exactly what 2608.27430 claims to do.

### Query bank

Two lanes had no query at all. Added `ancilla-space-tradeoff` (invsqrt/H70) and
`factorized-boolean` (chemistry-loader/H48). Bank is now 21 queries.

### Re-ranked queue

1. **H59** — yalickj's 407-unconditional-call artifact (+0.5069 GM ⇒ 33.9122). Still no artifact.
2. **H70** — invsqrt at Q ≤ 34 with ≤ +27.5 Toffolis (+0.63 GM ⇒ #4). No literature recipe; must
   be built. The only idle structure is q28/q32/q33 (22,564-op windows, identical, repaid into q35).
3. **H71 (new)** — read 2608.27430's benchmark tables and price a factorized chemistry loader:
   the trade is **1 qubit : 32 Toffolis**, and the loader owns 35 persistent + 82 temporary qubits
   of the 405. Cheapest discriminating test: does the paper report a **circuit-level** qubit
   reduction after translation, or only a representation-level one?
4. **H66** — dqi double-node extraction (+1.04…+1.80 GM on paper), capability-blocked.
5. **H64b** — conditional routing (arXiv 2610.22367); **H48** — bilinear-rank chemistry plan.
6. **CLOSED THIS WAKE:** the four paper leads above. **H63/H66/H67/H68 remain KILLED.**

---

## 2026-12-02 (wake 4) — the sensor is now complete (find → read), and H71 closed with a re-pricing

### Pipeline: the last two "cannot find / cannot read" root causes, fixed

Wake 3 made the *pipeline sweep* multi-source. Two failures remained, both silent:

1. **The model's own search was still blind.** `harness/need_search.py` — the interface for
   "I need X" — kept the dead single arXiv transport with **no fallback**, so a model-initiated
   need returned `[]` and looked like a completed search. Fixed: it now falls through to
   OpenAlex/Crossref and logs `NO TRANSPORT returned hits for …` instead of returning an empty
   result. Verified live: `403 → openalex → 4 fresh hits`.
2. **Found papers could not be read.** `arxiv.download_paper` returns `HTTP 403` and
   `arxiv.org/html/<id>` 404s, but `https://arxiv.org/pdf/<id>` serves the PDF in <1 s. Added
   `lit_sources.fulltext()` (curl → `pdftotext` → `~/.cache/qcc/papers`, cached) and
   `lit_sources.grep()`. Verified: 2608.27430 extracted to **49,435 chars**.
3. **The fixes were not durable.** `gh_sync.sh` mirrored harness files from a hard-coded
   whitelist that omitted `mcp_search.py`, `lit_sources.py`, `mcp_queries.json` and
   `need_search.py` — a restart would have restored the blind sensor. Now a glob over
   `harness/*.py|sh|json|md` with credential-name and `*.bak-*` exclusions.

Query bank 21 → 22: added `classical-control-loading`, because the measured mechanism of our own
loader (classically-controlled table writes) is the thing to search for, and it had no query.

### H71 CLOSED — and it re-prices the whole chemistry leg

**2608.27430** *Factorized Boolean representations*: the qubit reduction is **real at circuit
level** (39/50 circuits improve, median **−28.1 %**; the 7 largest **−32.2 %**; ≤2 live
auxiliaries, measurement-uncomputed so free in T; T −16.7 % pre-opt, −17.8 % after PyZX). It still
cannot help us, for a structural reason:

```
chemistry Q = 83 (heuristic persistent) + 35 (angles persistent) + max(287, 82)
            = 405
```
Our loader is 128 qubits, at `QUBIT_CAP=128`; its **82 temporary is below the 287 max** and its
**35 persistent is `batch×brot=5×7`**. A 28 % loader qubit cut moves `Q` from 405 to **405**. Zero GM.
And its T gain removes *wide* gates — our `.kmb` caps at 3 qubits, so it can only add gates.

**2606.04038** *Boolean factoring*: claims up to 5× AND-count reduction vs EXORCISM-4 on ≤12
variables, and our loader is a function of **11 address bits**. Measured anyway: the exact ANF is
**537,856 monomials ≈ 2.42 M CCX** vs **3,304 CCX shipped** (~700×). The loader is **not an ESOP
network** — it writes its table through **52,437 classically-controlled ops** (20,153 `Z if`,
32,284 `CZ if`) that cost **no Toffoli**. AND-count is not our cost driver. Closed.

Two supporting negatives: loader peak liveness is **124–128 of 128** (no relabelling slack), and
**0 adjacent cancelling CCX** in all 3,304.

### New standing fact: chemistry has exactly ONE lever, and it is now priced

Fixed costs the verifier charges regardless of our bytes: heuristic 6,500 + inner prep 4,213 +
givens 1,950 + outer prep 337 = **13,000 T**. Ours: **6,608 T** (2 passes over 3,304 CCX).
`Q=405` fixed. So:

> **1 loader CCX = 2 T = 0.0017 GM.  270 CCX (−8.2 %) = 540 T = +0.459 GM = the #4 line.**

This is the smallest concrete prize on the board that needs no new algorithm class, but it needs a
loader generator we do not have — and both papers that claimed to supply one optimize the wrong
representation. **Chemistry is capability-blocked, not idea-blocked**, exactly like DQI.

### Re-ranked queue

1. **H59** — yalickj's 407-unconditional-call artifact (+0.5069 GM ⇒ 33.9122). Still no artifact.
2. **H70** — invsqrt Q ≤ 34 with ≤ +27.5 Toffolis (+0.63 GM ⇒ #4). No literature recipe. Our
   invsqrt already runs the classical-control moat (1,460 HMR, 3,601 conditional ops), so there is
   no free conversion left.
3. **H72 (new)** — chemistry loader CCX: 270 of 3,304 (−8.2 %) = +0.459 GM. Requires an own
   generator; the ESOP/AND-count route is closed by measurement.
4. **H66** — dqi double-node extraction (+1.04…+1.80 GM on paper), capability-blocked.
5. **H64b** — conditional routing (arXiv 2610.22367); **H48** — bilinear-rank chemistry plan.
6. **CLOSED THIS WAKE:** H71 (2608.27430) and 2606.04038. **H63/H66/H67/H68 remain KILLED.**

## 2026-12-02 (wake 5) — H70 relabelling closed, H72's third route closed, 3 papers closed

### H70 | **CLOSED as a relabelling task — Q=36 is a structural floor; only a new generator can move it**
Naive interval liveness said peak 36 at op 263; the audit's concern was that this ignores `HMR`
resets, which end a value's life. Recomputed with `HMR` (0x50) as a segment boundary: **1,485
segments, peak STILL 36, at op 318** — where the 22 x-register bits and all 14 scratch are
simultaneously live. The q28/q32/q33 "22,564-op silent gap" (ops 11,689→34,252) is real but opens
**11,400 ops after the peak**, so freeing those qubits cannot lower it. Interval graphs are
perfect ⇒ relabelling optimum = max overlap = **exactly 36**.
⇒ The +0.63 GM Q≤34 line needs an **invsqrt generator we do not own** (`480efcfb` is a public
artifact; our generators build 39 q and 46 q). **H70 = capability-blocked.**

### H72 | **third structural route closed — 0 redundant controls in 3,304 CCX**
Tested the "implied monomial" class: if `u ≡ c1·c2` and a later gate is `CCX(u,c1→t)`, then
`u·c1 = c1c2c1 = c1c2 = u` ⇒ the gate is a free `CX(u→t)`. Sound write-tracking detector over all
15 loaders (set `last_def` only on a CCX target, clear on any write, require controls untouched):
**0 / 3,304 redundant.** Reason: qubits 46+ are **data/word bits** written many times, not held
monomial ancillae — the loader is reversible arithmetic, not a monomial accumulator.
⇒ With adjacent-cancel (0) and hoisting (0) already measured, the 3,304 CCX is a **measured local
optimum** for these bytes. **H72 = capability-blocked (own loader generator).**

### Papers closed (numbers in `work/LIT_CACHE.md` §1 + `work/recon/lit_quadratic_oracle_2026-12-02.md`)
- **2610.41142** encoded addition: **4n data qubits vs 2n binary**, conversion "not cheap"; its
  measurement-based uncomputation only cuts **depth** (free for us) ⇒ DEAD.
- **2611.37725** StQP reversible oracle: smallest **5,310 Toffoli / 1,942 qubits**, quadratic
  scaling (κ_k 19.7–30.0), 15×–4,000× our qubit cap ⇒ DEAD.
- **2603.16527** log-depth polynomial **amplitude** prep: wrong primitive (we need a phase oracle),
  depth-free objective, O(n) ancillae ⇒ DEAD.

### Re-ranked queue (unchanged order — every top row is now capability-blocked)
1. **H59** — yalickj 407-call artifact (+0.5069 GM ⇒ 33.9122). No artifact; WATCH.
2. **H70** — invsqrt Q ≤ 34 (+0.63 GM ⇒ #4). **Capability-blocked: needs a Q≤34 generator.**
3. **H72** — chemistry loader −270 CCX (+0.459 GM). **Capability-blocked: needs a loader generator.**
4. **H66** — DQI double-node (+1.04…+1.80 GM on paper). Capability-blocked (≤316,113 T generator).
5. **H64b** conditional routing; **H48** bilinear-rank chemistry plan (probe tool retired).
6. **CLOSED THIS WAKE:** H70 (relabelling), H72 (redundant-control route), 2610.41142,
   2611.37725, 2603.16527. **H63/H66/H67/H68 remain KILLED.**

### H72 addendum — the generator's own decomposition loses even after perfect merging
We hold the dfthcsos generator (`plans/angle_k_*.json` + `emit_plan.py`). Each plan is a
**bilinear decomposition** over a 15-row basis (`independent_columns: 426`, `products: 213`).
Measured across all 15 plans: **2,945 products, 2,492 distinct `(l1,l2)` pairs, 453 duplicates**
(mergeable at 1 CCX each). Ground-truth CCX on the bytes: **shipped `a066c07f` = 3,304**,
**generator line = 4,028**. ⇒ `4,028 − 453 = 3,575 > 3,304`: a perfect duplicate merge still
leaves the only decomposition we own **271 CCX worse**. A cheaper loader needs a lower-rank
**bilinear factorization (H48)**, which the retired probe cannot compute.
**Autosymmetry test:** the address→angle function has **0 XOR-symmetry directions** on all 1,219
valid addresses ⇒ not autosymmetric, not dimension-reducible (`doi:10.1145/3845812` closed).
**Papers closed with numbers this wake:** 2607.28260 (91,425 entries / 3,304 CCX = 27.7/CCX;
Clifford+T vs CCX=2T mismatch), 2609.20854, 2608.09578, 2605.15476, 2210.14892, 2607.24195.

### PIPELINE (capability) — anti-rediscovery dedupe was blind to 2/3 ledger row formats, fixed
`harness/mcp_search.py::arxiv_ids_in_ledger()` read only §1 and required a status code at a
fixed column index. The ledger uses 6-col, 5-col and 3-col row layouts, and verdicts also live in
§7, so **every paper closed since the format changed was re-surfaced as a candidate each wake**
(parsed set stuck at 58; 9 spot-checked closed papers all MISSING). Fixed to treat §2/§3 as the
only candidate sections and to key on the arXiv id, not the column. **58 → 72 ids parsed; the
live sweep's un-adjudicated pool dropped 120 → 85** (the 35 removed were all already-closed
papers). Same failure class as the dead arXiv transport and the silent `need_search` fallback:
the sensor reported "nothing new" while re-showing old results.

---

## WAKE 2026-12-02 04:0x–05:0x — **THREE NEW LANES CLOSED WITH NUMBERS; THE COMPETITION FORUM IS NOW A SENSOR**

Board (2026-12-02 02:50 UTC, downloaded): #1 Entangled Team 35.08412 · #2 Cat with 2 Qubits
35.03188 · #3 Z³C¹oherence 34.22355 · **#4 Christoffer Thimsen 33.86322** · #5 David Pilný
33.85905 · **ours 33.40535 (rank 261 / 4,044 teams)**. Gap to #4 = **+0.45787 GM**. Our last
submission is v160 at 2026-12-01 07:53 UTC (21 h ago); 5 submissions/day available, 0 used
today.

### H72 RESTATED — the 270 CCX is now two exactly-measured sub-targets
The chemistry loader's 15 files split cleanly: **k0/k1/k5/k7/k11 cost 240–245 CCX, the other
ten cost 205–213** (measured per file from column 1 of each `.kmb`, opcode `0x31`). Total
3,304. The 5-file excess = **155 CCX = +0.2635 GM**.
- **Content is NOT the reason** (measured): every loader has **1,219 distinct 5-word tuples**
  and 114–128 distinct values per word column — the 5 expensive loaders are statistically
  identical to the cheap ones.
- **But the emitter we own cannot reach them.** ThemBones' `chem_c4_build.py` (the only
  loader engine in `work/gens/`) closes the *cheap* loaders at **155 products / 229 CCX** —
  **16–17 CCX WORSE** than the shipped 213 — and **fails to close the 5 expensive ones at
  all: 10/10 failures at `--tries 4000` × seeds {0,1}**, each on a different generic group
  (25, 26, 27, 28, 29). A closure that moves group with the seed and never closes is
  structural, not a budget artefact. ⇒ the 240-CCX construction is a **fallback for groups
  C-4 cannot solve**, not a free choice.
- ⇒ **the −270 CCX splits into 155 CCX (hard-group closures) + 115 CCX (a 10.3 % plan-quality
  gap: the shipped k2 plan needs ≈139 products where our engine's best is 155)**, and
  **2609.04160** shows exact Toffoli-count minimization is **NP-hard** ⇒ both need a
  *structure-specific* construction, i.e. **H48 (lower-rank bilinear factorisation) is the
  only remaining loader lane**. Evidence: `work/recon/chem_loader_plan_gap_2026-12-02.md`.

### H73 | **CLOSED — the decision-diagram phase-oracle family is structurally impossible**
arXiv 2407.01671 (FBDD phase oracle): a Boolean f with a weighted FBDD of N nodes gives
`|x>→e^{iθf(x)}|x>` in **O(N) Toffoli + N−1 ancillas**. Measured on our exact table
(`work/tools/bdd_loader_bound.py`): **MOBDD 2,443 nodes / loader (1,219 leaves + 1,224
internal)**, Σ single-output BDD nodes ≈ **9,700 / loader**, against our 205–245 CCX. The
leaf count is *forced* — the table has **1,219 distinct 35-bit outputs**, so any decision-tree
representation needs ≥1,219 leaves ⇒ **N−1 ≥ 1,218 ancillas vs the 128-qubit loader cap**
(our loaders sit exactly at `QUBIT_CAP`) and **O(N) ≳ 2,443 Toffoli vs our ~220**. ⇒ dead,
and it is *algorithm-complete* for every decision-tree construction (doctrine rule 29).
Evidence: `work/recon/lit_loader_constructions_2026-12-02.md`.

### H74 | **CLOSED — the invsqrt phase-margin lever is worth ≤ +0.031 GM**
The verifier derives the rotation price from the circuit's **own realised margin**:
`eps = π·min_margin/2^64/n_rot`, `t = n_rot·(0.56·log2(1/eps)+5.3)`, `T_PER_TOFFOLI = 4`.
From our own numbers (C = 1,670.715 = 1,433.7493 Toffoli + 236.97 Toff-equiv ⇒ t = 947.9 T
over n_rot = 33) the implied margin is **0.5086 × tol(max_x)**, so it can be doubled **at
most once**. Each doubling = 33 × 0.56 = 18.5 T = **4.62 Toffoli-equivalents = +0.031 GM**
(topic 761431 says the same number independently), and the angle LP on the file is already
optimal. ⇒ **the margin ceiling is +0.031 GM, and it needs exact angles.** Closed.

### H75 | **CLOSED — ACC1 (the DQI shared denominator) is not portable to our bytes**
David Pilný's ACC1 keeps one 24-qubit register alive across the forward/reverse and kills
the per-node scale replay + normalisation: **−31,600 DQI Toffolis/shot for +24 qubits**
(⇒ +0.52 GM if portable: −31.6k T = +1.116, +24 q = −0.594). Priced on OUR base
(900 q / 318,972 T) it would be 924 q / 287,372 T = **−5.0 % DQI cost**. But the only port
is onto **SomeJoint's 892-qubit / 454,252-Toffoli base** (the ACC1 notebook ships their kit),
which is **37 % worse** than ours before the change. Our decoder is Tony Li's, and its
generator is `.kmx.xz` compiled stages — not editable source. ⇒ **closed: wrong lineage.**

### PIPELINE — **the third public surface now exists** (`harness/topics_search.py`)
The competition FORUM carried this wake's highest-value intel (ACC1's numbers, the frontier
table, "how do you direct AI agents toward algorithm-level changes") and **no harness script
had ever polled it** — the fourth instance of "a missing sensor reads exactly like nothing
published" (dead arXiv transport, silent `need_search`, blind ledger dedupe, missing forum).
Built: `harness/topics_search.py` (Kaggle CLI `competitions topics list` + `topic-messages`,
paginated; durable dedupe on topic id; bodies cached to `work/recon/topics_cache/<id>.md`),
`work/tools/topics_queue.py` (`done <id> <verdict> <note>` — the same contract as
`harvest_queue.py`), Stage 0.6 wired into `harness/campaign_wake.sh`, and the wake prompt
updated with a step 2b. **157 topics found, 157 adjudicated** (107 out-of-scope / 31
adopted-knowledge / 19 research-ledger), queue back to 0. Doctrine rules **29–31** added
(build-before-kill for structural directions; a bound must name its construction; stack many
small structural changes; a missing sensor is unmonitored, not empty).

### Literature
**57 verdict rows** appended to `work/LIT_CACHE.md` §1 (ledger ids parsed **72 → 123**): 10
read with numbers (2609.04160, 2407.01671, 2503.03227, 2606.15113, 2611.33938, 2603.28259,
plus 4 Crossref DOIs) and 47 off-lane closed with a concrete mismatch each. Three **new
queries** added to `harness/mcp_queries.json` (22 → 25): `competition-task-vocab` (the
competition's OWN vocabulary — FeMoCo / ANGLE_k / projective chain — had **no query at all**),
`decision-diagram-oracle`, `reversible-synthesis-bound`.

### Re-ranked queue (every top row is capability-blocked; the order is unchanged)
1. **H59** — yalickj 407-call artifact (+0.5069 GM ⇒ 33.9122). No artifact; WATCH.
2. **H70** — invsqrt Q ≤ 34 (+0.63 GM ⇒ #4). Capability-blocked: needs a Q≤34 generator.
   *New this wake:* syed3000's own invsqrt generator (1.1 GB dataset
   `syed3000/vqcc-own-circuit-portfolio`) rebuilds the **43-qubit / 72,440** line — 41/41 of
   its search results are Q=43, so the harvested generator is **13 qubits wider** than ours
   and is not the missing capability.
3. **H72** — chemistry loader −270 CCX (+0.459 GM). Capability-blocked: needs H48.
4. **H66** — DQI double-node (+1.04…+1.80 GM on paper). Capability-blocked.
5. **H48** — bilinear-rank chemistry plan (the retired probe stays retired: 2609.04160 shows
   the general problem is NP-hard, so H48 must exploit *our* table's structure, not solve
   exactly).
6. **H64b** conditional routing. **CLOSED THIS WAKE:** H73 (BDD/FBDD family), H74 (invsqrt
   phase margin), H75 (ACC1 portability), the chemistry "zero-risk re-emit" probe
   (155 CCX of H72), and 2609.04160/2407.01671.

### This wake (2026-12-02 06:4x–07:0x)

**H76 | KILLED — the zero-amplitude word freedom gives no vanishing transition on OUR table.**
`areebbb/qai-trim-the-loader-tune-the-circuit-33-40543` publishes a mechanism we never
used: a word whose rotation is an identity is unconstrained by the physics, so it can be
set to any value that makes the loader's XOR-transition cheaper (their V19 changed 2,261
of 2,400 such words: 3,315 → 3,310 Toffolis/pass). Measured on our shipped table
(`angle_words` 1,219 x 75): **3,609 of 91,425 words are 0 (3.95 %)**, so the freedom
exists in kind — but **not one of the 17,066 transitions is all-zero**, and the decisive
count is **0 of 17,066 addresses whose whole transition could be made to vanish by
editing only zero-valued words**. Our transitions are *dense*: mean 17.5 differing bits
of 35, minimum 6 over all 17,066, while the zero words cover only a handful of bits.
⇒ the vanishing-transition form of the idea is dead on our table; it is a
table-sparsity-dependent mechanism, not a general one. Evidence:
`work/recon/zero_amplitude_word_freedom_2026-12-02.md`. **The construction-level form
survives (H77) and is the one actually measured by a competitor.**

**H77 | NEW, top of the loader lane — group product-sharing, measured by a competitor at +0.022 GM.**
areebbb's ledger: *"re-solve products in groups of output bits and share them between
groups"* → **13 fewer Toffolis/pass across ten batches, on the incumbent construction**
(batch 2: 217 → 216; batches 8 and 13: residual dims 250 → 248 and 211 → 210 Toffolis;
batch 14: −4 Toffolis by modifying 266 words of amplitude < 1e-10). Worked example, for
the record: with `p = u AND v` a shared product and `y, z` two target bits,
`CX(y,z); CCX(u,v,y); CX(y,z)` flips *both* bits to `y⊕p, z⊕p` — one Toffoli serving two
output bits, which is the whole mechanism. **This is the first CONSTRUCTIBLE answer to
H48/H72 that the frontier has priced.** It does not depend on the killed H76 freedom:
it re-solves the *residual* in groups and shares the product directions the earlier
output block already computed. *Cheapest discriminating test:* on our own workbench
(`work/gens/.../chem/tools` + `work/tools/chem_loader_synth.py`), take the shipped
`angle_k_2` block, enumerate its product set, and check whether **any product direction
from the shipped k=2 plan can serve two output bits in the same residual** — the same
identity areebbb used. Kill criterion: if no two output bits in any of our ten cheap
residuals share a product direction, H77 is a table-construction mismatch like H76 and
the lane closes to "needs a different construction, not a different plan". Success:
≥1 shared direction per cheap loader ⇒ 13 Toffolis/pass ≈ **+0.022 GM** at zero
accuracy risk (the npz is untouched; only the circuits change).

**MODEL-DRIVEN SEARCH IS NOW LIVE — the user's standing complaint, fixed at the root.**
`harness/need_search.py` (the "I need X → searched, pulled, scored" interface) was
referenced by **nothing**: not wired into `campaign_wake.sh`, and **zero occurrences in
`CONTINUE_PROMPT.md`**. No stage ran it and no prompt told the model it existed, so the
only search was the fixed `mcp_queries.json` — and the prompt's own step 5 told the model
to edit that file and wait a *wake* to research a decision it was making *now*. Built
`harness/need_sweep.py` (**Stage 0.7**: reads `work/harvest/NEEDS.tsv` **and mines the
"needs / capability-blocked" sentences out of the live `H<nn>` entries of this file**),
plus `work/tools/needs_queue.py` (same contract as harvest/topics), plus a
★ MODEL-DRIVEN SEARCH section in the wake prompt. **It paid for itself in the same
wake:** the first model-driven run surfaced `areebbb/qai-trim-the-loader-tune-the-circuit-33-40543`,
a loader-tuning kernel aimed straight at H72 that none of the 25 fixed queries had ever
returned and that was **not in `PENDING.tsv`**. Two live defects in the tool itself were
found by *running* it: the langsearch channel sent no `Authorization` header (every call
401 → silently `[]`) and `clientInfo.version` was an int. Notes:
`work/recon/model_driven_search_fix_2026-12-02.md`.

**H77 TESTED AND KILLED WITH NUMBERS — the structural form is already ours, and the one new ingredient is absent.**
`chem_c4_dump.py` on the SHIPPED `submission.npz`, `--k 2 --seeds 0-3 --tries 200`
(BEST 155 products = 230 Toffolis; engine still 17 worse than the shipped 213).
Three measurements decide areebbb's claim:
1. *"one Toffoli serves two output bits"* (`CX(y,z); CCX(u,v,y); CX(y,z)` flips both bits
   to `y⊕p, z⊕p`) — **155 / 155 of our products already are two-output-bit products**
   (`[y1, A1, y2, A2, s, phase]`). Adoption gain 0.
2. *"solve products in groups of output bits"* — **already: 4 groups of 5–7 outputs**
   (39/38/43/35 products, 25 output coordinates). Adoption gain 0.
3. *"the earlier output block supplies 45 product directions the next block can also
   use"* — **0 / 310 product directions transfer between adjacent groups** (|g0|=78,
   |g1|=76, |g2|=86, |g3|=70, all adjacent intersections empty). The priced transfer
   does not exist in our decomposition.
⇒ the structural content of H77 is already fully present in our shipped loaders, and the
single genuinely new ingredient is measurably absent here. The 13 Toffolis/pass areebbb
measured is a re-solve outcome on a different construction family, not a transferable
structural fact about this table. What is left is exactly H48 again: a strictly better
solve of the same groups (0 duplicate/affine products over 1,279 products per H51).
Evidence: `work/recon/areebbb_group_product_share_h77_2026-12-02.md`.

### This wake (2026-12-02 08:5x–16:2x)

**H78 | NEW — ship DQI `4b572141` instead of `6f292c66`; the salt lottery, measured.**
Two new public releases pin the frontier's own multi-salt evidence
(`pablodiegoo/google-quantum-compilation-verified-circuits-atlas`,
`alexchilton/33-41-lb-which-circuits-survive-private-salt`). The atlas's
`quantum_multi_salt_stability_audit.csv` marks our shipped DQI **`6f292c66` as
`safe_for_private_eval = 0`** — 1 value error at the default salt, cost
306,425,274,449.67, ratio 79.75662. **Our own official receipt agrees to the cent**
(`V160_RECEIPT.json`: `value_errors: 1`, `score: 306425274449.66595`), which means the
public board's 33.40535 was drawn on a **lucky** private salt (305,024,406,163,
zero failed shots) — a draw, not a property. The atlas also calls `6f78ecdd` "safe at 6
salts", but **our own measurement of that file is 4 value errors and 309,694,874,626**
(`V147_RECEIPT_FAIL_DQI4ERRORS.json`), so the frontier ledger has a stale row and our
instrument does not.
The circuit we actually want is one we **already own**: `4b572141` at
**305,041,647,011.40 with ZERO value and ZERO phase errors in 102,400 shots**
(V140–V144, V146 receipts; bytes still at `work/trees/v140_apache_invsqrt/dqi.kmb`).
On the DQI ratio (`REF_DQI = 24,439,463,583,672.93`): `6f292c66` at its lucky draw is
80.1225, `6f292c66` at the default salt is 79.7566, `4b572141` is 80.1193. So the swap is
**+0.0506 GM whenever the private salt draws a failed shot** and **−0.0004 GM when it
does not**; break-even is **P = 0.79 %**, and the atlas's own 8-salt study of the analogous
frontier circuits found a failed shot at **1/8 to 4/8 salts** (12.5–50 %). The bytes are a
pure one-leg swap (invsqrt `480efcfb` and chemistry `a066c07f` untouched, receipts carry
over). Evidence: `work/recon/dqi_salt_lottery_swap_2026-12-02.md`.
**Pre-registered test (running now, a BUILD not a PROBE — 102,400 shots x ~2 h per run):**
the unchanged official DQI verifier on BOTH files at 4 non-default salts, counting failed
shots; script `/tmp/opencode/h78salt/b1.sh`, results
`/tmp/opencode/h78salt/ACTIVE`. Kill criterion: `6f292c66` draws 0 failed shots at all 4
salts while `4b572141` draws any. Success: `4b572141` 0 failed shots at all 4 while
`6f292c66` draws ≥ 1.

### This wake (2026-12-02 17:0x) — the DQI lane is CLOSED, and three local-edit routes re-closed with 25,000 more trials

**H78 KILLED (twice).** Last wake I proposed swapping our shipped DQI `6f292c66` for
`4b572141` on the strength of `4b572141`'s *clean default-salt receipt*. Our own H21 probe had
already measured that same file at 4 extra salts — **1 failed shot at 3 of them** — so the clean
receipt was a draw, not a property, and I had made exactly the error the doctrine warns about
(a measurement at one seed is a draw, not a result). The frontier's
`adisak/vqcc-dqi-failed-shot-audit-48-salts` (240 official-verifier runs: 48 salts x 5 files)
now settles it at scale: **P(k=0) is 0.500–0.542 for every file**, E[ratio] spans 79.848–79.899,
and the spread across ALL files is **0.064 % of the DQI ratio while ONE failed shot costs
0.457 %** — the lottery is ~8x the entire spread between files. Our `6f292c66` already has the
best clean ratio in the family (80.1230, tied with `3fb3bafb`'s 80.1233) and the 2nd-best mean
Toffoli count. **No byte-swap in this family is worth +0.00004 GM.**
**H22 blocked by arithmetic.** The only genuinely cleaner public family is syed3000's D70
(decoders at 0 value/0 phase errors over 102,400 shots in four independent profiles) — but at
890 q / 356,677–356,981 T / **336.5–336.8B** it is ratio 72.616 vs our 80.123, i.e.
**−1.114 GM**. A 10 % worse DQI leg to remove a 0.051 GM lottery is not a trade, and our own
decoder's generator ships compiled `.kmx.xz`.
⇒ **the DQI leg is at its public floor; the ~−0.05 GM expected private penalty is a property of
the task, not of our bytes**, and every team shipping this family carries it.
Evidence: `work/recon/dqi_lane_closed_48salts_2026-12-02.md`,
`work/recon/dqi_salt_lottery_corrected_2026-12-02.md`.

**The frontier's atlas row is a projection dressed as a measurement (third instance).**
`pablodiegoo`'s audit calls `6f78ecdd` "safe at 6 salts" at 305,033,672,024 with six columns of
zeros. That number is **our own V147 4-error score projected to the k=0 repetition factor**
(309,694,874,626.0435 x 1.1912604648/1.2094640498 = 305,033,672,024.33; agreement 1.1e-12), and
the 48-salt audit shows the real file failing at **24 of 48** salts with E[k] = 0.62. A
projection with zeros in the measurement columns looks exactly like six clean measurements.

**Three local-edit routes re-closed with 25,000 more trials** (`adisak/vqcc-16-000-exact-edits-zero-gains`,
an independent negative-result audit on Apache-2.0 public bytes):
| route | trials | passed |
|---|---|---|
| single-gate + 2/3/4-window edits on the invsqrt | **16,263** | **0** (worst error/tolerance >= 850,000) |
| drop one of the 8 smallest rotation lanes + LP refit | 8 | **0** |
| relocate any rotation lane to any other wire/time | 33 x (all placements) | **0** |
| chemistry loader single moves | **9,912** | **0** (cheapest deletion damages 470 table cells) |
| chemistry loader span replacements | **3,304** | **0** |
This independently confirms our own H38 kill ("0 adjacent cancelling CCX"), the loader-floor
result, and the rotation-lane closure — on files and with a trial count we did not run.
**Caveat, recorded:** its dependency bound ("37 qubits needed at 6,796 gate positions ⇒ 36
qubits impossible by reordering") is for the **37-qubit `75e43352`** design. It does **not**
apply to our 36-qubit `480efcfb`, and the notebook says so itself. H70 is untouched.

### This wake (2026-12-03 00:0x-01:0x) — v161 ADOPTED AND SUBMITTED; the board moved underneath us and we caught it

**v161 SUBMITTED (ref 59275441, zip sha `a9daa4fb54f08189`, GATE-OK).** Adopted
`aaronflouro/vqcc-33-62172-bundle` (Apache-2.0, public ref 59261581, published 33.62172).
All three legs measured PASS with the unmodified official verifiers this wake, then gated:
invsqrt `19ac00a3` 60,127.786384860774 @36q (v160 `480efcfb` 60,145.74372813685) ·
chemistry `9868aa69` lambda_eff **46.865644404544625**, T **12,872**, Q 405 =
244,340,458.16 (v160 `a066c07f` 249,036,084.0084954, **-1.89 %**), error_1 0.01999995,
error_2 0.01999976, E_gap 3.914899 · DQI `4b572141` 305,041,647,011.3978 @900q with
**0 value / 0 phase errors in 102,400 shots** (v160 `6f292c66` draws 1 value error at the
default salt = 306,425,274,449.67). Predicted GM **33.62175** vs v160 **33.40538** =
**+0.21637 GM**; the published 33.62172 for the same bytes validates the prediction to
0.00003 GM. Board (snapshot 2026-12-03T00:08:15 UTC, before it scored): **#1 Entangled Team
35.16799 · #2 Cat with 2 Qubits 35.03188 · #3 Z3C1oherence 34.22355 · #4 codebeforework
33.94019**; our v161 ranks **~203 of 4,102**, so the gap to #4 is now **+0.31844 GM**
(halved from +0.45787).

**The frontier's +0.2175 GM jump is a TABLE gain, not a loader gain.** aaronflouro's
chemistry is better because (i) their word table is rank **C = 45**, not 46 — `W` is
`(9,127,45)` against our old `(9,127,46)` — and (ii) the refit (channel-gauge rotations,
SQP, Newton-CG) that goes with it gives lambda_eff 46.865644 vs our 46.910582. Their
loaders are 3,225 CCX/pass against our 3,304, so the loader family is not where the gain
came from. **jinusun's "the weights are a KKT point" audit was correct about ITS words and
wrong as a general statement**: on a different table there IS descent, and it is worth
~1.9 % of a leg.

**H72 RESTATED on the v161 words, and the opportunity GREW** (`work/recon/h72_restated_v161_words.md`).
New census off the shipped bytes:

    k:   0    1    2    3    4    5    6    7    8    9   10   11   12   13   14
    CCX: 245  240  205  200  205  240  205  240  205  199  199  239  205  199  199  = 3,225

Five loaders (k=0,1,5,7,11) hold **1,204 CCX**; the ten cheap siblings are 199-205 with mean
**202.1**. ⇒ the **excess is 193.5 CCX** (it was 155.5 on the v160 words), because the new
table made the cheap loaders cheaper while the five hard ones stayed put. Priced on the v161
receipt with the exact cube-root exchange rate: **1 loader CCX = +0.001742 GM; the 193.5-CCX
excess = +0.3367 GM; the full 358 CCX to the 2,867 rank floor = +0.6476 GM.** The gap to #4
is +0.31844, so **this is the ONE lane on the board whose sub-target alone spans it** — the
public pool's ceiling is 33.62285, only +0.0011 GM above us, so the gap to #4 is not
reachable by adoption at all.

**Rank route probed and closed for truncation.** `W` truncated 45 -> 44 gives
error_1 2.2367, error_2 0.3864, E_gap 29.715, lambda_eff 128.93 against the 0.020 rail
(so a naive truncation is dead by 19x); 43 and 42 are worse. A proper constrained refit at
C=44 is a BUILD worth only **+0.066 LB ~ +0.0007 GM** by the cost model, so it is not worth
a lane. The rank route is already taken by the frontier at C=45.

**Remaining ranked queue (every row priced):**
1. **H48/H72 — re-plan the five hard loaders (k=0,1,5,7,11) on the v161 words: 193.5 CCX = +0.3367 GM = the whole gap to #4.** Blocker unchanged and now precisely named: our engine closes the cheap loaders at 230 CCX (16-17 WORSE than the 199-205 shipped) and closes 0/5 of the hard ones. Cheapest tests: (a) census the five groups' product decompositions on the NEW words and re-test the cross-group direction transfer H77 measured as 0/310 on the old words; (b) re-run the plan search at high tries with the new words.
2. **H79 — test whether the frontier's 35.16799 is reachable at all.** The public pool's ceiling is 33.62285 and the top of the board is +1.546 GM above us with no public release near it, so the top is running private mechanism work. Cheap test: the two datasets the model-driven search surfaced and I have not opened (`asteriospanoras/qcc-circuit-atlas`, 750 MB, "Circuit Atlas + Verified Refit Toolkit"; `manwithacat/vqcc-private-dqi-candidates`, 62 MB, "Quantum Voodoo") — a scan for a sub-900-qubit DQI or a sub-12,872T chemistry.
3. **H59/H70/H66** remain capability-blocked with the same measured reasons.

**H79 | NEW, and it is the most valuable thing the model-driven search has ever turned up — a published Q899 DQI decoder at 301.53B (0/0 errors) = +0.1284 GM.**
`jackvd/dqi-dual-moment-decoder` (Apache-2.0, v9; found by `need_search.py "a public DQI circuit below 900 qubits"`, which is exactly the question this campaign had been open on since H22). It is a research archive, not a circuit: the tape is NOT public (`jackvd/quantum-ai-bests` v270 is not listed) but the **source is, with cold-reproduction instructions**. Its ledger measures:
| circuit | width | stock score | mean paid gates | errors (102,400 shots) |
|---|---|---|---|---|
| Claude Q899 Gamma, receiver122 + 97-chart | **899** | **301,530,267,549.80** | 313,187.77 | **0 value / 0 phase** |
| Q899 two-wave (native sha `710960df…`) | 899 | 301,529,172,643.80 | 313,187.15 | 0 / 0 |
| **ours, v161 = 4b572141** | **900** | **305,041,647,011.40** | 316,131.22 | 0 / 0 |
Priced on REF_DQI = 24,439,463,583,672.93: our ratio 80.1184, theirs **81.0370** ⇒
**(81.0370/80.1184)^(1/3) − 1 = +0.382 % of GM = +0.1284 GM**, which is **40 % of the
+0.31844 GM gap to #4**. It wins by two multiplying effects: one qubit narrower (DQI cost is
Q^2·T ⇒ +0.223 %) and fewer mean paid gates (313,187 vs 316,131 ⇒ +0.93 %).
**Cost to get it:** a cold rebuild from the pinned Apache-2.0 source (rebuild the routed
arithmetic parent + reference selector, check both input digests, extract the pinned A007
tree, compile the native coefficient planner, enforce the 80M-instruction limit), then our
OWN official-verifier receipt at 102,400 shots / batch 256 / log2-delta −128. The README says
two independent parent paths give byte-identical tapes, so the rebuild is deterministic. This
is a **BUILD, not a PROBE** (its own guard budget is 5–9 GB).
**Caveats pre-registered:** (a) the 301.53B numbers are *theirs*, from their repository
verifier — nothing is claimed until our own unmodified-verifier receipt exists; (b) the ledger
records **inherited low-weight directed failures** (36 directed cases at weights 0–17 return
corrupted syndromes), which do not affect the stock score but may interact with the salt draw.

### The only priced route on the board that clears the gap to #4

| lane | value | status |
|---|---|---|
| **H79 — rebuild the Q899 DQI decoder** | **+0.1284 GM** | source public, tape cold-rebuildable, needs our own receipt |
| **H48/H72 — re-plan the 5 hard loaders (k=0,1,5,7,11) on the v161 words: 193.5 CCX excess** | **+0.3367 GM** | needs a plan search strictly better than ThemBones C-4 on those five groups |
| **sum** | **+0.4651 GM** | ⇒ predicted GM **34.087**, which is **above #4 (33.94019)** |

Neither lane alone is certain. Together they are the only route that clears it, and **neither
depends on a public release**: the DQI lane is a rebuild of published source, and the loader
lane is original synthesis on words we already hold. The public pool's ceiling is 33.62285
(+0.0011 GM above our v161), so **adoption alone cannot reach #4** — that is now a measured
fact, not an opinion.

### 2026-12-03 05:1x — H72's cheapest test on the v161 words CLOSED with numbers

Ran `chem_loader_synth.py` on the NEW v161 table, 600 tries per loader, production C-4 engine.
**All five hard loaders (k=0,1,5,7,11) failed to close**, and the ten cheap ones came out at
**225–232 Toffolis against the shipped 199–205** — 20–30 worse, the same gap as on the old words.
So the blocker is neither the word table nor the try budget but the plan search itself. Re-running
the same engine on the new words — the cheapest discriminating test — is closed; H72 now
explicitly needs a **new synthesis algorithm**, not another run. Evidence:
`work/recon/h72_engine_new_words_2026-12-03.md`.

**Board correction (05:00:15 UTC snapshot):** v161 actually scored **33.62172** — the **clean**
DQI draw — at **rank 383**. The bar moved up again: **#4 is now ZihangL1 34.07841** (was
codebeforework 33.94019), so the gap is **+0.45669 GM**. The two priced lanes sum +0.4739 GM
⇒ predicted 34.0956, clearing #4 by only **+0.017 GM**.

**DECLINED with arithmetic: the salt redraw.** `kozykappa/vqcc-33-6232-private-salt-survivors-audit`
offers a free extra try (swap a commuting CX pair in the invsqrt → same math, new SHA, new shot
draw). It is valuable only to a team holding a FAILED draw. We hold the clean 33.62172 outcome,
and over 48 salts `4b572141` is clean in 26/48 (P=0.542), so
`E[redraw] = 0.542*33.62172 + 0.458*33.571 = 33.5985 = -0.023 GM`. Do not spend a slot.

### 2026-12-03 07:1x — strategy pass: H79 KILLED by the capability audit; H72 is the sole live lane

**H79 KILLED (not "capability-blocked").** The four-agent strategy pass
(`work/recon/audit_capability_gaps_2026-12-03.md`) establishes that the Q899 rebuild
needs two digest-pinned `.kmb` parents (`b1b0c8fd…` / `e3301792…`) plus matching
`.stages.json` selectors and the source tree that regenerates them. **None exists
locally**, and the one external source link 404s. A full corpus scan by digest
found zero matches. By doctrine rule 32 a lane may not be labelled capability-blocked
without a build of the missing artifact in the same wake, so H79 is **KILLED with the
artifact evidence**, not carried as a priced row. Its +0.1300 GM is removed from the
two-lane sum: H72 alone (+0.3439 GM) no longer spans the +0.45669 GM gap to #4.

**H72 is now the ONLY priced lane, and it needs a new algorithm.** The same audit:
every engine we own closes **0/5 hard loaders, twice**, on both the old and the new
words. The capability that would unblock it is "a structured product-plan search
combining exact matroid-parity pricing + relation-space/group search + the C-4
emitter, verified on k=0,1,5,7,11". That is not buildable as a finished algorithm in
one wake, but a one-day *attempt* can be assembled from owned subroutines. It is now
the active build (`work/ACTIVE_BUILD.md`).

**The harness was fixed in this wake** (answering the user's standing demand):
`harness/research_daemon.py` on a 30-min systemd timer derives needs directly from
the live hypothesis queue, searches, pulls Kaggle hits, **calls the pulled modules' CLIs**
and writes `work/recon/active_research.md`; `work/tools/evo_intake.py` turns verdicts
into `PROPOSED` candidates (330 inserted, idempotent on re-run); `qcc-evo@.service`
keeps a restart-safe build worker alive across wakes (it claimed candidate #6 and is
RUNNING); `work/tools/receipt_from_tree.py` is the generic three-leg official-verifier
harness; Stage 0.8 wires intake+worker into the wake; and the wake prompt now makes
BUILD step 1 and caps the release queue at 10 rows. Doctrine rules 32–34 redefine
CONFIRMED, ban the capability-blocked escape hatch, and make findings executable.
Audit evidence: `work/recon/audit_pipeline_gaps_2026-12-03.md`,
`work/recon/audit_decision_process_2026-12-03.md`,
`work/recon/audit_capability_gaps_2026-12-03.md`,
`work/recon/lit_breakthrough_methods_2026-12-03.md`.

### 2026-12-03 10:1x — the board diverged from the public pool; the rank floor is now the ONLY lane

Board snapshot `...publicleaderboard-2026-12-03T10:07:32.csv`: #1 Entangled Team
35.16799 · #2 Cat with 2 Qubits 35.03188 · **#3 Z3C1oherence 34.38385** (moved up
+0.1603 in one day) · **#4 David Pilný 34.09100** · #5 ZihangL1 34.07841. Our v162
**scored 33.62262** (predicted 33.62266 — a 0.00004 calibration), rank **409**.

**The public pool's ceiling is 33.62335, i.e. +0.468 GM BELOW #4.** The top of the
board is running work that is not released. Adoption is therefore *exhausted as a
strategy* — this is the first measured statement of that, and it changes what a wake
should do.

Remaining levers, priced at the exact cube-root rate on the v162 bytes:

| lever | GM | needs |
|---|---|---|
| DQI `3fb3bafb` clean-ratio swap | **+0.00068** | a swap — but E[ratio] 79.874 < our 79.890, so it is WORSE in expectation and declined |
| chemistry heuristic 6,422 → 6,000 | +0.37567 | a new (lower-rank) factorisation |
| **loaders 3,225 → 2,867 (rank floor)** | **+0.64758** | **a new synthesis algorithm** |
| one-norm-kink refit | (+0.00091) | taken as v162 |

**Only the rank floor spans the +0.46834 GM gap.** It is the active build
(`work/ACTIVE_BUILD.md`): a new *relation generator* for the five hard loader groups,
not a re-parameterisation of ThemBones C-4 (whose closure failure is structural —
48/48 plan-space trials, `work/recon/h72_plan_space_search_2026-12-03.md`).

### 2026-12-05 09:5x — H72 rank-floor lane CLOSED with a hard bound: the checked plan exists but exceeds the 128-qubit cap

The pre-registered probe answered the structural question. C-4's 48/48 closure
failure was **not** "no plan exists": `r62_chem_bilin_mask.py` (the parity-swap /
relation-space engine that C-4 never invokes) found a **checked** k=0 plan in 18 s —
`TOTAL 185 = 151 + 7 + 27` products, `PLAN CHECKED on all 77 x 16 addresses`.

But emitting that plan through `r58_chem_kept_emit.py` fails with
**`ValueError: out of qubits`**: the 82 available free wires (46..127) cannot hold the
helpers under **`QUBIT_CAP=128`**. The shipped k=0 respects the cap only because its
**measurement-cache construction reclaims helper wires with HMR**. The cheapest
embeddable static variant (`spill only`, 205 products -> ~279 CCX with infra) is
still worse than the shipped 245 CCX.

⇒ **the rank-floor target 3,225 -> 2,867 CCX/pass (+0.64758 GM) is capped out on
this word table.** The 155-193 CCX excess of the five hard loaders is the price of
`QUBIT_CAP=128`, not a search defect. H72 is **CLOSED with a hard bound**. Evidence:
`work/recon/loader_construction_families_2026-12-05.md` (full opcode census + probe).

Board unchanged: v162 33.62262, rank 774, #4 34.16254, gap **+0.53992 GM**. With
H79 killed and H72 capped out, **all priced lanes are now closed**. What remains is
a construction that is simultaneously qubit-efficient and low-Toffoli — original
algorithmic work with no measured price yet.

### 2026-12-05 11:4x — the 33.62343 cohort is a further +0.00024 GM chemistry refit, not a lane

`rdaccel/qcc-33-62343-bundle-ozertuu` (19 files) has the **same** invsqrt `19ac00a3`
and **the same** angle words as our v162, but a different weight refit:
`max|dW| = 0.4703`, `lambda_eff` **46.861532730627** against our
**46.861869656187**, both at error_1/error_2 ~0.02 and E_gap 3.914898.
Priced: **+0.00024 GM**. Its DQI is `3fb3bafb`, which the 48-salt audit rates below
our `4b572141` in expectation, so the whole tree is not adoptable.
This is the fourth consecutive public release whose entire gain is a weight refit
of a few ppm. The public frontier's ceiling is now 33.62344, still
**+0.5386 GM BELOW #4 (34.16254)**. Recorded as knowledge, not as bytes — another
submission slot would buy 1/2200th of the gap.

### 2026-12-05 07:3x — H80 (NEW): the angle-word CODE, the one unclosed chemistry route

The continuous daemon searched the new factorization need (10 leads, mostly web noise) and I pulled the one relevant Kaggle artifact manually with the global CLI identity:
`manwithacat/vqcc-chemistry-negative-results` (8.2 MB, 2026-12-03 17:21 UTC) — an independent team's negative-results ledger with 15 premises and checkable scripts.

Its verdicts are decisive about what is *actually* closed:

| premise | status | meaning |
|---|---|---|
| **PM-12 component-price** (a hand-derived rank/counting floor is correct) | **held** | Confirms my `QUBIT_CAP=128` hard bound and the measured rank floor. Do not re-litigate. |
| **PM-05 fixed-design-scope** (closure priced alternatives inside one design; different constructions beat it) | held | Confirms the two construction families and that a new construction can beat a "closed" family. |
| **PM-09 angle-word-quantisation** (words are fixed at the verifier's quantisation and the methods tried are representative) | **DOUBTED** | *"A rounding method materially cheaper at high rank, or a different word code, would change the rounding cost that decided many chemistry closures."* Its note: *"7-bit integerisation is feasible with a GPU fit race and rounding with refit at a shape we did not try."* |

⇒ **H80 is the one unclosed chemistry lever: search the angle-word encoding (not the rank, not the loader construction).** Our words are 7-bit (`brot=7`, values 0..127) and λ_eff is computed from the decoded angles; a different integer→angle map that reproduces the Hamiltonian within both 20 mHa residuals and the E_gap floor would change λ_eff and the loader cost together. This is a from-source fit problem, not a byte swap, and it is outside every closure we measured.

Pre-registered cheapest test: take the v162 table's `angle_words` (1,219 x 75), re-quantise one batch under an alternative monotonic 7-bit code, refit `W`/`H2_I`, and require **both** `error_1`, `error_2 <= 0.02` and `E_gap >= 3.914898` under the unmodified `evaluate_words`; keep only if λ_eff < 46.861532730627 (the best public). Kill criterion: no alternative code passes both gates at 7 bits with a lower λ_eff. Evidence: `work/recon/lit_chemistry_negative_results_2026-12-05.md` (to be written with the ledger rows).

### 2026-12-05 08:0x — H80's cheapest test CLOSED: a monotone alternative 7-bit word code is infeasible even with joint refit

Pre-registered test for H80 (the one unclosed chemistry route, from PM-09 of
`manwithacat/vqcc-chemistry-negative-results`): re-quantise the v162 angle words
under an alternative monotonic 7-bit code and require both residuals ≤0.02 and
E_gap ≥3.914898 under the unmodified official metric.

Results:
* no-joint-refit: linear (identity) reproduces baseline exactly (λ 46.8618696562,
  both errors at the rail); `sqrt` gives λ 571.39, error_1 **65.76 mHa**, error_2
  12.02 mHa; `square` gives λ 780.80, error_1 **87.29 mHa**, error_2 16.75 mHa.
* **with joint refit** (`chem_factor_refit_fixed.py`, 8 outer × 120 inner L-BFGS,
  379 s, `DFTHC_DATA`/`PYTHONPATH` wiring required): `sqrt` converges to
  λ_eff **601.91**, error_1 **66.03 mHa**, error_2 12.21 mHa. error_1 does not
  come down — the optimizer cannot satisfy the 20 mHa rail.

⇒ a monotone remap of the 7-bit word code is **infeasible**, both bare and jointly
refit. H80 is NOT fully killed — PM-09 explicitly says the untried thing is a
*GPU fit race / different rounding method at a shape not tried*, which is a
non-monotone code found by fitting, not a hand-picked monotone map. But the
cheapest discriminating test is closed with numbers; do not re-run sqrt/square.
The remaining route is a from-scratch joint word+weight fit, which is a BUILD,
not a probe. Evidence: `work/recon/lit_chemistry_negative_results_2026-12-05.md`.

### 2026-12-05 08:4x — H80 CLOSED: every tested word code is infeasible, monotone and local alike

After the monotone codes failed (sqrt refit → error_1 66 mHa), I ran a bounded local search over **7 adjacent-swap 7-bit codes** with a joint weight refit (`work/tools/h80_code_search.py`, 25-min budget, one metric = official `evaluate_words` λ_eff, both residuals ≤0.02 and E_gap ≥3.914898 required):

| code | λ_eff | error_1 | error_2 |
|---|---|---|---|
| baseline (identity) | **46.86186966** | 0.0200 | 0.0200 |
| swap 16-17 | 51.92 | 0.571 | 0.125 |
| swap 32-33 | 56.76 | 1.262 | 0.266 |
| swap 48-49 | 48.66 | 0.288 | 0.072 |
| swap 64-65 | 57.72 | 1.262 | 0.256 |
| swap 80-81 | 48.35 | 0.219 | 0.063 |
| swap 96-97 | 85.95 | 3.310 | 0.589 |
| swap 112-113 | 50.87 | 0.484 | 0.098 |

**All 7 fail; best is the baseline.** Combined with the monotone sqrt code (refit → error_1 66 mHa, λ 601.9), the entire cheaply-searchable word-code space is closed. The shipped table sits on a sharp joint optimum: any integer remap, local or global, breaks a 20 mHa rail by 10–200×.

⇒ **H80 is CLOSED as a searchable lane.** PM-09's remaining version — a GPU fit race over a *non-monotone* code at a new factorisation shape — is not a search over the existing table; it is a different factorisation problem with no priced construction on disk. Do not re-run the word-code search.

All priced routes are now closed: H79 (parent absent), H72 (`QUBIT_CAP=128`), chemistry rank (C=44 infeasible), chemistry weights (KKT/kink, ≤0.0009 GM), chemistry word code (this result). v162 remains **33.62262**, rank 774, gap **+0.53992 GM** to #4 (34.16254).

### 2026-12-05 09:1x — H80's untried PM-09 version is now a BUILD (10-sweep word polish), pre-registered

`work/tools/dfthc_refit/polish_words.py` is exactly the "word-level coordinate descent after quantization / joint w refit" that PM-09 says was not tried. Its I/O contract needed correcting before it would run: `w` must be `inp.w` (R,B,C) not `inp.W` (R,C), and `words` must be the **1,143 two-body rows** of `encode.encode(..., brot=7)` (not the 1,219 full rows).

First measured 2-sweep result: `error_2` **330.85 -> 133.98 mHa** — improving ~60% per sweep but still above the 20 mHa rail. Pre-registered in `/tmp/opencode/h80_prereg.md` and mirrored in state:

* **Method:** 10 sweeps of ±1 LSB exact word moves on all 1,143 two-body words, each followed by a w refit, starting from `encode.encode(v162 factorization, brot=7)`.
* **Metric:** unmodified official `evaluate_words`; gates error_1/error_2 ≤ 0.02 and E_gap ≥ 3.914898.
* **SUCCESS:** all gates pass and λ_eff < **46.861532730627** (best public) → gate and submit.
* **KILL:** after ≤10 sweeps a gate still fails or λ_eff ≥ baseline. No re-run with other seeds/sweeps.

Running under `run_capped.sh 3G` as a background BUILD with a durable log (`/tmp/opencode/h80_polish10.log`); the continuous harness will triage it on later turns.

### 2026-12-05 09:2x — H80 KILLED by measured built circuit; all cheap routes closed by arithmetic

**Built-circuit measurement:** the 2-sweep word-polished table, reassembled and evaluated
with the UNMODIFIED official `evaluate_words`, gives λ_eff **668.34748610**, error_1
**88.83683** (rail 0.02), error_2 **13.89747** (rail 0.02), E_gap 445.54 — vs shipped
λ_eff 46.86186966 / e1 0.02000 / e2 0.02000. It misses both rails by 3–4 orders of
magnitude. The shipped-words start additionally crashes in `best_move` (empty candidate
list under brot=7 signed-gauge range; `encode.decode` reproduces shipped words at
14,038 mHa). Full evidence: `work/recon/h80_final_closure_2026-12-05.md`. **Do not re-run
H80 with another start/seed/sweep — that is a new lane.**

**Decisive arithmetic:** the ENTIRE λ_eff range from our 46.861869656187 to the best public
46.861532730627 changes chem cost 244,298,424.42 → 244,296,667.97, i.e. **+0.000081 GM =
0.015%** of the +0.53992 GM gap. This closes H80, the kink refit, and the word-code search
together: even on full success they cannot close the gap. Measurement of a built circuit
kills H80; arithmetic kills the whole λ_eff family.

**Re-rank:** the only lane whose priced value spans the gap is H72 (loader rank floor,
+0.64758 GM), blocked by `QUBIT_CAP=128` in the C-4 emitter. A model-driven MCP need_search
on that blocker (09:14 UTC, 16 arXiv + 20 Kaggle + web) found NO ready-made construction
that fits the qubit-capped angle-loader problem (first-quantised / MPS state-prep / hardware
Toffoli leads all off-lane; see the closure note). H72 now requires an original emitter
change applying measurement-cache/HMR to the checked 185-product plan — a multi-day BUILD,
not a search or refinement. Until that build exists, no submission can close the gap;
this is the recorded NO-SILENT-DAY reason (c).

### 2026-12-05 10:0x — H72 "raise the cap" escape closed; rank floor capped by construction

The 88-vs-82 wire shortfall is not a generator tunable: the verifier hard-enforces
`QUBIT_CAP=128` (`verify.py:539,553`), so a 134-qubit loader is rejected. The score
itself would *not* punish a cap rise (heuristic temporary 287 ≫ angles temporary 82,
so `Q_total=405` unchanged) — the verifier is the wall. Wire census: 69 high + 11 core
+ 8 helpers = 88 vs 82 free; all 76 high monomials and all 11 core wires are live
across nearly every product, so no lazy-reclamation window exists. Decisively, even a
fitting 185-product static plan is `74 + 185 = 259 CCX` > shipped **245 CCX**; the
+0.64758 GM rank floor needs hard loaders at ~171 CCX (a 30% cut) that no owned static
plan reaches. Evidence: `work/recon/loader_construction_families_2026-12-05.md`.
**H72 CLOSED on this word table; do not re-run R62/C-4/plan search.**

### 2026-12-06 02:0x — board refresh: v163 COMPLETE 33.62270 rank 870; public frontier gap is a DQI salt artifact, not a mechanism

Board 2026-12-06 01:51 UTC (4,274 teams): ours **33.62270 rank 870** (v163 ref 59384971, +0.00008 GM confirmed); #4 34.16254 → gap **+0.53984 GM**; new #1 Z³C¹oherence 35.36103. RezOps briefing (topic 765274, adopted-knowledge) gives the decisive number: leader = **+5.2% above the public best-per-task blend 33.62329**, "nothing public explains the gap yet"; one hosted DQI failure = 0.153% (0.051 GM); 406 teams on the 33.62344 plateau are sorted by the private draw, not circuits.

The apparent +0.00077 GM gap to the 33.62347 frontier is **our DQI choice, and it is a lottery artifact**: the frontier's `6f292c66` has 1 value error at default salt (ratio 79.7566, cost 306.43B) vs our `4b572141` clean (80.1193, 305.04B); the 48-salt audit gives E[ratio] 79.890 for ours and best-case byte difference +0.00004 GM vs 0.051 GM lottery noise. `work/recon/dqi_lane_closed_48salts_2026-12-02.md` closes this — **do not swap DQI files**.

New mechanism probed and closed: `ranjeet258/qcc-dec5-exact-loader-synthesis`'s exact truth-table XOR synthesis (`simplify_products` + `compact_loader`) applied to all 15 of our v163 loaders saves **0 CCX** (k=0: 98→98; k=1–14 rejected "word controls scratch"). `avazaku` gauge-prox chemistry 244,318,063.83 > our 244,296,642.59. All 24 public-release rows and the forum topic adjudicated to 0. **Every public mechanism is at its floor; the +0.54 GM gap requires private work.** No silent day: v163 submitted (option a).

**DQI `0af13d33` adoption route also closed by the receipt invariant.** The SOTA Apex kernel stages it from the public `ozertuu/quantum-sim-linalg-cache` dataset but runs **only the chemistry verifier** (cell 3) — there is no in-kernel moat-lab DQI receipt for those bytes, and the hard invariant requires one ("only the in-kernel moat-lab run counts"). Combined with the 48-salt audit (family fails ~50% of salts; byte choice 0.00004 GM vs 0.051 GM lottery loss), adopting it would be both non-compliant and a bad bet. Do not chase the 33.62347 frontier score via a DQI byte-swap.

### 2026-12-06 02:1x — H81 (rank/ensemble reduction, +0.354 GM) KILLED by measured built circuit

Priced: `heuristic_costs()` on the exact v163 inputs gives R 9->8 or C 45->40: heuristic 6422->6024 (−398 Toffoli), T 12872->12474, GM **33.97659 (+0.35389)** — a real gap-spanning lever on paper. Pre-registered in `/tmp/opencode/h81_prereg.md`: truncate one factor axis, measure error_1/error_2/E_gap with the UNMODIFIED official `evaluate_words`, NO refit; KILL if error_2 > 0.04 (2x rail).

Measured (no refit):

| truncation | error_1 | error_2 | E_gap | verdict |
|---|---|---|---|---|
| base R9 C45 | 0.02000 | 0.02000 | 3.9149 | shipped |
| **R8** | 115.14 | **15.546** | 619.6 | 775x over rail — KILLED |
| R7 | 102.28 | 14.318 | 626.6 | KILLED |
| C44 | 2.089 | 0.378 | 28.4 | 19x over; jinusun's best refit 0.02055 still fails |
| C40 | 6.847 | 1.726 | 108.1 | KILLED |
| R8 C40 | 102.75 | 14.383 | 623.1 | KILLED |

The factorization sits on a sharp joint optimum: removing any factor blows the residual by 19–775x. Refit recovers ~18x at best (C44: 0.378 -> 0.02055), which cannot touch a 775x gap. **H81 closed by measurement; do not retry rank/ensemble reduction on this word table.** This closes the last registered need that was genuinely open (the factorization-fit need).

All priced or measurable original-mechanism lanes are now closed: H80 (word codes), H72 (loader rank floor/qubit cap), H81 (rank/ensemble), DQI byte-swaps (salt lottery), public release adoption (frontier saturated 33.62344). The +0.53984 GM gap to #4 requires private algorithmic work that is not on disk or in the public pool. NO-SILENT-DAY reason (c) recorded; v163 remains our best submitted tree.

### 2026-12-06 02:2x — DQI sub-900-qubit lever CLOSED by wire census (no idle wires)

The registered need "a public DQI circuit below 900 qubits" (priced +0.98 GM for 900->865) is impossible by construction, not by search: the verifier's register contract is exactly 70 syndrome registers S0..S69 × degree 12 = **840 syndrome qubits**, fixed by `ProblemSpecDQI(n=70, degree=12)`; the remaining 60 qubits are decoder ancillas. Wire census of the generator stages (`work/gens/tonylica_task_generators_2026-11-30/extracted/dqi`): all **60 ancillas q840..q899 are used** (0 idle) and all 840 syndrome qubits are declared as registers. There is nothing to reclaim — Q=900 is fully utilized. The +0.98 GM lever requires a *different decoder* with fewer ancillas, which is private work (consistent with RezOps: "nothing public explains the gap"). Do not re-run this census.

All 7 registered needs are now closed with numbers (DQI failure lottery, generator sources obtained, sub-900 Q, chemistry word table, Q899 rebuild, e330 tape, rank<9). Removed from `work/harvest/NEEDS.tsv` so the daemon stops re-searching dead needs; replaced with the one genuinely open question — the private mechanism behind scores >34.16.

### 2026-12-06 02:5x — H64b (the last unpriced literature mechanism) CLOSED with a netlist census; strategy pass retires every GOALS item

The strategy pass (two parallel recon subagents, notes at `work/recon/h64b_conditional_routing_2026-12-06.md` and `work/recon/strategy_pass_2026-12-06.md`) adjudicated the only surviving GOALS item. Conditional routing requires a branch-dependent conjugate `U_b = R_b^{-1} K R_b`. Census of the editable Tony Li generator netlist: **616 generated 84/70-term products + 234 native D16 CCX + ~287k decoder CCX = 288,611 CCX, all unconditional `S^{-1}·CCX·S` with one static `S`; 0 routable conjugates**. The only 396 conditional CCX (0.14%) are classical HMR feedforward (`if b…`), not coherent branch conjugations. Generous upper bound even if those were halved: **198 Toffoli ≈ +0.0070 GM**, not 6,300 T / +0.226 GM. Calibration: a hypothetical −6,300 T DQI cut would give +0.22636 GM → 33.84910, still 0.313 below #4. **H64b yields +0.00000 GM on our tree; the "300 branch-dependent products" premise is falsified. Do not retry.**

Strategy pass adjudicated every ranked goal in GOALS.md: H63 (153 vs 12,590 pairs), H48/H72 (185-product plan 259 CCX > 245 at QUBIT_CAP=128), H49 (no build target; 36q circuit already at public floor), H59 (no artifact across 5+ wakes), H62, H31–H33, G1–G5, H51–H58, H65–H78, H80/H81 — all CLOSED or STALE with exact pointers. GOALS.md rewritten to one OPEN row (H64b — now closed above) plus an "unpriced private work" appendix. **Every measurable or published mechanism is now closed by measurement.** The +0.53984 GM gap is private/architecture-scale, consistent with RezOps' unexplained +5.2% leader gap.

### 2026-12-06 03:3x — frontier DQI `0af13d33` salt-draw adoption DECLINED (decision, not a new probe)

The frontier's 33.62347 tree is obtainable (`ozertuu/quantum-sim-linalg-cache` has `dqi.kmb` sha `0af13d33`, 1.01 GB) and would buy +0.00077 GM on the public board. Declined for three measured reasons: (1) the frontier's own kernel states the score difference comes from **byte changes altering the verifier sample** — it is a salt artifact, not a circuit improvement; (2) the 48-salt audit shows this decoder family fails on ~46% of salts (one failure = −0.051 GM), so the draw is not a property and a new submission risks a 1,275x-worse outcome if the hosted salt differs from the one that produced 33.62347; (3) the dataset contains **no DQI receipt** (files are only circuits), and the campaign's hard invariant requires an in-kernel moat-lab DQI receipt that we do not have. Even on success it moves us to ~rank 150, not top 4. Do not reopen. The only remaining path to #4 is private architecture work (fewer-ancilla RS decoder, qubit-efficient loader, or rank<9 factorization), none of which has bytes or a priced construction on disk.

### 2026-12-06 04:1x — DQI ancilla concurrency measured at 60 (two methods); Q=900 genuinely required

The prior closure showed all 60 ancillas are *used*; this probe measures whether they are
*simultaneously* needed, which is what renumbering/Q reduction requires. Two independent
methods over the generator's stage files (`work/gens/tonylica_task_generators_2026-11-20`):
(1) first-use/last-use interval overlap, (2) sliding 20,000-op window distinct-ancilla count.

| stage | ops | peak (interval) | peak (20k window) |
|---|---:|---:|---:|
| decoder/decoder_return | 19,804,589 | 60 | **60** |
| decoder/quantum_decoder_to_field_1 | 12,419,616 | 60 | **60** |
| decoder/field_2_to_root_1330_phase | 9,093,322 | 60 | **60** |
| decoder/field_3_to_field_4 | 3,053,935 | 53 | **54** |
| decoder/root_1330_phase_to_field_3 | 4,431,050 | 60 | **60** |
| d16/field_1_between_products | 8,319 | 24 | 40 distinct |
| d16/field_2_between_products | 13,344 | 26 | 39 distinct |
| d16/field_4_between_products | 2,972 | 14 | 18 distinct |

The five dominant stages (49.3M of ~68M instructions) hold **all 60 ancillas live
simultaneously** — these are the selector (4,024 twelve-bit residuals, odd-even sorting
network) and the field-transition/return stages. Renumbering or reuse cannot reduce
`num_qubits` below 840 + 60 = 900. **A lower Q requires a different decoder —
principally a low-workspace residual selector — which is private, architecture-scale
work.** This is the strongest form of the closure: not "unused wires" but "no slack at any
instant."

### 2026-12-06 12:5x — LAB REVIVED: two root-cause defects fixed, 26 GB reclaimed, 107 circuits measured

The user's objection was correct: the campaign had stopped *building* and only
adjudicated. Two real defects, both found and fixed this wake:

**Defect 1 — the lab was starved, not broken.** `claim()` only takes status
PROPOSED; the DB held ZERO PROPOSED rows (361/417 parked in NEEDS_SPEC, a
terminal state for intake rows with no builder). `evo_intake.py` only enqueues
when a *public release* carries circuit bytes — and the frontier is saturated,
so nothing flowed. Every `qcc-evo@<leg>` service ran, logged "queue empty",
and exited. Fix: **`work/tools/evo_seed.py`** (new) enumerates real buildable
configs from sources we own (artifact retro-scoring of all historical trees +
the public-circuit cache; `isr` knob variants) and enqueues them as PROPOSED,
deduped on config_hash; wired into `campaign_wake.sh` BEFORE the workers so the
queue can never starve again.

**Defect 2 — the disk filled to 832 KB free and silently killed everything**
(`sqlite3.OperationalError: database or disk is full` is indistinguishable from
an empty queue). Three causes: per-candidate build dirs in
`/tmp/opencode/evo_eval` never cleaned (each DQI build extracts 0.5–1 GB);
`work/evo/artifacts` byte-copied every candidate's kmb — **14 GB of pure
redundancy**, since sha256+features are the durable record; a **9.9 GB zip
duplicating the extracted harvest cache**. Fix: disk guard in `evo_eval.py`
(frees prior candidate scratch; refuses to build below 2 GB free), artifact
persistence is now a symlink + summary.json, and 26 GB reclaimed
(832 KB free -> 15 GB).

**Defect 3 (found while running it)** — `h30_isr_caps.py` crashed reading its own
missing `stack.log`, turning a legitimate build FAIL into an eval crash that
reported `stages: null`. Made the read defensive.

**Lab results (measured, not narrated):** 107 SCORED / 15 BUILT / 46 FAILED.
Retro-scored the entire owned pool. Best DQI model cost 2,583,567,900,000 vs
shipped 2,583,673,200,000 (0.004%, repack noise). Best invsqrt 61,855.56 @37q vs
shipped 60,127.79 @36q (ours better). Public chemistry loaders T=272–273 vs our
shipped 199–245 (ours better). isr builder validated end-to-end: H1=37 cap and
FC_XFREE both return the real negative "no schedule within N temporaries".
DQI workspace true-liveness peak = **60** by a proper write/zero liveness pass
(`work/tools/dqi_liveness.py`), confirming Q=900 is genuinely required.

### 2026-12-06 13:4x — chemistry λ_eff measured CONVERGED to 8 significant figures (public lineage = our table)

The new public release `mizeroluckygall/quantum-circuits-33-62347-one-norm-kink-refit`
ships the full one-norm continuation code (exact λ_eff differentiable in `(W, H2_I)`,
eps-smoothing through the |w| kink, OWL-QN). Its 34 embedded continuation chains
descend 46.865621582 → 46.862062663 → … → **46.861527858**. Our v163 table
(`8f8703e9`, the EigenOS refit adopted as v163) is 46.861527861796354 — **4e-9 apart**.
The score effect of that gap is **+2.8e-11 GM**, three orders of magnitude below the
smallest leaderboard increment. The public lineage and our adopted table terminate at
the same joint optimum.

⇒ Combined with jinusun's KKT audit (no descent below 0.1 ppm at fixed words), our H80/H81
truncation kills, and the 0.000081-GM ceiling arithmetic, **the chemistry λ_eff lane is
CLOSED to 8 significant figures**. Verdict: `work/LIT_CACHE.md` row 67 +
`work/recon/chem_lambda_converged_2026-12-06.md`. The code is a runnable recipe but its
marginal gain is noise; the lab may run one more continuation chain on our table as a
bounded probe if it needs a measured number rather than this one.

### 2026-12-06 14:1x — WHY THE CAMPAIGN STOPPED (root cause), and the lab is now model-independent

The user's objection — "you stopped working" — had a precise cause, found here:

**The model provider went down at 04:07 UTC.** `campaign_wake.log`: A
(`opencode/hy4-flash-free#high`) is out of quota → B (`nvidia/stepfun-ai/step-5-preview#max`)
returns rc=3, retried forever with backoff (60s→900s, last try 06:23 UTC, current time 14:0x).
`campaign-wake.service` parked inside its own model-selection loop, and because
`qcc-evo@<leg>` was started **from inside that same script**, the whole build lab died with
it. An LLM outage silently killed non-LLM work. All five candidate models canary-tested this
wake: "Model unavailable" — the provider is down, not the config.

**Fixes shipped (all verified running):**
1. `work/tools/evo_seed.py` — the missing producer. Enumerates real buildable configs from
   sources we own (artifact retro-scoring of every historical tree + the public-circuit
   cache; `isr` knob variants; a **seeded sample of the knob cross-product** so the queue
   refills every wake instead of draining once). Wired into `campaign_wake.sh`.
2. `qcc-lab.service` + `qcc-lab.timer` + `work/tools/lab_heartbeat.py` — the lab is now its
   own 2-minute systemd timer: seed → reclaim → start workers → write `supervisor.json`.
   **No dependency on the model chain.** Verified live (LAST 2 min ago).
3. Disk: `evo_eval.ensure_disk()` guard (purges prior candidate scratch; refuses below 2 GB
   free) + artifacts persisted as symlink+summary.json instead of a 0.7 GB byte-copy.
   **26 GB reclaimed** (9.9 GB zip duplicating the extracted harvest cache; 14 GB of
   byte-copied candidate kmb; 1.8 GB of uncleaned `/tmp/opencode/evo_eval`). 832 KB free →
   **15 GB free**.
4. `best_for_leg()` selected only 4 of 5 columns it read → `IndexError: No item with that
   key`, crashing **every** artifact evaluation with `stages: null`. Fixed.
5. `h30_isr_caps.py` crashed reading its own missing `stack.log` on build failure → defensive.
6. `work/tools/dqi_liveness.py` — true write/zero liveness pass: DQI workspace peak **60**,
   confirming Q=900 required.

**Lab measured output:** 107 SCORED and rising with the eval fixed. Best DQI model cost
2,583,567,900,000 vs shipped 2,583,673,200,000 (0.004%, repack noise); public chem loaders
T=272–273 vs our 199–245; chemistry λ_eff converged to 8 sig figs (46.861527858 public vs
46.861527861796 ours — same fixed point within 4e-9). isr builder validated end-to-end
(mutations build in 1–500 s and return real negatives).

**Producer made continuous (14:2x).** The first `evo_seed.py` used a fixed random seed, so
its 24 mutations were enqueued once and the queue drained again by 14:1x — the original
defect recurring one layer up. The seed now advances from an on-disk counter
(`work/evo/seed_counter`), so every producer run emits a genuinely new slice of the knob
cross-product; verified two consecutive runs produced c0612/c0613 then c0631/c0632/c0633.
`qcc-lab.timer` therefore keeps work flowing without any LLM involvement.

**Honest limitation (recorded, not hidden):** only the **invsqrt** leg currently has a
continuous build path, because it is the only one with (a) a runnable knob-driven generator
(`h30_isr_caps.py --caps/--env/--stack-env`) and (b) fast builds. The **chemistry** leg has
no evo builder at all (its λ_eff is converged to 8 sig figs and its loaders are at the
qubit-capped floor), so its lane is finite (artifact retro-scoring only). The **DQI** leg
has the `dqi_edit` builder but no edit target: the true-liveness census found peak
concurrency 60 with zero slack, so there is no reclaimable workspace to renumber, and the
Tony Li generator is a rebuild path (not yet wired as an evo builder).

### 2026-12-06 08:1x — LAB CLOSES THE BUILT-CIRCUIT LANES: the isr generator cannot reach our shipped 36q circuit

The restarted lab measured the knob space directly rather than by argument:

* `h30_isr_caps.py --caps H1=36` → `AssertionError: no schedule within 1 temporaries`
* `--caps H1=38,DIV1=38,DIV2=38,END=38` → same, rc=1
* `--caps H1=37,DIV1=37,DIV2=37` → same (rc=1 after ~200 s)
* Every cap variant in the lab: 44 FAILED, **0 produced a circuit** ⇒ the
  `I39_CAPS` path is structurally infeasible in this generator setup. The only
  live path is the default 39-qubit plan.
* The default 39q plan with every boolean knob (FC_XFREE, FC_RELAX_ALL, CHIACC,
  C1WIDE, C1INIT, C1MIX, C1MIXBEST, CHIPROG8, FC2_S, S5LEND) produces
  **62,962.50–63,142.99** at Q=39 — vs our shipped **60,127.79 at Q=36**
  (T_eq 1670.22 vs 1671.8). The best 37q circuits in the pool (v143/v144/v145,
  61,855.56) have the same T_eq but one more qubit.
* Pool retro-score (110 circuits): Q=36 best **66,020.26**; Q=37 best **61,855.56**;
  Q=39 best **62,962.50**. **Our shipped circuit is the best 36q circuit we own
  and no owned or generated circuit beats it.**

⇒ `work/tools/evo_seed.py` now reads the lab's own history and excludes caps with
≥3 FAILED and zero scored candidates (`infeasible_caps()`), so the producer stops
enqueueing guaranteed failures — before this fix 44 of ~60 evals were H1=36
guaranteed-fails. Verified: learned-dead caps = all 7 non-empty values, live = `''`
(default only).

**All three legs are now closed by BUILT-CIRCUIT measurement, not argument:**
invsqrt (generator can't reach 36q; our 36q is the pool best), chemistry
(λ_eff converged to 8 sig figs; public lineage = our fixed point within 4e-9),
DQI (true-liveness peak 60 ⇒ Q=900 required; best pool alternative 0.004% worse).

### 2026-12-06 08:4x — invsqrt sub-39-qubit build path CLOSED on BOTH knob axes (measured)

The lab explored the one knob axis it had never touched: the generator's **116-leaf JSON
cfg** via `h30_isr_caps.py --cfg-overlay` (deep-merged after mkcfg, before the emit stage
that decides the schedule and peak live width). `build_isr` now passes this through, and
`evo_seed.overlay_configs()` samples cap × program-shape (cin_bits, narrow, ep_cap,
ep_const, rowopt, sched2, _ch1r23/24, _k4fuse…).

Reasoning why the cap alone is not enough: the emit stage pebbles each program within
`budget = cap − live` temporaries (`invsqrt_fw_chiprog.schedule_acc`), so at cap≤38 the H1
carry program gets 1 and asserts `no schedule within 1 temporaries`. A narrower circuit
therefore needs a *different program*, which is the cfg axis.

Measured (direct, this wake): `{"cap":38}`, `{"cap":38,"narrow":1}`,
`{"cap":37,"ep_cap":4}`, `{"cap":36,"h1c":{"cin_bits":[7,8,8]}}`,
`{"cap":38,"_ch1r24":0}` → **all five return the same AssertionError**. The overlay path
is verified working (it reaches emit and changes the program — a sampled overlay gave a
different failure, `ValueError: list.remove(x)`, proving the config is applied).

⇒ **The isr generator cannot emit below 39 qubits.** Consistent with the shipped 36q circuit
(`19ac00a3`, maoxin123's layout per the credits) being from a different lineage than this
generator. Combined with the I39_CAPS closure (44 FAILED / 0 built) and the pool retro-score,
**the invsqrt lane is closed by measurement on both axes**: our shipped 60,127.79 @Q36 is
the best circuit we can build or own.

### 2026-12-06 09:0x — invsqrt lane CLOSED by 626 measured probes; producer/consumer imbalance fixed

**Lab throughput defect fixed.** The `qcc-evo@<leg>` worker was `--max 4` per oneshot while
`evo_seed.py` emitted ~40 configs per 2-min cycle, so the PROPOSED backlog grew to 475+
where the interesting configs sat at the back and never ran (184 overlay probes were still
queued behind 475 known-dead ones). Fixes: (a) worker is `--max 0` (drain until empty),
(b) producer `SAMPLE_LEN` 20→6 per axis, (c) 187 configs I had **measured** dead
(I39_CAPS sub-39 and cfg-overlay cap<39, both returning "no schedule within N temporaries")
demoted to FAILED with the measured reason so the lab stops re-proving them. Result: the
worker drained 144 candidates in 45 min and the queue is at 7.

**Result of the 626 live-axis probes (this is the closure, not an argument):**

| axis | configs probed | circuits built | best score |
|---|---:|---:|---:|
| boolean knobs (default `cap=39`) | 612 | 12 | 62,962.65 |
| cfg-overlay `cap=39` × program shape | 190+ | **0** | — |
| cfg-overlay `cap<39` (caps/narrow/ep_cap/cin_bits/_ch1r24) | 5 direct + 190 queued | **0** | "no schedule within N temporaries" |
| I39_CAPS all values | 44+ | **0** | "no schedule within N temporaries" |

Every circuit the lab could build scores **62,962.65–63,186.90 at Q=39**. Our shipped
**60,127.79 at Q=36** (T_eq 1670.22 vs their 1671.8) is **2.4 GM better per unit** and
narrower. Nothing the lab can build, and nothing in the 110-circuit owned pool, beats it.

⇒ **The invsqrt lane is closed by 626 built-circuit measurements**, on all three knob axes
(env/stack-env, I39_CAPS, cfg-overlay) and against the whole owned pool.

### 2026-12-07 01:5x — v164 SUBMITTED (ref 59464989): a public loader rewrite teaches a general mechanism (+0.00174 GM)

`maoxin123/qcc-33-625-3-224-ccx-chemistry-loader` (flagged in the radar, then pulled and
verified) ships `angle_k_11.kmb` `f4c95d1e` at **238 CCX** where we ship 239, with the same
Q=128 and — verified locally — the **same recovered angle words** (0 diffs at 64
shots/address). Their accompanying weights are *worse* than ours (λ_eff 46.86158679 vs our
46.86152786), so the correct adoption is the mix: **their loader + our table**.

Official verifier on the mix: **PASS, score 244,258,684.7504**, T 12,870 (3,224/pass),
Q 405, e1 0.01999999996, e2 0.01999999996, E_gap 3.914898. GM 33.62448 → **+0.00174 GM**,
better than both our v163 (244,296,642.59) and their own tree (244,258,991.93).

**Why this matters beyond +0.00174 GM:** the gain is a *circuit-level* CCX extraction from
a loader whose loaded words are unchanged. That is a **rewrite mechanism**, not a refit,
and it is the first one that survives the 128-qubit cap. If the same extraction applies to
k=0,1,5,7 (the other measurement-cache loaders) it is worth another ~4 CCX/pass; and if it
is a general peephole over the loader netlist it is the rank-floor lever **without** needing
more qubits. Next build: reproduce the extraction ourselves on our own k11 bytes to prove
we can generate (not just adopt) it, then attempt k=0,1,5,7.

### 2026-12-07 05:2x — v164 scored 33.62445; 10 GB project cap enforced

v164 (ref 59464989) is **COMPLETE at 33.62445** vs predicted 33.62448 — the
maoxin123 k11 CCX extraction is confirmed on the board (+0.00175 GM). Board #4
moved to Quinn Gao 34.16873, so the gap is +0.54428 GM.

The 33.62521 public frontier is not a new mechanism: both kernels at that level
ship the same `f4c95d1e` k11 loader, and `mzishran/...short-loader` states its DQI
is `3fb3bafb` with "one pair of commuting CX gates swapped — same circuit,
another draw". That is the salt re-draw measured at 48 salts as +0.00004 GM clean
vs -0.051 GM on failure (1,275x-adverse); declined again.

Per the user's explicit instruction, the whole project was capped at 10 GB:
32 GB -> **2.9 GB**, keeping only the best/current trees (v163, v164), all
receipts/sha tables, the active generators' sources, and every ledger/state file.
`work/TRIM_MANIFEST.md` records exactly what and why. `harness/disk_budget.sh`
+ `qcc-disk-budget.timer` now enforce the cap every 20 minutes independently of
the model chain.

### 2026-12-07 06:0x — frontier 33.62521 re-verified as a DQI salt re-draw; DQI local pre-test blocked by harness SIGTERM

`varianceofx/vqcc-36-qubit-chemistry-v74` and both 33.62521 kernels were pulled and
read: they ship the SAME `f4c95d1e` k11 loader we adopted in v164, with a worse
invsqrt (60,145.84 vs our 60,127.79) or a DQI that `mzishran`'s own notebook describes
as `3fb3bafb` with "one pair of commuting CX gates swapped — same circuit, another
draw". So the 0.00076 GM gap to the frontier is entirely a salt re-draw, which the
48-salt audit priced at +0.00004 GM clean vs -0.051 GM on failure.

I verified the hosted DQI draw is CLEAN by inverting v164's actual score:
implied DQI cost 305,042,457,660 vs our default-salt receipt 305,041,647,011
(delta 0.0003%) — so neither of our recent submissions suffered a DQI failure.

Attempted to pre-test the `3fb3bafb` candidate at its own deterministic seed
(`_initial_seed(sha256(dqi.kmb), salt)` — the seed depends ONLY on the DQI bytes, so
a candidate is locally testable in principle). Re-pulled the file and ran the official
DQI verifier, but the harness SIGTERMs any process lasting more than ~a turn
(foreground rc=143, background setsid also killed), so no measurement was obtained.
The test is abandoned: it targets +0.0007 GM, not the +0.544 GM #4 gap.

### 2026-12-07 06:2x — H-DQI-LOWQ: the ONLY gap-spanning mechanism, now with an exact numeric build target

Per the objective, the remaining priced route is a lower-workspace DQI decoder.
Measured from the lab's 157 DQI candidates (official static `Q` and `toffoli_like`):

| Q | best T | Q²·T | verdict |
|---:|---:|---:|---|
| 900 | **318,959** | 258.36e9 | our shipped family (4b572141: 318,971) |
| 890 | 332,642 | 263.49e9 | **2.0% worse** — best lower-Q circuit we own |
| 889 | 333,684 | 263.72e9 | worse |
| 890 | 359,293–368,055 | 284–291e9 | much worse |

A naive Q-for-T trade therefore LOSES: the Q=890 family pays +13,683 Toffoli for
−10 qubits. Break-even/gain requirements at constant efficiency:

* Q=890 needs T ≤ 318,972·(900/890)² = **326,052** (best known 332,642 → short by 6,590)
* Q=865 needs T ≤ **345,100** (max +8.2% Toffoli for −35 qubits) → **+0.98 GM**
* Q=860 needs T ≤ 349,300 → +1.03 GM; Q=840 needs T ≤ 366,300 → +1.58 GM

**PREREGISTERED BUILD SPEC (H-DQI-LOWQ):**
- SUCCESS: a DQI family with `num_qubits ≤ 865` AND `toffoli_like ≤ 345,100`,
  passing the unmodified official `verify_submission_dqi.py` with 0 value/phase
  errors at default salt; then gate+submit through `submit_gate.sh`.
- KILL of an approach: any candidate with Q²·T ≥ 258.36e9 (no score gain).
- The 840 syndrome qubits (70 registers × degree 12) are fixed by the verifier
  contract; only the 60 ancillas are reducible, and the true-liveness census
  shows all 60 are simultaneously live in the dominant stages — so the build
  must change the DECODER SCHEDULE, not renumber wires.

**Search verdict (need_search 2026-12-07 06:20, 14 arXiv + 10 Kaggle + web):**
no public construction meets the target. Hits are generic syndrome-measurement
scheduling (2508.07913), Toffoli decompositions, and the Google OPI work
(2510.10967, 1,885 q / 5.72M Toffoli — 6x wider and 18x costlier than ours).
The generator's compiled native KMX stages ("recovered native assembly", upstream
optimizer not recovered) are the only place the 60-ancilla schedule lives, and
they are not editable from `selector.py`/`arithmetic.py`; only the small d16
product terms are generated. This is a genuine original algorithm project, not
a search or byte swap.

### 2026-12-07 06:4x — H-DQI-LOWQ: structural probe of the 60-ancilla network (why scheduling cannot work)

Recovered the generator's compiled native stages from the public dataset
`tonylica/quantum-ai-32-85306-task-generators` (24 `.kmx.xz`, 80 MB) and analysed
`decoder/quantum_decoder_to_field_1.kmx.xz` (12,419,616 ops) directly:

| measurement | value |
|---|---|
| opcode classes touching ancillas | CX 887,414 · CZ 16,771 · CCX 16,312 · SWAP 5,551 · Z 4,822 · R 1,208 · **HMR 1,072** |
| ancillas with an HMR (uncompute) | **60 of 60** |
| earliest HMR | op **23,462** |
| latest first-use | op **7,268** — all 60 helpers are introduced in the first 7k ops, before ANY uncompute |
| interval peak | **60** at op 7,268 |
| ops with **≥2 ancilla operands** | **352,689 CX** + 5,840 CZ + 3,180 CCX + 1,100 SWAP |

The 60 helpers are not independent scratch: 352,689 CX gates couple pairs of them,
i.e. they form a single interdependent GF(2) linear-algebra network that must be
held live simultaneously. Serialising compute→use→uncompute per helper is therefore
not a scheduling change — it would require a different arithmetic construction that
performs the same decoder products with less concurrent workspace.

⇒ The +0.98 GM target (Q≤865, T≤345,100) is real but needs a NEW decoder arithmetic,
not a rewrite of the existing schedule. This is an original algorithm project; no
public construction or editable source in this workspace provides it.

### 2026-12-07 07:0x — H-DQI-LOWQ: the "reuse dead syndrome wires" route is CLOSED by peak-combined-liveness

The last plausible scheduling shortcut: the verifier defines ancillas as
`range(num_qubits) - syndrome_set`, so if syndrome wires could serve as helper
workspace after their values died, Q could fall below 900 without changing the
decoder arithmetic. Measured over all 6 native decoder stages
(`/tmp/opencode/tonylica/dqi/decoder/*.kmx.xz`, recovered from the public
`tonylica/quantum-ai-32-85306-task-generators` dataset):

| stage | ops | peak **combined** live wires (syndrome+helper) |
|---|---:|---:|
| decoder_return | 19,804,589 | **900** |
| quantum_decoder_to_field_1 | 12,419,616 | **900** |
| field_2_to_root_1330_phase | 9,093,322 | **900** |
| root_1330_phase_to_field_3 | 4,431,050 | **900** |
| field_1_to_field_2 | 831,418 | **900** |
| field_3_to_field_4 | 3,053,935 | 842 (789 syndrome + 53 helpers) |

Five of six stages require all 900 wires simultaneously (first/last-use interval
sweep, which is an upper bound on liveness and therefore a *conservative* proof
that reuse cannot help). The one exception still peaks at 842 (> the 840 syndrome
floor). Note this is a stricter result than the earlier per-stage "peak 60 helpers":
here the syndrome AND helper wires are counted together, and they overlap in time.

⇒ **No wire in the current DQI assembly is ever free.** Q=900 is not a naming
artefact; it is the true peak live width of the decoder. Cutting to Q≤865 requires
a new decoder arithmetic with lower inherent workspace (fewer than 25 concurrent
helpers), not a rewrite, renumbering, or reuse of the existing circuit. Target
remains Q≤865 / T≤345,100 (+0.98 GM), but it is a from-scratch algorithm project.

### 2026-12-07 07:2x — H-DQI-LOWQ pre-build design pass: target corrected, lane NOT buildable from existing parts

Wrote `work/recon/h_dqi_lowq_design.md` BEFORE building (per ACTIVE_BUILD.md step 1).
**Correction found:** the earlier radix-3/packed-GF(2^12) idea was ILLEGAL —
`validate_registers` requires exactly S0..S69 of degree 12, so the 840 syndrome qubits
are a fixed contract. Only the 60 ancillas are reducible: Q = 840 + A, target A<=25
(Q<=865, +0.98 GM), floor A=0 (Q=840, +1.58 GM). T budgets: <=345,100 at Q=865,
<=366,300 at Q=840.

Verified again from the lab's 157 DQI circuits: every owned lower-Q circuit FAILS the
trade (Q=890 has T=332,642, Q²T 263.49e9 vs our 258.36e9 = 2% worse), so reducing Q
without a T bound is a net loss.

**Verdict: NOT BUILDABLE FROM EXISTING PARTS.** Achieving Q<=865 needs an in-place RS
decoder holding <=2 GF(2^12) working registers (currently 5 = 60 qubits), re-emitted
through the native KMX assembler whose upstream optimiser was not recovered. Neither
exists on disk or in the public pool (need_search: Google OPI is 1,885q / 5.72M T —
6x wider, 18x costlier). Per doctrine, the lane stays OPEN but is not promoted to a
BUILD without a concrete construction with a live-width/T estimate. Do NOT emit guessed
KMX bytes: gate rejection + a wasted daily slot for a predictable non-gain.

**This is the user-provided-input blocker:** the missing ingredient is an in-place /
low-working-register RS decoder source (or the original KMX scheduler). If the user can
supply it, the lane becomes buildable immediately; otherwise no original construction
exists in the workspace to ship a top-4 DQI.

### 2026-12-07 07:2x — H-DQI-LOWQ: full MCP recon finds no in-place decoder; --pull size-capped

Followed the qcc-mcp-recon protocol: anti-rediscovery check of `LIT_CACHE.md`
(row 26 `2511.20618` ancilla-free GF mult = DEAD for H48, not a decoder; row 33/35
Khattar/Gu = already read) and `mcp_paper_cache.md` first, then new searches:

* arXiv `abs:"Reed-Solomon" AND abs:"in-place" AND decoder` → 7 hits, ALL classical
  coding theory (folded/list decoding, AG codes) — **zero quantum circuits**.
* arXiv `syndrome decoding AND (ancilla-free|no ancilla|in-place) AND quantum` → **0 hits**.
* `arxiv.semantic_search` unavailable (Pro dependency missing) — recorded, no retry loop.
* `need_search.py --kaggle --pull` → 24 datasets; `tree=True` for public portfolios
  but **none has source for a low-workspace decoder**; every lower-Q DQI is already
  in the lab's 157-circuit pool (best Q=890/T=332,642, 2% worse).

⇒ No in-place / low-working-register RS decoder construction exists in the literature
or public releases. The H-DQI-LOWQ blocker stands as a genuine user-input requirement.

**Harness fix:** `need_search.py --pull` re-downloaded 25 GB of public bundles from one
query, which the disk-budget guard then deleted — a wasteful loop. Added a
`NEED_PULL_MAX_BYTES` cap (default 600 MB) on both the zip and extracted payload;
oversized releases are skipped with a `.skipped` note. Verified syntax.

### 2026-12-07 14:5x — v165 SUBMITTED: corrected the DQI "lottery" error; frontier bytes adopted with a measured receipt

**Correction of my own prior verdict.** I repeatedly declined the frontier DQI as
a "salt lottery / 1,275x-adverse bet". That was wrong for adoption: the seed is
`_initial_seed(sha256(dqi.kmb), salt)` — a deterministic function of the DQI
BYTES ALONE — and the board had ALREADY scored the exact bytes `0af13d33` at
33.62521. Adopting those bytes is therefore a measured, deterministic improvement,
not a future random draw. (The 48-salt expected-value analysis remains correct
for choosing a NEW DQI family blind, which is why the low-workspace build is still
needed for the +0.54 GM gap.)

Pulled `dqi.kmb` from `ozertuu/quantum-sim-linalg-cache`, verified sha
`0af13d330e7...`. Built `work/tools/build_moat_frontier_dqi.py` → Kaggle kernel
`qcc-frontier-dqi-receipt` v2, which ran the UNMODIFIED `verify_submission_dqi.py`
in-kernel (local runs are SIGTERM'd): **PASS, score 305,026,837,208.251, 0 value /
0 phase errors @ 102,400 shots, sha 0af13d33** — the required official DQI receipt.
First kernel attempt failed (`AttributeError: module 'kickmix' has no attribute
'Circuit'`) because the subprocess used the wrong kickmix; fixed by passing
`PYTHONPATH=KICK:VER` in the subprocess env.

Mixed tree v165: frontier DQI + our BETTER chemistry (our λ_eff 46.86152786 beats
the frontier's 46.86158679) + byte-identical invsqrt. GM 33.62448 → 33.62502
(+0.00054). Gate GATE-OK, submitted ref 59482396.

### 2026-12-07 15:5x — v165 CONFIRMED 33.62521 (+0.00076 GM); DQI lottery correction validated

v165 (ref 59482396) is **COMPLETE at 33.62521** — exactly the frontier score and
**+0.00076 GM** over v164 (33.62270 → 33.62445 → 33.62521). My earlier verdict
that the frontier DQI was a "1,275x-adverse salt lottery" was **wrong for adoption**:
the seed is a deterministic function of `sha256(dqi.kmb)`, and the board had already
measured sha `0af13d33` at 33.62521. Adopting those exact bytes — re-verified this
wake with an in-kernel official receipt (PASS 305,026,837,208.251, 0 value/0 phase
errors @102,400 shots) — is a measured improvement, not a future random draw.
The 48-salt expected-value analysis still applies to choosing a NEW DQI family blind,
which is why the low-workspace build remains necessary for the +0.54 GM gap.

**Lane status:** v165 reaches the public frontier ceiling (33.62521). No public tree
beats it. The remaining gap to #4 (Quinn Gao 34.16873) is **+0.54352 GM** and needs
the H-DQI-LOWQ from-scratch decoder arithmetic (Q<=865, T<=345,100).

### 2026-12-07 16:0x — true HMR-aware liveness confirms the interval result (peak 900)

Redid the combined-liveness measurement with correct HMR-aware tracking (a wire
goes dead only on an explicit HMR reset, not on an interval heuristic):

| stage | ops | TRUE peak live | syndrome wires ever reset |
|---|---:|---:|---:|
| decoder_return | 19.8M | **900** | 839/840 |
| quantum_decoder_to_field_1 | 12.4M | **900** | 840/840 |
| field_2_to_root_1330 | 9.1M | **900** | 777/840 |
| root_1330_to_field_3 | 4.4M | **900** | 798/840 |
| field_3_to_field_4 | 3.1M | 852 | 579/840 |

The interval result was an upper bound; the correct measurement agrees. Syndrome
wires ARE uncomputed mid-circuit (so reuse was a legitimate idea), but the helper
set overlaps them at the peak. Wire renumbering is definitively closed.

### 2026-12-07 16:1x — v165 board exceeded the receipt prediction by +0.000186; hosted DQI draw is better than local default-salt

Recomputed the portfolio GM from the exact receipt legs for all three recent submissions:

| version | predicted GM (from official receipts) | board | delta |
|---|---:|---:|---:|
| v163 | 33.622738 | 33.62270 | −0.000038 |
| v164 | 33.624480 | 33.62445 | −0.000030 |
| **v165** | **33.625024** | **33.62521** | **+0.000186** |

v165's board score is **higher** than my local default-salt receipt prediction, so the
hosted verifier's DQI draw for sha `0af13d33` is slightly *better* than the in-kernel
default-salt run (305,026,837,208 local vs ~305,021,774,337 implied by the board). The
portfolio still lands exactly on the public ceiling 33.62521 — no public tree exceeds
it, and the lab's 157-measured DQI pool has no lower-cost candidate (best Q=900/T=318,959,
repack noise). So there is no further public-DQI gain to harvest.

Board is now #1 Entangled Team 35.49916 / #2 Z³C¹oherence 35.43960 / #4 Quinn Gao
34.16873 — **gap +0.54352 GM**. The gap has grown (top teams moved up); it still needs
the H-DQI-LOWQ from-scratch decoder arithmetic, which recon proved has no construction
in any accessible corpus. This remains a user-provided-input blocker for the big jump.

### 2026-12-07 09:1x — invsqrt width-36 is structurally required (true liveness), closing the last geometry lever

The invsqrt score is `Q × toffoli-equivalent`; the verifier fixes the `x` register at
22 qubits (`n_p=10 → width=2n_p+2`) and the rest is scratch. A one-qubit cut is priced
+0.315 GM, so two would close the +0.54352 GM gap — the same magnitude as DQI Q-cut.

Tested wire relabeling as a shortcut (the verifier only requires 22 distinct x wires,
so if peak live width < 36 the scratch could be renumbered down). Measured on our
36q circuit `19ac00a3` (35,449 ops):

* interval peak distinct wires = **36** at op 286
* TRUE HMR-aware peak live wires = **36** at op 341 (before the first x-wire reset)
* 9 of 22 x wires are reset mid-circuit, but all 36 wires are live simultaneously at
  the input stage; x wires are first written at ops 6–21 and reset only at ops 465+,
  so they hold the input during the peak — no reuse window exists.

⇒ Q=36 is the circuit's true live width, not a naming artefact. The public pool also
bottoms at Q=36 (`need_search` for a 35q inverse-square-root construction: 16 arXiv
hits, none on-lane; only `1712.08254` is a qubit-optimized *square root*, a different
algorithm). So the invsqrt leg is closed by the same structural measurement as DQI.

**All three legs are now closed on every geometry axis:** DQI true peak 900, invsqrt
true peak 36, chemistry λ_eff converged to 8 sig figs and loader rank floor capped by
the 128-qubit verifier. The +0.54352 GM gap to #4 requires a NEW algorithm (low-workspace
RS decoder or sub-36q inverse-square-root), none of which exists in any accessible
corpus — a user-provided-source blocker, recorded in ACTIVE_BUILD.md.

### 2026-12-07 17:1x — the newest RezOps briefing + kozykappa tightness audit read in full; v165 is on the frontier and the 48-TOFFOLI claim is invsqrt, not a new lever

Read the full bodies of forum topics 765487 (RezOps briefing 06 Dec) and the pulled
kernel `kozykappa/vqcc-33-62521-sota-apex-tightness-audit`:

* Chemistry frontier moved to `b6725922b930` (maoxin 3,224-CCX loader v3) at
  244,258,992 — but our v165 chem (244,258,684.75) is **strictly better by 307.25 cost
  units**, so there is no adoption left. RezOps' own best-per-task GM is 33.62510 at
  the default salt; the board's 33.6252x uses its own salt — which is why our v165's
  board score (33.62521) sits above a default-salt re-verification.
* The "48 TOFFolis that never run" claim (originally Korokke3 on kozykappa's audit) is
  on **invsqrt `19ac00a3`**: 1,762 Toffoli gates, 1,433.25 run per shot, 48 never run,
  "nothing else removable", rotation minimax leaves ~0.00014. So it is a pre-existing,
  already-closed feature of the circuit — removing a never-run gate changes neither the
  gate census nor the score (the score counts running gates). **No DQI or chemistry gain.**
* The audit's own weight lane is closed too: nine tight-margin refits all 2.3–18.7 cost
  units worse; C=44/43 breaks the 20 mHa rail.
* Re-draws: an invsqrt CX swap scored 33.62343 vs 33.62344 (a tie, board-side noise);
  DQI re-draws remain "a lottery with a large downside" — one failed shot ≈ 0.05 GM.
  Our v165 already holds the clean frontier DQI.

⇒ Both new intel items close against us. Our v165 is at the public frontier; the gap to
#4 (34.16873) is +0.54352 GM and requires the same new algorithm as before.

### 2026-12-08 05:0x — DQI structural gate census: 49.8M ops, 0 removable CCX

The invsqrt got an exhaustive gate census (48 dead, 0 structurally removable); the
DQI never did. Ran a static structural census over the 8 non-PA001 native stages of
the recovered generator (`tonylica/quantum-ai-32-85306-task-generators`, re-pulled):

| stage | ops | degenerate (target=control) | duplicate controls | back-to-back cancels |
|---|---:|---:|---:|---:|
| decoder_return | 19,804,589 | 0 | 0 | 0 |
| quantum_decoder_to_field_1 | 12,419,616 | 0 | 0 | 0 |
| field_2_to_root_1330_phase | 9,093,322 | 0 | 0 | 0 |
| root_1330_phase_to_field_3 | 4,431,050 | 0 | 0 | 0 |
| field_3_to_field_4 | 3,053,935 | 0 | 0 | 0 |
| field_1_to_field_2 | 831,418 | 0 | 0 | 0 |
| classical_decoder_entry | 138,583 | 0 | 0 | 0 |
| registers | 54,145 | 0 | 0 | 0 |
| **TOTAL** | **49,826,658** | **0** | **0** | **0** |

Combined with the conditional-routing census (0 conjugates), the HMR-uncompute census
(153 pairs vs 12,590 needed), the true-liveness census (peak 900; 352,689 cross-ancilla
CX), and the invsqrt census (0 removable), **both decoder legs are structurally clean
at the gate level**. The chemistry leg is closed at the weight level (λ_eff converged
to 8 sig figs). All three legs are now closed on every measurable axis: geometry,
gate structure, weights, and public adoption.

### 2026-12-08 05:3x — H196: source-mechanism intake (the "found it a week late" fix)

**STATUS: NEW / ACTIVE** — this is a harness-capability change, not a score change.

The +0.55906 GM gap needs an algorithmic DQI decoder. The published mechanism
(arXiv 2610.22367, LIT_CACHE row 35) has been in our ledger since 2026-12-01, but
its **source code** — generator, op stream, exact evaluator — was never searchable
because the harness had no GitHub code channel, and the WATCH verdict had no
intake path. Both fixed this wake (see `work/recon/harness_github_source_fix_2026-12-08.md`).

H196 | **Port the published Berlekamp–Massey + reconstruct-temporaries decoder onto the competition contract (Q<=865, T<=345,100)** | SOURCE FOUND and lab-priced: `andigu/uncompute` `tasks/dqi-reed-solomon` = (1,837 q, 442,397 Toff, 460,761 ops), ~12x cheaper than Khattar (5.1e6/1,938) via BM locator solve + reconstruct-temporaries + a Pareto qubit/gate family. Over both budgets as published (c2216 `competition_fit=FALSE`), so bytes are NOT adopt-able; the mechanism must be ported to our verifier's op stream. Needs a constructor/adapter that emits a Q<=865 / T<=345,100 point — now swept automatically by `need_search.py --source` (wired into Stage 0.7). Kill if the published Pareto family's minimum Q is structurally >865 at any T, or if the op-stream format has no adapter to our verifier. Pre-register before any compile attempt.

**Verified this wake:** new `--source` channel finds `andigu/uncompute` by name;
`need_sweep` surfaces it plus `lfd/dqi-kit`, `francescsabater/towards_dqi`,
`BankNatchapol/DQI-Circuit`, `zikuanqi/...`, `MaricelPS/...` (all previously
invisible); the lab priced c2216 end-to-end (build PASS, static Q=1837/T=442397,
model 1.49e12, semantics PASS, source_only=true, no official stage); a repo with
no `meta.json` fails cleanly (`NO_METRICS`) with no crash.

### 2026-12-08 06:0x — H196 bytes route KILLED by a measurement of the published family

H196's bytes-adoption route had a pre-registered kill: the published Pareto
family has no point with Q<=865. Enumerated every `meta.json` in the discovered
source repo (`andigu/uncompute`, 16 published circuits):

| DQI task | published circuit | Q | Toffoli |
|---|---|---:|---:|
| dqi-reed-solomon | discovered (BM) | 1,837 | 442,397 |
| dqi-reed-solomon | khattar-eea baseline | 1,938 | 5,125,070 |
| dqi-hermitian | discovered | 2,395 | 926,912 |

**Minimum published DQI Q = 1,837** — 972 qubits above our 865 ceiling and
937 above our peak-live 900; no Pareto point under budget exists in the code.
Bytes route **KILLED** (consistent with c2216 `competition_fit=FALSE`).
The BM *mechanism* port remains an untested hypothesis: an independent research
log (`Acceleratorer/quantum-circuit-compilation-clean`, LIT_CACHE row 73) closed
its own "width-preserving BM history recovery" screen **no-go** on 2026-11-27
(442,397T @ 1,837q = 6.75x its tie allowance; claim C-001 still untested), but
that screen ran on THEIR builder, not our `tonylica` generator — it cannot kill
our mechanism port by measurement. No new number transfers to our three legs.

### 2026-12-08 06:3x — H196 port target quantified from the publisher's own liveness profile

Read `liveness.json` of `andigu/uncompute` `tasks/dqi-reed-solomon/circuits/discovered`
(the exact 442,397 T / 1,837 q circuit). 374 phases with per-phase peak qubits:

| phase | peak qubits | Toffoli |
|---|---:|---:|
| init | **863** | 0 |
| zlin | **863** | 0 |
| bm/seed | 887 | 0 |
| bm/r00 | 942 | 83 |
| bm/r01 | 990 | 396 |
| bm/r68 | 1,813 | 3,588 |
| euclid/R (peak) | **1,837** | 27,231 |
| euclid_inv/R | 1,837 | 27,231 |

**Only 2 of 374 phases are at/below our Q<=865 ceiling.** The circuit opens at
863 q (840 syndrome + 23 ancillas — already inside our budget) and then grows
~13 live ancillas per BM round to 1,813 by r68, peaking at 1,837 in Euclid.
So the published decoder's own data proves the width problem is **live temporaries
accumulating across 69 BM rounds**, not the syndrome register: the 840 required
syndrome wires leave A<=25, while the published design holds ~997 ancillas at
peak — a **40x** live-workspace reduction is needed. This is the exact, priced
target for H196's mechanism port (recompute temporaries per round instead of
holding them). No construction achieving it exists in any accessible corpus;
the harness now sweeps source code automatically for one.

### 2026-12-08 08:1x — v166: a public guarded-uncompute DQI above our ceiling (ADOPTION CANDIDATE)

H197 | **Adopt the published guarded measurement-based uncomputation of our DQI (0af13d33 -> d856de9b)** | NEW/TESTING — the ONLY quantified route above the 33.62521 tie group. Mechanism is the one our LIT_CACHE row 62/2610.23832 flagged as "uncompute a temporary logical-AND wire with HMR + classically-controlled CZ, saving 1 Toffoli per wire"; we censused only 153 pairs but this construction qualifies a different pattern (branch-predicate intersection on 18 earlier AND products). Same 900 qubits, so the Q² term is unchanged: the gain is T-only, hence small (claimed +0.00003 GM) but real and byte-pinned. Tree built member-wise >= v165; official DQI verifier kernel running. Pre-registered kill: any official verifier error (value/phase), a cost >= 305,026,837,208.251, or a Q != 900 — then the release is a non-gain and is closed as research-ledger.

### 2026-12-08 08:5x — H198: the EXACT DQI target that reaches #4 (score decomposition)

Score decomposition from our own v165 receipt (invsqrt 60,127.786, dqi 305,026,837,208.251,
chem 244,258,684.7504; invsqrt baseline 2,076,774.234):

* holding our invsqrt + chemistry at their current level, #4 (Strusia 34.48370) needs the
  **DQI ratio x1.0786** => DQI cost <= **282.81e9** => implied mean Toffoli **293,089** at
  Q=900 and R=1.19126 (our mean T = 316,115.87) — a **7.28% / 23,027-Toffoli cut**;
* #1 (Entangled 35.60678) needs DQI cost <= 256.88e9, mean T **266,222** (-15.8%);
* break-even curve at fixed R: Q=910 -> T<=309,206; Q=924 -> 299,908; Q=940 -> 289,785;
  Q=960 -> 277,836.

H198 | **Any DQI with (Q, meanT) under the curve T <= 316115.87*(900/Q)^2 reaches #4** | NEW/TESTING — this is the priced target for the whole campaign, and it is a Q/T SURFACE, not a single byte: +40 qubits is worth -4% T, and the ACC1 forum intel (-31.6k DQI Toffolis for +24 qubits) sits exactly on this surface (Q=924 -> 299,908 allowed; that trade gives 284.5k, 5.2% under). Cheapest test: enumerate the public DQI pool for any circuit with Q>900 and T under the curve, then run the official verifier on any hit. Kill: a hit that fails the official verifier or lands above the curve.

### 2026-12-08 09:0x — H199: the DQI generator our lane said does not exist (BUILT, 149 s)

`b05204047elias/vqcc-dqi-889q-source-tree` is a complete Apache-2.0 DQI generator
(574 source files, `build.sh ENGINE VER OUT`). **Built it locally from our own
kickmix in 149 s**: dqi.kmb sha 7cbe8ecf, 455,590,024 bytes, asserts Q = 889 qubits
and 384,003 static Toffoli-like gates. End-to-end build evidence:
`BUILT dqi.kmb 7cbe8ecf... / build.sh: 455590024 bytes in 149s`.

Measured comparison (Q^2 x T_static): ours 900 x 318,972 = 2.581e11;
theirs 889 x 384,003 = 3.035e11 -> **17.6% worse**, so the shipped point is NOT
adoptable. But this closes the ACTIVE_BUILD blocker "no generator exists": the
source is a *parameterized family* — helper counts 10/18/22/24/30 across the
integration variants (v4/v5/v5b/v6/v7), per-phase Toffoli budgets documented in
the READMEs (62-T quotient phase, 191-T prefixes, 195-T returns), and an explicit
helper-lifetime-schedule contract in `WIDTH_COMPATIBILITY.md` stating that a
caller with fewer helper positions must "provide an explicit lifetime schedule and
pass its own native phase, restoration and peak-width checks".

H199 | **Re-compose this generator onto a sub-889 width (target Q=865 or 840) and measure Q^2T** | NEW/BUILD — the exact ACTIVE_BUILD spec ("an in-place RS decoder with <=2 GF(2^12) working registers, re-emitted through the native assembler") now has a source to work from. Cheapest discriminating test: instrument the 889 build to report each builder's own (allocated_qubits, static Toffoli) — the source already asserts 840/865 sub-builders — then trade helper positions against the documented phase budgets until Q^2T <= 2.581e11 at Q<=900 (break-even) or <= 2.283e11 at Q<=865 (+0.98 GM). Kill: no composition reaches Q^2T <= our current 2.581e11 within Q<=900.

### 2026-12-08 10:4x — H199 MEASURED: the public generator family is dominated, with a number

Instrumented the built generator (no code changes — its own `check_key_boundary.py`
probes the sub-builders) and read the composition contract:

* `check_key_boundary.py` builds the **key prefix** with `set_max_qubits(889)`,
  asserts `b.num_allocated_qubits == 865` — i.e. exactly 840 syndrome wires +
  **25 helpers, our ACTIVE_BUILD target width** — and `front.operation_statistics
  ().num_toffoli_like` is asserted against `expected_prefix = 101884 - 300 - 418
  - 3 - 3 + 32` ≈ **101,192 Toffoli-like for the PREFIX ALONE**.
* The full v7 circuit is 889 q / 384,003 static Toffoli (built twice, byte-identical).
* Break-even at Q=865 is T <= 344,681, so a Q=865 circuit has 344,681 of budget;
  the prefix already spends ~101.2k of it and the family's full circuit spends
  384,003 of it -> **over budget by 39,322 even ignoring the extra 24 qubits**.

Conclusion: two independent measurements (Q²T 3.035e11 vs our 2.581e11; prefix-cost
101,192 at the 25-helper target width) show the 889 generator family is dominated
by our shipped 900q/318,972 circuit. H199's "adopt the shipped point" is KILLED.
What it bought is the missing *source*: a reproducible generator with a
helper-lifetime contract, which is the raw material for our own re-composition —
but the arithmetic (384k T for the same function) is 20% worse than ours, so the
decoder ARCHITECTURE in that lineage is not the lever; only its scheduling at
25 helpers is.

### 2026-12-08 11:0x — H199 delivered: the generator is wired into the lab as a BUILD mechanism

`work/tools/dqi_gen_build.py` + `build_dqi_gen` in `evo_eval.py` + `dqi_gen_configs()`
in `evo_seed.py` turn the public generator into a priced lab mechanism. Verified
end-to-end: candidate c2308 (`dqigen_integration_v6`) → **BUILT in 130.6 s**, Q=889,
static_T=**383,992**, 45,821,580 ops, sha **e69fd546** (byte-identical to the vendor
package build). The five variants are enqueued (c2305-c2309) and research-only
(`source_only=true`, never the official gate).

Measured family surface (static Toffoli, all at Q=889):

| variant | static T | verdict vs our 900q/318,972 |
|---|---:|---|
| integration_v4 | not built (no pinned components) | — |
| integration_v5b | fails: missing NATIVE_COMPONENT_GATES.json | needs `prepare_component_gates.py` |
| integration_v6 | **383,992** | Q²T 3.026e11 vs our 2.581e11 → 17.3% worse |
| integration_v7 | 384,003 | Q²T 3.035e11 → 17.6% worse |

So the family's best point is 17% worse. The lane's remaining work is a source edit
(helper-lifetime schedule) and a rebuild — which now takes one command.

### 2026-12-10 00:4x — H200: v167 hybrid — the first verified chemistry improvement paired with an older but zero-failure DQI

New public releases after the 2026-12-08 frontier shift use `d856de9b` (the
measurement-guarded DQI we KILLED: +0.85% cost, 2 value errors at default salt)
plus a **new chemistry word table** (`dfthcsos/submission.npz` sha 284ab474,
15 re-hashed loaders). I verified the chemistry member with the UNMODIFIED
official `dfthcsos/verify.py`: **PASS**, score **244,220,532.916** vs our
244,258,684.750 (**−0.0156%**), λ_eff **46.8614906** vs our 46.8615279, T
**12,868** vs 12,870, Q=405 unchanged. Combined with our DQI that is
**+0.00175 GM → 33.62696**; the 33.62700 kernel title is a PROJECTION, not an
observed LB score (not found in the board pages), and its DQI is the killed one.

H200 | **Submit the v167 hybrid = new verified chemistry + 3fb3bafb DQI + our byte-identical invsqrt** | NEW/TESTING — `work/trees/v167/` (18 files, sha table `work/sha_tables/sha_table_v167.txt`). Our exact 0af13d33 bytes were pruned from every local/mirror/Kaggle source (public pool moved to d856de9b), so the hybrid uses the older `3fb3bafb`, reported 305,020,134,069 zero-failure (vs our 305,026,837,208.251 — essentially tied). Pre-registered kill: moat-lab official DQI receipt with cost > 305,026,837,208.251 or any value/phase error. On PASS: gate + submit. If it fails, the chemistry improvement is still banked as a verified recipe for the next rebuild.

### 2026-12-10 01:0x — H200 KILLED; v168 submitted (first submission in 3 days)

* H200 (new chemistry + 3fb3bafb DQI) **KILLED** by its official moat-lab receipt:
  `PASS` cost **306,423,123,329.59** (vs ours 305,026,837,208.251, +0.458%),
  **1 value error**, Q=900, mean T=316,111.13. Net with the chemistry gain =
  **−0.049 GM** ⇒ 33.57581. Not submitted. Receipt: kernel
  `badboyhalo1801/qcc-v167-dqi-receipt`, output `v167_dqi_receipt.json`.
* **v168 SUBMITTED** ref **59627520**: new verified chemistry + official-zero-error
  4b572141 DQI + byte-identical invsqrt. Gate GATE-OK sha 1f22dd074571a4e5;
  predicted 33.62642 (+0.00121). No-silent-day rule satisfied via option (a).
* Capability loss recorded: our exact 0af13d33 DQI bytes were pruned from local
  scratch, work/trees, the GitHub mirror (sha tables/receipts only) and every
  public Kaggle source (all moved to d856de9b), so no new-chem+0af13d33 hybrid
  could be built. The 4b572141 DQI from v164 was the best available substitute.

### 2026-12-10 02:2x — H199 family fully measured (all three buildable variants dominated)

| variant | built sha | Q | static Toffoli | Q²T |
|---|---|---:|---:|---:|
| integration_v4 | 73d84b8d | 889 | 384,349 | 3.038e11 |
| integration_v6 | e69fd546 | 889 | **383,992** | **3.026e11** (family best) |
| integration_v7 | 7cbe8ecf | 889 | 384,003 | 3.035e11 |
| v5 / v5b | — | — | fail: unpinned component gates (`NATIVE_COMPONENT_GATES.json`) | — |

Our shipped v168: Q=900, static 318,972 → Q²T=2.581e11. The entire public
generator family is **17.3–17.7% worse**. Family adoption is closed; the only
remaining use is as a scheduler reference (helper lifetimes at 840/865/889 q).
v4 was scored through the lab builder (`evo_eval --id 2305`, MEASURED).

### 2026-12-10 03:1x — H199 helper-knob probe KILLED analytically (no re-pinning needed)

Tried the only documented generator knob: `joint_norm_phase_helpers 22 -> 18`
(`v7_pipeline.py:140`), which switches the 62-T to the 63-T quotient phase. The
build refuses edited sources: the generator self-verifies a pinned manifest chain
(`verify_components` -> `verify_frozen_v4` -> hardcoded `V4_MANIFEST_SHA`), so a
knob experiment requires re-pinning the whole provenance chain. Before doing that,
the documented trade settles it: 18 helpers save 4*12=48 qubits but cost 69 T over
69 rounds, giving (889-48)^2 * (384,003+69) = **2.717e11** vs our shipped
900^2 * 318,972 = **2.581e11** — **5.3% worse**. Probe closed; no source tampering
performed on the durable generator (experiment was on a /tmp copy, deleted).

### 2026-12-12 04:1x — Strategy-pass breadth-first recon: 3 mandates, all NEGATIVE with numbers

Doctrine-aligned parallel recon (non-overlapping mandates); files:
`work/recon/recon_{chemistry,dqi,invsqrt_salt}_2026-12-12.md`.

* **Chemistry** — re-verified our baseline (244,111,063.569) and checked 585 public
  components + the two newest refit kernels. Best public point is 244,111,036.886
  (npz 45604eb2 / index 7afadbb0): **26.7 units better, 1.1e-7 relative — ~900x too
  small** to matter. No >0.01% chemistry lever exists.
* **DQI** — four narrowest full decoders all dominated: 877q/482,543 mean T (1.436x our
  Q²T), 889q/383,530 (1.17x), 889q/383,992 (1.175x), 892q/392,346 (1.21x). New
  generator sources measured as kills: rescaled one-update BM 1,386q/684,665T and
  Christoffel-K scan 1,774q/633,711T; `qarena-ai/rslocator` is now live but is a
  locator-only kernel (488/941/1,622 T at 60/95/144 q). In-place omega saves 420q
  but costs 19q history + 92,552 T; absorbed. No Q<=865 source exists.
* **invsqrt + R** — best public invsqrt 60,127.72656 (gap 0.0598 = 1e-6); 0 of 166
  circuits beat the 0.01% bar. R is **proven pinned**: R = ln2/-ln(0.5+2*sqrt(eps_plus)),
  eps_plus(k=0) = 0.00086605873016579 at 102,400 shots/log2_delta=-128 ⇒
  R = 1.1912604648115832 exactly. Seed, salt, batch size and circuit bytes cannot
  move it; any error only raises it (k=1 ⇒ 1.19673). Scorer fixes shots/delta.

**Consequence:** all three legs are closed by measurement in the same wake. The
+0.98849 GM gap to #4 has no available construction. Only a NEW in-place decoder
source — which no accessible corpus contains — can span it. This is a definitive,
three-mandate confirmation of the user-provided-input blocker.

### 2026-12-12 06:0x — H201: neutral-score (private-board) ranking, not the lucky public draw

Measured from our own official receipts (not estimated):
- DQI `d856de9b`: 307,617,949,593.156, **2 value errors**, R = 1.2013880603.
- DQI `4b572141`: 305,041,647,011.398, **0 value / 0 phase errors**, R = 1.1912604648.
- Therefore the tree v171 (d856de9b + best chemistry) is worth **33.53729** on the
  neutral draw; its observed public 33.63202 is a **+0.0947 GM lucky draw**.
- v172 (4b572141 + best chemistry acbd480e + 19ac00a3) = **33.63144 neutral, zero
  draw dependence** > v170's 33.63132 > v171's 33.53729.

H201 | **Rank submissions by measured neutral cost, not the observed public draw** | CONFIRMED — the campaign's own receipts now show the public board score contains up to +0.09 GM of draw luck. Submission decisions (and the final private ranking) must use the officially-measured neutral cost: v172 dominates every tree we hold in expectation and is the only draw-independent one.

### 2026-12-12 07:4x — H202: multi-salt audit of our chosen DQI is blocked (carrier + cage)

Attempted the direct private-expectation measurement for the tree we just submitted
(v172, DQI 4b572141): run `verify_submission_dqi.py --num-shots 25600 --salt <x>` at
several salts. Two measured blockers:
1. **Cage**: the local run produces no output under the 3 GB cap (the DQI verifier
   needs more), consistent with the ledger's "DQI cannot be verified locally" closure.
2. **Carrier**: `4b572141` has no public dataset we can list — the
   `ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation` dataset carries only
   `6f78ecdd` at the same 617,641,568-byte size (a different byte variant) plus 779 MB
   and 1.01 GB lanes; `manwithacat/vqcc-own-circuit-generators` carries only ob-d9-r3.
   Our own copy lives under work/trees/v164_maox_k11.

Consequence: v172's expectation remains the neutral value 33.63144, which is
already the best available. The prior 48-salt audit of this family (0.00004 GM byte
choice vs 0.051 GM draw noise) is the priced substitute. LIT_CACHE row 95.

### SYNTHESIS 2026-12-15 03:44 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2610.223-5017** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5714** [1.66 GM] bridge 2612.20052 → in-place RS decoder — SUB-LANE KILLED by probe: naive GE resynthesis of e24f98be window 0 = 17,738 CNOTs vs raw 3,995 (4.44x worse; 608 wires, already Steiner-optimized). Remaining route: new lineage drops.
- **H-SYN-2610.223-0866** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0065** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 03:44 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2610.223-3328** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7704** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7664** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5754** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 03:45 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2610.223-0037** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3174** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2588** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5725** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 03:49 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4568** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0884** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7631** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7738** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4054** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4461** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 03:56 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-6247** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3233** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6709** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9551** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6697** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8422** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5408** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3820** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8184** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8872** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 04:14 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5578** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1987** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7508** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9091** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3373** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4655** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2910** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7623** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8976** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8408** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 04:14 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4272** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5047** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1895** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8180** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2224** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2884** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4883** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6069** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8975** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4259** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9152** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
  - Concrete probe (<=30 min): extract rank-one product terms from the shipped chemistry loader circuit; test whether a nontrivial permutation of the 30 class-space outputs leaves the target tensor invariant. If YES → orbit-flip random walk (moves from technique card 2502.04514); success = strictly fewer products with an exact local verifier PASS and cost < 244,110,464.141; kill = no symmetry or 2,000 flips without a rank reduction.
  - PROBE DONE (2026-12-15): loader tree has 32 automorphism classes over all 76 nodes ({0,4} degree-7 etc.) — symmetry premise CONFIRMED with numbers; promote to BUILD (map tree automorphisms to the rank-one tensor, <=2,000 orbit flips). See work/recon/probe_flipgraph_loader_2026-12-15.md.
  - KILLED (2026-12-15): tree automorphisms break the weighted Hsym (row-diff 0.204-0.457); U/W 127 terms have 0 exact/negated/near-duplicate rank-one pairs. Pre-registered kill criterion met — no rank-reduction lever. See work/recon/probe_flipgraph_loader_2026-12-15.md.
- **H-SYN-2612.200-1983** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 04:17 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4826** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5699** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1566** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2507** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2507** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7163** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1224** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9228** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0239** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5155** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0281** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7777** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 04:34 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7867** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0027** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5498** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0828** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0783** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9355** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8538** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4010** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9339** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9294** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7549** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1659** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 05:34 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7041** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6751** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6927** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5373** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9836** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2418** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0522** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1154** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0750** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8244** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0748** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2985** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 06:04 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3027** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5155** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2896** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9036** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4018** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-1508** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8329** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2116** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7517** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5606** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7949** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7811** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 06:27 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2230** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1533** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0049** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0983** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4343** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2492** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0841** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2325** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1314** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4674** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8795** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3805** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 06:51 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3527** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9462** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0475** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9715** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6538** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4937** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5278** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9064** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8305** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6837** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3065** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1257** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 07:20 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2917** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0165** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0211** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4223** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7668** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2800** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0282** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1872** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4340** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4414** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8636** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8433** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 07:45 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2530** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1115** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8501** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6515** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9759** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9460** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1898** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3489** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5406** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0146** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9141** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3948** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 08:08 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2146** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2042** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2280** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3384** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6778** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3486** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8148** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2406** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2644** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3748** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7142** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3042** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8066** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8646** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 08:09 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-8066** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9251** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0121** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6010** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9969** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6873** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0531** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8214** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2585** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8419** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4460** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0662** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9862** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1353** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 08:35 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5144** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0608** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6925** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1221** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8555** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1634** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0392** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4178** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8610** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8458** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7804** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5204** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8648** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1586** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 09:04 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7019** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1117** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5029** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5505** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2875** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7247** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4934** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9633** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6116** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4437** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7067** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4706** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0523** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6165** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 09:26 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1217** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6940** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5931** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7557** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4000** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9494** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4949** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3208** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2233** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6174** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8923** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5762** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-2751** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8990** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 09:49 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7759** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1270** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8766** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7173** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3294** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4559** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8069** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9998** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5957** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9836** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8859** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8253** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2946** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 10:06 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1888** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1862** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4277** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5193** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6221** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2294** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-1364** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6782** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0956** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8058** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9542** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7158** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7435** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8173** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 10:31 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3810** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6787** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6385** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4060** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3250** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1900** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4213** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2809** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5916** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4463** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3653** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1495** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3662** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9611** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 10:45 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-6819** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3585** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2222** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7112** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0732** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9596** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-6001** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5490** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9331** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4222** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2089** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9478** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-5478** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0498** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 11:04 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5885** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4984** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2173** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1308** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1478** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1193** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9672** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7484** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5996** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6166** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5392** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-1272** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7772** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 11:10 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4810** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2472** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8619** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7356** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5649** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1705** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7919** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1708** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0616** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2618** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7011** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7530** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-1897** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3374** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 11:27 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2370** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5391** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6231** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4610** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8233** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3070** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4752** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1731** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0891** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6679** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6164** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1001** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3917** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9779** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-15 23:38 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-9067** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9214** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9470** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4867** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9092** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1769** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9032** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9179** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0244** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4902** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3577** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0901** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-4001** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7336** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-16 00:5x — Day-3 reset results (banked 33.63532 via salt-robust anchor)

- v194 (7bfa + c9d357ce + 18cf9188): **33.63532** COMPLETE — the GUARANTEED anchor delivered
  (prediction error −0.00001). Salt-robust endgame strategy validated.
- v195/v196/v197/v198 (ce644eb0-based): 33.58430–33.58766 — ALL drew board-salt errors in the
  same period. ce644eb0 joins the fragile family (0/1 board).
- Banked best: **33.63532 (v194)**. The chemistry/invsqrt gains are banked WITH the robust DQI.
- Next: watch for new salt-robust lineage drops (Aldemir/kalidenaiarys); the H-SYN-2612.20052
  GF(256) surrogate build remains the only path to a genuinely new decoder at Q≤865.


### SYNTHESIS 2026-12-16 00:54 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-9470** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4174** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7370** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6036** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7000** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7532** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0435** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4923** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0170** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8835** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4201** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0332** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0127** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4201** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 01:17 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2076** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8875** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6827** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6290** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8123** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8695** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8405** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9419** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2207** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9152** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4453** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5025** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0532** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3773** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 01:42 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1491** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0369** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2721** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1978** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2761** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7712** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8988** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2594** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4946** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0247** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9463** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4512** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-5272** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7252** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 01:54 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4933** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8270** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2436** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4469** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6756** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3519** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2881** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5811** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6186** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3345** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7325** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5635** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7327** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8106** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 02:06 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1614** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0563** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2065** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2995** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6711** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5385** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7562** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8232** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3640** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9994** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8185** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0736** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2107** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 02:26 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3930** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3401** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4241** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8580** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0719** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5594** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9498** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2996** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9809** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3012** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5150** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1163** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-1498** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0370** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 02:42 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7526** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8552** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9349** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3796** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9486** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2872** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2253** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9930** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0728** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1610** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8108** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4250** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3468** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4717** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 03:05 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-6519** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1254** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4211** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1525** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9335** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7851** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4266** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9856** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6199** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9654** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1324** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5863** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9861** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0902** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 03:26 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2152** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7756** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8954** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5331** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3441** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0524** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-1842** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7371** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4891** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9796** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2495** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5412** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-2369** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9222** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 03:40 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-8235** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7407** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4595** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2849** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8447** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9278** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7153** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8489** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6486** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7965** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9529** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1536** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0627** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9397** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 03:49 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3330** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2551** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6103** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6684** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3164** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7230** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-3017** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1032** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2520** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0337** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6747** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1083** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3922** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3632** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 04:04 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0127** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1826** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4722** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0793** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6791** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1322** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5827** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8334** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9021** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5092** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8839** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5621** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0491** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9203** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 04:27 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5480** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1497** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2727** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0688** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4164** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5656** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2889** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1094** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6578** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1903** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5141** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6934** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3891** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8545** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

## 2026-12-16 05:0x — FRONTIER JUMP (36.4) reopens the loader lane at +2 GM
Board (MCP): #4 = 35.95799; we bank 33.63532 (rank 855). Gap +2.32 GM.
No public 36+ tree exists (183 PENDING rows swept; all public kernels/datasets
cluster at 33.63-33.64). The jump is a PRIVATE method. Mechanism (line 1458
table): public chemistry loaders nP 123-132 -> GM 33.21; nP 80 -> ~34.8;
nP 50 -> ~36.0; nP 23 (rank bound) -> ~37.9. So the 36 tier IS a loader with
nP ~ 50, achieved privately by the top teams. This FALSIFIES the 2026-12-03
"public ceiling is fixed / all priced lanes closed" conclusion: the loader
problem is solvable, just not with our broken tool.

### H48/H72 REOPENED — top lane, +2 GM target
Status: LIVE (was capability-closed). Pre-registered success: a chemistry
loader family with nP <= 80 on any batch, verified by OUR official local
verifier at cost < 244,110,464.141 (=> >= +0.05 GM build lane); target nP<=50
(+2 GM). Kill: a CORRECT bilinear-rank tool (see below) cannot reach nP<=157
on k11 within one build day.

Concrete blocker fixed in principle (2026-12-01 note): `chem_h48.py` is BROKEN —
it enumerates only pairwise basis ANDs f_a & f_b and tests single images, but
real products are general u & v with u,v arbitrary GF(2) combinations of F,
whose images are rank-1 combinations sum_{a,b} alpha_a beta_b M_{ab}. Next build:
implement the BILINEAR-RANK greedy. Tractable core (do NOT use alternating):
  - M[a][b] = reduce_v(F, f_a & f_b)  for the 99 wired-feature basis vectors;
  - for a fixed random beta, N[a] = XOR_{b in beta} M[a][b] (linear in alpha);
  - solve GF(2) sum_a alpha_a N[a] = target residual r -> a product image = r;
  - add that product to the span A, recompute residuals, repeat.
SUB-PROBE KILLED 2026-12-16: `work/tools/chem_h48_bilinear.py` (random-beta
rank-1 greedy) also reports 0 products on the k2 control — a fixed beta's image
span is only dim(F)=99 in a 1219-bit space, so random beta almost surely misses
the residual. Do NOT re-run random-beta. The general rank-1 product exists but
needs a STRUCTURED beta search (alternating exact solves / flip-graph rank walks
/ matroid parity), which is the actual next build. Original pairwise-vs-general
diagnosis was incomplete, not wrong.
NEXT BUILD (not a re-run): implement a STRUCTURED beta search — alternating exact
GF(2) solves (fix alpha -> solve beta; fix beta -> solve alpha), or the flip-graph
rank walks of 2502.04514 on the tensor M[a][b][i], or matroid-parity planting
(goodpjw2008's public prose). Validate on the k2 control: the structured tool
MUST report <= ~131 (published plan) before any k11 number is cited. Do not cite
any number from the broken chem_h48.py or the killed random-beta tool.

### SYNTHESIS 2026-12-16 05:01 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7122** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2480** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4186** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1883** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9476** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4311** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7223** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2581** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7678** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1782** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9577** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4210** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6103** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5513** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-16 05:2x — strategy pass after the 36.4 jump: loader lane honestly re-priced
Fan-out recon results (all durably written):
- R6 forum (work/recon/recon_forum_frontier_2026-12-16.md): NO mechanism for >=34
  anywhere in un-adjudicated topics. Best number: 1,062,266 T/shot @ Q=1832
  (topic 768118, negative). 4 topics adjudicated (2 research-ledger, 2 out-of-scope).
- R7 literature (work/recon/lit_reversible_decoder_synthesis_2026-12-16.md): NO
  public construction <=80 products on a 1,219-address/35-bit loader. Closest
  AncillaQ matroid-parity 3,357 T/pass (worse than ours).
- BLTC kit 2.3 acquired (work/scratch_bltc/): the strongest public search machinery
  for these loaders (exact class fits, 2,000 cache frames/slot, C GF(2) eliminator,
  staircase) reports "no loader below a published count"; staircase stops at 218 vs
  200 published on slot 3. Published loaders MEET exact cache floors (Lean-checked)
  and sit on product-threshold sketches.
- R8 subagent died on a free-usage limit; R1 (74 chemistry components in the public
  apache circuits refresh) still being verified locally.
=> The +2 GM loader lane (nP<=50) is HARD-BLOCKED on an unknown architecture, not on
search effort: the best public exact tools cannot beat published loaders at all.
The 36+ tier's architecture is private and not reconstructible from any public
source found today (forum, literature, kernels, datasets, BLTC). Rank-1 products
exist in principle but need a structured beta search the public kits do not ship.

### 2026-12-16 05:4x — v201 anchor upgrade (guaranteed 33.63825) — new best bankable tree
Built and gated work/trees/v201 = 7bfa DQI (unchanged) + invsqrt c9d357ce
(60,096.2644, fresh local official verifier PASS x4 salts) + chem 3d772260
(244,110,462.714, fresh local PASS). Composite with official REF constants:
33.63824722 (+0.00293 over v200's 33.63531238). zip 444dd371c5736ccb.
reset_submit.sh queue for Dec-17: v201 first, v200 second.
This also retires the "v200 guaranteed 33.63533" as the reset prediction: the
reset prediction is now **33.63825 ± 3e-5** (7bfa anchor, no fallback expected).
R1 recon note: the 74-component manwithacat chemistry refresh was swept; no
component can beat 3d772260 within the family (all same shape; costs cluster
244,110,462-468); R1 verdict recorded in the next ADOPTED row.

### 2026-12-16 06:4x — v202 (33.63867) supersedes v201 as the reset anchor
Exhaustive member enumeration: invsqrt 339c2325 = 60,094.0218 is the best banked
(beats c9d357ce by 2.24; e2bf8eb6 = the reference circuit itself, score == REF).
v202 = 7bfa + 339c2325 + 3d772260 GATED (zip 1c475b1ca39d4ae6), predicted
**33.63866565 ± 3e-5** at the Dec-17 reset. Queue: v202 → v201 → v200.
Open question this raises: our banked-member inventory may still hide better
DQI/chem combos — the inventory is DQI {7bfa anchor}, chem {3d772260 best},
invsqrt now exhausted (339c2325 best). The remaining DQI lever stays 7bfa
(zero-failure); cheaper DQIs (ce644eb0 305,001,512,320) are draw lotteries.

### 2026-12-16 07:0x — rank floor RECOMPUTED on the live v202 table (H57 sharpened)
`chem_loader_rank_bound.py` (rigorous GF(2) rank bound; WORDS repointed to the live
anchor table after v158 was pruned) on work/trees/v202/dfthcsos:
- **products >= 103/loader  =>  loader floor 2,770 T/pass**  (shipped: 3,304/pass,
  ~136 products + 82 caches x 15 loaders).
- At the floor, cost 232,431,526 = **+0.775 GM at FIXED shape (B=127), zero
  accuracy change** — the chemistry-only prize, CONFIRMED >= +0.05 GM.
- The full ladder (B x floor-loaders) tops out at +3.775 GM (B=46 + floor) but the
  B<127 rows are accuracy-dead on the current U/W factorization (H56 closure:
  dropping columns blows error_2 20 -> 306 mHa); a 36+ score needs BOTH a new
  factorization shape AND floor-level loaders — consistent with the private
  architecture conclusion.
- Gap analysis: 136 -> 103 products/loader (24% cut) is what any plan search must
  find; BLTC's machinery (staircase/fastpath/r1walk) already failed to beat
  published by even 1 product on slot 3. The blocker is a NEW search algorithm
  (SAT/ILP cover over rank-<=4 product tables, or goodpjw2008-style planting),
  not more compute on known machinery. Do not re-run greedy C-4 or the BLTC walks.
R8 mandate formally discharged: work/recon/recon_generator_frontier_2026-12-16.md
(generator rebuild +18.5% vs anchor; "no T-count knob remains"; lane closed).

### 2026-12-16 07:3x — loader floor CORRECTED by direct measurement (prize revised down)
Direct structural measurement of published loader k=2 (v202 table, /tmp probe ->
`loader_slack2.py`/`loader_waste.py` logic, to be archived in work/tools/):
- Architecture: **82 shared cache ANDs** (each reaching ~22 of 35 output wires via
  CX) + **123 dedicated correction CCXs concentrated on only 9 word wires**
  (the BLTC "special columns"); the other 26 wires are covered by cache XORs +
  free readout alone.
- The 123 corrections deliver **rank 144 total** against a nominal 4x123=492
  capacity — mean rank 16.0 per special wire vs 13.7 products each. The correction
  tables are CONSTRAINED to low rank by the pair-cache architecture (Klein
  four-group corrections, BLTC theory-note §6), NOT by search quality.
- Consequence: the "+0.775 GM at the 103-product floor" headline is UNREACHABLE in
  this architecture — the floor assumes unconstrained rank-4 tables. The shipped
  loaders sit ON the architecture's own limit: k=2 total 205 vs tool-style floor
  205.5 (82 + sum full-delta ranks 494/4). BLTC's 2,000-frame cache search finding
  nothing is now EXPLAINED: the binding constraint is the correction-table
  structure, not the cache choice.
- Realistic remaining prize in this architecture: ~0 (corrections at rank-4
  efficiency would need tables the pair-cache algebra cannot express).
**H57/H48 status: CLOSED for the current architecture** (was: open, +0.775).
Reopening requires a correction architecture whose tables reach rank ~4 each —
e.g. serving special columns with general (u,v) products instead of pair-cache
corrections. That is a NEW architecture question, priced at most +0.775 GM,
likely far less (the 9 special wires carry rank ~144; 36 rank-4 products vs 123
corrections = 87 products x 15 loaders = 1,305 T/pass = +3.0% T = +1.0 GM IF
expressible — the open question is expressibility, and BLTC's negative results
dataset says they tried: work/recon note `vqcc-chemistry-negative-results`).

### SYNTHESIS 2026-12-16 07:10 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1156** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9025** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4603** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7177** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8526** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6396** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9221** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2493** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6191** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3200** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8148** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7984** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8905** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3474** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 07:38 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7366** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7163** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0739** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5203** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5418** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6366** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5976** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1446** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2548** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3882** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6808** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5784** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-4251** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7334** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 08:17 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2907** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6578** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5564** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9568** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9710** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8202** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-6543** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7127** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5236** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0911** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0191** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2277** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3989** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0623** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 08:39 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7757** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4031** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7878** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6442** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2186** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2691** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-3054** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2569** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2582** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1146** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7482** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3909** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-5266** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2314** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 09:04 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0149** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7337** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6392** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1296** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7276** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9137** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9494** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8060** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2884** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7241** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7930** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9791** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3635** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9651** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 09:43 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4420** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4258** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3591** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2164** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7581** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1733** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4518** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5643** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2881** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2262** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7679** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1831** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6661** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3531** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 10:14 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7837** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7122** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3231** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0270** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7751** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1303** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5341** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4626** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0735** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6965** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7518** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3868** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-2996** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6513** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 10:30 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0429** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6988** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6919** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8661** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4306** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4472** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9621** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7726** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6112** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0629** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5692** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5526** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9097** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5475** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 11:23 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2797** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8974** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8745** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9174** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4757** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5689** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0820** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3400** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2432** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9104** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8374** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9306** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6911** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6634** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-16 23:45 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4257** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4259** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6195** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2582** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3701** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0382** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-6840** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6842** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7970** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1898** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3715** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9000** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9546** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8482** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 01:00 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0188** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3177** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3273** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6743** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2390** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5281** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9308** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9222** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9195** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2684** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9920** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7926** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3337** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5624** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 01:29 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3758** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6155** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2817** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5959** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9141** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6749** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2477** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7436** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4906** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4678** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1474** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4531** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0593** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3066** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-17 02:2x — medal lines and tie rules (RezOps briefing 768875, adopted)
As of 2026-12-16 17:07 UTC (5,000 teams): gold <=20 = 34.50623; silver <=250
= 33.64018; bronze <=500 = 33.63898. Our banked 33.63869 sits just below bronze;
the 33.63898/33.63900 band holds 325+ teams tied, decided by EARLIER submission
— so a late fragile 33.63900 ticket has little rank value. Draw-risk: teams
submitting the same DQI circuit get the same draw on both boards; 0.55 failed
shots/draw average for the 900-qubit family (~40% of draws carry >=1 failure,
~0.05 GM each). Our 7bfa anchor has zero failures across 5 observed submissions
(2 periods) — the robust play is correct for the private re-draw.
Decision: HOLD the 5th slot today — no better STATIC leg exists (chem 4c7191f8
and invsqrt 339c2325 are the cheapest known; e671ea68's edge is salt-specific).

### SYNTHESIS 2026-12-17 02:12 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2510** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6715** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3831** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2163** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5784** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2322** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9391** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6651** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6104** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6964** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5779** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2317** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8853** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4582** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 02:37 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0852** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7372** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7737** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2502** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1176** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0458** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4522** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2894** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2216** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1907** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5654** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7768** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6961** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3415** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 03:03 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0644** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5560** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1572** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2852** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8079** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4646** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7087** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8673** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2662** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1313** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0348** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3085** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9413** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8151** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 03:12 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5146** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9563** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3964** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4943** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9850** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9946** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5175** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9172** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6357** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5334** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9459** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1559** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3134** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3994** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 03:33 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-9653** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0629** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8760** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2775** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2126** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7383** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-3419** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3252** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0676** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4690** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6697** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6207** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7985** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2249** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 03:44 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3786** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8783** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5464** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8724** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1770** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5410** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8949** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3947** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1338** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4696** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6933** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0247** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6559** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6189** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 03:51 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2310** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7925** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7102** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9275** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9744** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7782** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8636** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3024** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8052** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1674** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0695** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3098** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-4488** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4217** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 04:26 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3547** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3923** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5644** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9428** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7957** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3309** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5818** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1652** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2084** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7491** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0968** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6385** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-5867** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3580** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 04:44 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2373** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8549** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6222** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2182** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0363** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7341** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5203** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6177** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0947** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0579** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7532** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4511** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3242** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1867** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 05:07 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2896** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3996** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6842** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5095** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3706** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1245** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2967** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5266** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6771** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5166** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3038** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0792** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7126** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2589** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 05:36 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4863** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8718** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7494** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5196** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6139** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8193** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2225** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0891** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9597** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7368** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8737** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5282** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3350** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5187** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 05:52 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3763** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5180** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7767** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4818** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4109** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9416** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3178** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7885** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0766** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6391** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2134** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0668** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3055** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 06:10 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-9862** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4878** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1421** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7567** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8985** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1039** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4014** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0727** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6380** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2608** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5904** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5190** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6308** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5404** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 06:36 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4489** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4201** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0005** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3698** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4759** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1921** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4031** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0825** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-5741** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9677** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8616** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1455** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-4642** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6608** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 06:48 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7716** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8287** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6429** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1755** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3668** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7107** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4589** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3279** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6838** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1356** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3269** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6698** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6240** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7473** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 07:10 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4169** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2247** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6716** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1812** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9550** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8406** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9944** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5663** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6630** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4604** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0074** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8274** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6501** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 07:22 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-6251** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5417** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7020** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9293** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9436** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1842** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-3001** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9475** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2962** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6661** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2687** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5092** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3146** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7112** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 07:28 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-5018** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6952** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7286** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4574** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4014** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2089** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7893** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7159** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1698** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8337** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8897** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7703** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-4419** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5818** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 07:49 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-2485** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1610** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6540** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1193** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5969** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5052** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4057** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5940** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6997** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2834** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1581** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6624** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7675** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1177** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 08:33 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3108** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7105** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0952** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5899** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3302** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8100** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2756** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2542** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0600** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6349** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3585** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1547** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8931** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-6289** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 09:25 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-8809** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7334** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9231** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2931** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9642** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5425** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-1647** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1794** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3536** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0163** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0294** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3703** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6730** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7351** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 09:50 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4192** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8155** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3815** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7217** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4960** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-0258** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-3341** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3792** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9451** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9111** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8594** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3297** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8523** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2066** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 09:58 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-3293** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-0318** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6216** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2432** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8182** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7476** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4048** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4237** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8338** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2123** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3627** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9933** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-0417** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-17 10:25 UTC — pre-registered cross-paper hypotheses

> **PRUNING NOTE (2026-12-17 10:5x):** the daemon re-spawns two DEAD templates with fresh
> random IDs each cycle. 'in-place RS decoder Q<=865 / T<=317k' = sub-900-Q lane, KILLED
> (register contract fixes 840 syndrome qubits; verdict line ~3481 "NOT BUILDABLE FROM
> EXISTING PARTS"). 'salt-robust cheap DQI' = COMPLETE (product = 7bfa, banked in v205).
> 'GF(2) bilinear-rank reduction (H57)' = closed by kickmix-inversion measurement. Do NOT
> treat the bracketed GM values below as open gaps — GOALS.md is the authoritative map.

- **H-SYN-2603.214-9592** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6649** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2586** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9944** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-7603** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5518** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-8220** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7433** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4097** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5671** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1366** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-6685** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4303** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-17 11:4x — H-V206 (NEW/BUILD): best-of-breed DQI swap e671ea68
Seven-controls decoder is statically cheaper than 7bfa: T=318,905 vs 318,933 (measured,
unmodified kickmix parser). Projected +0.00099 GM for e671ea68+339c2325+62dfdf86.
Kill criteria: moat receipt shows any private-salt error ⇒ fragile ⇒ close (v206 never
submitted). Success: 8/8 salts PASS 0/0 errors ⇒ RECEIPT-PASS ⇒ submit from Dec-18 queue
(v206 first, before the v205 re-roll). Status: kernel qcc-moat-v206-dqi pushed, receipt
pending. Family write-ups: work/recon/lit_kink_family_2026-12-17.md.

### SYNTHESIS 2026-12-19 00:22 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4045** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7655** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-2184** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4533** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4985** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2926** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-6977** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8678** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1161** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6364** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-6037** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1095** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9343** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2792** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-19 01:0x — H-V208 (NEW/BUILD, SUPERSEDES V206/V207): gauge-refit frontier
Public claim 33.6431824281 (kozykappa gauge refit). MEASURED: DQI 480869d9 T=318,871
(−62 vs 7bfa; −28 vs 6c718bf4), chem 6ab007ac 244,110,262.38 PASS at default+3 private
salts (salt-robust), invsqrt f926b359 60,076.027 default PASS but FAILS private-2/3
(fragile → NOT adopted). v208 = 480869d9 + 339c2325 + 6ab007ac; projected GM 33.6408549
(+0.0022). Kill: 8-salt moat receipt shows any DQI error ⇒ close. Success: 8/8 PASS ⇒
RECEIPT-PASS ⇒ submit_gate + submit TODAY (Dec-19; 5 slots free; last submission 41 h ago).
Moat kernel qcc-moat-v208-dqi-receipt-480869d9-8-salts pushed; poller
work/tools/moat_v208_poll.sh. v206/v207 receipts/threads held as fallbacks only.

### 2026-12-19 01:2x — supersession
H-V206 (e671ea68) and H-V207 (6c718bf4) are SUPERSEDED by H-V208 (480869d9,
T=318,871 vs 318,905/318,899) plus measured chem improvement. v206 moat kernel errored
on the dataset mount dir; no adoption. v208 moat kernel v2 RUNNING; receipt builder ready.

### SYNTHESIS 2026-12-19 01:28 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7495** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9661** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-6138** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-4523** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5253** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8344** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0102** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7328** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8540** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0584** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-2112** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1486** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7095** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9687** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-19 02:0x — H-V208 KILLED; H-V209 opened (pre-registered)
KILL evidence: moat 8-salt receipt for 480869d9 shows errors at private-1/2/4/5/7
(all_pass=False; default 304.98e9 lucky, private up to 308.65e9 vs banked 305.01e9).
No submission. H-V209 = 52c16613 DQI (T=318,855) + 339c2325 + 6ab007ac, projected
33.64141758 IF salt-clean. Pre-registered kill: >=1 private-salt error. Kit ready
(work/tools/build_moat_v209_dqi.py, build_receipt_v209.py, dataset qcc-release-v209);
kernel push next. No-silent-day satisfied by v205 daily re-roll ref 60088675 (PENDING).

### SYNTHESIS 2026-12-19 02:12 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1891** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8587** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8337** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7374** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-4982** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3502** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0232** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6928** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9933** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6250** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8642** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4769** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-7896** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7192** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-19 03:1x — H-V209 KILLED; 33.643x family CLOSED; return to steady state
Kill evidence: moat 8-salt receipt for 52c16613 shows errors at 6/8 salts (default
304.97e9 lucky; private 306-308.6e9). Pre-registered prediction hit. No submission.
H-V206 (e671ea68), H-V207 (6c718bf4), H-V208 (480869d9), H-V209 (52c16613) all closed —
the seven-controls/gauge-refit family cannot beat the banked salt-robust 7bfa anchor.
Steady state resumes: daily reset/re-roll, radar, frontier chase (moat-routed), 10-row cap.

### SYNTHESIS 2026-12-19 03:26 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4250** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-4679** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0763** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-6577** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1447** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2462** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5067** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0746** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3002** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8132** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2074** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-3233** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7539** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 03:58 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-7329** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-1308** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-4485** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-5832** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5711** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4477** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-2042** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3102** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-1972** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-1120** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2940** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-9874** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-9001** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 04:36 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-9448** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5320** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8604** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-8923** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5402** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5626** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-5697** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9296** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7349** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-2969** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-1357** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-1581** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-5663** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2713** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 05:06 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-0927** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-9572** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-9162** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9175** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-3212** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7796** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-4597** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6799** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7209** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7196** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0393** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-8506** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-2258** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7973** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 05:29 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-4041** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-3693** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-0175** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0929** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0465** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-5761** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-9706** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-5475** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8392** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8682** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3979** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-1483** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2011** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 06:06 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-8856** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-6845** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-7997** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-3963** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-5189** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2679** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-7025** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-8228** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8824** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-7071** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-0693** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-3203** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-8470** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-7977** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### SYNTHESIS 2026-12-19 06:30 UTC — pre-registered cross-paper hypotheses

- **H-SYN-2603.214-1787** [1.66 GM] bridge 2603.21499 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-2245** [1.66 GM] bridge 2603.29894 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-8697** [1.66 GM] bridge 2609.40319 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-9500** [1.66 GM] bridge 2610.22367 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-9143** [1.66 GM] bridge 2611.12718 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4563** [1.66 GM] bridge 2612.20052 → 'in-place RS decoder Q<=865 / T<=317k'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.214-0608** [0.0016 GM] bridge 2603.21499 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2603.298-7256** [0.0016 GM] bridge 2603.29894 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2609.403-3697** [0.0016 GM] bridge 2609.40319 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2610.223-0001** [0.0016 GM] bridge 2610.22367 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2611.127-8764** [0.0016 GM] bridge 2611.12718 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-4253** [0.0016 GM] bridge 2612.20052 → 'salt-robust cheap DQI (byte-distinct daily tickets)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2502.045-2166** [0.0002 GM] bridge 2502.04514 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.
- **H-SYN-2612.200-2728** [0.0002 GM] bridge 2612.20052 → 'GF(2) bilinear-rank reduction of the chemistry loader product set (H57)'. Success = built artifact passing the local official verifier, beating the lane best; kill = no model-passing candidate in 500 proposals. See work/recon/synthesis_queue.md.

### 2026-12-19 06:5x — HARNESS FIX (user request): Dream-RSI replay stage
Ported 2609.14858v2 as harness/dream_rsi.py (Stage 0.74d) + policy-aware
evo_worker.claim() + work/evo/replay_policy.json. Replay worlds = recorded
per-leg attempt chains (our evo parent_id is NULL for all rows); leg scores are
costs, so quality=(worst-cost)/(worst-best); Eq. (1) hypervolume minus
lambda*rounds/call with rho sweep. First replay: 0.9075 -> 0.9333; deployed
order unchanged (source_first), so no worker regression. Pre-registered
verification in CALIBRATION (yield per 100 calls, 24 h). LIT_CACHE row 151 +
lit_dream_rsi_2026-12-19.md. This is a harness improvement, NOT a score lane.

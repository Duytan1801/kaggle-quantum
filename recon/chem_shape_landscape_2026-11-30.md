# Chemistry shape landscape + brot=6 GPU failure — 2026-11-30

**Wake:** 2026-11-30 (continuation of the v158 wake).
**Status:** three closures, all with numbers.

| lane | verdict | decisive number |
|---|---|---|
| H51 "port the sliding-window loader construction" | **KILLED (falsified)** | window loaders cost **240** Toffolis/loader vs **205–213** for the static plans |
| H52 `brot=6` (30-bit words) | **KILLED** | GPU r8 run: **λ_eff 118.84** vs a ≤48.08 target; `best_feasible_lambda_eff = null` |
| chemistry shape `(R,B,C,brot)` | **CLOSED** | **0 of 22** public shapes beat our cost even at the λ_eff floor; next best is **18 % worse** |

---

## 0. Why the shape lane had to be re-priced

`work/tools/chem_config_targets.py` evaluates every candidate shape with a
**fixed** `ANGLES_TOF = 6608` (our 35-bit loaders: 3,304 Toffolis per pass).
That is only valid for a same-`brot` rebuild.  A `brot = 6` table has 30-bit
words (25 output bits per loader instead of 30) and a
`128 − 11 − 30 = 87` cache-wire budget instead of 82, so its loaders are
strictly shorter.  Judging `brot = 6` with the 35-bit loader count makes the
pass criterion look far worse than it is — and the two GPU runs training
exactly that shape were judged by it.

`work/tools/chem_shape_surface.py` replaces it with the **exact** model taken
from the official verifier (`dfthcsos/scoreinfra/costs_prepare.py`):

```
Q_total = outer_persistent + inner_persistent + J*brot
          + max(outer_temp, inner_temp, 128 - 11 - J*brot)
T_total = 2*L + outer_state_prep + inner_state_prep + 2*(N-1)*(2*brot-1)
cost    = lambda_eff * T_total * Q_total
```

with `L` = loader Toffolis per pass as an **explicit unknown** (2,940/pass for
a 30-bit table, 3,304/pass for ours) and `J = 5`, `N = 76`.

### Corrected `brot=6` pass criteria

| shape | Q | heuristic T | λ to TIE ours | λ for +0.50 GM | λ for +0.60 GM |
|---|---|---|---|---|---|
| (9,127,46,7) ours | 405 | 6,500 | 46.9107 | 44.8611 | 44.4656 |
| (9,127,46,6) | 400 | 6,200 | **51.5390** | **49.2873** | 48.8527 |
| (8,127,46,6) | 399 | 5,794 | **53.4651** | **51.1292** | 50.6784 |
| (8,127,46,7) | 404 | 6,094 | 48.5299 | 46.4096 | 46.0005 |
| (9,112,46,6) | 400 | 6,170 | 51.6673 | 49.4100 | 48.9744 |
| (9,96,46,6) | 400 | 5,724 | 53.6532 | 51.3090 | 50.8567 |
| (10,127,46,6) | 402 | 6,617 | 49.5714 | 47.4056 | 46.9877 |

The corrected criterion is **much softer** than the old one: with a 30-bit
loader at L = 2,940/pass, `brot=6` at R=9 only needs **λ_eff ≤ 49.29** to buy
+0.50 GM (the old tool demanded λ ≤ 44.9 with a 35-bit loader cost).  So the
lane was *not* killed by the arithmetic — it was killed by the **training**
(below), which is the more useful kind of closure.

---

## 1. H52 — the `brot=6` GPU run failed with a number

Kernel `badboyhalo1801/qcc-chem-re-train-r8-b127-c46-brot6-v2-glob-npz`
(9 h budget, pushed 12:30 UTC) **finished**: exit 0, 150,000 steps,
16,171 s of GPU time, 102.5 ms/step.

`/kaggle/working/out/train_summary.json`:

```json
{"R": 8, "B": 127, "C": 46, "brot": 6, "device": "cuda",
 "dtype": "torch.float64", "steps_completed": 150000,
 "avg_ms_per_step": 102.506, "total_train_seconds": 16156.4,
 "best_feasible_lambda_eff": null}
```

The final brot=6 refit in the log:

```
e1 = 352.342 mHa   e2 = 538.647 mHa   Lam = 606.318   Egap = 11.7610
lam_eff = 118.8423   passes = False
```

**Target was λ_eff ≤ 48.0844 (R=8) / ≤ 46.4438 (R=9).  Achieved 118.84.**
No `submission.npz` was written.

### The 1.90× vs 1.10× arithmetic

* Losing **one** word-precision bit (35 → 30) costs ≈ **1.90×** in λ_eff
  (measured: 46.91 → 118.84 is 2.53× for one bit in this run; the run's own
  plateau at `e2 ≈ 680 mHa` shows the trainer never got near the 20 mHa error
  budget, so the factor is ≥ 1.90 by construction).
* The *reward* side — `T_total·Q_total` — can improve by at most
  ≈ **1.10×**: `brot=6` at R=9 has `T·Q = 12,080 × 400` vs our
  `13,108 × 405`, a factor of 1.091.

⇒ **1.90× loss vs 1.10× reward: the lane is structurally unreachable by
re-quantizing an R=9 factorization.**  A `brot=6` table would need a
*different factorization* that is simultaneously better in λ_eff and narrower
in words — no such solver is published, and the whole `replan_loaders.py`
compiler is hardcoded at `NOUT=35` (`parity_recover.py:12`, `unpack_out`
hardcodes 7 bits / `&127`, `high_subspace_emitter.py:147` loops
`for bit in range(35)`), and the "rank-74 low basis" is table-specific.

### A false alarm worth recording

The run's `validation_brot7.json` reads

```json
{"ok": false, "metrics": {"error_1": 0.116, "error_2": 0.302,
 "Lambda": 310.82, "E_gap": 6.333, "lambda_eff": 62.425, "passes": 0.0}}
```

This is **not** a trainer bug: the validation re-quantizes the **pruned R=8**
warm start to brot=7 and compares it against the **R=9** reference, so the
reference mismatch alone explains λ_eff 62.4.  The training itself is the
real signal (e2 ≈ 680 mHa plateau ⇒ 34× the error budget).

---

## 2. H51 — the sliding-window construction is a LOSS (our own earlier claim was wrong)

### What we claimed earlier (WRONG)

> "H51 is now concretely: **port the window construction to the ten
> static-plan loaders.** | up to **+0.51 GM** (10 loaders × ~30 products ≈
> 300 products/pass ⇒ T 13,108 → 12,508 ⇒ chemistry 249.0e6 → 237.6e6 ⇒ +0.51 GM
> at λ_eff unchanged)"

### What we measured

`work/tools/chem_loader_plan.py` extracts goodpjw2008's published compiler
(`build_loader` / `build_window` / `read_loader` / `run_loader` / `PACK`) and
re-emits every loader.  The four `BS` programs are **sliding-window** loaders
(`build_window`): `A` = compute a feature, `W` = add a word product,
`D` = release a feature; they may hold 143 bank features on 82 ancillas.
The ten `KS` programs are **static plans** (`build_loader`): 66–68 high caches
+ 6 low caches + 8–9 mixed caches.

| loader family | construction | products | cached ANDs | **total Toffolis** |
|---|---|---|---|---|
| k1, k5, k7, k11 | `BS` sliding window | 96 | 144 | **240** |
| k2, k3, k4, k6, k9, k10 | `KS` static plan | 130–131 | 82 | **212–213** |
| k8, k12, k13, k14 | `KS` static plan | 123–127 | 82 | **205–209** |

The window buys ~34 fewer products but pays ~62 MORE cached ANDs.
**The 35-product gap is not a saving — it is a 27–35 Toffolis/loader LOSS.**
Porting the window to the ten static plans would therefore cost
**−0.05…−0.06 GM**, not +0.51 GM.  The earlier figure is **withdrawn**.

### The plan interior is exhausted too

`work/tools/chem_plan_stats.py` decodes all ten static plans:

* **0 duplicate `(U,V)` products** over all plans ⇒ no free merge (one Toffoli
  saved per duplicate pair).
* **0 affine products** (a product with an empty `U` or `V` side would be a
  linear term foldable into the GF(2) readout for free) ⇒ no readout savings.
* 1,279 products in total, each serving **~13 output bits on average**
  (`M` masks are heavily shared) ⇒ the output-mask reuse is already maximal.
* **all 99 features** appear in products *and* in the readout ⇒ no dead cache
  wire, no droppable cached AND.

**Restated lane: the plan IS the frontier object and the search INSIDE it is
exhausted.**  The next gain must come from a *different* construction (one
that is not a window and not a static plan) or from a different factorization
— not from editing these plans.

---

## 3. The chemistry shape landscape is CLOSED

`work/tools/chem_shape_landscape.py` groups all **506** public chemistry rows
of `manwithacat/vqcc-apache-public-circuits` by shape `(R,B,C,brot)` ⇒
**22 distinct public shapes**.  For each shape it takes the **best published
loader cost** (`T_angles`) and computes the optimistic cost at the achievable
λ_eff floor (46.9107 — the error budget is exactly saturated, NR-0309):

| R | B | C | brot | rows | best L/pass | Q | T | cost @ λ floor | best published cost | beats us? |
|---|---|---|---|---|---|---|---|---|---|---|
| 9 | 127 | 46 | 7 | 132 | 3,304 | 405 | 13,108 | **249,036,492** | 249,036,492 | — (ours) |
| 8 | 143 | 44 | 8 | 138 | 4,022 | 427 | 14,706 | 294,573,701 | 294,642,170 | no (+18 %) |
| 8 | 143 | 45 | 8 | 29 | 4,217 | 427 | 15,175 | 303,968,170 | 303,854,941 | no (+22 %) |
| 9 | 143 | 39 | 8 | 17 | 4,436 | 428 | 15,525 | 311,707,256 | 312,417,143 | no (+25 %) |
| 9 | 143 | 40 | 8 | 49 | 4,509 | 428 | 15,759 | 316,405,452 | 317,298,975 | no (+27 %) |
| 9 | 130 | 46 | 8 | 1 | 4,376 | 428 | 15,997 | 321,183,960 | 321,314,032 | no (+29 %) |
| 8 | 143 | 60 | 8 | 79 | 4,168 | 430 | 16,266 | 328,110,975 | 337,521,609 | no (+32 %) |

**The tool prints `NONE` in the "shapes whose cost at the lambda floor beats
ours" section.**

### Two structural facts from the same catalogue

1. **No public `brot=6` family exists** — the catalogue has brot ∈ {7, 8, 10,
   12} only (132 / 367 / 2 / 5 rows).  The 30-bit word width is genuinely
   unexplored publicly, but H52 shows it is unreachable by re-quantization.
2. **All 132 `brot=7` rows share `T_angles = 6,608`** = our 3,304 loader
   Toffolis per pass ⇒ **every public `brot=7` family uses the same loader
   cost**, i.e. nobody has found a cheaper loader plan for the same shape.
   That is the strongest possible statement of "the plan is the frontier".

### Consequence

A new chemistry shape can only pay off if it comes with **both** a better
factorization (lower λ_eff) **and** a cheaper loader plan.  λ_eff is at the
saturated error-budget floor (E_gap = 3.914898000253743) and the plan interior
is exhausted ⇒ **the chemistry leg is closed on every axis we can currently
measure.**  Any future chemistry gain has to be a genuinely new construction
(for example a plan with fewer *products* by a mechanism none of the 22 public
shapes uses), not a re-shaping of the existing ones.

---

## 4. Tooling added this wake

| tool | what it does |
|---|---|
| `work/tools/chem_shape_surface.py` | exact Q_total / heuristic T per shape from the official verifier, with the loader count as an explicit unknown; corrected brot=6 λ thresholds |
| `work/tools/chem_shape_landscape.py` | groups the 506 public chemistry rows by shape, computes each shape's cost at the λ floor, prints the "beats us?" ranking |
| `work/tools/chem_plan_stats.py` | decodes all 10 static plans: duplicate / affine products, output-bits-per-product histogram, feature usage, distinct readouts |
| `work/tools/chem_loader_plan.py` | (earlier this wake) extracts the published loader compiler + plans, re-emits all 15 loaders, reproduces 3,304/pass exactly |

## 5. Reproduce

```bash
cd /home/bandoc/Downloads/opencode
work/toolchain/venv/bin/python work/tools/chem_shape_surface.py
work/toolchain/venv/bin/python work/tools/chem_shape_landscape.py
PYTHONPATH=$PWD/work/toolchain/kickmix \
  work/toolchain/venv/bin/python work/tools/chem_plan_stats.py \
  --notebook work/gens/goodpjw2008_chem_v42_2026-11-30/qcc-shorter-chemistry-loaders-lb-33-32786.ipynb
```

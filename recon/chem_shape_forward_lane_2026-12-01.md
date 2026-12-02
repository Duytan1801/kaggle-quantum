# Chemistry shape lane, second pass — a RIGOROUS rank bound, H55 killed, and the address-count lever (2026-12-01)

**Headline.** The chemistry error obeys a hard spectral bound
`error_2 ≥ tail(R·min(B,C))` where `tail(L) = ‖h − best_rank_L(h)‖_F`. Measured on
the official target:

| rank `L` | `tail(L)` | meaning |
|---|---|---|
| 240 | **42.345 mHa** | shape (6,96,40) — **mathematically impossible** at the 20 mHa budget |
| 276 | **24.890 mHa** | shape (6,127,46) — impossible |
| 290 | **20.000 mHa** | the hard floor `L*` |
| **414** | **3.506 mHa** | our shipped (9,127,46) |

So **H55 (the (6,96,40) shape-forward lane) is KILLED by a proof, in 11 seconds of
CPU, with no GPU run** — it needed 42.35 mHa before any fitting is attempted.

> **⚠ THE TABLE BELOW IS WRONG (falsified 2026-12-01 00:40 UTC).** The loader is
> **not** linear in the address count: every product's value table has GF(2) rank
> ≤ 4, so `products ≥ Σ_o rank_o/4` (109/loader, floor 2,867/pass) and the rank is
> invariant in the bank count. Use the corrected ladder in
> `work/recon/chem_loader_rank_2026-12-01.md` §5 (B=46 ⇒ **+2.750 GM**, not +8.65).
> The `Q` and `heurT` columns below are still exact; only the `L/pass`, cost, GM
> and ΔGM columns are dead.

The same computation exposes a **much better lever**, which is now H56: rank
depends only on `R·min(B,C)` and the parameter count only on `R·B·C`. Holding
`R` and `C` fixed and pruning `B` therefore cuts `heurT` and `Q` with **zero
rank loss**:

| B | addresses | Q | heurT | L/pass | T | chemistry cost | × ours | GM | ΔGM |
|---|---|---|---|---|---|---|---|---|---|
| 143 (T7421 warm) | 1,363 | 423 | 6,971 | 3,695 | 14,361 | 284,966,006 | 1.1443 | 31.86 | −1.46 |
| **127 (shipped)** | **1,219** | **405** | **6,500** | **3,304** | **13,108** | **249,036,492** | **1.0000** | **33.3278** | **0** |
| 112 | 1,084 | 405 | 6,470 | 2,937 | 12,345 | 234,540,098 | 0.9418 | 34.00 | +0.67 |
| 96 | 940 | 405 | 6,024 | 2,547 | 11,117 | 211,211,768 | 0.8481 | 35.21 | +1.88 |
| 64 | 652 | 389 | 5,115 | 1,765 | 8,644 | 157,743,944 | 0.6334 | 38.81 | **+5.48** |
| 48 | 508 | 386 | 4,656 | 1,374 | 7,403 | 134,058,097 | 0.5383 | 40.97 | **+7.64** |
| 46 | 490 | 386 | 4,234 | 1,325 | 6,884 | 124,646,981 | 0.5005 | 41.98 | **+8.65** |

`Q` and `heurT` are exact (official `heuristic_costs`); `L` uses our measured
loader rate 3,304 Toffolis/pass per 1,219 addresses = **2.7104 per address**.
The kernel `badboyhalo1801/qcc-chem-shape-prune-b46-1201` is running the ladder
`112 → 96 → 64 → 48 → 46`.

---

## 1. The bound, and why it is exact

The official chemistry metric is

```
error_2 = ‖ x xᵀ − h ‖_F ,     x ∈ R^{D×(R·C)},   D = n(n+1)/2 = 2,926
```

with `h` the symmetry-shifted two-body target in the triangular metric
(`chemistry.packed_target`; verified symmetric to 0.0e+00, `‖h‖_F = 12.184185`,
one negative eigenvalue at −2.98e−4).

For any DF-THC factor

```
x = [x_1 | … | x_R],    x_r = P_r w_r,
P_r ∈ R^{D×B}  (B chosen leaf projectors),  w_r ∈ R^{B×C}
```

so `rank(x_r) ≤ min(B, C)` and therefore

```
rank(x) ≤ R · min(B, C)          (the SHARP cap)
error_2 ≥ tail(R · min(B,C))     (the SHARP bound)
```

Since `‖x xᵀ − h‖_F ≥ ‖h − best_rank_k(h)‖_F` whenever `rank(x xᵀ) ≤ k`, and
`tail(k)² = Σ_{j>k} λ_j²` over the eigenvalues of `h`, the bound is a **theorem
about the target alone** — no fitting, no choice of `B`, no GPU time can beat it.

*Note on the earlier (looser) statement:* `rank ≤ R·C` is only valid when
`C ≤ B`. When `C > B` the binding cap is `R·B`. The scan below uses the sharp
one.

Tool: `work/tools/chem_rank_bound.py` (11 s; writes
`work/recon/chem_rank_bound.json`).

### Verification against our own tree

Our shipped (9,127,46) has `rank_x = 414` measured (SVD), exactly the cap, and
`tail(414) = 3.506 mHa`. The shipped factor's own error is
**19.997 mHa** (stored continuous `U`,`W`) and **20.0000 mHa** (the 7-bit
angle-word reconstruction) — i.e. the fit sits on the 20 mHa line and wastes a
factor **19.997 / 3.506 = 5.70** of the available rank headroom.

That 5.70 is the reason the *practical* requirement is `tail ≲ 3.5 mHa`, i.e.
`rank ≥ 414` — and it is why the ladder keeps `R·C = 9·46 = 414` constant.

## 2. H55 is killed

H55 proposed the shape (6,96,40): `rank = 6·min(96,40) = 240` ⇒
`tail(240) = 42.345 mHa`, **2.1× the entire error budget**, before any fit.
No amount of GPU time, `brot`, or clever initialisation can rescue it. The
companion point (6,127,46) (`rank = 276`) is also dead at 24.890 mHa.

This is consistent with the measured facts that killed the earlier framing:
the 22 public shapes contain **no** feasible shape cheaper than ours, and the
atlas shows the fit "always sits right on the 20 mHa line" — the budget is
being spent on *rank*, and rank is the scarce resource.

**H55 is closed. Do not re-open the (6,96,40) family.**

## 3. The address-count lever (H56)

Three quantities decouple:

| quantity | depends on |
|---|---|
| rank / error floor | `R · min(B,C)` |
| parameter count (hence `heurT`, `Q`) | `R·B·C` |
| **addresses** (hence the loader `L`) | `76 + R·B` |

Holding `R` and `C` fixed and shrinking `B` leaves the rank **and** the error
floor untouched, reduces `R·B·C` (cheaper state prep), and reduces the address
count linearly. Because `addresses = 76 + R·B = 76 + (R·B·C)/C`, the same
argument says **raising `C` is free**: our (9,127,46) and the T7421 (9,143,46)
differ only in `B`.

Full scan (1,344 → 66,558 shapes, `work/tools/chem_shape_rank_opt.py`,
`work/recon/chem_shape_rank_opt.json`) under the sharp cap:

* cheapest **HARD-feasible** (`tail ≤ 20 mHa`): (7,48,42,6) at 0.4307× — but
  `brot=6` is killed twice by measurement (H52), so not actionable;
* cheapest **PRACTICAL** (`tail ≤ 3.506 mHa`) at **brot=7**: **(9,46,46,7) at
  0.5005×**;
* the whole top-20 is `R ∈ 8..10`, `B ≈ C`, i.e. the `addresses ≈ 76 + rank`
  corner, exactly as the algebra predicts.

## 4. The one real risk: does the fit survive B = 46?

`rank` is fine by construction. What is *not* guaranteed is that the optimiser
reaches 20 mHa with a 46-vector dictionary instead of 127. Two independent
probes:

**(a) Spectral DCT initialiser** (`work/tools/chem_dct_init_probe.py`, CPU,
~8 min). Absolute level is useless as a predictor (the initialiser is 165×
above the trained factor) but the *relative* ordering is clean:

| shape | init E2 / ours | addresses | cost ratio |
|---|---|---|---|
| (9,127,46) control | 1.000× | 1,219 | 1.0000 |
| (9,96,46) | 1.182× | 940 | 0.7711 |
| (9,64,46) | 1.511× | 652 | 0.5349 |
| (9,48,46) | 1.791× | 508 | 0.4167 |
| (6,127,69) | **0.990×** | 838 | 0.6874 |

So dictionary shrinkage costs only ~1.2× per halving of `B` in the initialiser —
mild. (The `(6,127,69)` row is the *other* free lunch: identical rank 414,
identical 52,578 parameters, marginally better init, 31 % fewer addresses ⇒
0.8401× ⇒ +1.99 GM. It needs a group re-split rather than a prune, so it is the
follow-up, not this kernel.)

**(b) The published prune ladder.** leotang09's `recipe.json` documents exactly
this operation: the (9,143,46) continuous fit at **11.33 mHa** → pruned to 132 →
**12.426 mHa** → pruned to 130 → **12.562 mHa**. Pruning `B` 143→130 costs
**+1.23 mHa**, and that is the only published measurement of the lever. It
supports the direction; it does not reach `B=46`.

**Smoke test (local, measured):** `c1d_final.npz` is *not* the 11.33 mHa
continuous fit — it is the **rounded/refit** table at **19.267 mHa**
(`physical_error` on the stored `U`,`W`). Raw Schur pruning of it is
destructive and the numbers are the ladder's starting points, not results:

```
(9,143,46) 19.27 mHa → prune 120: 312.07 mHa → prune 64: 1,761.4 → prune 46: 2,691.6
```

`curriculum.run` trains after every prune (60 % L-BFGS, 40 % full-H
Gauss–Newton, plus a deep retry below 25 mHa), so 2,692 → 20 is a **135×
recovery** the optimiser must supply. That is the experiment.

## 5. The second dependency: the loader must be re-planned

The +8.65 GM figure uses **our** loader rate (2.7104 Toffolis/address). The
ViberTeam kit's own compiler emits **8,250 Toffolis/pass for 940 addresses =
8.777/address**, 3.2× worse. If a new table cannot be re-planned at our rate:

| B | our rate | ViberTeam rate |
|---|---|---|
| 64 | +5.48 GM | **−2.06 GM** |
| 48 | +7.64 GM | +0.18 GM |
| 46 | +8.65 GM | +0.81 GM |

So **the loader re-plan is worth 4.6–7.8 GM on its own** and is the single most
important engineering dependency of this lane. Our compiler is
address-count-hardcoded:

* `work/chem/syed_src/rebuild.py::complete()` asserts
  `words.shape == (1220, 75)` and pads to `1,232 = 77×16`;
* `compiler/parity_recover.py` has `NOUT=35`;
* `compiler/high_subspace_emitter.py` loops `for bit in range(35)`.

A 490-row table pads to `496 = 31×16` and needs **9** selection bits (vs 11),
which also frees one more cache wire. That is a contained change — but it is a
change, and it should be built *while* the GPU fit runs, because the fit's
result is worthless without it.

## 6. Pre-registered criteria (set before the kernel finishes)

Kernel `badboyhalo1801/qcc-chem-shape-prune-b46-1201`, ladder `112 → 96 → 64 →
48 → 46`, `total_seconds=18000`, `stage_seconds=1500`, brot ladder `(8,7)`.

* **SUCCESS (promote to BUILD)** — any stage reaches
  `error_1 ≤ 0.020 ∧ error_2 ≤ 0.020 ∧ Lambda > 49 ∧ E_gap > 3.914898` (the
  verifier's own `passes_accuracy`) **and** the emitted family passes the
  unchanged official verifier. The measured cost is then
  `λ_eff · (2L + heurT) · Q` with `L` from the compile report.
* **PARTIAL** — the ladder stops at `B = 64` or `96`: adopt the best passing
  stage (+1.9…+5.5 GM) and re-run the ladder from there with a longer budget.
* **KILL** — if the fit cannot get `(9,96,46)` below 20 mHa, the address lever
  is dead for `C = 46`; the remaining option is the `(6,127,69)` same-parameter
  re-split (+1.99 GM at zero rank/parameter risk).
* **Independent of the fit:** if the loader cannot be re-planned below
  ~2.71 Toffolis/address at 490 addresses, the win shrinks to +0.81 GM.

## 7. Reproduce

```bash
cd /home/bandoc/Downloads/opencode
# 1. the bound (11 s)
PYTHONPATH=work/toolchain/verifiers work/toolchain/venv/bin/python work/tools/chem_rank_bound.py
# 2. the shape scan under the sharp cap
work/toolchain/venv/bin/python work/tools/chem_shape_rank_opt.py
# 3. the dictionary-size probe (~8 min)
work/toolchain/venv/bin/python work/tools/chem_dct_init_probe.py
# 4. the GPU ladder
python3 work/tools/build_shape_fit_kernel.py --id qcc-chem-shape-prune-b46-1201 \
    --title "QCC Chem Shape Prune b46 1201" --shapes 112 96 64 48 46 \
    --total-seconds 18000 --stage-seconds 1500
python3 work/tools/nb_lint.py /tmp/opencode/shapefit/kernel/shape_fit.ipynb
kaggle kernels push -p /tmp/opencode/shapefit/kernel
```

## 8. Provenance

* Shape-parameterised fit machinery: **ViberTeam / anazemcev**,
  `vqcc-viberteam-verified-circuits` (Apache-2.0) —
  harvested to `work/gens/anazemcev_viberteam_r6_2026-12-01/`. Used unmodified
  except `curriculum.run`'s beta ladder `(10,9) → (8,7)`, because our tree uses
  7-bit words.
* Warm-start factor: **leotang09 / T7421**, `vqcc-t7421-eligible-generators`
  (Apache-2.0), `chem/c1d_final.npz` (9,143,46). Harvested to
  `work/gens/leotang09_t7421_generators_2026-11-25/`.
* Official cost model and verifier: unmodified competition `verifiers/dfthcsos`.

---

# CORRECTION (2026-12-01 ~00:40 UTC) — the loader is NOT linear in the address count

**§3 and §5 of this note are WRONG.** The claim that the ANGLE loader scales with
`76 + R·B` at 2.7104 Toffolis/address is falsified by a GF(2) rank theorem, so
every "+8.65 GM" and "+1.99 GM" figure in this file is superseded. Full proof and
measurements: **`work/recon/chem_loader_rank_2026-12-01.md`**;
tool `work/tools/chem_loader_rank_bound.py` → `work/recon/chem_loader_rank.json`.

* Every loader product's value table `M[bank, low]` has **GF(2) rank ≤ 4**
  (two bank outer products + two mixed + one low outer product), so
  `products ≥ Σ_o rank_o / 4`, and `L ≥ 15·(82 + Σ_o rank_o/4)` for any plan.
* Measured: `Σ_o rank_o` = 413…480 per loader on our shipped table ⇒
  `products ≥ 109`, floor **2,867/pass** (we ship 3,304 with ~136 products).
* **Rank is invariant in the bank count:** 77 banks → 6,547; 31 banks → 6,499
  (−0.73 %); 16 banks → 6,173. Deleting addresses buys **zero** products.
* Therefore the whole address-count lever is `2·(3,304−2,867) = 874` of
  T = 13,108 = **6.7 % ⇒ +0.9 GM**, and only for a plan at the bound. The
  (6,127,69) re-split is worth **+0.03 GM** (Q 404 vs 405, identical params).
* **The real lever is `heurT` + `Q`** at unchanged loader cost: (9,46,46) has
  T 13,108 → 10,842 (`heurT` 6,500 → 4,234) and Q 405 → 386 ⇒ **0.7883× =
  +2.750 GM**. At the rank floor 2,867 it is +3.775. Break-even loader cost is
  **L_crit = 4,760/pass**, so the 490-address table only has to *match* our rate.
* `work/tools/chem_loader_scaling.py` is **retired**: its greedy over
  single-feature-pair ANDs cannot represent the real plan and stalls at a
  6,748-bit residual on every address count.

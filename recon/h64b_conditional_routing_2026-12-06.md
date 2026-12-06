# H64b — conditional routing: target search over our own DQI netlist (2026-12-06)

**Mandate:** bounded research only. No circuits modified, nothing submitted. Question: does any 70-term/84-term product block in the editable Tony Li generator implement `U_b = R_b^{-1} K R_b` (a *branch-dependent* multiply-accumulate whose branch is a conjugation), so that Gu et al.'s factor-2 routing lemma (`T_naive(n)=3n²+17n−2 → /2`) could halve its Toffoli count? Separately: price a hypothetical −6,300 Toffoli DQI cut in GM.

## 0. Anti-rediscovery check (done first)

`work/LIT_CACHE.md` row 35 (line 65) gives 2610.22367 (Gu et al.) verdict **WATCH** with the mechanism already recorded: conditional routing ⇒ factor-2 on branch-dependent multiply-accumulate; our `extract`/`middle` stages merely *hypothesised* to have that shape; paper **not re-read**. `work/recon/lit_dqi_gate_reduction_2026-12-01.md:155-195` was read for the recorded numbers only (§3: routing lemma, 12-bit product = 42 T, extract ≈ 1,117 product-equivalents). The target search below is over **our own source**, not the paper.

## 1. What the editable generator actually contains

Source root: `work/gens/tonylica_task_generators_2026-11-30/extracted/dqi/`.

### 1a. The product emitter — `arithmetic.py:19-45` (exact lines)

`product_term(stream, lhs, rhs, outputs)` (lines 19–34):

- `a = min(lhs)`; if `a ∈ rhs` it rewrites `rhs ^= lhs − {a}`; `b = min(rhs − {a})`; `target = min(outputs)`.
- `basis = [(source, a) for source in sorted(lhs − {a})] + [(source, b) for source in sorted(rhs − {b})] + [(target, dest) for dest in sorted(outputs − {target})]` (lines 28–30).
- Emits `CX` setup (line 31–32), then exactly **one** `CCX q{a} q{b} q{target}` (line 33), then the reverse setup (line 34).

This is `S^{-1} · CCX · S` where `S` is a **compile-time-fixed CX basis change**. There is no branch index `b` (qubit or classical bit) anywhere in the function: the only index is the row number of the input-form table, and every row is emitted **unconditionally**. This is a single uncontrolled multiply-add over GF(2^12) — i.e. the lemma's *endpoint*, not its starting point.

`emit_product` (lines 37–45) reads the wiring JSON, checks `set(inputs) & set(outputs) == ∅`, zips `input_forms` rows against `output_forms` rows with `strict=True`, and calls `product_term` once per row. Multi-output rows fold all destination parities into the same single CCX via the `CX(target,dest)` entries in `basis` — already maximal sharing per product.

### 1b. The 70/84-term formulas — `stages.json` + wiring JSON

`stages.json` lines 22/28 (field 1), 46/52 (field 2), 76/82 (field 3), 100/106 (field 4) point at `d16/field_{1..4}_wiring_{84,70}.json`; `build.py:38-47` dispatches each to `emit_product`. Representable sizes:

| table | rows (products) |
|---|---:|
| `d16/inputs_84.tsv` | 84 |
| `d16/inputs_70.tsv` | 70 |
| `d16/outputs_70.tsv` / `field_{1..4}_outputs_84.tsv` | 70 / 84 each |

⇒ **154 products per field site × 4 = 616 product terms = 616 unconditional CCX** from the generated formulas. Each wiring JSON lists disjoint `input_wires`/`output_wires` and a hex-mask TSV; e.g. `field_1_wiring_84.json:2-5` has inputs `[0,3,4,…,70]`, outputs `[1,2,23,…,896]`, forms `inputs_84.tsv` / `field_1_outputs_84.tsv`. The masks (`e65f8b619 8f7619992`, …) are static GF(2) linear forms; nothing in them depends on a runtime branch.

The native D16 blocks add 42/96/54/42 CCX (`field_{1..4}_between_products.kmx.xz`) with **zero conditional CCX**; entry/exit blocks contain none.

### 1c. Full netlist census (decompressed KMX + generated products)

| stage | CCX instructions | of which `if b…` (classical) | coherent-branch products |
|---|---:|---:|---:|
| `quantum_decoder_to_field_1.kmx.xz` | 90,670 | 0 | 0 |
| `field_1_to_field_2.kmx.xz` | 2,893 | 0 | 0 |
| `field_2_to_root_1330_phase.kmx.xz` | 73,010 | 0 | 0 |
| `field_3_to_field_4.kmx.xz` | 13,766 | 19 | 0 |
| `decoder_return.kmx.xz` | 107,422 | 377 | 0 |
| D16 between-products (4 sites) | 234 | 0 | 0 |
| generated 84+70 products ×4 | 616 | 0 | 0 |
| **total** | **288,611** | **396 (0.137 %)** | **0** |

Sample of the main multiply-add streams (`quantum_decoder_to_field_1`, `field_2_to_root_1330_phase`, `field_1_to_field_2`): all `CCX qa qb qc` with **no** condition suffix, preceded/followed by CX basis changes — same `S^{-1} CCX S` shape as `arithmetic.py`. (README line 15 quotes 318,972 static "Toffoli-like" gates; the verifier's mean is 316,131.2215625 — the CCX census above is the raw `CCX` opcode count, the accounting difference is not branch structure.)

### 1d. What the `if b…` gates actually are

All condition bits in these files are **classical bits created by HMR measurement** (`HMR q… b…`): HMR counts per stage — `decoder_return` 19,645; `field_2_to_root_1330_phase` 43,745; `quantum_decoder_to_field_1` 12,016; `field_3_to_field_4` 1,561; `field_1_to_field_2` 271; D16 between blocks 12/36/0/12. `selector.py:23-52` likewise emits `BIT_STORE0/1`, `BIT_INVERT … if b…`, `PUSH_CONDITION if b…` on classical bits; the odd-even sort (`selector.py:115-142`) is a classical comparator network.

The 396 conditional CCX are spread over 22 distinct classical bits (`decoder_return`: b49140 ×87, b49187 ×126, b49272 ×26, …; `field_3_to_field_4`: b49773 ×10, b51164 ×9). There is **no negative/complementary condition** (`if !b…`) anywhere, and no pair of complementary branch unitaries. Example (`decoder_return.kmx.xz` around line 2,471,281):

```
CZ q289 q587 if b49140
CX q302 q557
CX q36 q580
CX q586 q580
CCX q730 q580 q302 if b49140      ← one extra product on ONE HMR outcome
...
CCX q730 q580 q557                  ← interleaved unconditional products
```

This is a **classically-controlled phase/product correction** (feedforward after measurement), not two coherent branch copies of a multiply-accumulate. Each shot executes exactly one classical outcome's gates; there is no superposition over branches to route, and no duplicated coherent work to halve.

## 2. Verdict on H64b's premise

**NO — the routing lemma cannot be applied to any block in this generator.** Precise structural reason:

1. Every GF(2^12) product in the 84/70-term formulas and in the decoder multiply-add streams is an **unconditional XOR product** implemented as `S^{-1} CCX S` with a **single, statically determined basis change `S`**. Gu's lemma requires a family `R_b` indexed by a *branch variable b* with ≥2 distinct values, naively implemented as separately controlled multiply-adds; here the cardinality of `{R_b}` is **1**, so the circuit is already at the lemma's one-uncontrolled-multiply-add optimum. Projected Toffoli saving from routing: **0**.
2. The only branch-like controls in the file are **classical HMR outcomes** (`if bNNNNN`), resolved before the gates execute. They are not coherent branch registers; routing them would require un-measuring (re-coherifying) 19,645/43,745/12,016 HMR events and their measurement records — a whole decoder architecture change with history-stack overhead, not a local rewrite of a product block. No local gate-count saving is claimable.
3. The "300 branch-dependent products" premise is falsified by the census: 288,611 CCX instructions exist, **396 (0.14 %)** are conditionally fired and none is a coherent branch conjugation; the hypothetical pool of 300 routable products does not exist.
4. Hanlon's razor alternative — even if the 396 classical conditional CCX were counted as "branch-dependent" and halved (an unjustified operation), the upper bound would be **198 Toffoli ≈ +0.0070 GM**, not 6,300 T / +0.226 GM.

**Minimal rewrite:** none exists. A literal rewrite of `product_term` would have to introduce a branch qubit and a family `R_b` that the mask tables do not contain; there is nothing to conjugate. Recommendation: close H64b as **structurally inapplicable**, with the numeric reason above (0 routable products vs the required ≥300). Keep the paper's other numeric mechanisms (BM locator 140k T, divstep branch decoding — prime-field only) in WATCH as already recorded; no further paper read needed.

## 3. Score value of a *hypothetical* 6,300-Toffoli DQI cut (for calibration only)

Authoritative constants from `work/trees/v163/RECEIPT.json` (board score 33.62270, `RESEARCH_STATE.md:3051-3053`):

- `REF_dqi = 24,439,463,583,672.93`; `R = 1.1912604648115832` (0-error draw); `Q = 900`; `T0 = 316,131.2215625`.
- `cost_dqi = R·Q²·T0 = 1.1912604648115832 × 810,000 × 316,131.2215625 = 305,041,647,011.3978` — exactly the receipt's DQI `score`.
- Other legs frozen: `ratio_invsqrt = 34.539342932441315`, `ratio_chem = 13.735758104439599`; `GM = (ratio_invsqrt · ratio_chem · (REF_dqi/cost_dqi))^{1/3}` (`CALIBRATION.md:17-24`).

With `T1 = T0 − 6,300 = 309,831.2215625`:

| quantity | before | after (hypothetical) |
|---|---:|---:|
| `cost_dqi = R·Q²·T` | 305,041,647,011.3978 | **298,962,644,859.4643** |
| `ratio_dqi = REF/cost` | 80.11844881876 | **81.74755** |
| GM (exact receipt legs) | 33.62273821627287 | **33.84910182396419** |

- **ΔGM = +0.22636360769** (exact receipt legs); anchored to the displayed board score 33.62270, **ΔGM = +0.22636335** ⇒ **33.84906**.
- Marginal rate at this operating point: one DQI Toffoli = `GM/(3T) = +3.54523×10⁻⁵ GM`; 6,300 T × that ≈ +0.223 (nonlinear exact recomputation gives +0.22636).
- Cross-check: even this full hypothetical cut lands at 33.84906, **still 0.31348 GM below #4 (34.16254)** — so it would not by itself close the public gap. Since the routable-product count is actually **0**, the real H64b GM value is **0.00000**.

## 4. Bottom line

- Literature mechanism: already priced in `LIT_CACHE` row 35 as WATCH — no re-read performed, no new literature claim.
- Netlist search: **negative with numbers** — 616 generated + 234 native D16 products and ~287k decoder products are unconditional GF(2) multiply-adds `S^{-1} CCX S` with one static `S`; 0 branch-dependent conjugations; 396 classically-conditioned CCX are HMR feedforward corrections, not coherent branches.
- Toffoli saving achievable by conditional routing on this tree: **0**. Projected GM from H64b: **+0.00000**. Hypothetical 6,300-T cut would be **+0.2263636 GM**, recorded purely as the calibration price.
- No circuits or files other than this report were modified; no submission made.

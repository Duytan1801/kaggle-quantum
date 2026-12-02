# RECON — literature & feasibility: cutting the T-count of the 33 generic rotations (invsqrt leg)

**Date:** 2026-11-29 · **Scope:** rotation-level T-count reduction for the 37-qubit `invsqrt` leg
(current public frontier `work/trees/v153/invsqrt.kmb`, sha `b08370f2…`, verifier score **60,769.33**,
37 q, 36,785 ops, 33 generic rotations).
**Method:** arXiv MCP (LaTeX-section + full-text tools), LangSearch/web, plus exact local
re-simulation of the official verifier's phase model on the full legal domain
(x = 1 … 3,133,452) with the `kickmix` engine.

---

## 0. TL;DR — the answer before the details

1. **The binding constraint is the verifier's price schedule, not the synthesis algorithm.**
   A generic `Z_POW` is charged `0.56·log2(1/eps) + 5.3` T *regardless of its angle*
   (`work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py:148-149`, docstring `:31-38`),
   so the only three levers are **(i) reduce `n_rot`**, **(ii) increase `min_margin`**, and
   **(iii) turn one generic rotation into a Clifford/T-angle one (free / 1 T)**.
   Everything else in the literature (exact synthesis, GridSynth, phase kickback, catalysis)
   only matters *through* those three levers.

2. **The literature technique that matches the problem is Dyadic Phase Fixing (DPF) /
   phase kickback** — arXiv:**2606.05397** (Kalloor, Weiden, Younis, Kubiatowicz, Iancu),
   *Multi-Qubit Dyadic Phase Fixing for Fault-Tolerant Quantum Compilation*.
   DPF greedily snaps `Rz(φ)` to multiples of `2π/2^k` and re-synthesises them *exactly* by
   phase kickback, keeping an HS-distance error budget (§3.1, read in full).

3. **DPF does not transfer to our angles, and I measured why.** Our 33 rotations are exact
   dyadics at Clifford-hierarchy **levels 120–128** (reduced denominators 2^119 … 2^127, odd
   numerators — computed exactly, table in §5). DPF's phase kickback needs `k ≈ level`:
   a `k`-qubit phase-gradient register plus `k-2` adder scratch qubits = **2k−2 ancillas**, with
   adder T-count ≈ **4k** (2606.05397 §2.1, citing Gidney arXiv:1709.06648).
   ⇒ **238–254 extra qubits and ≈ 480–512 T per rotation**, against a 37-qubit circuit whose
   whole rotation block is 945.67 T. Dead.

4. **The only DPF-flavoured edit that fits our budget is snapping one rotation onto the free
   lattice (Clifford/T angle), and I measured it failing.**
   Cheapest candidate: **KMX line 8804** (op-seq 8779, q31, level 127), distance
   **2.5995e-11 half-turns**;
   the error budget is `min_margin` = 53,936,454 units of 2^-64 turns = **5.8478e-12
   half-turns** ⇒ the snap is **4.445× over budget** in isolation.
   Full-domain re-simulation of the snapped circuit: **1,512 violating x**, `min_margin`
   **−185,823,147** units, worst `|err|/tol` **1.295138 at x = 3,054,803 ⇒ FAIL**.
   A single-knob compensation (the one clean-linear dial angle, KMX line 8441) reduces violations
   1,512 → 925 but still **FAILS** (min_margin stays −185,823,125).

5. **Bottom line: no literature technique changes what we build next.** The whole rotation
   block is 8,747 cost units (14.4 % of the leg); the *entire* lane is worth at most
   **+0.13 GM** (margin ceiling) or **+0.049 GM per rotation removed**, against **+0.30 GM**
   for one fewer qubit (37 → 36 q). The only work item worth a bounded slot is the
   **carry-aware, branch-explicit joint refit (H54)** of the 33 dial angles, which is the
   only formulation in which a snap could ever be absorbed.

---

## 1. COMPETITION TOLERANCE SEMANTICS — exact, with file/line evidence

Source of truth: `/home/bandoc/Downloads/opencode/work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py`
(sha `ddef520d…`, per `work/recon/invsqrt_phase_source.md:22`).

### 1.1 What is checked

* `:15-20` — for every `x ∈ [1, max_x]` and every shot, the tracked phase `theta` (in turns) must
  satisfy `|theta − beta/sqrt(x)| ≤ tol(x) (mod 1)`, with `tol(x) = 2^-24·beta/sqrt(x)`.
  "Phases are compared in 64-bit fixed point (units of 2^-64 turns): rounding the tracked phase
  and the target moves the pass/fail boundary by less than 2^-63 turns, a negligible fraction of
  `tol(max_x)`."
* `:22-27` — every `x` is run `shots_per_x` times (64 by default; **200M shots for the benchmark
  instance**), and the repeated shots probe the *seeded* outcomes of measurement-based
  uncomputation (`HMR`, `R`); those outcomes are seeded with the **SHA-256 of the circuit's
  `.kmb` bytes** (merged with `--salt` when given). ⇒ **any byte change reshuffles the outcome
  stream**; see §1.5 for why the *phase error* nevertheless does not move (H26 §1).
* `:11-13` — `x` must be a distinct-qubit register, restored; all other qubits are scratch and
  must return to |0>; no other registers allowed.

### 1.2 The numbers are computed exactly (no floats in the comparison)

* `:117-131` `reference_values()` — with `r = floor(2^65·|beta|/sqrt(x)) = isqrt(floor(2^130·beta²/x))`:
  `target = round_to_nearest(r)` (uint64 units of 2^-64 turns, mod 1 turn) and
  `tol = min(r >> 25, 1<<63)` — i.e. the tolerance is **floored and capped at 1/2 turn**.
* `:134-137` `half_turns_to_units()` — a KMX `Z_POW` exponent (half turns) is converted to
  `2^-64`-turn units by `(((n<<64)//d + 1) >> 1) & MASK64` (round to nearest, mod 1 turn).
* `:140-145` `z_pow_class()` — the price class of a `Z_POW`:
  `clifford` if `half_turns % 1/2 == 0`; `t` if `half_turns % 1/4 == 0`; otherwise **`rotation`**.
  (So the *free/T lattice* in half-turn units is the multiples of **1/4** = multiples of 1/8 turn.)
* `:148-149` `rotation_t_count(eps) = 0.56·log2(1/eps) + 5.3`  (T per generic rotation).

### 1.3 The pass/fail test and the margin

* `:284-288` — `theta` (uint64) minus `target` (uint64) is viewed as `int64` ⇒ the signed error
  in (−1/2, 1/2] turns; `used = |error|`.
* `:289-293` — **fail** if `used > allowed` for any shot of any `x`
  (`AssertionError: x=…: phase error … exceeds tolerance …`).
* `:294-296` — `ratio = used/allowed`; `min_margin = min(min_margin, allowed − used)`
  **in units of 2^-64 turns**.
* `:313-314` — `min_margin` is the min over **all chunks × all shots × all x**;
  `worst` is the max of `(|error|/tol(x), −x)`.

### 1.4 The cost model — the whole reason this recon exists

* `:316-324`:
  ```python
  eps     = math.pi * min_margin / 2**64 / n_rot      # n_rot = generic rotations per shot
  if n_rot and not eps > 0: raise AssertionError('No tolerance left for rotation synthesis error.')
  t_count = t_base + n_rot * rotation_t_count(eps)
  toffolis = toffoli_count + t_count / 4              # T_PER_TOFFOLI = 4  (:65)
  ```
  and `:325-341` reports `score = circuit.num_qubits * toffolis` (`:327`), plus
  `rotation_eps`, `rotation_count`, `worst_error_over_tolerance`, `worst_x`.
* `:29-41` (docstring) states the same accounting, and that the synthesis error is *not*
  simulated: "the worst case `n_rot * 2 eps` must fit in the tolerance left over by the
  simulated error, `2π·min_x(tol(x) − |error(x)|)` radians".

**⇒ The price of a generic rotation depends only on `min_margin` and `n_rot` — never on the
angle.** Any "use a better synthesis algorithm" idea is therefore worthless *inside* the
submission: the verifier charges the mixed-fallback rate (arXiv:2203.10064) no matter how the
rotation is actually realised, **unless** the rotation is emitted as a Clifford/T-angle `Z_POW`
(class `clifford`/`t`, priced 0 T / 1 T) or as an explicit T sequence (priced by the actual T
count).

### 1.5 Local numbers for the current frontier (reproduced exactly)

Measured with the bit-exact re-implementation of the verifier's phase model
(`work/tools/kmxsim.py`, `work/tools/invsqrt_errprofile.py`, full domain, 1 shot per x):

| quantity | value | where |
|---|---|---|
| `min_margin` | **53,936,454** units of 2^-64 turn (= 2.923901e-12 turns) | reproduced; equals the verifier's value |
| `eps` | **2.783547e-13** | `π·min_margin/2^64/33` |
| rotation price | **28.6566 T** each | `0.56·log2(1/eps)+5.3` |
| rotation block | 33 × 28.6566 = **945.67 T** = 236.42 Toffoli-eq = **8,747.4 cost units (14.39 %)** | `work/recon/invsqrt_phase_source.md:157-161` |
| worst ratio | **0.998987518 at x = 426** | matches the published `worst_error_over_tolerance` (`invsqrt_phase_source.md:159`) |
| score | 37 × 1642.4144 = **60,769.33** | `invsqrt_phase_source.md:157` |

**Outcome-independence (why local simulation is trustworthy):** H26 (`work/recon/invsqrt_refit_2026-11-21.md:25-36`)
proved the signed phase error is *bit-identical* across four independent outcome streams
(forces all-0/all-1 included), because the outcome-dependent part of the circuit lives entirely
in the 17 free Clifford/T rotations. Hence a 1-shot-per-x profile reproduces the verifier's
`min_margin` and worst ratio exactly, and a *byte-level angle edit* does not reshuffle the error
profile. (The seed still changes; only the official verifier can certify a candidate file.)

---

## 2. PAPER / RESOURCE TABLE

| # | resource | what I actually read | the claim that matters here | verdict for our leg |
|---|---|---|---|---|
| 1 | **arXiv:2606.05397** — *Multi-Qubit Dyadic Phase Fixing for Fault-Tolerant Quantum Compilation* (Kalloor, Weiden, Younis, Kubiatowicz, Iancu; 2026-06-03) | LaTeX outline (19 sections) + §1, §2, §2.1, §3, §3.1, §3.2, §4–§6 read in full; §8 excerpt via full-text search; abstract | §2.1: phase kickback needs a `k`-qubit phase-gradient state + `k−2` adder scratch = **2k−2 ancillas**, adder T-count ≈ **4k** (cites Gidney, arXiv:1709.06648); for a *generic* angle you must pick `k` so the dyadic snap is within `eps`, i.e. **large `k` ⇒ expensive adder**. §3.1: DPF greedily snaps `Rz(φ)` to the nearest multiple of `m·θ`, re-synthesises the remaining angles numerically (BQSKit-FT), and accepts the fix only if the HS distance stays under `eps/B`; **`k_max ≥ 4` is required for any gain** (`k = 3` ↔ `T`). §3.2: a decision matrix over (register size `k`, number of fixed `Rz`, per-gate error) chooses `k_reg`, falling back to gridsynth when nothing wins. Abstract/§1: **up to 70 % T-count reduction vs gridsynth**, up to 60 % vs Repeat-Until-Success. | **Conceptually the right technique** (it is exactly "snap a rotation to a free/dyadic angle"), but our angles need `k ≈ 120–128` ⇒ 238–254 ancillas and ≈500 T each. **Not applicable as implemented.** Its *idea* (snap + global error budget) survives as our only cheap lever. |
| 2 | **arXiv:2604.21333** — *pygridsynth: A fast numerical tool for ancilla-free Clifford+T synthesis* (Yamamoto, Yoshioka; 2026-04-23) | outline (42 sections) + abstract + §2.2.1 verbatim + §3.4/§5.5/§6.1 read earlier in this recon | §2.2.1: GridSynth-style synthesis of a `Z`-rotation to tolerance `eps` has **T-count `3·log2(1/eps) + o(log(1/eps))`** ("near-optimal", within an additive constant of optimal). Abstract: for `n ≥ 3` qubits the partial-decomposition trick gives `(21/8·4^n − 9/2·2^n + 9)·log2(1/eps)+o(log)`; the mixed-synthesis workflow empirically improves the error from `eps` to `eps²/(2n)`. | **Offline tool only.** At our `eps = 2.78e-13`, `3·log2(1/eps) ≈ 125 T` per rotation vs the verifier's 28.66 T charge ⇒ expanding a rotation into explicit Clifford+T in the submission costs **+96 T each** (+33·96/4·37 ≈ +29,400 cost units): catastrophic. Keep the `Z_POW` form. PyPI `pygridsynth` 2.0.0 (2026-01-09), MIT, pure-python wheel 55,830 B, `requires-python >=3.10`, deps `mpmath>=1.3, setuptools, matplotlib, numpy, scipy, cvxpy, numba`; CLI `pygridsynth <theta> <epsilon> [--dps …]`; library `from pygridsynth.gridsynth import gridsynth_gates` (source: `https://pypi.org/pypi/pygridsynth/json`). |
| 3 | **arXiv:1212.6253** — *Efficient Clifford+T approximation of single-qubit operators* (Selinger; 2012-12-26, v2) | abstract + §2, §3, §4.1, §4.2, §7.3 passages via full-text search (PDF not read end-to-end) | abstract: for a **z-rotation** the algorithm gives **T-count `K + 4·log2(1/eps)`, `K ≈ 10`**, and there is a **worst-case lower bound `K + 4·log2(1/eps)` with `K = −9`**; for general `SU(2)`, `K + 12·log2(1/eps)`. §3: exact Clifford+T synthesis ⟺ all entries lie in the ring `D[ω] = Z[1/√2, i]` (Kliuchnikov–Maslov–Mosca). | **Two consequences.** (a) *Exact* synthesis of our level-120…128 rotations is **impossible** — `e^{iπ·m/2^t}` with `t ≥ 3` is not in `D[ω]`. (b) The best *classical* ancilla-free rate is `3–4 T per bit`, i.e. **5–7× worse** than the verifier's 0.56/bit charge — confirming the verifier's price is already aggressive, not a loophole to exploit. |
| 4 | **arXiv:2510.07627** — *Asymptotic Gate Count Bounds for Ancilla-Free Single-Qubit Synthesis with Arithmetic Gates* (Sano, Morisaki, Akibue; 2025-10-08) | abstract + §1, §3, §4.1, §5.2 passages via full-text search (PDF not read end-to-end) | For Haar-a.e. `U`, the minimal `G`-count is **exactly `3·log_p(1/eps)`** (necessity *and* sufficiency), and **probabilistic (mixed-channel) synthesis improves the leading constant to `3/2`**; for unitaries whose ratio of matrix elements lies in a specified number field, `4·log_p(1/eps)` is necessary (leading constant 2 with probabilistic synthesis); and there exist unitaries for which the rate does not converge. | **Bounds the ceiling of "better synthesis".** The `3/2` probabilistic constant is the only documented route below GridSynth's 3 — and it lives in the *mixed/probabilistic* channel model (cf. the mixed fallback of arXiv:2203.10064, which is exactly what the verifier prices). It cannot be used *inside* the submission (the verifier charges the mixed-fallback rate anyway), so it changes nothing. |
| 5 | **arXiv:2203.10064** — *Shorter quantum circuits via single-qubit gate approximation* (Kliuchnikov, Lauter, Minko, Paetznick, Petit; Quantum 7, 1208 (2023)) | abstract + §3 "Summary of main results" tables + §4.2 table (PDF not read end-to-end) | abstract: over the **Clifford+√T** gate set, mixed-fallback approximations give **non-Clifford count `0.23·log2(1/eps) + 2.13`** and **T-count `0.56·log2(1/eps) + 5.3`** for diamond-norm accuracy `eps`; §3 tables repeat `0.56·log2(1/eps)+5.32` for Clifford+√T (mixed fallback) and `0.53…`/`0.57…` for Clifford+T variants. | **This is the literal source of the verifier's price** (quoted in the verifier docstring `:31-34`). ⇒ The charge is already the state of the art for a *generic* rotation; the only way to pay less is to change the *class* of the angle (Clifford/T ⇒ 0/1 T) or to emit fewer generic rotations. |
| 6 | **arXiv:1206.5236** — Kliuchnikov–Maslov–Mosca, *Fast and efficient exact synthesis of single qubit unitaries generated by Clifford and T gates* (2012) | abstract only | exact Clifford+T synthesis ⟺ entries in `Z[1/√2, i]`; optimality guarantee on #H and #T. | Ring argument ⇒ our angles are **not** exactly synthesizable (§3, row 3). Dead for us. |
| 7 | **arXiv:1212.0506** — Giles–Selinger, *Exact synthesis of multiqubit Clifford+T circuits* (2012) | abstract only | with local ancillas, exact Clifford+T ⟺ entries in `Z[1/√2,i]`; **one ancilla always suffices**. | Same ring obstruction (our angles' entries are not in the ring); and an ancilla does not change the *angle class* the verifier prices. Dead. |
| 8 | **arXiv:1403.2975** — Ross–Selinger, *Optimal ancilla-free Clifford+T approximation of z-rotations* (2014) | abstract only | near-optimal ancilla-free synthesis of a z-rotation with **T-count `3·log2(1/eps) + O(log log(1/eps))`** (requires a factoring oracle for exact optimality). | The 3/bit barrier for ancilla-free synthesis; the verifier's 0.56/bit (mixed fallback) is already better. Dead. |
| 9 | **arXiv:1501.04944** — Forest–Gosset–Kliuchnikov–McKinnon, *Exact synthesis of single-qubit unitaries over Clifford-cyclotomic gate sets* (2015) | abstract only | for the "Clifford-cyclotomic" set (Clifford + `Rz(π/n)`), exact synthesis uses the minimum number of `π/n` rotations; the ring characterisation `Z[e^{iπ/n}, 1/2]` holds for a handful of small `n` and **fails for 100 % of positive even `n`** beyond them. | Generalisation of the ring obstruction: `n = 2^127` is hopeless. Dead. |
| 10 | **arXiv:2005.05581** — Mooney–Hill–Hollenberg, *Cost-optimal single-qubit gate synthesis in the Clifford hierarchy* (2020) | abstract only | cost-optimal sequences over Clifford+T *and higher-order Clifford-hierarchy* z-rotations; using a **Z-rotation catalyst circuit** to reduce costs lowers the average sequence cost by up to 54 ± 3 % (magic-state-distillation accounting: 33 ± 2 %). | A *physical* cost model for fault-tolerant circuits, not a change to the `.kmb` gate set that the verifier prices. Inapplicable to the submission; relevant only as background for the 36-qubit architecture work. |
| 11 | **arXiv:1010.0104** — Campbell, *Catalysis and activation of magic states in fault tolerant architectures* (2010) | abstract only | catalysis/activation protocols to produce magic states more cheaply. | Magic-state *preparation* economics — orthogonal to the verifier's logical T-count. Dead for this lane. |
| 12 | **arXiv:1303.3066** — Jones, *Distillation protocols for Fourier states in quantum computing* (2013) | abstract only | the `n`-qubit Fourier state is prepared with error `O(2^-n)` at `O(n log n)` Toffolis; "phase kickback … could be the current lowest-overhead method for generating arbitrary phase rotations". | The *state-preparation* half of phase kickback; again `n ≈ level ≈ 128` ⇒ 128-qubit Fourier state + `O(n log n)` Toffolis. Dead at our granularity (consistent with row 1's 2k−2 ancillas). |
| 13 | **arXiv:1709.06648** — Gidney, *Halving the cost of quantum addition* (2017) | abstract only | `n`-bit adder T-count improved from `8n+O(1)` to **`4n+O(1)`** ("temporary logical-AND"). | The adder that DPF's phase kickback uses ⇒ the `≈4k` T term (2606.05397 §2.1). Quantifies why kickback is hopeless for level-120+ angles. |
| 14 | **arXiv:2606.27358** — Xu & Wang, *Cultivating logical catalysts for fault-tolerant dyadic phase rotations* (2026-06-25) | abstract only | a **reusable logical catalyst** implements **exact** fine dyadic `Z^{2^-b}` by phase kickback; the catalyst is an eigenstate of a high-period Clifford circuit `U` with a direct construction on **`O(2^b)` logical qubits**; demo: catalyst for `√T = Z^{1/8}` with a nine-qubit brickwork `U`, `controlled-U` = 8 controlled-CNOTs; cultivation is a *surface-code* protocol (distance-3 rotated blocks, logical leakage ~1e-6 at p = 1e-3, ~7 expected attempts). | The only route to *exact* fine dyadic phases — but `O(2^b)` logical qubits (`b ≈ 127` ⇒ astronomically many) and it is a **physical cultivation protocol**, not a logical-circuit change the verifier could price. Dead for the `.kmb` submission. |
| 15 | PyPI `pygridsynth` 2.0.0 — `https://pypi.org/pypi/pygridsynth/json` | full JSON | package facts quoted in row 2. | Offline certifier only. |

**Accessibility note.** Full LaTeX/HTML source was retrieved for 2606.05397, 2604.21333, 1212.6253,
2510.07627 and 2203.10064 through the arXiv MCP (`download_paper` + `list_paper_latex_sections` +
`get_paper_latex_section` + `search_paper_text`). For 1212.6253, 2510.07627 and 2203.10064 I read
the abstract plus targeted full-text passages (§-indexed), **not** every section end-to-end; the
other rows are **abstract/metadata only** (no full-text access was attempted beyond the
abstract). Every numeric claim above is one I read in the text or abstract, not from memory.

---

## 3. WHAT WE WOULD ACTUALLY DO (ranked, implementable)

The verifier gives us exactly three levers (§1.4): fewer generic rotations, a bigger margin, or a
rotation whose *angle class* is Clifford/T. Everything is ranked by expected GM.

### Rank 1 — Carry-aware, **branch-explicit** joint refit of the 33 dial angles (H54)
**Why:** this is the only formulation in which *any* rotation-level win can exist, and it is the
one place where the literature's "snap to a dyadic multiple with a global error budget" (2606.05397
§3.1) can be instantiated inside our cost model. It has two sub-goals:
(a) raise `min_margin` ⇒ cheaper rotations; (b) absorb **one** snap ⇒ `n_rot` 33 → 32.

**What is already measured (this is the key structural fact):**
`work/tools/invsqrt_dial_model.py` measures, over the **full domain**, the exact response of the
tracked phase to a `δ = 2^-40` perturbation of each of the 33 angles
(`/tmp/opencode/dialmodel/dial_model.log`, `dial_model.npz`):

* **32 of 33 angles are pinned at branch thresholds**: their response is
  `{0, −2^63 + O(δ/2)}` — i.e. *any* perturbation (even `δ = 2^-60`) flips a **half turn** on a
  subset of x. These angles are **not** smoothly tunable; they are branch selectors.
* **Exactly one angle (KMX line 8441, op-seq 8416, q19, k = 1, level 120) has a clean linear
  response**: `{0, +δ/2 turns}` on a fixed indicator set `I1` of **1,566,836** x's, with no branch
  flip at any scale down to `δ = 2^-60` (`/tmp/opencode/dial_probe.json`).

So the refit is **not** the smooth Chebyshev LP that H26 ran (and that H26 proved is already
minimax-optimal in the *old* indicator basis, `work/recon/invsqrt_refit_2026-11-21.md:38-47`):
it is a **combinatorial branch-selection problem** over the 32 thresholded angles, with one
continuous knob (the line-8441 angle).

**Concrete next actions (bounded):**
1. Split the measured response table into *branch offsets* (the `−2^63` half-turn part) and
   *linear coefficients* (`±1/2`), and rebuild `work/tools/invsqrt_dial_lp.py` on that split.
   The current LP **fails outright**: HiGHS returns `"(HiGHS Status 2: Model error)"`
   (`/tmp/opencode/diallp/lp.json`) because the coefficients mix `2^63`-scale constants with
   `δ/2`-scale slopes; the fix is to work in **integer units of 2^-64 turns** and to treat each
   thresholded angle as a **binary variable** (branch up / branch down) rather than a continuous
   `δ`.
2. Maximise `min_x (tol(x) − |e(x)|)` over the branch vector (and over the continuous knob
   `δ` on the line-8441 angle), with the snap of the line-8804 rotation optionally forced.
3. Success criterion (hard): a rebuilt `.kmb` whose full-domain profile has **0 violating x** and
   `min_margin ≥ 53,936,454` units, then confirmed with the official verifier.

**Value:** (a) alone is capped by `min_margin ≤ tol(max_x) = 6.21e8` units ⇒ ≤ 16.98× ⇒ price
28.66 → 26.37 T ⇒ ≈ −698 cost units ⇒ **≤ +0.13 GM** (same ceiling H26 derived,
`invsqrt_refit_2026-11-21.md:55-68`). (b) alone is worth **+0.049 GM** (below). Both together
cannot exceed +0.13 GM.
**Cost:** hours, all tools local. **Risk:** the branch structure may make (a) infeasible.

### Rank 2 — The one *legal-looking* snap, treated as a constrained problem (not an isolated edit)
**Why:** it is the only edit that changes `n_rot`, i.e. the only edit that changes the *shape* of
the cost formula (fewer rotations ⇒ bigger `eps` ⇒ cheaper each). It is also the exact analogue
of DPF's "fix one angle to a dyadic multiple" step (2606.05397 §3.1) — the difference is that
DPF's budget is an HS distance on a *whole* circuit, while ours is a per-x phase-error budget.

**Measured state (full domain, exact Fractions, 1 shot/x):**

| edit | worst `|err|/tol` | at x | `min_margin` (units) | violating x | verdict |
|---|---|---|---|---|---|
| baseline | 0.998987518 | 426 | **+53,936,454** | 0 | PASS |
| KMX line 8804 (op-seq 8779, q31, level 127) → `0.0` (Clifford), snap `2.5995e-11` half-turns | 1.295138 | 3,054,803 | **−185,823,147** | **1,512** | **FAIL** |
| KMX line 9061 (op-seq 9033, q25, level 128) → `0.0`, snap `5.5411e-11` | 1.711381 | 2,970,725 | −457,142,812 | 129,784 | FAIL |
| KMX line 8680 (op-seq 8655, q31, level 127) → `0.0`, snap `1.1623e-10` | 2.618132 | 3,054,803 | −1,018,097,017 | 1,015,920 | FAIL |
| line-8804 snap **+** one-knob compensation `δ(line 8441) = −0.25·d` | 1.287267 | 2,889,151 | −185,823,125 | 925 | FAIL |
| line-8804 snap **+** one-knob compensation `δ(line 8441) = −0.5·d` | 1.287267 | 2,889,151 | −185,823,125 | 803 | FAIL |
| line-8804 snap **+** one-knob compensation `δ(line 8441) = −1.0·d` | 1.287267 | 2,889,151 | −185,823,125 | 1,303 | FAIL |
| line-8804 snap **+** one-knob compensation `δ(line 8441) = +1.0·d` | 1.676263 | 3,054,803 | −425,582,748 | 43,216 | FAIL |

Arithmetic that explains the table: the snap shifts the phase by `d/2 = 1.2997e-11` turns =
`2.3976e8` units of 2^-64 turn at every x where that rotation fires (its indicator set has
**1,569,284** x's), while the budget is only `5.3936e7` units ⇒ **4.445× over**. A single
continuous knob cannot repair it: `I1` (1,566,836 x's) is *not* a superset of the damaged set
(`|A \ I1| = 784,381`), so the knob necessarily injects an equal-and-opposite error elsewhere.

**⇒ Rule: never snap an angle in isolation.** A snap is admissible only if a *joint* re-selection
of the other 32 threshold branches restores `min_margin ≥ 53,936,454` with 0 violations.
**Value if it works:** `n_rot` 33 → 32 ⇒ score 60,769.33 → **60,496.90**
(−272.4 cost units) ⇒ **+0.049 GM** at GM 33.075 (`dGM = GM/3 · Δcost/cost`, `work/GOALS.md:41-42`).

### Rank 3 — pygridsynth / GridSynth as an **offline certifier only**
**Why:** it is the right tool to answer "is this candidate angle within the allowed synthesis
error of an explicitly synthesised circuit?" and to produce an independent certificate of the
`eps` budget for a candidate file. It must **never** be used to expand rotations inside the
submission: `3·log2(1/eps) ≈ 125 T` per rotation vs the 28.66 T the verifier charges for the
`Z_POW` form (2604.21333 §2.2.1 vs 2203.10064). Installable with `pip install pygridsynth`
(MIT, Python ≥ 3.10). **Value:** 0 score, but it makes the "exactness" of any candidate
defensible; it also lets us *prove* the claim "the snapped angle is not exactly Clifford+T
synthesisable" from Selinger's ring argument.

### Rank 4 — Do **not** re-open the rest of the rotation lane
The entire rotation block is 8,747 cost units (14.4 % of the leg). Realistic ceiling of the whole
lane ≈ **+0.13 GM**; per-rotation ceiling ≈ **+0.049 GM**. The 37 → 36 qubit move is worth
**+0.30 GM** (`work/GOALS.md:131,158`) and is the only *architectural* prize in this leg.
**Recommendation: keep the rotation lane at "one bounded experiment" (Rank 1/2) and put the
remaining slots into the architecture work.**

---

## 4. DEAD ENDS / "DOES NOT APPLY" (with the evidence)

| # | idea | why it dies | evidence |
|---|---|---|---|
| D1 | **DPF / phase kickback for our rotations** | our angles are level 120–128 ⇒ `k ≈ 128` ⇒ **2k−2 = 238–254 ancillas** and adder T ≈ **4k ≈ 512** per rotation, vs 37 q and 28.66 T/rotation | 2606.05397 §2.1; measured levels (table §5); arXiv:1709.06648 (4n adder) |
| D2 | **Catalysed exact dyadic rotations (Xu & Wang)** | needs `O(2^b)` logical qubits (`b ≈ 127`) and is a surface-code *cultivation* protocol, not a logical-circuit edit the verifier prices | arXiv:2606.27358 (abstract) |
| D3 | **Exact Clifford+T synthesis of our angles** | `e^{iπ·m/2^t}`, `t ≥ 3`, is not in `D[ω] = Z[1/√2, i]` ⇒ no exact Clifford+T circuit exists (ancillas do not help) | arXiv:1212.6253 §3; arXiv:1206.5236; arXiv:1212.0506; arXiv:1501.04944 |
| D4 | **Better ancilla-free synthesis (GridSynth / pygridsynth / Ross–Selinger / probabilistic)** | best known ancilla-free rate is `3·log2(1/eps)` (or `3/2` with probabilistic mixing); the verifier already charges `0.56·log2(1/eps)+5.3` T, i.e. **5.4× cheaper** than GridSynth; expanding a rotation in-submission costs +96 T each | arXiv:2604.21333 §2.2.1; arXiv:1403.2975; arXiv:2510.07627; arXiv:2203.10064 |
| D5 | **Merge two generic rotations on the same qubit** | **0 mergeable pairs**: every same-qubit pair is separated by **4–29 non-commuting ops** (CX-into-target / X / H / HMR), so the two phases cannot be added; blocked gaps: q18 10, q19 17, q25 1, q31 1 | `work/tools/invsqrt_zpow_merge.py` run on `work/trees/v153/invsqrt.kmb` (34,903 parsed ops, 33 generic rotations, q18:11, q19:18, q25:2, q31:2); `/tmp/opencode/litrecon/merge_v153.json` |
| D6 | **Drop one generic rotation** | the 33 indicators are linearly independent (Gram eigenvalues 12.87 … 1.48e-4, rank 33); dropping one gives LP min-margin **−1.45e11** (negative) | `work/recon/invsqrt_refit_2026-11-21.md:69-81` |
| D7 | **Add a generic rotation** | price 7.24 Toffoli-eq/rotation (≈268 cost units) vs margin gain ×1.33 at best; break-even needs ×2.96 ⇒ +273.7 cost units **worse** after 1 rotation | `work/recon/invsqrt_refit_2026-11-21.md:83-98` |
| D8 | **Smooth Chebyshev refit of the 33 angles (H26) / basis probe (H25)** | in the *old* indicator basis the current angles are already minimax-optimal (LP 36,584,657.8 vs current 36,584,657) and the margin ceiling is +0.13 GM; the x-register basis buys ×1.082 where ×2.96 is needed | `work/recon/invsqrt_refit_2026-11-21.md:38-47,55-68`; `work/recon/invsqrt_basis_probe_2026-11-21.md` |
| D9 | **H53 zero-response probe** | measured at the wrong scale/field: the dial angles respond at `δ = 2^-40` with branch flips, not at `2^-60`; replaced by the H54 model | `work/tools/invsqrt_dial_model.py:1-14`; `/tmp/opencode/dialmodel.log` |
| D10 | **Isolated snap of one rotation to a free lattice point** | **measured FAIL**: 4.445× over budget; 1,512 violating x; `min_margin` −185,823,147 | this document §3 Rank 2 table |
| D11 | **Snap + single-knob compensation (line-8441 angle)** | **measured FAIL**: best variant 803–925 violating x, `min_margin` still −185,823,125; `I1` does not cover the damaged set (`|A \ I1| = 784,381`) | this document §3 Rank 2 table |
| D12 | **Exact "phase-kickback-free" T-count accounting tricks** | the verifier prices by *angle class* only (`z_pow_class`, `:140-145`); there is no "hierarchy-aware" discount, so a level-4 angle is charged the generic price and a level-128 angle cannot be made cheap | `verify_submission_invsqrt.py:140-149` |
| D13 | **Exploiting the salt/shot randomness** | the phase error is outcome-independent (H26 §1), so no shot-stream manipulation can buy margin; and the seed is the SHA-256 of the `.kmb` bytes, so any edit changes it (but not the error profile) | `work/recon/invsqrt_refit_2026-11-21.md:25-36`; verifier `:22-27` |

---

## 5. THE 33 GENERIC ROTATIONS — exact facts (and the formatting rule)

Computed exactly with `Fraction` from the KMX of `work/trees/v153/invsqrt.kmb`
(KMX text dump `/tmp/opencode/litrecon/v153.kmx`, 36,808 lines = 23 header lines + 36,785 ops;
54 `Z_POW` total, of which **33 are generic**, on q18/q19/q25/q31 only; all **unconditional**).

*Indexing convention:* **KMX line** = 1-based line number in the text dump (grep-able);
**op-seq** = 0-based index in the parsed operation list *excluding* the 1,882 `POP_CONDITION`
lines (the numbering used by `work/tools/invsqrt_zpow_merge.py`).

* All 33 angles are **exact dyadic** numbers: reduced denominators `2^119 … 2^127`, odd numerators
  ⇒ Clifford-hierarchy **levels 120–128**. (The KMX prints them as 128-digit decimals because
  `1/2^127` needs 127 decimal digits.)
* The *free* lattice (multiples of 1/4 half-turns = multiples of 1/8 turn) is nearest to angle
  `2` for 32 of them (snap target `0.0`, class `clifford`) and to `1.75` (class `t`) for the
  KMX line 8923 rotation.
* The cheapest possible snap costs **2.5995e-11 half-turns** = **2.398e8** units of 2^-64 turn,
  i.e. **4.445×** the entire error budget (5.3936e7 units).

| k | KMX line | op-seq | qubit | hierarchy level | exact denominator | distance to nearest free lattice (half-turns) | in 2^-64-turn units | snap target |
|---|---|---|---|---|---|---|---|---|
| 16 | 8804 | 8779 | q31 | 127 | 2^126 | 2.5995e-11 | 2.398e+08 | `0.0` (clifford) |
| 27 | 9061 | 9033 | q25 | 128 | 2^127 | 5.5411e-11 | 5.111e+08 | `0.0` (clifford) |
| 10 | 8680 | 8655 | q31 | 127 | 2^126 | 1.1623e-10 | 1.072e+09 | `0.0` (clifford) |
| 0 | 8435 | 8410 | q25 | 128 | 2^127 | 2.4171e-10 | 2.229e+09 | `0.0` (clifford) |
| 17 | 8811 | 8786 | q19 | 126 | 2^125 | 4.6542e-10 | 4.293e+09 | `0.0` (clifford) |
| 28 | 9068 | 9040 | q19 | 127 | 2^126 | 9.2880e-10 | 8.567e+09 | `0.0` (clifford) |
| 11 | 8687 | 8662 | q19 | 128 | 2^127 | 1.8631e-09 | 1.718e+10 | `0.0` (clifford) |
| 1 | 8441 | 8416 | q19 | 120 | 2^119 | 3.7256e-09 | 3.436e+10 | `0.0` (clifford) |
| 18 | 8835 | 8810 | q19 | 128 | 2^127 | 7.4508e-09 | 6.872e+10 | `0.0` (clifford) |
| 29 | 9090 | 9062 | q19 | 128 | 2^127 | 1.4905e-08 | 1.375e+11 | `0.0` (clifford) |
| 13 | 8717 | 8692 | q18 | 127 | 2^126 | 2.9803e-08 | 2.749e+11 | `0.0` (clifford) |
| 3 | 8470 | 8445 | q18 | 127 | 2^126 | 5.9604e-08 | 5.498e+11 | `0.0` (clifford) |
| 19 | 8840 | 8815 | q18 | 128 | 2^127 | 1.1921e-07 | 1.100e+12 | `0.0` (clifford) |
| 30 | 9095 | 9067 | q18 | 128 | 2^127 | 2.3842e-07 | 2.199e+12 | `0.0` (clifford) |
| 12 | 8704 | 8679 | q19 | 128 | 2^127 | 4.7684e-07 | 4.398e+12 | `0.0` (clifford) |
| 2 | 8457 | 8432 | q19 | 126 | 2^125 | 9.5367e-07 | 8.796e+12 | `0.0` (clifford) |
| 20 | 8878 | 8853 | q19 | 126 | 2^125 | 1.9073e-06 | 1.759e+13 | `0.0` (clifford) |
| 31 | 9136 | 9108 | q19 | 128 | 2^127 | 3.8147e-06 | 3.518e+13 | `0.0` (clifford) |
| 15 | 8749 | 8724 | q18 | 127 | 2^126 | 7.6294e-06 | 7.037e+13 | `0.0` (clifford) |
| 5 | 8502 | 8477 | q18 | 125 | 2^124 | 1.5259e-05 | 1.407e+14 | `0.0` (clifford) |
| 21 | 8884 | 8859 | q18 | 127 | 2^126 | 3.0518e-05 | 2.815e+14 | `0.0` (clifford) |
| 32 | 9141 | 9113 | q18 | 127 | 2^126 | 6.1035e-05 | 5.629e+14 | `0.0` (clifford) |
| 14 | 8736 | 8711 | q19 | 128 | 2^127 | 1.2207e-04 | 1.126e+15 | `0.0` (clifford) |
| 4 | 8489 | 8464 | q19 | 128 | 2^127 | 2.4414e-04 | 2.252e+15 | `0.0` (clifford) |
| 24 | 8950 | 8925 | q19 | 128 | 2^127 | 4.8828e-04 | 4.504e+15 | `0.0` (clifford) |
| 25 | 9028 | 9000 | q19 | 127 | 2^126 | 9.7656e-04 | 9.007e+15 | `0.0` (clifford) |
| 9 | 8663 | 8638 | q18 | 128 | 2^127 | 1.9531e-03 | 1.801e+16 | `0.0` (clifford) |
| 7 | 8531 | 8506 | q18 | 128 | 2^127 | 3.9063e-03 | 3.603e+16 | `0.0` (clifford) |
| 23 | 8935 | 8910 | q19 | 128 | 2^127 | 7.8125e-03 | 7.206e+16 | `0.0` (clifford) |
| 26 | 9036 | 9008 | q18 | 128 | 2^127 | 1.5625e-02 | 1.441e+17 | `0.0` (clifford) |
| 8 | 8654 | 8629 | q19 | 126 | 2^125 | 3.1250e-02 | 2.882e+17 | `0.0` (clifford) |
| 6 | 8522 | 8497 | q19 | 128 | 2^127 | 6.2500e-02 | 5.765e+17 | `0.0` (clifford) |
| 22 | 8923 | 8898 | q19 | 128 | 2^127 | 1.2500e-01 | 1.153e+18 | `1.75` (t) |

### 5.1 Formatting rule for any angle edit (important)

* **Never format an angle through a float.** `work/tools/invsqrt_dial_model.py:65-66` uses
  `f'{float(a):.40f}'`, which throws away the dyadic structure (a float64 carries only 53 bits,
  so the angle is perturbed by ~1e-16 half-turns ≈ 5.5e-17 turns and stops being an exact
  dyadic). For edits to the *submission*, parse with `Fraction`, add/subtract exactly, and write
  the **exact decimal expansion** (for a dyadic `n/2^t` this is `n·5^t / 10^t`).
* Verified locally (`/tmp/opencode/litrecon/angle_fmt_test.py`): `kickmix` parses a 129-digit
  decimal **exactly** and round-trips it bit-for-bit; it requires a decimal point
  (`Z_POW q0 2.0` is accepted and printed back as `0.0`, i.e. the exponent is reduced mod 1 turn).
* The verifier converts the exponent with `half_turns_to_units` (`:134-137`), i.e. it reads the
  KMX number as **half turns**.

---

## 6. REPRODUCIBILITY — every number above, and how to re-run it

Assets copied next to this file: `lit_rotation_tcount_2026-11-29_assets/`

| artifact | what it produced |
|---|---|
| `snap_probe.py` / `snap_probe.json` | the 33-rotation lattice table, the baseline profile, and the three isolated-snap FAILs (§3 Rank 2) |
| `comp_probe.py` / `comp_probe.json` | the single-knob compensation sweep (7 magnitudes × 2 signs) and the `I1` / damaged-set overlap analysis |
| `angle_fmt_test.py` | proof that kickmix round-trips exact long decimals and reduces the exponent mod 1 turn |
| `angle_arith.py`, `emit_table2.py`, `emit_numbers.py`, `rot_indices.py` / `rot_indices.json` | exact dyadic decomposition, hierarchy levels, canonical op indices, cost arithmetic (`cost_from()` in `work/tools/invsqrt_dial_lp.py:41-48`) |
| `merge_v153.json` | output of `work/tools/invsqrt_zpow_merge.py` on the current frontier (0 mergeable pairs) |
| `v153.kmx` | text dump of the current frontier `work/trees/v153/invsqrt.kmb` |

Commands (engine: `/home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python`, CPython 3.13 + numpy;
the scripts read the KMX from `/tmp/opencode/litrecon/v153.kmx`, a copy of which is in the assets folder):

```bash
cd /tmp/opencode/litrecon          # or: work/recon/lit_rotation_tcount_2026-11-29_assets
PYTHONPATH=/home/bandoc/Downloads/opencode/work/toolchain/kickmix \
  /home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python snap_probe.py   # ~50 s
PYTHONPATH=/home/bandoc/Downloads/opencode/work/toolchain/kickmix \
  /home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python comp_probe.py   # ~2.5 min
```

Pre-existing local tools reused: `work/tools/kmxsim.py` (bit-sliced full-domain simulator),
`work/tools/invsqrt_errprofile.py` (per-x error profile), `work/tools/invsqrt_dial_model.py`
(H54 response model), `work/tools/invsqrt_dial_lp.py` (H54 LP — currently failing, see Rank 1),
`work/tools/invsqrt_dial_sens.py`, `work/tools/invsqrt_dial_probe.py`,
`work/tools/invsqrt_zpow_merge.py` (merge analysis), `work/tools/rot_hier_probe.py`
(hierarchy pricing probe).

**Caveat (honest limits of this recon):** all local numbers come from my own bit-exact
re-implementation of the verifier's *phase* model on the full legal domain with 1 shot per x
(verified to reproduce the verifier's `min_margin` 53,936,454 and its published worst ratio
0.9989875177643798 at x = 426). Per H26 the phase error is outcome-independent, so this is a
faithful proxy — but **only the official verifier can certify a candidate file**
(`work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py`), and any byte change also
changes the SHA-256 seed (`:22-27`).

---

## 7. THE ONE-PARAGRAPH ANSWER

The literature's best-matching technique is **Dyadic Phase Fixing / phase kickback
(arXiv:2606.05397)** — snap `Rz` angles to dyadic multiples and realise them *exactly* by
phase kickback under a global error budget. For our leg it is **inapplicable as implemented**
(our angles are level 120–128 ⇒ 2k−2 ≈ 250 ancillas and ≈500 T per rotation, arXiv:2606.05397
§2.1) and **inapplicable as a free lunch** (the cheapest snap is 4.445× over our error budget and
was measured to FAIL on 1,512 of 3,133,452 x values). The technique is therefore **approximate,
not exact**, and the only admissible instantiation is a **joint, branch-aware refit** of the 33
dial angles that re-selects the threshold branches while one rotation is snapped to a Clifford
angle (worth ≤ +0.049 GM; the whole rotation lane ≤ +0.13 GM). It **does not change what we
build next**: the 37 → 36-qubit architecture remains the lever (+0.30 GM), and rotation-level
work stays a single bounded experiment.

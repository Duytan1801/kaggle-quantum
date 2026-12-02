# DQI cost model + board-draw calibration — 2026-11-29

**Status: CONFIRMED (arithmetic exact). This file is the canonical reference; do not
re-derive it.**

## 1. The DQI score formula

`work/toolchain/verifiers/dqi/verify_submission_dqi.py:415-420`

```python
rep_factor = repetition_overhead(eps_plus)
toffolis   = sum(r[2] for r in results) / num_shots      # MEAN EXECUTED toffoli_like
num_qubits = circuit.num_qubits
...
'score': rep_factor * (num_qubits ** 2) * toffolis,
```

**DQI cost = `rep_factor x Q^2 x mean_executed_toffoli`.**

Three consequences:

* **`Q^2` is a squared lever.** One fewer qubit at Q=900 is worth **+0.0247 GM**
  (matches `work/GOALS.md`). 900 -> 889 qubits = **+0.27 GM**; 900 -> 800 = **+2.8 GM**.
* **Toffoli is a linear lever**: +3.5e-5 GM per Toffoli removed (316,113 Toffoli).
* **`rep_factor` is a discrete step function of the observed error count** — see below.

## 2. `repetition_overhead` and the Clopper-Pearson bound

`verify_submission_dqi.py:130-171`

```
R(eps) = ln(2) / -ln(1/2 + 2*sqrt(eps))          for 0 <= eps < 1/16
R(0)   = 1.0
eps_plus = one-sided Clopper-Pearson upper bound on eps at confidence 1-2^log2_delta
DEFAULT_LOG2_DELTA = -128   ->  delta = 2^-128
DEFAULT_NUM_SHOTS  = 102400  (400 * 256)
```

Verified numerically against the verifier's own code (exact bisection on the binomial tail):

| failed shots `k` | `eps_plus` | `rep_factor` |
|---|---|---|
| 0 | 8.6580587e-04 | **1.1912604648115832** |
| 1 | 9.1041976e-04 | 1.1967314991687559 |
| 2 | 9.4881557e-04 | 1.2013880602795501 |
| 3 | 9.8390910e-04 | 1.2055843238398525 |

**The floor is `rep_factor = 1.19126` even with ZERO failures** — the 2^-128 confidence
bound over 102,400 shots contributes `eps_plus = 8.658e-4` by itself.

## 3. THE BIG CALIBRATION WIN — the "+0.05095 GM board correction" is SOLVED

We had been modelling the board as having an unexplained **+0.05095 GM** "DQI board
draw" correction over the local default-salt GM (seen twice: v153 and v154).

It is **not** mysterious. It is exactly the **k=0 vs k=1 Clopper-Pearson step**:

| quantity | value |
|---|---|
| v154 local default-salt DQI score | 306,435,642,981.16 (= 1.196731 x 810000 x 316124.05028) |
| v154 local GM | 33.25972372224263 |
| v154 board GM | 33.31068 |
| board-implied DQI score | 305,031,503,633.74 |
| **board-implied rep_factor** | **1.191247875364641** |
| **predicted rep_factor if board had k=0** | **1.1912604648115832** |
| difference | 1.26e-5 (pure rounding of the stored `305,031.4e6` figure) |

**=> The board's DQI draw for `b183c793` had ZERO failed shots; our local default salt
had exactly one.** The GM gap `(1.196731/1.191260)^(1/3)` = +0.05084 GM reproduces the
observed +0.05095 GM.

### Why the board differs from our local default salt

`verify_submission_dqi.py:300-304`

```python
def _initial_seed(circuit_hash: str, salt: str) -> int:
    if not salt:
        return int(circuit_hash, 16)
    return int(hashlib.sha256(f'{circuit_hash}{salt}'.encode('utf-8')).hexdigest(), 16)
```

* The RNG seed depends on the **circuit hash** AND the salt.
* **Default salt is empty** -> seed = `int(circuit_hash,16)`. We can regenerate the exact
  official shots locally with **no secret inputs**.
* The board uses a **different (unknown) salt**, so its shot stream differs -> a
  different number of failures -> a different rep_factor.
* **Consequence: every distinct DQI byte string is a fresh "lottery ticket"** on the
  board's salt. Nothing about the bytes determines the draw; only the decoder's true
  failure probability does.

### The DQI leg's board score is therefore a random variable

The per-shot failure probability is ~1e-5 (1 failure in 102,400 shots), so the board's
failure count is approximately Poisson(mean ~1):

| failure rate | mean k | E[rep_factor] | GM vs current E |
|---|---|---|---|
| 1e-5 (current) | 1.0 | ~1.1958 | 0 |
| 1e-6 | 0.1 | ~1.19164 | +0.0388 GM |
| 0 (exact decoder) | 0 | 1.191260 | **+0.0423 GM** |

...**plus the elimination of a +-0.05 GM one-shot variance on the DQI leg**, which today
is the single largest source of noise in our board score.

**=> H55 (NEW): make the DQI decoder fail ZERO shots.**  Pre-registered success
criterion: rebuilt DQI scores `value_errors=0, phase_errors=0` on the official verifier
over 102,400 shots.  Pre-registered kill criterion: the failure is inherent to the
algebra (the error pattern is outside the decodable set), so no circuit change can fix
it -> then record the +0.0423 GM as a lottery EV we cannot control, and move on.

## 4. The protocol (what the decoder must do)

`verify_submission_dqi.py:236-260` (`sample_shots`), spec at `:52-58` and `:74-77`:

* `m = 4095` physical positions, `n = 70` syndrome bits, `degree = 12` (GF(2^12),
  modulus 0x1053), `r = 2016`, `max_errors = n//2 = 35`.
* A shot picks an error **weight** `k` from `optimal_dqi_weights(...)**2` (principal
  eigenvector of the 36x36 DQI tridiagonal matrix, arXiv:2408.08292 Lemma 9.2), then
  `k` distinct positions `pos` and `k` nonzero magnitudes `vals`.
* Syndrome: `s_i = sum_j vals_j * alpha^(i*pos_j)`, i = 1..70 — i.e. the evaluation of
  the **sparse polynomial** `P(x) = sum_j vals_j x^(pos_j)` at 70 points `alpha^i`.
  This is **sparse polynomial interpolation / Reed-Solomon decoding**; the natural
  classical algorithm is **Berlekamp-Massey**.
* The circuit must (a) recover the error support+values from the 70 syndromes,
  (b) apply the phase correction, and (c) **restore the syndrome register exactly**
  and leave no ancilla junk:
  `val_err = reg_diff.any(axis=0) | junk.any(axis=0)` (`:389`).

**Measured weight distribution** (computed locally from the verifier's own function):

```
mean weight 31.0467
k=30: p=1.4176e-1   k=31: p=1.7583e-1   k=32: p=1.8394e-1
k=33: p=1.5395e-1   k=34: p=9.1992e-2   k=35: p=2.7666e-2
```

A weight-tail explanation is **RULED OUT**: the decoder handles weight 35 in ~2.77% of
shots (2,833 per 102,400), so a weight-only weakness would fail ~2,833 shots, not 1.
**The failure is a rare degenerate pattern (~1e-5 per shot).**

## 5. We HAVE the generator (Apache-2.0, Copyright 2026 Syed Asad Ali)

Harvested at
`work/gens/q2026_v154/dqi/repo/experiments/dqi/iterations/541_dqi_public_821bf8d1_base/builder/dqi_source/src/`

```
controller_work/gen_dqi.py                       entry point
controller_work/night_c27/build_candidate.py      the builder
controller_work/night_c27/synthesis/fixed_pipeline.py
controller_work/night_c27/synthesis/{projective_finish,fused_crt_synthesis,
    quadratic_phase_scan,additive_fft_phase_scan,public_geometry}.py
controller_work/night_c27/arithmetic/{c27_paths,gf24_arithmetic,raw_query_extractor,
    phase_inverse12}.py
controller_work/night_c27/controller/{rolling_tail,rolling_tail_conditional,
    scalar_seed}.py
controller_work/night_c27/census/{census.cpp,reference.py,validate.py,prepare_config.py,
    report.py,AMENDMENT_V1.md}      <- 500M-draw failure-probability census (NEVER RUN)
controller_work/night_c27/mask_gauge/mask_gauge_blocked.py
controller_work/research_audit/even_forney_classical.py
controller_work/night_root/extension24_tensor.py
pro1_controller_bundle/1_task/official/kickmix.so
pro1_controller_bundle/1_task/tools/rare_cases.py
```

**It runs locally.** Verified 2026-11-29 with a 120-position engineering scan:

```bash
cd $D/controller_work/night_c27
PYTHONPATH=$D/pro1_controller_bundle/1_task/official:\
$D/controller_work/night_c27/synthesis:\
$D/controller_work/night_c27/arithmetic:\
$D/controller_work/night_c27/controller \
  work/toolchain/venv/bin/python -B build_candidate.py \
  --output /tmp/opencode/dqitest/dqi.kmb --log-directory /tmp/opencode/dqitest/logs \
  --engineering-scan-positions 120 --conditional-flag-phases
```

Observed: builds fine, ~20 s for the prefix stages, **`allocated_Q` = 865-866 even at only
120 physical positions** (full build = 900).  => **Q is set by the fixed decoder
overhead, not by the 4095 positions.**  That is where the `Q^2` lever lives.

### The known weak points (from the generator's own docs)

`controller_work/night_c27/census/AMENDMENT_V1.md`:

* "A zero N mod q_i or D mod q_i is a **finite failure**. At the first such failure,
  record the index and kind and stop this active recurrence; **there is no unjustified
  continuation through a pole**."  (the Euclidean recurrence over GF(2^12) can hit a pole)
* "The native full-35 core **rejects** a nonconstant gcd, a degree drop > 2,
  simultaneous drop-2 starts {17,15}, or simultaneous drop-2 starts {14,12}."
* The failure census was **planned but never executed** (`runs/` contains only
  `validate10000/config/config.json`).  So the failure probability was never certified.

`pro1_controller_bundle/1_task/tools/rare_cases.py`:

* "This is a targeted finite test corpus, **not a proof of full decoder exactness**. In
  particular, early retained-node poles do not replace tests of late PCC reconstruction
  or **the separate final-pole reconstruction approximation**."

=> The **final-pole reconstruction approximation** is the prime suspect for the ~1e-5
residual failure rate.

`controller_work/after_v3/` contains many hard-coded rare-case auditors
(`check_paired_phase_rare27.py`, `check_rare27_preimage.py`,
`check_quotient63_preimage.py`, `check_masked_parked_scale_phase.py`, ...) — the
"rare27" family is clearly the known-hard-case family.

## 6. Concrete next steps (ranked)

1. **CHEAPEST, HIGHEST VALUE — local classical failure hunt.**
   Regenerate the 102,400 official shots locally (seed = `int(circuit_hash,16)`, empty
   salt; `sample_shots` is pure numpy and needs NO quantum simulation), then run the
   generator's classical decoder on each and find the failing pattern(s). The classical
   decoder lives in the same repo (`raw_query_extractor.py`, `c27_paths.py`,
   `gf24_arithmetic.py`, `census/reference.py`).
   * If the **classical** decoder fails on some shots -> the algebraic gap is real; look
     at the final-pole reconstruction and the pole/degree-drop rejection list.
   * If the **classical** decoder succeeds but the circuit fails -> the bug is in the
     *circuit implementation*, and is patchable in the builder.
   Pass criterion: identify >=1 concrete failing (positions, values) pattern, or prove
   the classical decoder is exact on all 102,400 official shots.
2. **Q reduction (`Q^2` lever).** The generator allocates Q from a fixed structure.
   Find the allocation site and ask whether the retained-node / rolling-tail schedule can
   use fewer qubits.  900 -> 889 is **+0.27 GM**; every qubit is +0.0247 GM.
3. **Toffoli reduction.** +3.5e-5 GM per Toffoli; `fixed_pipeline.py` /
   `fused_crt_synthesis.py` / `public_geometry.py` are the knobs.
4. **Exact-decoder patch.** Once (1) localises the gap, patch the final-pole
   reconstruction to be exact -> 0 failures -> guaranteed `rep_factor = 1.19126`
   (+0.0423 GM expected, variance removed).

### Cost/feasibility notes

* Local DQI *verification* exceeds our 3 GB cap, so **only in-kernel moat-lab can
  certify a DQI member** — unchanged from before.
* The *builder* runs locally (see above). A full 4095-position build may need ~4 GB
  (the guard's default reserve) -> use `harness/run_capped.sh 3G`, or build on Kaggle.
* Rebuilding the DQI changes the circuit bytes, hence the circuit hash, hence the board's
  shot stream — so every rebuild is a new lottery ticket. **Only submit a rebuild that
  has a measured improvement.**

## 7. DO NOT RE-DERIVE / ALREADY KNOWN DEAD

* The "+0.05095 GM board draw correction" is **SOLVED** — it is the k=0 vs k=1
  Clopper-Pearson step. Stop treating it as an unexplained property of the DQI bytes.
* The **"+0.05056 GM DQI gain" from konrad's own receipt was a LOCAL default-salt
  artifact**, not a board gain (V38 with the same DQI scored only +0.00024).
* **DQI width lane is NOT dead** in the "cannot merge live wires" sense — that was about
  editing the existing circuit. A *rebuilt* circuit can allocate fewer qubits
  (`allocated_Q` is a builder parameter, and the competitor syed3000 ships 889 q).
  The old blocker was "no generator for our 900q/316k family" — **we now HAVE the
  generator** (section 5).
* Weight-tail explanation of the DQI failure is **ruled out** (section 4).
* The 500M-draw failure census was **planned but never run** — we are not inheriting a
  certified failure bound.

# Harvest: `syed3000/vqcc-own-circuit-portfolio` — the three from-source generators (2026-12-01/02)

**Ref:** `syed3000/vqcc-own-circuit-portfolio` (dataset), durable copy at
`work/harvest/cache/datasets/syed3000__vqcc-own-circuit-portfolio/x/` (1.1 GB, 4,088 files).
**Verdict:** `adopted-knowledge`. **Every one of the three generators rebuilds its published
circuit byte-for-byte on this box**; none of the three is cheaper than our frontier.
**Why it matters:** this is the first time the campaign holds a *reproducible* generator for
all three legs. It settles the prize-eligibility question the organisers raised
("circuit-generation source required", alexchilton 33-41 page) for the bytes we can rebuild.

Symlinks in `work/gens/syed3000_portfolio_2026-12-01/` were repointed this wake from the dead
`/tmp/opencode/harvest/syed_ds/x/…` to the durable cache path.

## What each generator builds (measured, not read)

| generator | Q | static Toffoli-like | official score | build | SHA-256 | ours |
|---|---:|---:|---:|---|---|---|
| `dqi_generator` | 890 | — | 336,559,961,203.1761 (D70 Lane B v2, default) | 435 files, 52 MB src | `7cbe8ecf…` (455,590,024 B) | **305,024,406,163.35** |
| `invsqrt_generator` | 46 | 1,511.57 | — | 2,935 files, 139 MB | `321aff83…` | **60,145.7437** (36 q) |
| `dfthcsos_generator` | 405 | 4,074 / pass | — | 506 files, 40 MB | `6418ec8e…` (npz) | **249,036,084.0085** (3,304 / pass) |

`dqi_generator` ships four profiles, all worse than ours:

| profile | score |
|---|---:|
| default (`stack100` + head + deferred) | 336,559,961,203.1761 |
| `head-deferred` | 336,652,203,913.76245 |
| `deferred-bulk` | 336,727,624,337.3586 |
| `stack100` (historical D70) | 336,846,688,159.40564 |

## Measured rebuilds (this wake)

### dqi_source (`billedenfield/vqcc-generator-line-sources`, 12.9 MB, Apache-2.0)

```
PY=work/toolchain/venv/bin/python WORK=/tmp/opencode/dqibuild/work KEEP_WORK=1 \
  harness/run_capped.sh 3G bash dqi_source/build.sh work/toolchain/kickmix work/toolchain/verifiers /tmp/opencode/dqibuild/out
```
* `BUILT dqi.kmb 7cbe8ecf6f6e9743529b574f019504bb1712ce06fbb570c719ce9d9e2c914cd9`
* 455,590,024 bytes in **137 s**, peak RSS **1.03 GB** (the guard allows 4 GB), exit 0.
* Both host files hash-pin exactly to ours: `kickmix.so c66b3216…`, `verify_submission_dqi.py f14274bc…`.
* Independent measurement of the output (our `kmb_cols`): **Q = 889**, static Toffoli-like **384,003**,
  52,930,855 ops. The generator's own `allocated_Q` peaks at **865** at the seam stages and the
  final circuit is 889 — i.e. 24 qubits are allocated after the last seam, they are not idle.
* **Not adoptable.** Even on the optimistic assumption that every conditional fires
  (static = mean), the cost ratio is `(889/900)² × (384,003/316,113) = 1.185` ⇒ **+18.5 % worse**,
  GM −0.056. The mean is worse than the static because the conditional machinery fires.

### dfthcsos_source (same dataset)

```
bash dfthcsos_source/build.sh <kickmix> <verifiers> /tmp/opencode/chembuild/out
```
* `all 16 output files match the target SHA-256 list` in **4 s**;
  `own exact branch proof: PASS, 15 circuits x 2 directions, 1220 addresses, all HMR outcomes`.
* **ANGLE Toffolis per pass = 4,074** (the generator prints it) vs the frontier's **3,304** ⇒
  23 % more expensive. Syed's own chemistry table (`submission.npz 6418ec8e…`) is not
  `a066c07f` and not `07f81f5f`. **Not adoptable.**

### invsqrt_source (same dataset)

```
bash invsqrt_source/build.sh <kickmix> <verifiers> /tmp/opencode/invbuild/out
```
* `BUILT invsqrt.kmb 321aff83636214196daa9cbc9dcc9c5e12a155bcff8d9989e98b8cee40935177`
  (291,626 B) in **75 s**; `proof: PASS_EXACT_NATIVE_TEXT_ALL_REQUESTED_INPUTS_ALL_HMR_TRANSCRIPTS`.
* Independent measurement: **Q = 46**, 34,789 ops, static Toffoli-like **1,599**.
* **Not adoptable.** `46 × 1,511.57 = 69,532` before the rotation tax, against our
  `36 × 1,670.715 = 60,145.74` ⇒ **≥ 15.6 % worse**.

## What this closes

* **H65 is closed as REPRODUCIBLE-BUT-DOMINATED.** The generator line is real and runs on our
  machine, but all three members are behind the frontier by 10–23 %. There is no T-count knob
  left in these sources that the authors did not already ship: the four published DQI profiles
  span only 336.56–336.85e9 and the chemistry loaders are the pre-3,304 construction.
* **The DQI lane (H066) cannot be attacked from this source.** H066's paper gate
  (frontier 281 = 182 + 99, two one-way chains) is a statement about *Tony Li's* 4b572141
  architecture. Syed's D70 is a different lineage; the public ledger's own attempt at this
  (H171, an own-generator double-node build) landed at Q 890 / static 374,780 and **3.66 %
  above the public best**.

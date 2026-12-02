# gp334's chemistry leg — MEASURED with the official verifier, not inferred

2026-12-02 05:1x–06:0x. `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-40544`
(2026-12-02T04:08Z) is the only public release above the 33.40543 frontier that
publishes a *reproducible* chemistry leg. Its loader plans ship as a base85 blob, so
anyone can rebuild the circuits. This note records the measurement.

## What was already true before this measurement

`work/tools/extract_gp334_loaders.py` decoded the PACK blob and rebuilt all 14
embedded plans:

* blob sha matches `112333d2d868d360876d9c31367cbccb61bf6926f7267849b760ee9f3923fa98`;
* the reconstructed word table matches their pinned `9b6c3f72f205219ec1c94b7aed5bb4c9dfb9eb9093f4448611f37adb79fdffa9`;
* **CCX per loader is identical to ours** — the familiar
  [245,240,213,212,212,240,213,240,205,212,212,240,209,206,205] = **3,304**;
* loaders k=1,2,6,7,8,9,10,11,12,14 rebuild **byte-identical** to our shipped `.kmb`;
* k=3,4,5,13 differ, and their table differs from ours in **426 words, all in batches 3–4**.

So the *loader mechanism* is not new to us. The whole question was the one the
score actually turns on.

## Why the loader count does not decide it

`score = lambda_eff * T_total * Q_total`, with `Q_total` fixed at 405 and
`T_total = 2*L + 6500`. At identical L = 3,304 the T and Q factors cancel exactly,
so **the entire difference is `lambda_eff`** — and lower is better.

## The measurement

`work/tools/build_gp334_chem.py` assembled their leg (their 4 changed loaders +
their rebuilt table + their extracted weights) and ran the **official**
`verifiers/dfthcsos/verify.py` on it **and on our own leg as the control**, in the
same process, same seed.

**First run failed on both** — including our control — with
`no submission.npz in <dir>; pass tree_edges explicitly`. The cause was the harness,
not the legs: `verify.py` takes the directory that *contains* `submission.npz`
(`<tree>/dfthcsos`), not the tree root. Corrected to `sub = tree / 'dfthcsos'`
(matching `work/l1/score_portfolio.py:85`) and re-run.

| | λ_eff | score | T | Q |
|---|---|---|---|---|
| **ours (control)** | 46.91058217364108 | 249,036,084.0084954 | 13,108 | 405 |
| **gp334** | 46.910535422252806 | 249,035,835.81753036 | 13,108 | 405 |
| shipped receipt | 46.91058217364108 | 249,036,084.0084954 | 13,108 | 405 |

The control reproduces the shipped receipt to the last digit, so the harness is
calibrated and the comparison is trustworthy.

* `score_delta_gp334_minus_ours = -248.19096502661705` → **gp334's leg is better, by 248.19 points**;
* `lambda_eff_delta = -4.675e-5`;
* board effect: **+0.000011 GM** (33.40535 → 33.40544).

## Verdict: real, adoptable, and worth ≈ nothing

This is a **strict** improvement — every gate passes, the bytes are reproducible,
and the mechanism (a different word table + a weight refit) is one we own the tooling
to rebuild. It is also the first public release strictly above our frontier.

But +0.000011 GM moves no rank: we are at rank ~261 with a **+0.45787 GM** gap to #4.

**For scale: the same chemistry leg carries a −270 CCX loader target worth +0.4717 GM
(the exact cube-root rate measured on this receipt), which alone spans the whole gap
to #4.** gp334's gain is 248 points; the loader lane is worth ~6,075,000 points.

The loader lane is the only one on the board whose full target spans the whole gap,
and 155.5 CCX of it sits in five files.

## Reproduce

```bash
cd /home/bandoc/Downloads/opencode
PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
  work/toolchain/venv/bin/python work/tools/build_gp334_chem.py \
    --gp334 /tmp/opencode/gp334_out --out /tmp/opencode/gp334_chem
# -> /tmp/opencode/gp334_chem/gp334_chem_verdict.json
```

Artifact: `/tmp/opencode/gp334_chem/gp334_chem_verdict.json` (volatile; the numbers
above are the durable record).
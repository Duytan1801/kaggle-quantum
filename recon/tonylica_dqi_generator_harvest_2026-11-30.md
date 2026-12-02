# Tony Li's DQI generator — harvested and rebuilt byte-for-byte locally (2026-11-30)

**Release:** `tonylica/quantum-ai-32-85306-task-generators` (83.8 MB, Apache-2.0)
→ `work/gens/tonylica_task_generators_2026-11-30/extracted/dqi/`.

**Why it matters.** The public catalogue records `rebuild=byte-exact` for
several DQI rows whose `generator_ref` is a public dataset, so the DQI *is*
rebuildable from public sources — but nobody had harvested the generator
itself. Doing so gives us the **source** of the 69.8 M-instruction DQI
assembly, not just its bytes.

**Contents.** `build.py` (with `--pa001`), `selector.py`, `arithmetic.py`,
`stages.json` (the 15-stage assembly plan), `decoder/*.kmx.xz` (the compressed
KMX stages) and `d16/*` (the D16 field products).

**The rebuild works.** Our `work/toolchain/kickmix/kickmix.so` has sha-256
`c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e`, which is
the SDK the release requires, so the build reproduces the released bytes
exactly:

| build | instructions | Toffoli-like | Q | sha-256 (16) | wall |
|---|---:|---:|---:|---|---:|
| `build.py` (release) | 69,782,188 | **318,972** | **900** | `4b572141…` | ~40 s |
| `build.py --pa001` | 69,650,533 | **319,028** | **900** | `3e079631…` | ~40 s |

`--pa001` is **56 Toffolis worse** (319,028 vs 318,972) at the same 900 qubits,
so the parent variant is dominated and is **not** adopted.

**The KMX wire format (new knowledge).** The assembly is *flat text* with
explicit wire names and **no alloc/free markers**:

```
CX q749 q50
Z q50 if b55188
```

Opcode census over all decoder stages: `CX` 38,727,999 · `BIT_INVERT` 5,879,984 ·
`CZ` 1,770,484 · `BIT_STORE0` 787,870 · `SWAP` 557,467 · `PUSH_CONDITION`
515,259 · `POP_CONDITION` 515,259 · `Z` 403,839 · `CCX` 312,310 · `X` 202,688 ·
`HMR` 80,632 · `APPEND_TO_REGISTER` 49,980 · `R` 40,741 · `CCZ` 6,718 ·
`REGISTER` 4,165 · `BIT_STORE1` 3,363 · `NEG` 309.

**Per-stage Toffoli census** (new tool `work/tools/dqi_stage_census.py`):
318,972 total = stage 13 `decoder_return` **109,515** + stage 3
`quantum_decoder_to_field_1` **90,766** + stage 7
`field_2_to_root_1330_phase` **77,036** + stage 9 23,844 + stage 11 14,068 +
stage 5 2,893 + four D16 field sites 850. The `lambda_selector` stage is
19,845,490 instructions but **0 Toffolis** (purely classical `BIT_*`), so
konrad's "light MU selector" cannot reduce the score.

**Verdict: ADOPTED as a capability** (source-level reproducibility of the DQI
leg; enables the stage census and the liveness analysis). It is **not** a score
gain: the rebuild reproduces the bytes we already ship.

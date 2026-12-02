# H24 correction — generator angle refit and retention-cap census (2026-11-22)

This note records the two measurements that close tempting but false H24
sub-leaves.  Both were run against the editable 39 q inverse-square-root
build `/tmp/opencode/gen39_v140.kmx` (24,387 ops), not against the public
37 q release.  No score or width claim below is inferred from a sampled
proxy.

## 1. Generator-specific angle refit: measured, but economically dead

The exact all-input Chebyshev refit was run with
`work/tools/invsqrt_refit.py` on the generator's measured sense matrix
`/tmp/opencode/gen39_sens_s1.npz`.  The fit output is
`/tmp/opencode/gen39_refit_s1.json`.

| quantity | exact value |
|---|---:|
| baseline minimum phase margin | **23,944,050** units |
| fitted minimum phase margin | **23,944,051.920346737** units |
| absolute gain | **1.920346736907959** units |
| relative gain | **8.02014169244e-8** |
| baseline `rotation_eps` | 1.2357022033283555e-13 |
| fitted `rotation_eps` | 1.235702302433423e-13 |
| baseline priced-rotation cost `rot_t` | 29.31265111228756 |
| fitted priced-rotation cost `rot_t` | 29.312651047492096 |

The score model prices the 33 rotations as
`Q * n_rot * rot_t / 4`.  At the generator's 39 q width the refit therefore
changes inverse-square-root cost by only **-0.00002084794 cost units** (and
only -0.00001977882 if transplanted to 37 q).  The corresponding GM change
is below display precision.  This is not a mechanism improvement.

The one-stream fit is enough for the kill decision here: the gain is less
than two integer phase-margin units out of about 23.9 million, while the
rotation-price logarithm is continuous.  A private-salt stream cannot turn
a gain this small into a material gain.  The generic refit lane is already
closed by `work/recon/invsqrt_refit_2026-11-21.md`; this generator-specific
run is an independent confirmation.

**Verdict: KILL the generator-specific angle-refit leaf.**  It does not move
H24's width/cost frontier and must not be represented as a breakthrough.

## 2. Corrected repeated-product retention-cap census

The value-width and repeated-product machinery in
`work/tools/atlas_tools/qccscope/` was rerun on the generator.  Static peak
width and value-level peak width are both **39**.  For each candidate
retention interval, the selector may add a retained value only where the
value-level occupancy is below the requested physical cap.  The exact
earliest-end greedy census was:

| physical cap | free selected intervals | first selected intervals |
|---:|---:|---|
| **37** | **0** | none |
| **38** | **0** | none |
| **39** | **0** | none |
| **40** | **2** | `(7222, 7352)`, `(9789, 10573)` |
| **46** | **10** | `(7222, 7352)`, `(7241, 9789)`, `(117, 9889)`, `(9789, 10573)`, `(9718, 10623)`, `(9682, 10650)`, `(9690, 10659)`, `(9628, 10708)`, `(9636, 10717)`, `(10573, 16105)` |

The earlier optimistic wording “retain repeated products with 0 extra
qubit(s)” was misleading.  At cap 39 there is **no interval at which a
retained product fits without raising the physical width**.  The first
positive capacity appears only at cap 40, and a 46 q cap permits ten.  Thus
retention cannot itself take the 39 q generator to 38 q or 37 q.

The interval census uses 256 sampled inputs for value identification, so it
is not by itself an all-input construction.  That does not weaken the
negative conclusion at caps 37/38/39: those caps have zero selected
intervals, while the measured static/value width is already 39.

**Verdict: KILL retention as a width mechanism for this generator.**  It may
later be useful as a zero-width Toffoli-retention pass only after a separate
all-input proof; it cannot supply either missing qubit.

## Consequence for H24

H24 remains a physical-allocation problem, not an angle or retention problem:

1. the exact two-wire carry pipeline removes seven simultaneously stored
   carry outputs and is semantically exact, but remains **39 q**;
2. generator-specific angle refit has a negligible score effect;
3. repeated-product retention has no room at caps 37, 38, or 39.

The next admissible experiment must eliminate one of the two highest
physical wires (q38 and q37) by a Boolean rewrite or by an op-level
allocation whose shared-wire occupancy is proved.  It must then rerun the
exact all-input state/phase comparison and the unchanged official verifier.

## Reproduction artifacts

* `work/tools/invsqrt_refit.py` — exact all-input Chebyshev refit
* `/tmp/opencode/gen39_sens_s1.npz` — generator sense matrix
* `/tmp/opencode/gen39_refit_s1.json` — fitted angles and exact minimum margin
* `work/tools/atlas_tools/qccscope/values.py` — value width and repeat finder
* `work/tools/atlas_tools/qccscope/liveness.py` — static width/liveness
* `work/receipts/H24_PIPELINE_ALL_INPUT_COMPARE.log` — exact carry-pipeline comparison

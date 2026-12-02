# H24 width lane — measured state 2026-11-23 (39 q generator substrate restored)

## Substrate restored byte-exactly

`work/gens/tony_invscale/build.py` rebuilt the published 39 q generator
invsqrt circuit with SHA-256
`68eb8c13ebc75c5e443ed5a8c6357c2c77e6676c499ed1324108bf025faf1489`
(216,408 bytes, **24,387 instructions, 39 wires**) — the exact release
artefact.  The 39 q build scores 61,696; a semantically identical build at
**37 q would score ≈58,531.7** (cost scales linearly in Q), i.e. about
**+0.43 GM** over our current tree and close to the 33.83493 leader
(an inverse-square-root cost <= 58,237.0814940 would match it).

## New tools and measurements

* `work/tools/h24_liveness.py` — backward liveness pass: per-wire live ranges,
  mergeable pairs, peak simultaneously-live wire set.
* `work/tools/h24_peak_explain.py` — for a chosen op, prints for every live
  wire the write that started its live range and its next use.

### 1. Pure physical re-allocation is dead for this build

```
mergeable (non-overlapping) wire pairs: 0
peak simultaneously-live wires: 39   (all wires), over 11,791 ops / 2,850 spans
```

Every pair of wires has overlapping live ranges, so "borrow a dead wire"
cannot reduce the width.  The earlier affine-borrow kill (2026-11-22) and
this measurement now cover both routes to a free wire: *re-allocation* and
*affine recomputation*.

### 2. The peak is a CSWAP permutation network, not the carry chain

At the peak op 9797 the tape is inside the divider's permutation network:

```
CX q35 q34 | CX q35 q34 | CSWAP q35 q26 q31 | CSWAP q35 q5 q11 | CSWAP q35 q0 q30
```

All 39 wires are live there: the 22-wire x-register (q0..q21) is being
permuted against scratch q22..q32 using q34/q35 as the CSWAP control pair,
while q36..q38 hold divider state and q33/q28/q27 carry long-lived values.
The pipeline carry rewrite does **not** change this: the peak stays 39.

### 3. The pipelined carry rewrite is semantically exact

`work/tools/h24_pipeline_carry.py` replaces the seven simultaneously-live
reverse-carry outputs with one carry wire plus one reusable scratch
(24,396 ops vs 24,387).  Re-run on the freshly rebuilt reference it PASSES
the complete-state **and** phase comparison on forced-zero, forced-one and
three label-aligned random HMR streams:

```
{'mode': 'zero', 'state_equal': True, 'phase_equal': True}
{'mode': 'one',  'state_equal': True, 'phase_equal': True}
{'mode': '1'..'3', state_equal: True, phase_equal: True}
PIPELINE-PROBE PASS
```

So the earlier "eight dirty R resets" note was a stale intermediate result,
not a property of the current prototype.  The blocker is **width, not
correctness**: the rewrite frees carry outputs but the divider's permutation
network still needs all 39 wires at once.

### 4. The q38 OR rewrite is exact but does not free q38

32 canonical q38 OR blocks exist (16 forward rows at lines 3142–5369, 16
reverse rows at 19368–21600) of the form
`CCX a q37 q38; CX a q38; CX q37 q38; CX q38 b; CX q37 q38; CX a q38;
HMR q38 bN; CZ a q37 if bN`.  Replacing them with
`CX a b; CX q37 b; CCX a q37 b` computes the same OR without q38 and without
the HMR/CZ phase correction (the CCZ carries the phase exactly).  But q38 has
895 other uses in the tape, so this is a simplification, not a width win.

## Next discriminating steps (pre-registered)

1. **Divider network width study.**  Determine whether the CSWAP permutation
   network at the peak can be scheduled with fewer simultaneously-live
   scratch wires (e.g. by replacing the 3-wire CSWAP schedule with a
   Toffoli/XOR-based selection network that keeps only 2 scratch wires
   live).  Cheapest test: instrument the network and compute the minimum
   number of simultaneously-live wires for an equivalent schedule on the same
   permutation.  Kill: if the minimum equals the current count, H24's 37 q
   build is unreachable from this generator and the lane must be re-aimed
   (e.g. to a 36 q *reference* generator lineage).
2. **Peak-shift test for the carry pipeline.**  After (1), re-run
   `h24_liveness.py` on the combined build and require the peak to drop
   below 39 *before* any physical re-labelling; the re-labelling then only
   has to renumber wires.
3. Only if the peak drops to 37: rebuild the KMB, run the unchanged official
   inverse-square-root verifier over the full domain (200,540,928 shots), and
   only then the two-receipt gate.

## The width driver is the divider's sorting network (structural finding)

The peak region (ops ~9,737–9,840) is a long run of **CSWAPs that permute
the x-register wires against the scratch wires**:

```
X q22 / X q30 / X q29 / X q31 / X q38            (temporaries)
...
CX q35 q34
CCX q24 q34 q19
CX q35 q34
CSWAP q35 q26 q31
CSWAP q35 q5 q11
CSWAP q35 q0 q30
CSWAP q35 q3 q13
CSWAP q35 q2 q14
CSWAP q35 q1 q22
CSWAP q35 q4 q12
CSWAP q35 q25 q29
CX q35 q24
CSWAP q24 q26 q0
...
CSWAP q34 q2 q36
CSWAP q34 q4 q38
CSWAP q34 q5 q32
```

Counting the arithmetic: **39 = 22 x-register + 15 permutation participants +
2 control/scratch (q34, q35)**.  Every participant must hold its value while
the network runs, which is exactly why the peak is 39 wires and why no pair of
wires can be merged.

⇒ **A 37 q (or even 38 q) build of this generator is not reachable by
re-allocation, affine recomputation, or a local gate patch: the divider's
sorting network itself must be restructured** so that at most 13 (resp. 14)
scratch wires participate at once — e.g. a streaming divider that keeps one
carry and one data buffer instead of permuting 15 values simultaneously.
That is an algorithmic change to the divider, not a compilation trick, and it
is the single remaining route to the 33.83493 leader (which needs an
inverse-square-root cost <= 58,237.0814940).

Consequence for the campaign: the public-release lane has reached its floor
(chemistry 251,089,557.46576697, DQI 4b5721411adc239f, inverse-square-root
bb676b95f94c); the *only* remaining upside is a new inverse-square-root
mechanism.  Everything else (further public harvests) is worth <= 1e-5 GM.

## Evidence

* `work/tools/h24_liveness.py`, `work/tools/h24_peak_explain.py`
* `/tmp/opencode/gen39_rebuild.kmx` (volatile), `/tmp/opencode/h24_pipeline_candidate.kmx`
* `/tmp/opencode/h24_liveness_39q.json`, `/tmp/opencode/h24_liveness_pipeline.json`
* `work/recon/h24_divider_or_rewrite_prereg_2026-11-23.md` (prereg + addenda)

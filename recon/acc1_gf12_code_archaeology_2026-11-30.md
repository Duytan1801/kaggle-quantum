# ACC1 / GF(2^12) code archaeology — SUPERSEDED (2026-11-30)

**Status: MOOT — do not resume.** This note exists only so the archaeology is
not redone.

**What was investigated.** The `q2026_v154` tree (dziyanavalenta's
`q2026-v156-dqi-generator` lineage) contains a GF(2^12) `normal_pipeline.py` with
an **ACC1 hook** — a 24-bit shared-denominator `Z` accumulator and the
"some-joint" decoder family around it. The question was whether that ACC1
construction could replace our shipped DQI decoder.

**Why it is moot.** The tree's DQI member is **not** the DQI we ship. We ship
the Tony-Li / syed3000 decoder family (`dqi.kmb` = `6f292c66cf0b24c0…`), whose
generator we now rebuild byte-for-byte locally
(`work/recon/tonylica_dqi_generator_harvest_2026-11-30.md`). The
`q2026_v154` ACC1 code is an ancestor of a *different* branch of the public
tree.

**What the measurements actually said** (they still hold as measurements, they
just do not apply to our shipped member):

* **The SomeJoint / ACC1 family is WORSE than ours.** Both of David Pilný's
  entry points were extracted (67 SHA-256-verified kit files, tool
  `work/tools/extract_acc1_kit.py`) and built locally:

  | entry point | Q | instructions | Toffoli-like |
  |---|---:|---:|---:|
  | `kit/playbook/kit/decoder/decode.py` | **883** | 61,466,298 | **483,503** |
  | `kit/playbook/kit/decoder/final_decoder/decode.py` | **897** | 56,066,561 | **454,252** |
  | **ours (Tony Li)** | 900 | 69,782,188 | **318,972** |

  The ACC1 24-bit shared-denominator `Z` cannot reach top-4 from the published
  family: `Q² × T` is 46 % worse than ours.

* **Build recipe (for the record).** `S` must be `b.alloc_qubits(12)`, **not**
  `create_quantum_register` — the kit frees the "border" register during the
  synthesis and reclaims it during the undo
  (`exp/alternating_gauge/kernel.py:55,61` and `final_decoder/decode.py:190,192`),
  and kickmix's `free()` only accepts `alloc_qubits` wires (`create_quantum_register`
  raises `ValueError: Freed a qubit that wasn't allocated`). `final_decoder` must
  **not** be on `sys.path` (its `decode.py` does `import decode as baseline` and
  shadows the kit's root `decode.py`). `exact_subs` lives in
  `kit/exp/r-main/narrow240`. The kit's flat imports (`from common import *`,
  `from field import ...`) need `exp/decoder`, `exp/arithmetic`, `exp/scan`,
  `exp/convert` and `exp/r-main/narrow240` on the path.

* **The DQI GF(2^12) bilinear lever is closed with an exact certificate** (this
  *does* apply to us): `workbench bilinear-structure --modulus 0x1053` gives
  left/right/output flattening ranks all **12**, **0** rank-one cross products,
  **0** non-zero annihilating input pairs and **no split witness**. The
  multiplication tensor is full, so no bilinear re-decomposition can lower the
  DQI's field-multiplier cost. See
  `work/recon/manwithacat_release_sweep_2026-11-30.md` §4.

**Verdict: KILLED / superseded.** Do not re-open the ACC1 archaeology. The live
DQI lanes are the Toffoli-count lane (public savings now 2–6 Toffolis/shot,
< 0.0002 GM), the width lane (**closed: peak simultaneous live wires = 900**,
see below) and the salt-draw lane (not a mechanism).

**DQI width closure (measured, for the record).** `work/tools/dqi_wire_liveness.py`
over the whole KMX assembly shows **peak simultaneous live wires = 900** (all 840
syndrome wires and all 60 workspace wires `q840..q899` live from line ~11 to
~79,984,9xx) ⇒ **Q = 900 is the packing floor** for the Tony-Li family. There
are no alloc/free markers in KMX, so the wire count is a choice, but the
liveness analysis shows the choice is already optimal. **The DQI width lever is
closed; do not re-run the liveness analysis.**

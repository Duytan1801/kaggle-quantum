# H24 — invsqrt generator 39 q → 38/37 q: lend machinery CONFIRMED (2026-11-21)

**Claim.** The public invsqrt generator's 39 q build (24,387 instr, 1,452
Toffoli-like, score 61,696) would score 60,114 at 38 q (GM 33.253) or 58,532
at 37 q (**GM 33.5518**, +0.45 over the board #1).  The qubit can only come
from a *lend*: a wire whose value is an exact affine function of other live
wires is XOR-ed out, reused as scratch, and XOR-ed back, so it does not need
a physical wire of its own.

## What was measured this wake

### 1. The lend relation exists and is exactly where `carry.py` says it is

New tool `work/tools/invsqrt_affine.py`: it runs the exact bit-sliced
simulator and, at sampled op indices, computes the **GF(2) null space of the
39 wire-value bit-vectors** (plus the all-ones vector for the affine
constant).  Every dependency is a lend candidate:
`Q[W] = XOR_{u in S} Q[u] XOR c`, exact over all 3,133,452 inputs.

Around the carry window (op indices 17,700–18,300) it finds, repeatedly:

```
[5, 7, 9, 10, 13, 14, 29, 39]      # 39 = the constant vector
     => q29 = q5 ^ q7 ^ q9 ^ q10 ^ q13 ^ q14 ^ 1
```

which is exactly the loan sequence in `carry.py`:

```python
loan = [f"CX q{source} q29" for source in (5, 7, 9, 10)] + ["X q29"]
```

(the extra q13/q14 terms are the block's own corrections at that point).
The dependency disappears exactly when the loan is executed (op 17,925:
`CX q7 q29` — the relation reduces to `[9, 10, 29, 39]`, i.e. the remaining
un-XOR-ed sources) and is restored afterwards.

### 2. The generator's 39 q build is reproducible and its structure is known

`PYTHONPATH=work/toolchain/kickmix python /tmp/opencode/gens/x/invsqrt/build.py`
→ 216,408 B, 24,387 instr, 39 q, sha `68eb8c13ebc75c5e443ed5a8c6357c2c77e6676c499ed1324108bf025faf1489`.
The x-register is 22 wires (fixed by the spec), scratch is q22..q38 (17
wires).  Liveness: all 39 wires are live across the whole circuit, **0
disjoint pairs** ⇒ plain re-indexing cannot save a wire; only a lend can.

## Open question (the next wake's first job)

Does any **second** wire have an affine relation that holds over a usable
window?  A full scan (`--stride 25`, 975 sample points) is running:
`/tmp/opencode/affine39_full.json`.

* If yes → implement the lend: XOR the relation out at the start of the
  window, use the wire as scratch, XOR it back at the end, then **re-index the
  circuit to 38 physical wires**.  Verify with the exact simulator
  (phase identical on all 3,133,452 inputs, x restored, scratch clean) and
  with the official verifier (target ≤ 60,114).
* If no → invsqrt is closed at 37 q / 60,955 and the campaign must move to the
  DQI/chem/public-release lanes.

**Constraint on any lend found:** the relation must hold for every measurement
outcome stream (the private salt), not just the default one — the same test
that was used for the invsqrt rotations (the outcome-dependent part of that
circuit lives entirely in its 17 free Clifford/T rotations).

## Files

* `work/tools/invsqrt_affine.py` — GF(2) affine-dependency scanner
* `/tmp/opencode/affine39_window.json` — the q29 lend relation (18 op indices)
* `/tmp/opencode/gen39.kmx`, `/tmp/opencode/gen39.kmb` — the generator build
* `/tmp/opencode/gens/x/invsqrt/{build.py,carry.py,divider.py,lend29.py,base_v90.kmx,angles.json}`

## Full affine scan of the 39 q generator build (stride 25, 975 sample points)

`/tmp/opencode/affine39_full.json` — **205 op indices carry a non-trivial
GF(2) dependency, 95 distinct dependency sets.**  Highlights:

* the q29 lend relation (op 17,725): `[5,7,9,10,13,29]`; after the loan
  (op 17,925): `[9,10,29,39]` (39 = the constant vector);
* **a mirror family around q30** (op 6,100–6,725):
  `[5,7,9,10,30]`, `[5,7,9,10,13,14,30]`, `[6,7,9,10,12,14,30]` — the SAME
  sources as the q29 relation.  At op 6,148 the circuit executes
  `CX q5 q30; CCX q6 q30 q32; CX q5 q30`, i.e. q30 is the temporary ancilla of
  a product term (`arithmetic.py:emit_product`).  So the forward carry block
  uses q30 as its ancilla and the reverse block uses q29 — the two "dual
  purpose" wires of the same kind.
* further families around q25/q26/q27/q28 (ops 2,675–3,225), q22/q29
  (ops 5,300–5,800), q27/q28 (op 21,625–21,900) and q23/q24/q28 (op 24,150).

### Wire live intervals (kmx lines, 24,410 lines total)

```
q22 44..24401   q26 64..24316   q30 116..23825   q34  600..24371
q23 47..24387   q27 77..24327   q31 129..23693   q35  602..24338
q24 50..24383   q28 90..24268   q32 142..23542   q36 2878..21885
q25 51..24349   q29 103..23938  q33 155..23372   q37 3010..21748
                                         q38 3142..21611
```

q22..q33 are the 12-wire ripple-carry chain: each is first touched in the
first ~150 lines and last touched near the end (the staircase 24,401 /
23,387 / 23,383 / 23,349 / 23,316 / 23,327 / 24,268 / 23,938 / 23,825 /
23,693 / 23,542 / 23,372 mirrors the uncompute order).  q34..q38 are the
divider block, live from lines 600/2878/3010/3142 to the end.

**Why this is not a free lunch:** the lend is an ALGORITHM-LEVEL structure —
`carry.py` borrows q29 because the *carry chain itself* needs an ancilla and
q29's affine content is recoverable from q5,q7,q9,q10.  The same is true of
q30 in the forward block.  A 38 q build therefore needs either
(a) a carry chain with one fewer ancilla, or
(b) a second dual-purpose wire whose affine content is recoverable while the
    circuit needs scratch.
The affine scan says the *relations* exist in abundance; what is missing is a
window in which a wire is simultaneously (i) affine in live wires and
(ii) not needed to hold data.

### Concrete next step (highest value first)

1. Build the **per-wire affine-relation timeline**: for each op index, which
   wires are affine in which others (not just the null space, but the
   per-wire decomposition).  The tool already has the machinery
   (`gf2_nullspace` returns the dependencies; a per-wire reduction gives the
   decomposition).
2. Find a wire W and a window [a,b] such that W is affine in wires that are
   live on [a,b] and W's *data* role ends before a and its *restore* happens
   after b.  Then: XOR the relation out at a, borrow W as scratch, XOR it back
   at b, and **re-index the circuit so W shares a physical wire with another
   wire whose live range is disjoint from [a,b]** — this is what actually
   removes a qubit (the liveness map says no two whole-wire ranges are
   disjoint, so the re-indexing must be done at the op level, not the wire
   level).
3. Verify: exact simulator (phase identical on all 3,133,452 inputs, x
   restored, scratch clean, 38 qubits) -> official verifier (target <= 60,114).

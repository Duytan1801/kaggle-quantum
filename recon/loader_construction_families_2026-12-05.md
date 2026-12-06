# The five "hard" loaders are a DIFFERENT CONSTRUCTION — not harder instances

2026-12-05. Full opcode census of the 15 shipped `angle_k_*.kmb` in
`work/trees/v162_kink_chem/dfthcsos/` (column 1 of each `.kmb`, read with
`work/tools/kmb_cols.py`). This is a direct census of the bytes we ship.

| k | CCX | CX | CZ-if | Z-if | HMR | X | family |
|---:|---:|---:|---:|---:|---:|---:|---|
| 0 | **245** | 34,746 | **5,367** | **2,229** | **147** | 121 | measurement-cache |
| 1 | **240** | 34,788 | 5,179 | 2,262 | 144 | 89 | measurement-cache |
| 2 | 205 | 36,743 | **82** | **0** | 82 | 413 | static-plan |
| 3 | 200 | 36,126 | 82 | 0 | 82 | 144 | static-plan |
| 4 | 205 | 36,328 | 82 | 0 | 82 | 393 | static-plan |
| 5 | **240** | 35,041 | 5,182 | 2,941 | 144 | 106 | measurement-cache |
| 6 | 205 | 37,116 | 82 | 0 | 82 | 422 | static-plan |
| 7 | **240** | 34,351 | 5,184 | 3,824 | 144 | 110 | measurement-cache |
| 8 | 205 | 36,842 | 82 | 0 | 82 | 442 | static-plan |
| 9 | 199 | 36,104 | 82 | 0 | 82 | 160 | static-plan |
| 10 | 199 | 35,559 | 82 | 0 | 82 | 432 | static-plan |
| 11 | **239** | 35,165 | 5,303 | 3,538 | 144 | 116 | measurement-cache |
| 12 | 205 | 37,173 | 82 | 0 | 82 | 397 | static-plan |
| 13 | 199 | 35,674 | 82 | 0 | 82 | 129 | static-plan |
| 14 | 199 | 35,666 | 82 | 0 | 82 | 113 | static-plan |

## What this overturns

The campaign has treated H72 as "the 5 expensive loaders are harder instances of
the same plan problem, with a 193.5-CCX excess over their siblings". That framing
is **wrong**. The five hard loaders use a **measurement-cache construction** —
~5,200 classically-controlled CZ and 2,200–3,800 classically-controlled Z, plus
144–147 HMR measurement operations. The ten cheap ones use a **static-plan
construction** with *exactly* 82 CZ-if, 0 Z-if and 82 HMR on every single file.
There is no continuum; the two families are disjoint.

This explains every failed attempt mechanically:

* The ThemBones C-4 engine emits the **static-plan** family (its output always
  has the 82/0/82 signature), so when we point it at a hard word block it tries
  to build a static plan for a block whose construction needs measurement-based
  phase repair. It fails to close — `no closed solve for group [0..6] in 200
  tries` — **at every plan, seed, and try budget** (48/48 trials,
  `work/recon/h72_plan_space_search_2026-12-03.md`).
* The KKT/refit/rank audits operated on the *word table*, not the construction,
  so they see no headroom there — consistent with jinusun's findings.
* Because classically-controlled gates are free in T, the extra ~5,000 CZ-if and
  ~3,000 Z-if cost nothing directly. The 35–40 extra CCX are the *price* of the
  measurement-based construction in the T axis.

## The corrected build target

The rank-floor target (3,225 → 2,867 CCX/pass, +0.64758 GM) is reachable only by
finding a **static-plan realisation of the five measurement-cache word blocks**
— i.e. by supplying the conditional-phase repair the C-4 relation solver lacks,
not by re-searching its group partitions. Alternatively, a cheaper measurement-cache
construction (fewer than 239 CCX) would do. Both require a new construction, which
matches the capability audit's conclusion but now names the exact missing piece:

> **the ability to emit classically-controlled Z/CZ phase repair inside the
> product-plan solver**, so the hard blocks can be built in the static family.

The engine already owns the primitives: `r62_chem_wired_*` records "RP: a free
block in V fixes a live cell's parity" and "a partition without a parity swap is
skipped"; the `chem_ld2_*` family has the `parV` / parity-swap machinery. What is
missing is wiring that phase repair into the *plan search*, so it becomes a
cheap alternative to an extra product rather than a post-hoc fix.

## Next experiment (one probe, ≤30 min, then BUILD)

For k=0 only: instrument `chem_c4_build.py`'s failing group `[0..6]` and record
whether the failure is (a) no relation exists in the static family at any
parity assignment, or (b) the solver gives up before the parity-swap branch is
tried. If (b), the build is to enable that branch; if (a), k=0 genuinely needs
measurement-cache and the remaining route is to shorten that family directly.
Pre-register before running; do not re-run the 48-trial plan search.

## Probe result (2026-12-05 09:5x) — the rank floor is capped out

Pre-registered probe: is the C-4 failure "no relation exists" or "the solver never
tries the parity branch"? It is the **latter** — the parity-swap machinery lives in
`r62_chem_bilin_mask.py`, which the C-4 driver never invokes. So I ran R62 itself on
the hard k=0:

```
CHEM_BROT=7 CHEM_HB=77 python -I r62_chem_bilin_mask.py <v162 table> --k 0 \
  --seeds 2 --effort 2 --cls 4 --json r62_k0.json --plan r62_k0.plan
```

**R62 found a plan where C-4 found none:**
`TOTAL 185 = 151 + 7 + 27` products, **PLAN CHECKED on all 77 x 16 addresses**
(every output pure). R62 also produced the 0-helper "spill only" variant at
`TOTAL 205 = 151 + 0 + 54`, also checked.

Emitting the 185-product plan through `r58_chem_kept_emit.py` fails with
**`ValueError: out of qubits`** — its allocator has 82 free wires
(`n_sel=11 + J*BROT=35`, then `range(46, QUBIT_CAP)`) and the helper wires do not
fit within **128 qubits**. The shipped k=0 respects the cap only because its
measurement-cache construction **reclaims helper wires with HMR** (the emitter's
`give()`), which is exactly the mechanism the static plan lacks.

### Verdict

* C-4's 48/48 closure failure was **not** "no plan exists" — R62 produces a checked
  plan in 18 s. It was that C-4 never reaches the parity-swap branch.
* But the better plan (185) **cannot be emitted under the 128-qubit cap**; the
  cheapest fitting static variant (205 products -> ~279 CCX with infra) is still
  **worse than the shipped measurement-cache loader (245 CCX)**.
* Therefore the **rank-floor target 3,225 -> 2,867 CCX/pass (+0.64758 GM) is
  capped out on this word table**: the five hard word blocks need measurement-based
  wire reclamation, and the 155-193 CCX excess is the price of `QUBIT_CAP=128`, not
  a search defect.

This is a hard structural bound, not another hypothesis. H72's rank-floor lane is
**CLOSED with a number**: a checked 185-product static plan exists and is
un-embeddable at 128 qubits; the embeddable static variant is worse than shipping.
Do not re-run the plan search or R62 on other word tables.

## Addendum 2026-12-05 10:0x — the "raise the cap" escape is closed by the verifier

A tempting reading of the 88-vs-82 wire shortfall is that it is only a *generator*
constant: `QUBIT_CAP = 128` in `chem_loaders_core.py` (line 32). It is **not** —
`work/toolchain/verifiers/dfthcsos/verify.py` hard-enforces the same cap:
line 539 rejects `angles_qubits > 128` and line 553 folds that into
`passes_accuracy`, so a 134-qubit loader would be rejected outright.

I also checked whether the cap could be raised *for free* in the score.
`Q_total = heuristic_persistent + angles_persistent + max(heuristic_temp, angles_temp)`.
Measured on our v162 inputs: heuristic persistent **83**, heuristic temporary **287**,
angles persistent 35 (J·brot), angles temporary 128−11−35 = 82. Because
`max(287, 82) = max(287, 88) = 287`, a 6-qubit cap rise would leave `Q_total = 405`
unchanged — **the score would not punish it**. The verifier, not the score, is the wall.

Wire census for the checked 185-product k=0 plan (`/tmp/opencode/r62_k0.plan`):
base registers 46 (selection 11 + J·brot 35) → 82 free wires; demand = 69 high
monomial wires + 11 core wires + 8 helpers = **88**, i.e. 6 short. Lazy reclamation
cannot close it: all 76 high monomials are used across essentially every product
(interval-overlap peak 76 at stage 9), and all 11 core wires' last use is stages
120–150 of 151. There is no slack window to reclaim.

**And even if it fit, it would not help:** `infra 74 + 185 products = 259 CCX`, worse
than the shipped measurement-cache loader's **245 CCX**. The rank-floor target needs
hard loaders at ~171 CCX (3,225 → 2,867 CCX/pass total, −358 across five loaders),
a 30% cut that no static plan we own reaches. H72 is capped out by construction, not
by a search budget or a missing paper. Do not re-open it on this word table.

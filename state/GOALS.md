# GOALS — breakthrough goals + leverage map (agent-maintained; rewrite freely)
# Last refresh: 2026-11-23 05:3x UTC (post v146 score 33.17029 + DQI zero-test-cut discovery)
#
# 2026-11-23 05:3x UTC refresh notes
# -------------------------------
# * **The public release lane is now EXHAUSTED at every leg**, all measured:
#   - chemistry: `varianceofx`'s table `16b4f5b5` = **251,089,557.02151904**
#     (beats our `e7f08627` = 251,089,557.46576697 by 0.44424793; the floor);
#   - DQI: `goodpjw2008`'s zero-test-cut `6f78ecdd` = **-9.00 Toffolis/shot**
#     (public LB 33.17067); their own scan rejects the other 62 of 72
#     candidate gates with measured reasons, so the mechanism is closed;
#   - invsqrt: `bb676b95` = 60,927.57739905387 (37 q) is still the public best.
# * **The public board's draw is NOT the default salt.**  alexchilton proved the
#   private board re-runs the verifiers with an unknown salt and that each DQI
#   file's shot draw is hashed from its own bytes; the default-salt verifier
#   number must therefore be calibrated against the board (our biases:
#   -0.00004472 for v144, -0.00004035 for v146).
# * **Frontier (2026-11-23 04:1x UTC board):** #1 `Entangled Team` **33.85279**,
#   #2 `codebeforework` 33.56726, #3 `Two-Qubit Gate` 33.51863; we are **rank
#   214 at 33.17029**.  With v147's DQI + chemistry fixed:
#     match #1  -> invsqrt <= **57,318.1631**
#     beat #2   -> invsqrt <= **58,793.3204**
#   With the 39 q generator build's per-wire cost 1,581.954652990519:
#     Q=38 -> 60,114.28 (GM 33.319567)
#     **Q=37 -> 58,532.32 (GM 33.617079, 2nd place)**
#     **Q=36 -> 56,950.37 (GM 33.925509, 1st place)**
# * **H31 (the evolutionary lane) is now LIVE on Kaggle**: the CodeEvolve
#   framework (inter-co/science-codeevolve, Apache-2.0, vendored unchanged)
#   evolves the *build plan* of the q2026-v154 ISR generator inside a private
#   Kaggle kernel, scored by the unchanged official invsqrt verifier.
#   3 islands run as PARALLEL processes and the build is single-threaded
#   (644 s on 2 cores), so the search really does use Kaggle's 12 cores.
# ⇒ **The inverse-square-root leg is the only meaningful lever** (one wire =
#   ten DQI wires), and it must come from the 39 q generator lineage (H24) or
#   from the q2026-v154 ISR generator (H30/H31).


## Leverage map (cost-formula anatomy, GM per unit)
Reference values (maoxin123's public notebook, `REFERENCE` dict):
`invsqrt 2,076,774.233715 · dqi 24,439,463,583,672.93 · dfthcsos 3,355,599,588.3155375`
`GM = (Π REF_i / cost_i)^(1/3)`; the marginal value of a *fractional* cost cut in one
leg is `dGM = GM/3 × d(cost)/cost`.

**CORRECTION 2026-11-19:** the old "+0.077 GM/qubit" for invsqrt was 2.8× too small
(it was computed with the wrong marginal formula). The exact numbers:

| move | dGM |
|---|---|
| **invsqrt: −1 wire (Q44→Q43)** | **+0.2168** |
| invsqrt: −1 wire (Q46→Q45) | +0.2042 |
| invsqrt: −1 wire (Q48→Q47) | +0.1928 |
| DQI: −1 wire (Q890→Q889) | +0.0211 |
| DQI: width → 840 hard floor | +1.1075 |
| invsqrt: −1% Toffoli at Q44 | +0.0939 |
| invsqrt: −1 rotation at Q44 | ~+0.05 |

⇒ **one invsqrt wire is worth TEN DQI wires.** The invsqrt leg is the highest-leverage
known lever by a wide margin.

| Leg | Score formula | Dominant factor | Marginal value |
|-----|--------------|-----------------|----------------|
| invsqrt | Q × (T_mean + T/4 + n_rot·price/4) | Q (linear) | **+0.2168 GM/wire @Q44**; +0.0939 per 1% Toffoli |
| DQI | rep × Q² × T_mean | **Q² (quadratic)** | +0.0211 GM/wire @Q890; +1.1075 total to the Q840 floor |
| chem | λ_eff × (T + qubit terms) | analytic-pinned | ~0 public headroom |

⇒ WIDTH is the currency of this competition, and **invsqrt width is the cheapest
currency** (one wire = ten DQI wires). Toffoli micro-cuts are dust by comparison.

## Goals (ranked)
G1 (breakthrough): Reduce DQI width below 890 — even 850 = +0.26 GM, 750 = +1.0 GM.
   Success: one verified-narrower dqi.kmb. Falsified if live-span anatomy shows peak ≈ declared width
   AND no packing structure exists (then record and re-aim).
   **RE-RANKED 2026-11-19 (H7, source-read):** the verifier WRITES the syndromes into the circuit's
   S0..S_{n-1} registers and requires them restored ⇒ **Q ≥ 70·12 = 840 is a hard floor**; our 890 =
   840 input wires + 50 ancillas ⇒ the width prize is capped at +1.1 GM, and the flat-wide anatomy (H1)
   is explained (the input wires are held for the whole circuit).  ⇒ the DQI lever is **T (mean
   Toffolis, 367,789)**, which needs a DQI generator that is not public.  G1 becomes: reduce ancillas
   50→0 or cut T, both generator-level.
G2 (stepping stone, elevated): invsqrt Q45/43 via minand_sat — direct value +0.08–0.16 GM, but the
   retirement/endpoint machinery is the SCAFFOLD for G1 (Euler→Navier–Stokes pattern). Build it once,
   transfer the method.
   **RE-RANKED 2026-11-19:** the Q45 stack now reaches the TAIL (every phase fits 45 except the T2
   donor-block replay, which needs 46).  But the *competitive* threshold is **Q42** (42×1743.42 = 73,206
   < our public 74,560.91) — Q45 alone is 78,454 and is NOT a submission.  The tail needs a native
   re-derivation with ≤5 simultaneous scratch wires (H2 kill criterion).  Method value only until Q43/Q42.
G3: Identify the top-2 mechanism (recon + inference from cadence/score jumps). Even a partial answer
   re-ranks everything. Attack from multiple framings simultaneously (their A/B vs C/D variant fan-out).
G4 (standing): Hold best-public-tree parity — adopt every better public leg within the same day.
G5 (NEW, elevated): Evolutionary generator search (H6, AlphaEvolve-style) — evolve the GENERATOR
   against the exact score formula with an automated evaluator, starting on the cheap invsqrt leg
   (74 s rebuild). This is the only lane that attacks the generator-level gap the top-2 teams keep
   private, and it is the only lane whose progress is measured rather than guessed.
   Success metric: a variant that scores strictly better than baseline, reproducibly.
   Precondition: the evaluator must be cheap and deterministic — build the population store
   (work/evo/population.json) BEFORE generating variants, or the search dies of amnesia.
   **STATUS 2026-11-19: evaluator LIVE and reproducible** (baseline 80,565.24511023414 reproduced
   exactly; ~10 s/variant; population v001–v015 with scores and artifact pointers).  Search space is
   now MEASURED, not guessed: work/evo/WIDTH_MAP.md (per-stage live ledger + the four killed levers:
   free-list reuse already in kickmix, loader work_cap is transient-only, divider is not the binding
   phase, no Q43/44/45 exists in the tree).  Next generation must target the *cost* ledger at Q46/Q45
   (need −7% Toffolis at Q46 to beat the public 44q) or a native tail re-derivation.

## Non-goals (with reasons)
- Public-LB rank vanity: the $150k pays on the PRIVATE split at 2027-01-20; only tree quality at freeze
  matters. Rank is a sensor, not a target.
- Toffoli-count micro-squeezes < +0.005 GM: dust; do not spend slots or wakes on them.
- Re-running any KILLED experiment (see RESEARCH_STATE.md).


## Leverage map refreshed 2026-11-19 (post v133 = 28.23441; measured, not guessed)

| move | GM | note |
|---|---|---|
| invsqrt −1 wire @Q44 | **+0.2168** | 1 wire ≈ TEN DQI wires (2.8× correction already applied) |
| invsqrt −1 Toffoli | +0.00695 | cost unit = 1.264e-4 GM |
| invsqrt −1 cost unit | +1.264e-4 | the unit the public releases trade in (v133: −21.97) |
| DQI −1 wire @Q890 | +0.0211 | hard floor Q ≥ 840 (840 input + 50 ancilla) |
| DQI −1 Toffoli | +2.6e-5 | needs a NEW algorithm (varianceofx: M 7,668 → 5,462) |
| chem −1 Toffoli | +0.000640 | T = angles_toffoli + 6662 heuristic |
| chem −1 qubit @Q427 | +0.02204 | Q = 84 + J×8 + max(303, angles_temp); J steps cost 8 wires each |
| chem λ_eff −1e-7 | +0.0000001 | λ_eff is pinned by the npz (46.9215626) |

**Current best public mix (v133):** invsqrt ecf908fec987b61a 74,383.698758 · dqi 15a4b740 345,256,821,433.9815
· chem npz 6ef06081 294,642,169.5117 ⇒ GM **28.23441**.  Leader #1 31.74002 ⇒ gap **+3.51 GM**, and
varianceofx's measurement attributes the whole gap to DQI T.

## Leverage map refreshed 2026-11-21 (post v135 = 33.07536)

| move | GM | why |
|---|---|---|
| **invsqrt -1 qubit @ 37 q** | **+0.30** | cost = Q x T_eq; the 44->37 step bought +4.8 GM |
| invsqrt -1 Toffoli-equivalent | +0.0002 | 1/1647 of the cost |
| dqi -1 qubit @ 900 q | +0.00074 | cost = rep x Q^2 x T |
| dqi -1 Toffoli | +0.0000011 | needs a new decoder algorithm |
| chem -1 qubit @ 405 q | +0.00082 | cost = lambda x T x Q |
| chem -1 Toffoli | +0.000025 | T 13,322 = 6,822 loaders + 6,500 heuristic |
| chem lambda_eff -1e-7 | +0.0000006 | refit-only, ~0.1 % total |

**Frontier:** #1 Z3C1oherence 33.34845, #2 No Bodies 33.10223, #3 Nic Barthelemy
33.10018, #4 Kotaro Terada 33.07974, #5 goodpjw2008 33.07404.  Public best tree
33.07536 (v135, ours).  Gap to #1: **+0.27 GM**, one invsqrt qubit or ~2.5 % on
one leg.

**Generator sources now public (the real capability unlock):**
- `tonylica/quantum-ai-32-85306-task-generators`: invsqrt (`build.py`, `carry.py`,
  `divider.py`, `lend29.py`, `v50/apply_best.py`, `base_v90.kmx`), chemistry
  (`build.py` + editable `W`/`H2_I`/`Hsym`/`tree_edges`/`angle_words`), DQI
  (decoder stages + selector).
- `prvsiyan/vqcc-verified-best-of-circuits-1106a`: refit code (`code/refit_grg.py`),
  26 versions of salt-verified members, README with measured costs.
- `alexchilton/33-08-lb-which-circuits-survive-private-salt`: the 8-salt table and
  the per-circuit price history.

## Leverage map refreshed 2026-11-21 (post v136 = 33.10022)

| move | dGM | comment |
|---|---:|---|
| **invsqrt -1 qubit @ 37 q** | **+0.2984** | the single biggest lever; 44->37 q once bought +4.8 GM |
| invsqrt -1 rotation (of 33) | +0.0487 | rotations cost 29.07 T each at eps 1.888e-13 |
| invsqrt -1 Toffoli-equivalent | +0.00670 | T_eq = 1,647.44 |
| **dqi -1 qubit @ 900 q** | **+0.0245** | cost = R x Q^2 x T, so qubits are squared |
| dqi -1 Toffoli (of 316,131) | +0.0000349 | needs an algorithmic decoder cut |
| dqi private-salt insurance (no public cost) | up to +0.0507 expected | lower per-shot failure rate at equal clean cost |
| **chem -1 qubit @ 405 q** | **+0.0272** | |
| chem -1 Toffoli (of 13,292) | +0.00083 | loaders are 2 x 3,396 of the 13,292 |
| chem -1 % T | +0.110 | |

**Frontier:** #1 Z3C1oherence 33.34845, #2 Kotaro Terada 33.10520,
#3 No Bodies 33.10223, #4-6 at 33.10018 (boristown's tree = our v136),
#7 Dan Pavlides 33.09354.  Our rows: v135 33.07531 (ref 58645864),
v136 33.10022 (ref 58646682).  Gap to #1: **0.24823**.

**What the public data says is exhausted (measured this wake):**
- chemistry loaders: at their public floor (T 13,292; the unconstrained public
  per-block minimum would be 13,286 but those bytes break the chemistry;
  `work/recon/loader_floor_2026-11-21.md`).
- chemistry lambda_eff: at its floor (46.918298 vs 46.916000 best known).
- invsqrt: every one of the 37 wires is live over ~80 % of the 60,790-gate
  stream; no pair can be merged without new synthesis.

**What is NOT exhausted (the ranked goals):**
1. **DQI qubit count 900 -> 890** (+0.245 GM) — the public DQI generator ships
   editable KMX stages (`dqi/decoder/*.kmx.xz`, `dqi/d16/*`, `dqi/selector.py`,
   `dqi/stages.json`); the four D16 arithmetic sites run sequentially and may
   be able to share their temporary wires.
2. **invsqrt 37 -> 36 q** (+0.298 GM) — needs new synthesis; the public
   generator (`tonylica/.../invsqrt/`) has the carry-borrow machinery
   (`lend29.py` transplants a free wire) that produced the last two steps.
3. **DQI private-salt insurance** (+0.05 expected, invisible publicly).

## Leverage map refreshed 2026-11-21 02:50 UTC (post v136 = 33.10022)

| move | GM delta | note |
|---|---:|---|
| **invsqrt -1 qubit @37 q** | **+0.2984** | closes the whole 0.248 gap by itself |
| invsqrt -1 rotation | +0.0487 | 33 rotations cost 959 T = 240 T_eq (14.6 % of the leg) |
| invsqrt -1 Toffoli-equivalent | +0.00670 | 1,406.31 CCX + 8.50 T + 33 rotations |
| **chem -1 % of T (13,292)** | **+0.110** | loaders 6,792 (2 x 3,396) + heuristic 6,500 |
| chem -1 qubit @405 q | +0.0272 | 118 persistent + 287 temporary |
| chem -1 Toffoli | +0.00083 | public loader floor reached at T = 13,292 |
| dqi -1 qubit @900 q | +0.0245 | cost = R(eps) Q^2 T, R fixed at 1.19126 for a clean draw |
| dqi -1 % of T (316,131) | +0.110 | |
| dqi -1 Toffoli | +0.0000349 | |

**Frontier:** #1 Z3C1oherence 33.34845, #2 Kotaro Terada 33.10520,
#3 No Bodies 33.10223, #4-6 at 33.10018 (boristown's tree = our v136),
#7 Dan Pavlides 33.09354.  Our rows: v135 33.07531, v136 33.10022 (pending).

**Equivalent targets for the 0.24823 gap:** 1 invsqrt qubit | 37 invsqrt
Toffolis | 5.1 invsqrt rotations | 2.26 % chem T | 300 chem Toffolis |
8.5 chem qubits | 10.1 DQI qubits | 2.5 % DQI T.

**Lanes closed this wake (evidence on disk):**
- chemistry loader re-splice: floor is T = 13,292 with public bytes; the
  unconstrained per-k minimum (3,393/pass) is NOT compatible with the base npz
  (4 swap candidates all FAIL the official verifier) — work/recon/loader_floor_2026-11-21.md
- loader ANF rewrite: dead, the 35 output bits are dense functions of the
  11-bit address (~670 ANF monomials each) — same file
- salt risk on the DQI: quantified at -0.05 GM expected, not zero —
  work/recon/dqi_salt_probe_2026-11-21.md

## Leverage map refreshed 2026-11-22 00:44 UTC (post v139, predicted 33.13881039)

| move | GM delta / target | note |
|---|---:|---|
| **public-release adoption v138 -> v139** | **+0.03690853 realized locally** | Leo T7421 chemistry cost 251,692,077.714951; submitted ref 58694635 |
| **invsqrt generator 39 q -> 38 q** | **+0.11680 → GM 33.255613** | predicted cost 60,114; **insufficient for the new frontier** |
| **invsqrt generator 39 q -> 37 q** | **+0.41375 → GM 33.552564** | predicted cost 58,532; beats current leader 33.51568 by **+0.03688** |
| invsqrt -1 qubit @37 q (our current lineage) | +0.2984 | DEAD: 36 is the spec floor for this lineage (all 37 wires live ~80 % of the stream) |
| invsqrt -1 rotation | +0.0487 | DEAD: the 33 angles are minimax-optimal (H26), the basis is full rank |
| invsqrt +1 salt-invariant basis function | +0.02..+0.05 | DEAD: measured margin gain is x1.0820, below the x2.96 break-even |
| chem -1 % of T (13,244) | +0.110 | public table/loader family is now at Leo T7421's measured frontier |
| chem -1 qubit @405 q | +0.0273 | DEAD: Q = persistent + max(heuristic_temp, loader_temp); heuristic 287 > loader 82 |
| dqi -1 qubit @900 q | +0.0246 | DEAD (H22): 900 wires live to the last stage, 0 disjoint pairs |
| dqi -1 % of T (316,131) | +0.110 | the only editable quantum part holds 850 of 318,972 Toffolis (0.27 %) |
| dqi salt insurance (cleaner draw) | +0.05 expected | OPEN (H23): require equal clean cost and a demonstrably lower multi-salt failure rate |

**Frontier:** #1 `Schrödinger’s cat lived` / `pjmathematician` 33.51568, #2
`Syed Asad Ali` 33.46157, #3 `codebeforework` 33.36663, #4 `Z³C¹oherence`
33.34845.  Our latest submitted tree is v139, predicted **33.13881039** (ref
58694635, pending at this snapshot); v138 scored 33.10186.  The predicted gap
to #1 is **0.37686961 GM**.

**Equivalent inverse-sqrt targets with v139's public DQI/chemistry held
fixed:** <=58,725.4560 matches #1, <=59,010.8080 matches #2, <=59,515.9632
matches #3, and <=59,613.3522 matches #4.  H24's 38 q/60,114 build misses
all four; its 37 q/58,532 build clears #1.

**Lanes closed this wake (evidence on disk):**
- invsqrt angle refit (H26): the fit is minimax-optimal and the margin ceiling
  is +0.13 GM — `work/recon/invsqrt_refit_2026-11-21.md`
- extra salt-invariant basis function (H25): x1.0820 measured margin gain
  versus x2.96 break-even — `work/recon/invsqrt_basis_probe_2026-11-21.md`
- DQI qubit cut (H22): 900 wires live to the last stage, 0 disjoint pairs
- rotation merge: 0 mergeable pairs under the correct commutation rule
- public chemistry permutations: Leo T7421's 251,692,077.714951 is the best
  distinct verified chemistry cost found; every other inspected family is
  1,713.08828307 or more cost units worse

## Current operating point — 2026-11-22 00:44 UTC

**Latest submitted tree:** v139, submission `58694635`, predicted GM
**33.13881038958233** (pending).  v138/ref `58659698` scored 33.10186 and
v137/ref `58658870` scored 33.10185.  The leader is 33.51568, so the
predicted remaining gap is **0.37686961 GM**.  One submission has been used
today; **four slots remain**.

### Ranked live goals

1. **H24 — reduce the editable 39 q invsqrt generator to a semantically exact
   37 q physical allocation (+0.41375 GM).**  This is the only active
   mechanism lane with enough upside to clear the current frontier.  A 38 q
   intermediate remains useful for validation, but the 38 q score 33.255613
   is already below #4.  The affine scan is complete: q29's lend relation is
   real, but the carry block simultaneously holds
   q29/q30/q31/q32/q33/q36/q37, so affine recoverability alone does **not**
   remove a physical wire.  Success requires a Boolean carry-chain rewrite or
   op-level allocation with a provably safe shared physical wire.
2. **H23 — DQI private-salt insurance (expected +0.05 GM, invisible on the
   public board).**  Reopen only when a public DQI has the same clean cost and
   a demonstrably lower multi-salt failure rate.
3. **H5 — public-release adoption.**  Passive radar remains mandatory at every
   wake.  v139 was adopted only after an exact 18-file SHA table, unchanged
   official verifiers PASS in moat-lab v53, an independent local chemistry
   PASS, and a full 25-row semantic queue adjudication.

### Guardrail for the next submission

A candidate is eligible only after all of the following hold:

1. exact all-input simulation agrees with the 39 q generator on phase,
   restored x-register, and clean scratch, including forced/random HMR
   outcome streams;
2. the rebuilt circuit compiles to at most 37 physical qubits (38 q is a
   research milestone, not a frontier submission);
3. the unchanged official invsqrt verifier returns PASS with cost <=58,532
   (and <=58,725.4560 to match board #1 with the public other legs);
4. the complete 18-file tree passes `harness/submit_gate.sh` with a static
   SHA receipt and an official in-kernel verifier receipt;
5. the tree bytes are distinct from v139 and every prior submission.

Evidence: `work/recon/public_harvest_2026-11-22_v139.md`,
`work/recon/invsqrt_basis_probe_2026-11-21.md`, and
`work/recon/invsqrt_lend_scan_2026-11-21.md`.


### 2026-11-23 06:2x UTC refresh (post-v147 submission + apache v173 full-manifest audit)

**Lever map after the audit — the board is now provably at its public floor:**

| leg | public floor (verifier-measured) | owner | our status |
|---|---|---|---|
| invsqrt | 60,927.57739905387 (37 q, `bb676b95f94c`) | varianceofx | **= ours**; runner-up 60,955.298422 ⇒ no public headroom |
| DQI | clean 305,033,672,024 (`6f78ecdd`, implied T 316,122.9567) | goodpjw2008 | **= ours**; best rival `1e6787a0` 305,041,576,300.78 (−7.9M behind us) |
| chemistry | 251,089,557.02151906 (table `81dbfe56d339` = `16b4f5b5`) | apache v173 manifest | **= ours** (their number vs our local differ by 2e-8) |

⇒ **Every public-release lane is closed at the floor.**  The only remaining
leverage in the whole competition is the **inverse-square-root physical width**
(one wire ≈ 1,582 cost units ≈ 0.28 GM at 37 q; 36 q ≈ 1st place).

**Ranked goals now:**

1. **H31 (CodeEvolve evolutionary width search, RUNNING on Kaggle since
   05:06 UTC, 8 h budget).**  The only automated route to a sub-39 q build.
   Harvest `search_summary.json` / `best_program.py` / `best_invsqrt.kmb` when
   the kernel completes; re-verify the best plan locally with the unchanged
   official verifier before any use.
2. **H32 (NEW — invsqrt `square_root` stage, "little-explored" in the public
   closure ledger; "other constructions of the consuming square root are
   untried").**  Cheap discriminating test: does the archived q2026-v154 ISR
   bundle contain a *different* square-root construction (the 44/46-qubit
   line's) that can be swapped in, and what does it cost in wires?  Kill
   criterion: if the bundle has only one square-root construction and its
   swap points are the same width, close it.
3. **H33 (NEW — invsqrt `table` stage, "active" on the 44-qubit line).**
   64-row table resyntheses are a public live lane; our H1 blocker is exactly
   the table program's 7-input/6-temporary schedule.  Test: take the public
   44-qubit table resynthesis *source* (if the bundle ships it) and rebuild the
   H1 table with one more input wire.
4. **Public-release radar (always on).**  8 rows adjudicated this wake, all by
   measurement; the apache archive is now harvestable file-by-file, which
   removes the last blind spot in the dataset channel.

**Guardrail unchanged and still binding:** a candidate is eligible only with an
exact 18-file SHA table + an unchanged-official-verifier in-kernel receipt, and
it must beat the incumbent on the *measured* leg costs.  No DQI member without
an official verifier receipt; no chemistry table without a local official PASS.

---

## 2026-11-25 01:2x UTC — leverage map refresh (post v148)

**Scored best:** v148 SUBMITTED (ref 58859204), predicted **33.21008**; previous
scored v147 = 33.17067.  The jump came entirely from the chemistry leg
(−893,577.67 cost units, +0.0395 GM) and is the first move in three wakes.

| leg | shipped | measured score | remaining public/known headroom | GM per unit |
|---|---|---|---|---|
| invsqrt | `bb676b95` 37 q | 60,927.577399 | Q=36 ⇒ GM +0.31; public floor on the 37-q line | largest |
| DQI | `6f78ecdd` 900 q | 305.03e9 clean | 5.78 % conditional skip; 267,934 hard-floor Toffolis; 900→882 q ⇒ +0.45 GM | largest |
| chemistry | `573d10be` + 3,334-T loaders | 250,195,979.354 | H39 (per-pass max discovery), H40 (weight refit ≈ +0.003) | small |

**Ranked goals**
1. **DQI width / skip-rate** — the only ≥+0.1 GM lever left.  H22 (width lane)
   closed on 0 disjoint pairs; the open route is a new stage design (H32-m6 is
   stage-blocked on `T = y >> 9`) or converting depth-0 Toffolis into
   conditional work (H38 proved measure-first cannot do it).
2. **invsqrt Q=37→36** — needs a live-wire count of 36 at H1; every relabeller
   confirms peak busy 37.  Needs a *different square-root construction* (H32).
3. **H39 chemistry per-pass max** — new, cheap: the 3,334 figure is a max over
   the *invoked* banks, and 5 loaders are dead weight.  −10 T/pass ≈ −0.007 GM.
4. **H40 chemistry weight refit at fixed words** — ceiling +0.003 GM (NR-0207).
5. **Public-release radar** — 88-row queue; 21 rows adjudicated by measurement
   this wake; nothing beats v148.

## 2026-11-25 12:0x UTC — leverage refresh after v149 (33.21179)

The chemistry score is `lambda_eff * T_total * Q_total`, and with the shipped
tree the three factors are now *fully* accounted for:

| component | value | lever? |
|---|---:|---|
| `lambda_eff` | 46.914325 | pinned: error_1 = error_2 = 20.000 mHa and E_gap = 3.914898 sit exactly on the gates (H43 killed the `brot` trade) |
| ANGLE Toffolis (both passes) | 6666 = 2 × 3333 | **the live chemistry lever** — 5 old loaders still cost 240–245 each |
| state-prep heuristic | 4550 | C-sensitive (C=16 → 2101) but blocked: C is pinned by error_2 and any change rebuilds all 15 loaders (H44) |
| Givens rotations | 1950 = 2·75·(2·7−1) | fixed by N=76 and brot=7 |
| `Q_total` | 405 = 83 persistent + 35 word regs + 287 inner temp | angles_temp = 82 is below inner_temp = 287, so **shaving loader ancillas buys nothing in Q** |

| leg | shipped | measured score | remaining public/known headroom | GM per unit |
|---|---|---:|---|---|
| invsqrt | `bb676b95` 37 q | 60,927.577399 | Q=36 ⇒ GM +0.31; needs a new square-root construction (H32/H41) | largest single lever |
| DQI | `6f78ecdd` 900 q | 305.03e9 clean | public DQI frontier closed (38 files scanned); 900→882 q ⇒ +0.45 GM | largest total, blocked |
| chemistry | v149 loaders + `573d10be` | 250,157,973.261 | **5 loaders at 240–245 → 215 would be +0.21 GM** (H42); H44 (shape C) and H40 (refit +0.003) | now the best-understood lever |

**Ranked goals**

1. **H42 — chemistry plan search for k = 0,1,5,7,11.** The plan machinery is now
   exact and machine-checked (`chem_plan.py` / `chem_rec.py` / `chem_struct.py`),
   the targets are reachable in principle (all 15 batches have the same
   dimension profile), and goodpjw's own 123–132 products per loader are far
   above the rank bound (≈8 products per output) — so the scheme is not
   exhausted.  Needs a *structured* product search; a random one is dead on
   arrival (probability ≈ 2^-905 per product).
2. **H41 / H32 — invsqrt 37 → 36 q** (+0.307 GM).  Unchanged; 185 leader tools
   confirm 37 is the peak busy width of the published construction.
3. **H44 — factorization shape C** (potentially +2 GM, but only after H42 can
   rebuild the loaders for a new table).
4. **DQI width / skip-rate** (+0.45 GM) — H22 closed, H32-m6 blocked on
   `T = y >> 9`.
5. **H40 — weight refit at fixed words** (+0.003 GM ceiling, CPU-only).
6. **Public-release radar** — the queue tool's kernel/dataset bug is fixed; the
   19 wrongly-closed kernel rows are being re-adjudicated by measurement.

---

# 2026-11-26 01:1x UTC refresh (post v150 = 33.25564, goodpjw v21 chemistry)

**Frontier moved by adoption, not by our own build:** the public line
(goodpjw2008) reached 33.25564 and we adopted it the same wake (v150, ref
58918753).  Board top is still far ahead (Entangled Team 33.85279); the
harvestable public frontier is the 33.25xxx line.

**Leverage map (updated at GM 33.25564, chemistry T 13,114):**

| lever | unit | GM per unit | note |
|---|---|---|---|
| chemistry | 1 loader-Toffoli | **+0.00169** | loaders run twice; 5 group-start loaders at 240–245 vs 205–214 |
| chemistry | 1 heuristic/state-prep T | +0.000845 | 6,500 T, C-sensitive, blocked by error_2 |
| invsqrt | 1 qubit (37→36) | **+0.31** | unchanged construction needed |
| invsqrt | 1 Toffoli | +0.0079 | |
| DQI | 1 qubit (900→882) | +0.45 | blocked |
| DQI | 1 Toffoli | +3.5e-5 | |

**Ranked goals**

1. **H48 — group-start chemistry loaders k = 0,1,5,7,11.**  Now the only
   chemistry headroom: 5 × ~28 loader-Toffolis = **+0.24 GM**.  We have
   goodpjw's decoded plan format (PACK blob + `build_loader`/`build_window`),
   the exact dead-word budget per batch (k11 = 240, k7 = 131; k0 = 5, k1 = 67,
   k5 = 60), and a measured structural difference: wired = 82 features
   (68 bank-only + 14 low/mixed) + 123–132 products; group-start = 144
   features (5 bank-only + 139 low/mixed) + 96 products.  Attack k11 first;
   pre-registered: nP ≤ 157 within one build day or the 82-feature approach for
   group starts is killed.
2. **H41 / H32 — invsqrt 37 → 36 q** (+0.31 GM).  Unchanged.
3. **H44 — factorization shape C** (+ up to 2 GM) — blocked on the 20 mHa gate.
4. **DQI width / skip-rate** (+0.45 GM) — blocked.
5. **H40 — weight refit** (≤ +0.003 GM).
6. **Public-release radar** — v150 came straight out of the queue within one
   wake; keep 4 detached adjudicators running every wake.

## 2026-11-28 leverage refresh (after v153 adoption)

The public frontier is now **33.29012** (V33).  The leaderboard top is
**34.77295**, so the public floor is ~1.48 GM below the leader and the gap is
still 100% unpublished.

Measured leg values at v153 (the numbers any new idea must beat):

| leg | cost | marginal value |
|---|---|---|
| invsqrt b08370f2 | 60,769.42127769003 (37 q, 1405.375 Toff) | +0.3051 / qubit, +0.00789 / Toffoli |
| DQI b183c793 | 305,031.4e6 (board draw) | +0.0247 / qubit |
| chemistry f2b6cc37 | 249,043,677.37 (T 13,108, Q 405, lambda 46.9120125) | +0.00085 / loader Toffoli |

**Ranked goals (updated):**
1. **Chemistry loader Toffolis.**  T 13,108 -> the V33 release itself shows the
   lever: 257 live words moved + 3 loaders re-solved = lambda 46.91427 ->
   46.91201 (+0.0039).  The next step is the group-start loaders (k0,k1,k5,k7,k11
   are still 240-245 CCX each) = up to +0.24 GM.  CodeEvolve chemistry bundle
   is ready; the deterministic reuse family is measured dead, so the search must
   do structural rewrites.
2. **invsqrt 37 -> 36 q** (+0.31 GM) — unchanged, construction-bound.
3. **DQI width** (+0.45 GM) — blocked (no generator for our 900 q family).
4. **Word descent** (adopt V33's method: move live words, refit, re-solve the
   affected loaders) — each round is ~+0.0005-0.002 GM and V33 did three rounds.
5. **Public-release radar** — the frontier moved +0.033 GM in 36 h; the queue is
   the highest-expected-value channel and must be adjudicated every wake.

## 2026-11-30 leverage refresh (after v158 scored 33.32780 and the public catalogue landed)

The public frontier is now **33.32784** (dennis6886's tree) and we are at
**33.32780** — 0.00004 behind, i.e. tied inside salt noise.  Top-4 line is
**33.82446**, so the gap to #4 is **+0.49666 GM** and the gap to the leader
(34.93746) is +1.61 GM.

**What changed in the world.**  `manwithacat/vqcc-apache-public-circuits`
(10.26 GB) is the **complete catalogue of all 818 public circuits** with their
official-verifier costs.  Recomputed from its manifest:

| leg | public minimum | ours (v158) | verdict |
|---|---|---|---|
| invsqrt | 60,566.4906 (`c52e0b94`, 36 q) | 60,566.49055755214 | **tied, exact** |
| dqi | 305,024,406,163.35 (`6f292c66`) | the same file | **tied** |
| chemistry | **249,036,492.0533** (`7e1d1d91fe04`) | 249,036,492.05325943 | **tied, exact** |
| chemistry loaders | min `T_angles` = **6,608** (= 3,304/pass) over all 506 rows | 3,304/pass | **tied** |

**⇒ We are on the public frontier in all three legs, and the public frontier has
no shorter chemistry loaders than ours.**  Any further gain must be a *new
mechanism*, not an adoption.  The catalogue's own stage map says where the
public frontier is still moving: DQI `extract` / `middle` / `synthesis` are
**active**; invsqrt `square_root` is **little-explored** ("about an eighth of
the 44-qubit pick and never changed in a public edit") and `divider_phase` is
closed-scoped but "the divider's construction itself is less explored";
chemistry `weights` / `loaders` / `table` are all **closed-scoped** (scoped to
the *current* design and word table, not closed at a floor).

**Measured leg values and their marginal prices (unchanged, re-verified):**

| leg | cost | marginal value |
|---|---|---|
| invsqrt `c52e0b94` | 60,566.49055755214 (36 q, 1,446.31 Toffoli/shot) | +0.00676 / Toffoli/shot (linear in `Q×C`) |
| DQI `6f292c66` | 900 q, 316,113.35 Toffolis/shot, clean-board 305,027,519,333.88 | +0.0247 / qubit, +0.0352 / 1,000 Toffolis/shot |
| chemistry `cb4ff0b9` | 249,036,492.053 (T 13,108, Q 405, λ_eff 46.91065903646806) | +0.001693 / loader Toffoli/pass, +0.02743 / qubit in Q_total, +0.002366 / 0.01 of λ_eff |

**Ranked goals (re-ranked 2026-11-30):**
1. **H51 — chemistry loader *plan* search on our own family (+0.63 GM ceiling).**
   We now have the exact loader IR (lift ⇄ emit) and our family is a
   *chained mixed-cache construction* that the public 403-family corpus does
   not contain.  Measured: 11 loaders pay 123–131 products, 4 pay 96; the gap
   is the target.  Cheapest test: a plan enumerator over (cache set on the 82
   wires, GF(2) readout) with the IR's exact 2,048-address checker.
2. **H52 — `brot=6` chemistry word width (+1.1 GM if λ_eff ≤ 46.4438).**
   Two GPU kernels RUNNING.  Cheapest test: harvest `final_metrics.json` and
   compare λ_eff against 48.0844 (R=8) / 46.4438 (R=9).
3. **DQI Toffoli lane** — the public frontier moved to dennis6886's
   `bdf9ad29dc763ecf`, which saves **exactly 2 Toffolis/shot** (paired
   2,048-shot, seed 20261130: 316,122.946 vs 316,120.946) ⇒ **+0.00007 GM**,
   far below draw noise, and it carries a rare-syndrome error risk ⇒
   **dominated, not adopted**.  The DQI GF(2^12) bilinear lever is **closed
   with an exact certificate** (full tensor).  The DQI **width** lever is
   **closed by measurement** (peak simultaneous live wires = 900).
4. **invsqrt 36 q is the floor** (exhaustive audit: 1,789 Toffoli-like gates,
   1,446.30/shot, **none removable**; 36 q is the packing floor).  The only
   named opening left is the catalogue's `square_root` stage, flagged
   **little-explored** — a new architecture, not a rewrite.
5. **Public-release radar** — now much cheaper to adjudicate: the 818-row
   catalogue prices every public circuit without downloading it.  Keep the
   radar on, but adjudicate *from the catalogue* first.
6. **Capability harvest is now a first-class goal**: the catalogue's author
   ships source-level tooling (loader IR compiler, 519-row negative-results
   ledger, QHDL + identity registry, dfthc-refit, DQI fast ranker, exact
   bilinear certificates, loader formal checker, modular parts catalogue).
   Adopting those *is* the cheapest route to a new mechanism.

## Leverage map refresh — 2026-12-01 00:45 UTC (CORRECTED: the chemistry PARAMETER count is the lever, not the address count)

**The single most important new fact:** the chemistry error is bounded below by
`tail(R·min(B,C))`, a property of the *target*; **but the ANGLE loader is not
priced per address.** Every loader product's value table `M[bank, low]` has
GF(2) rank ≤ 4, so `products ≥ Σ_o rank_o/4`; measured `Σ_o rank_o = 413…480`
per loader ⇒ floor **2,867/pass** vs the 3,304 we ship, and the rank is
**invariant in the bank count** (77 banks → 6,547; 31 → 6,499, −0.73 %). So
pruning `B` does **not** cut the loader. What it does cut is the **official
`heurT` and `Q`**, which depend on `R·B·C`.

| rank | lever | expected GM | state |
|---|---|---|---|
| **1** | **H56 chemistry parameter-count lever** (prune `B` at fixed `R=9,C=46`; `heurT` 6,500→4,234, `Q` 405→386) | **+2.7233 at B=46** (B=64 +1.4133; B=96 −0.344, B=112 −0.933) — priced with the MEASURED loaders (3,316/pass at B=46), not the assumed-invariant 3,304 | **TESTING** — the **loader side is SOLVED** (synthesised + officially verified: 3,316/pass at B=46, 3,467 at B=64); the gate is now purely the fit (continuous E2 17.6 @112, 26.4 @96 stalled) + β=7 QAT |
| 2 | loader plan **at the rank bound** (2,867 vs 3,304, needs 109 not 136 products) | **+0.79 max** (1 Toffoli/pass = 0.001693 GM) | **NEW (H57)** — the search code **does** exist (ThemBones `chem_c4_build.py` wired path + `--inj` plans + `chem_c4_g0plans.py`/`chem_c4_ns.py` annealer); its default plans are 8 % worse (229 vs 212 on `angle_k_4`) and cannot close `angle_k_0`, so this is a plan-search problem, not a missing capability. Zero accuracy/quantisation/draw risk (npz untouched) |
| 3 | `(6,127,69)` same-parameter re-split | **+0.03** (Q 404 vs 405) | dead — superseded by H56 |
| 4 | DQI / invsqrt / chemistry-word / chemistry-plan / λ_eff levers | ≤ +0.0002 each | all **closed** (exact certificates or measurements) |

**Break-even loader cost at B=46: `L_crit = 4,760/pass`.** We ship 3,304, so a
490-address family only has to *match* our rate; it does not need a better
Toffoli/address ratio. The "loader re-plan worth +4.6…+7.8" row is therefore
**withdrawn**.

**Consequences for strategy.**

1. **Stop looking for chemistry gains in the word table, the plan, `λ_eff`, or
   the address count.** All are closed with measurements or proofs. The only
   remaining degree of freedom is the **parameter count `R·B·C`** (through the
   official `heurT` and `Q`), at fixed rank `R·min(B,C) ≥ 414`.
2. **Rank ≥ 414 is the practical floor** (our fit wastes 5.70× of `tail`), so a
   "smaller shape" only helps if it keeps the rank. Any shape with
   `R·min(B,C) < 290` is provably impossible and must not be tested again.
3. **The loader is no longer the lever** (it is 3,304 of 13,108 T and does not
   move with the shape). The win is `heurT` (6,500 of 13,108) plus one qubit of
   `Q`.
4. **invsqrt, DQI and the DQI draw are fully closed** on every axis we can
   measure (salt, width, bilinear, Toffoli, 36 q floor). The composite GM is now
   chemistry-only.


## 2026-12-01 03:3x — leverage re-rank after H56 kill + H58 closure

**The top-4 gap is +0.49666 GM and every leg is now measured to its own frontier.**
Exchange rates (unchanged): chemistry 1 loader Toffoli/pass = 0.001693 GM, 1 qubit of
`Q` = 0.02743, `lambda_eff` 1 % = 0.11 GM; invsqrt 1 Toffoli/shot = 0.00676, 1 qubit ≈
0.0016; DQI 1 qubit = 0.0247, 1,000 Toffolis/shot = 0.0352, 1 failed shot = −0.0508.

| lever | what it would take | worth | status |
|---|---|---:|---|
| **chemistry loaders (H57)** | L 3,304 → ≤ 3,019/pass (−8.6 %) inside the hard 128-qubit cap, with no accuracy/quantisation/draw risk (npz untouched, only the 15 `.kmb` change) | **+0.497 = the whole gap** (+0.79 at the proven 2,867 floor) | **the only live lane.** Plan search inside the construction is exhausted (H51); the ThemBones engine is worse at this shape (≈3,570, cannot close `k=0`); needs a new synthesis formulation |
| chemistry shape `(9,B≤64,46)` (H56) | a factorisation at ≤20 mHa with B ≤ 64 | +1.41 … +2.72 | **KILLED**: continuous E2 20.89 mHa at B=104 and 25.67 at B=96 |
| chemistry `Λ` via the row gauge (H58) | any `Q ∈ O(46)` per bank | up to +1.6 in principle | **CLOSED**: the shipped basis is the gauge optimum (0/30 random restarts beat it) |
| chemistry `Λ` via a new factorisation (H50) | a different `G = w w^T` at the same 20 mHa corner | +0.11 per 1 % of `lambda_eff` | at the public frontier (283/291/308); 48k-eval search gained 0.003 % |
| all three legs, public-component swap | a public tree beating v158 | ≤ +0.00002 | nothing in the catalogue beats us (`manwithacat/vqcc-apache-public-circuits`: our three legs are each the public minimum to the last digit) |

**Ranked goal: (1) H57 loader synthesis — the only route to the gap. (2) keep the
public catalogue swept every wake (cheap, and it is the only way an adopted release
can land). (3) nothing else: invsqrt, DQI, the DQI draw, `lambda_eff`, the address
count, the shape, and the word table are all closed with measurements or proofs.**

### Correction to the loader floor (2026-12-01 04:1x) — "2,867 proven" is now "2,867 heuristic; 1,635 proven"

The `Σ_o rank_o/4` argument bounds the number of **terminal products**, not the
total gate count: a degree-4 monomial `(a·b)·(c·d)` costs 3 AND gates but enters the
readout as *one* terminal, so the bound is `total ANDs ≥ Σ_o rank_o/4` and nothing
stronger. Measured (`work/recon/chem_loader_rank.json`, 77 banks × 16):
`Σ_o rank_o = 413…480 per loader` (mean rank 14.55 over 30 outputs) ⇒
**proven floor 1,635–1,650/pass**, while 2,867 (82 cache + 109 products) is a
*heuristic* floor that assumes the cache ANDs are unavoidable on top of the terminals.
So:

* hard bound **1,635**/pass, heuristic floor **2,867**, ours **3,304**, target **3,019**.
* 3,019 is 1.85× the hard bound ⇒ **not excluded by any proof**, but it needs ~65 %
  of the remaining slack, which the plan-level search (H51: 0 duplicate products,
  0 affine products, every feature used) could not find in 15 loaders.
* the design family looks Pareto-flat at ~220/loader from both sides: the static plan
  gives 82 cache + 123–131 products (205–213) and the sliding-window gives 144 cache +
  96 products (240) — i.e. trading 30 products for 62 cached ANDs, in both directions.

**Cheapest next probe (≤ 30 min, zero risk, priced at up to +0.24 GM):** the four
sliding-window loaders (k1, k5, k7, k11) cost **240** each = 144 cached + 96 products,
while the static construction costs **205–213** elsewhere. If a *static* plan exists
for those four readouts, each drops by ~30 ⇒ −120/pass ⇒ **+0.20…0.24 GM** with the
npz untouched. The published compiler (`work/tools/chem_loader_plan.py`) can emit a
static plan given `P`; what is missing is the **plan generator** for an arbitrary
target set — the same missing capability as H57, but scoped to 4 loaders instead of a
new construction. Do this before any new synthesiser.

---

# Leverage map refresh — 2026-12-01 09:0x UTC (frontier jump: the public DQI census)

## The one-line leverage map

The competition score is the geometric mean of three `REF_i / cost_i` ratios, so a
**−3.85 % cost cut on exactly one leg** moves the board GM from 33.40535 to 33.85905
(the current top-4 line, David Pilný).  **One leg, one number.**  At 900 q the DQI's
`Q²` factor makes one qubit worth **+0.0218 GM** and one Toffoli worth **+2.94e-5 GM**
— i.e. the DQI must give up **thousands** of Toffolis, not tens.

| leg | ours (board) | what a −3.85 % cut needs | public frontier | lane status |
|---|---:|---|---|---|
| **DQI** | 305.024406163e9 (900 q, 316,113.3539 T/shot) | **−12,525 T/shot** (or 885 q — **closed**) | 305.022264877e9 (`3fb3bafb`) — **we ARE the frontier** | **H59** (407 "unconditional calls", +0.51 GM, blocked on a missing artifact) · **H63** (HMR+classically-controlled-CZ uncomputation, the seed paper's own lever) · conditional routing (factor-2 on branch-dependent multiply-accumulates) |
| invsqrt | 60,145.74372813685 (36 q, 1433.7493 T/shot) | ≤ **57,835** | 60,145.74 — **we ARE the frontier** (yalickj `480efcfb`) | H49 (new architecture, +0.31 GM, blocked); `square_root` stage = **little-explored** per the public stage ledger; **phase tuning closed** |
| chemistry | 249,036,084.0084954 (405 q, T 13,108, λ_eff 46.91058217) | ≤ **239,116,000** | 249,036,084.01 — **we ARE the frontier** (yalickj `a066c07f`) | **H48** bilinear-rank search for the 4 group-start loaders (+0.205 GM if a static plan exists; the *reuse* variant is now KILLED) · λ_eff gauge exhausted (H58) · shape/prune killed (H56) |

## What the 2026-12-01 public census changed

1. **We hold the public frontier on all three legs simultaneously** (invsqrt
   `480efcfb`, chemistry `a066c07f`, DQI `6f292c66` ≡ `3fb3bafb` to 0.0007 %).  There is
   **no adoptable public tree left** — the only way to move is a mechanism, and the
   mechanism has to be ours.
2. **The DQI width lane is closed on public data** (4 independent narrow builds, all
   worse) — the "spend qubits to save gates" exchange rate at Q = 900 is **702 Toffolis
   per qubit**, so every ancilla-spending idea is dead at the DQI leg and alive only at
   the chemistry leg (**65 Toffolis per qubit** at Q = 405).
3. **The DQI measure-first lane is closed on our bytes** (0 candidate sites in
   318,962 Toffoli-like ops) and the DQI conditional machinery is nearly exhausted
   (4,918 regions, 49,124 Toffolis inside, 5.78 % skip rate, 2,839 Toffolis/shot saved).
4. **The public stage ledger says where NOT to look**: DQI `scan` is *closed-at-floor*
   (11 Toffolis/point), `prep` has no Toffolis, `middle`'s convert-pair replacement is
   *closed on price*.  The live stages are `extract` (continued-fraction products and
   divisions) and `synthesis` (locator/evaluator unrolling).

## Ranked goals

1. **H63 — the HMR-uncomputation census** (arXiv 2610.23832, the seed paper of our own
   competition): *uncomputing a temporary logical-AND wire can use one HMR + a
   classically-controlled CZ instead of a Toffoli — **1 Toffoli saved per temporary-AND
   wire***.  We need **≥ 12,590** convertible pairs to close the top-4 gap.  This is a
   **census on our own netlist** (we rebuild the Tony-Li DQI generator byte-for-byte
   locally, so the build lane exists).  The census is running
   (`work/tools/dqi_hmr_census.py`).  **The stage-level version of this lever is already
   priced and killed** (NR-0084: replay/HMR of the `unextract` stage, 118,546 static T →
   kill; NR-0081: HMR release/recompute, 889→888 q at +424 T → partial) — only the
   per-wire census is unpriced.
2. **H59 — watch yalickj's release stream** for the "407 unconditional calls" artifact.
   Worth +0.51 GM and it would be a #4 slot, but the kernel does not exist yet.
3. **H48 — the bilinear-rank search** for a static plan on k1/k5/k7/k11: the *reuse*
   variant is KILLED (a published static plan's products cannot express the group-start
   deltas — the plans are batch-specific), but a *new* product set over the wired 82-AND
   space is still open and worth +0.205 GM.
4. **Conditional routing** (arXiv 2610.22367): a factor-2 cut on any branch-dependent
   multiply-accumulate (`(3n²+17n−2)/2`).  Our `extract` and `middle` are exactly that
   shape; our ledger prices a 12-bit GF product at 42 T and extract at ≈1,117
   product-equivalents ⇒ routing a few hundred products would deliver a large fraction of
   the −12,525 needed.  Needs a **target search over our own netlist**, not a re-plan.
5. **H62 — label our own `dqi.kmb`** against the 137 tagged public cards (a lookup) ⇒ the
   stage profile of the bytes we ship, which is the map H59/H63/H64 need.
6. **H49 — invsqrt at 36 q** (a new consuming-square-root construction; the `square_root`
   stage is the only "little-explored" stage in the public ledger).  +0.31 GM, big build.

# H30 — q2026-v154 ISR generator lane (preregistration)

**Pre-registered 2026-11-23 01:35 UTC, before any H30 test was run.**

## Claim

The q2026-v154 ISR generator (preserved at `work/gens/q2026_v154/isr/`, which
builds byte-exactly locally) can emit an inverse-square-root circuit **narrower
than 39 wires** without changing its function, and the resulting official score
is low enough to beat the current leader board.

## Why this is the right target

* Our scored best (v146, board **33.17029**) needs an inverse-square-root
  cost <= **57,407.3438787498** to match `Entangled Team` (33.83493) and
  <= **58,934.1648** to beat codebeforework (33.54018), with the DQI and
  chemistry legs held at v146's verified values.
* `cost = Q × toffoli_equivalent`.  The best per-shot circuit we can build
  today is the 39 q generator build (`work/gens/tony_invscale`) with
  toffoli_equivalent **1,581.954652990519** (per-wire 1,581.954652990519):
  * Q=37 → 58,532.10 → GM **33.6168** (2nd place)
  * Q=36 → 56,950.16 → GM **33.9252** (1st place)
* The q2026-v154 ISR generator exposes exactly the knob the H24 lane proved
  was necessary: `r64_inv_stack_xcrun.py` honours
  `I39_CAPS="H1=39,DIV1=39,DIV2=39,END=39"` (per-tag planning caps) and the
  final `inv_i39_relabel.py` sets the qubit count to the circuit's **peak live
  width**, not to a fixed 39.
* The same bundle also contains `invsqrt_fc_narrow.py` (checkpoint-schedule
  carry narrowing: fewer carry wires for more ANDs) — the H30 mechanism for
  the *adder* part of the width.

## Cheapest discriminating test (T1)

Run the generator unchanged except for `I39_CAPS`, at a strictly smaller cap,
and measure:

1. does the pipeline exit 0 and emit a circuit?
2. what is the relabelled peak live width (i.e. the new qubit count Q)?
3. what is the official inverse-square-root score?

**T1 settings (in order):** all four tags one narrower
(`H1=38,DIV1=38,DIV2=38,END=38`), then 37, then 36.  Each run costs ~5-8
minutes of wall clock on this box (the byte-exact reference build took ~6 min).

## T1 results

### T1a — all four tags one narrower (`H1=38,DIV1=38,DIV2=38,END=38`)

**Outcome: INCONCLUSIVE (the planner refuses the cap), not a kill.**

```
per-tag caps: {'H1': 38, 'DIV1': 38, 'DIV2': 38, 'END': 38} (others 39)
  ... invsqrt_fw_chiprog.py:499  emit
  assert sched is not None, "no schedule within %d temporaries" % budget
AssertionError: no schedule within 1 temporaries
EMIT FAILED (no .kmx)
```

Anatomy (from the reference run's emit log): the baseline plan is
`FC17 r24 undo: cap 39 live 37 C 2` — **37 live wires + 2 clean ("C") wires
= 39**, and the emitted file is `wires 40, peak busy 39` before
`inv_i39_relabel.py` folds it to 39 labels.  The failure is inside the
**H1** section (`invsqrt_fc2_patch_h1c.py:889 c.tag("H1")` →
`st_main_h1c` → `_sword_g0` → `table(bw)` → `chiprog.emit`), whose budget is
`max(1, c.cap - c.live)`: at cap 38 with live 37 the budget is **1**, and the
H1 accumulator's schedule for that word width needs **2** temporaries.

Consequences:

* The binding constraint is **not** the cap value but the *live* count at the
  H1 stage: a 38 q plan needs `live <= 36` there (so that C = 2 still fits),
  or an H1 accumulator schedule that needs only 1 temporary.
* The peak live width is set by the H1/MAIN section (37 live + 2 clean), not
  by the DIV/END sections, so lowering `DIV1/DIV2/END` alone cannot help.
* `invsqrt_fc_narrow.py` is the tool that is supposed to trade clean wires
  for ANDs; the cfg already has `"narrow": 1`, so the *default* narrow
  schedule is already exhausted at this program width — the next lever is
  the word width (`cfg["m"]`, `bt`, `br`) or a different `prog/*.json`.

### T1b (next) — same generator, different knobs

* `I39_CAPS` on DIV/END only → expected no-op on the peak (T1a anatomy);
  run only as a control.
* `cfg["m"]` / `bt` / `br` / `prog/q18_p7.json` variants → change the H1
  accumulator width so that a 1-temporary schedule exists at cap 38.
* `invsqrt_fc_narrow.py` with an explicit smaller clean-wire count `C`.
* Apply the leader's *circuit-level* tools (`invsqrt_fc_s18cubrank.py`,
  `r54_inv_tail_sat.py`, `invsqrt_pp_*`) to the **public 37 q** circuit
  `bb676b95f94c`: each Toffoli removed at Q=37 is worth **+0.0067 GM**, so
  -30 Toffolis would be worth ≈ +0.20 GM.

## Pre-registered criteria

* **SUCCESS (build lane):** pipeline rc=0, official verifier PASS, and
  official score **<= 58,934.1648** (beats codebeforework, GM >= 33.5402).
  *Stretch:* score <= **57,407.3438787498** → GM >= 33.83493 (matches the
  leader).  A score <= 55,000 would take 1st place outright.
* **PARTIAL:** pipeline rc=0 and official PASS, but the score is between
  58,934.1648 and 60,927.57739905387 (i.e. better than the public 37 q build
  but not enough for 2nd place) → keep the artifact, refine the caps, do not
  submit.
* **KILL:** the pipeline cannot emit a narrower circuit (rc != 0, or the
  planner refuses the cap) **and** `invsqrt_fc_narrow.py` cannot be applied to
  the 39 q reference at a lower clean-wire count → the ISR generator lane is
  closed and the campaign returns to the chemistry / DQI generator lanes.
* **NEVER KILL:** a *higher* score than 60,927.57739905387 is not a kill, it
  is simply a worse configuration — try the next cap value.

## Constraints (durable rules)

* A candidate only enters a submission tree after the **unchanged official
  inverse-square-root verifier** PASSes on the exact bytes
  (`work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py`).
* A candidate DQI member still needs an official in-kernel receipt (the rule
  adopted after the v145 failure).
* Nothing is submitted except through
  `harness/submit_gate.sh <tree> <sha_table> <receipt> <label> --submit`.
* Never resample identical bytes; <= 5 submissions/day (3 used today after
  v146? — **1 used today**, v146, 4 slots left).

## Evidence so far

* `work/recon/q2026_v154_generator_sources_2026-11-23.md` — the discovery.
* `/tmp/opencode/isr_build.log` — the reference build, exit 0, every
  `SHA256SUMS` entry MATCH (the generator works locally).
* `work/tools/h30_isr_caps.py` — this lane's driver.

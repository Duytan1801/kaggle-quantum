# AUDIT — decision process / why the BUILD never starts
**Date:** 2026-12-03 · **Mandate:** decision-making and time allocation only (pipeline architecture, technical capability and literature are covered by other agents).
**Sources (bounded reads):** `work/RESEARCH_STATE.md` (2,837 lines; read all), `work/GOALS.md` (696), `work/CALIBRATION.md` (1,030), `work/RESEARCH_DOCTRINE.md` (168), `harness/CONTINUE_PROMPT.md` (186), `KERNEL_WATCH.md` (lines 1–82 + 231–330), `work/harvest/ADOPTED.tsv` (2,191 lines), plus the recon notes cited inline.

## VERDICT (one line)
The campaign cannot start a BUILD because its prompt puts release adjudication before hypothesis work, and because it interprets "CONFIRMED ≥ +0.05 GM" as "the mechanism already works" — so every confirmed lane is forced through another probe, re-labelled "capability-blocked", and re-priced on the next word table; in 2026-12-01…03 it produced ~232 release verdicts and **zero** new circuits while two priced lanes summing **+0.4739 GM** sat unbuilt for at least four consecutive wakes.

---

## Q1 — How wake time is actually spent (counts and timestamps)

**Wake cadence:** 2 h (`harness/CONTINUE_PROMPT.md:4`). `KERNEL_WATCH.md` carries ~30 timestamped wake summaries from 2026-11-18 to 2026-12-03 (lines 105–330); **5 fall on 2026-12-03 alone** (lines 299, 306, 315, 320, 327).

**(a) Adjudicating public releases — dominant activity.**
`ADOPTED.tsv` rows by date: 387 (11-19) · 265 (11-21) · 108 (11-22) · 127 (11-23) · 210 (11-25) · 334 (11-26) · 137 (11-28) · 151 (11-29) · 162 (11-30) · 69 (12-01) · 93 (12-02) · **70 (12-03)** ≈ **2,113 verdicts** in 12 days, **232 in the last 3 days**. Single-wake bursts: **57 rows** (12-02 00:2x, `KERNEL_WATCH.md:263`), **42 rows** (12-03 02:4x, `:315`), **30 rows** (12-03 01:4x, `:312`), 25, 24, 19, 13 in earlier wakes (`RESEARCH_STATE.md:154, 212–214, 1097–1098, 1230`). Verdict mix (all-time): 707 rejected · 447 out-of-scope · 369 dominated · 272 research-ledger · **59 adopted** · 43 adopted-knowledge · 42 no-candidate. Since 12-01: 74 out-of-scope, 58 research-ledger, 46 dominated, 43 adopted-knowledge, **5 adopted** (one of them the single v161 tree, `ADOPTED.tsv:2122`). **≈97 % of adjudications produce no bytes.**

**(b) Measuring / closing hypotheses — second dominant activity.**
`RESEARCH_STATE.md` contains **46 "KILLED"**, **26 "CLOSED"**, **11 "capability-blocked"** mentions. Recent wakes close 3–7 lanes each: 12-02 01:0x (`H71`, 2606.04038; `KERNEL_WATCH.md:266`), 02:3x (`H70` + 3 routes of H72 + 7 papers; `:268`), 04:3x (`H73/H74/H75` + 57 paper verdicts; `:270`, `RESEARCH_STATE.md:2512–2561`), 16:2x (`H76/H77`; `:283–288`), 17:2x (`H78` killed twice, `H22` blocked, 25,000 edit trials; `:292–298`), 12-03 05:1x (H72 cheapest test closed; `RESEARCH_STATE.md:2818–2826`). Measuring includes **240 official DQI verifier runs** (48 salts × 5 files, `:293`), and 16,263 + 9,912 + 3,304 local edits re-checked by a *public* audit (`:297`).

**(c) Actually building a new circuit/generator — effectively zero.**
Every one of the ~41 submissions v121–v161 is an adoption of someone else's bytes (59 `adopted` verdicts; e.g. `ADOPTED.tsv:2122` v161 = aaronflouro's tree; `RESEARCH_STATE.md:2732–2745`). What *was* built in the last window is tooling, not circuits: loader synthesiser (12-01 02:20, `KERNEL_WATCH.md:258`), two GPU prune kernels (12-01 00:50/00:55, `:254,256`), chem-loader census kernel (12-02 06:4x, `:276`), H78 salt harness (12-02 16:2x, `:289`), Q899 *need* registration (12-03 02:4x, `:318`). The two real generator-build lanes were both killed by measurement: ISR CodeEvolve — 550 programs, 138 built, **every one Q=39**, `width_win=0` (`RESEARCH_STATE.md:1992–1998`); chemistry CodeEvolve — no better variant. **Ratio: ≈2,113 releases adjudicated vs 0 own new circuits; last 3 days: 232 adjudications vs 0 circuits.**

**Is the queue eating the turn? Yes — structurally.** `CONTINUE_PROMPT.md:128` says "PUBLIC-RELEASE QUEUE — check this FIRST, every wake"; step 2b (`:146`), the MCP research-first block (`:24–51`) and model-driven search (`:53–102`) all precede the actual hypothesis step at `:162`. When the queue is empty the pipeline manufactures more work (four "blind sensor" repairs in 3 days: paper transport 12-02 00:5x `:265`, ledger dedupe 02:1x `:269`, forum 04:3x `:270`, need_sweep 06:4x `:273`). There is no step that says "stop measuring and build".

---

## Q2 — The two CONFIRMED +0.05 GM lanes: never given a full wake

**Facts.** H79 (published Q899 DQI decoder, 301.53B, 0/0 errors, priced **+0.1284 GM**; `RESEARCH_STATE.md:2782–2802`, `ADOPTED.tsv:2148`) and H72 (193.5 CCX excess on the five hard loaders, priced **+0.3439 / +0.3367 GM**; `RESEARCH_STATE.md:2756–2769`, `KERNEL_WATCH.md:309`) sum **+0.4739 GM** (`RESEARCH_STATE.md:2830–2831`, `KERNEL_WATCH.md:322`) against a gap to #4 of **+0.45669 GM** — by doctrine (`RESEARCH_DOCTRINE.md:29–33`) both qualify for SPRINT. At the displayed precision they clear the bar by only **+0.017 GM**, which is exactly why a full wake is needed.

**Have they ever had a full wake? No.** Timeline after they were declared "the only route" (12-03 01:4x, `KERNEL_WATCH.md:306–313`):

| wake | timestamp | what actually consumed it | build progress |
|---|---|---|---|
| 1 | 2026-12-03 01:4x (`:306–313`) | v161 adoption/submission, **30 queue rows**, two-lane *pricing*, mirror sync | none |
| 2 | 2026-12-03 02:4x (`:315–319`) | **42 queue verdicts**, adoption of a competitor's headroom audit, **"needs registered for the next wake … so the BUILD starts with everything it needs"** | deferred again |
| 3 | 2026-12-03 05:0x (`:320–325`) | board-score read, salt-redraw *declined with arithmetic*, census kernel status push, H79 "capability-blocked on the parent" | none |
| 4 | 2026-12-03 05:4x (`:327–330`) | adjudicate a +0.0003 GM refit, **H72's cheapest test closed (0/5 hard loaders at 600 tries)**, queue drained | a probe, not a build |

**The circular definition is the root cause.** The doctrine says SPRINT only for a "CONFIRMED mechanism with expected GM ≥ +0.05" (`RESEARCH_DOCTRINE.md:32–33`). In practice CONFIRMED is read as "the mechanism already works": H72 is priced but labelled "capability-blocked" (`RESEARCH_STATE.md:2778`), H79 is priced but "capability-blocked on the parent" (`KERNEL_WATCH.md:325`). You can never satisfy that reading without building, so the rule forbids the very step it was written to authorize. Rule 13 ("when a hypothesis CONFIRMS, immediately re-point all available effort at it and demote the rest", `RESEARCH_DOCTRINE.md:59–61`) has never fired for either lane.

---

## Q3 — The measurement trap, quantified

Every wake finds a release → measures it → closes it → writes a ledger row, and the ledger row *looks* like the state change doctrine rule 37 demands (`RESEARCH_DOCTRINE.md:37: "a hypothesis turn is done when its STATE changed"`). Releases are cheap, plentiful and always produce a number; circuits are expensive, singular and often fail. The rationally chosen action is therefore always adjudication.

- 232 release verdicts in 3 days; 2,113 all-time; **5 adopted** since 12-01 (one tree).
- The clearest instance: 12-03 05:4x spent the whole logged wake on `goodpjw2008/qcc-past-the-one-norm-kink-lb-33-62335`, worth **+0.0003 GM**, and recorded the headline "QUEUE DRAINED TO 0" — while H72 (+0.3439 GM, **1,146× larger**) sat open. `ADOPTED.tsv:2187` even quotes the frontier pricing H72 as "10× this whole notebook's gain", and still closes with "Adopted as knowledge, not bytes".
- Second instance: 12-03 02:4x drained 42 rows and wrote "Needs registered for the next wake" instead of executing the build it had just ranked as the only route (`KERNEL_WATCH.md:315,318`).
- Third: 12-03 01:4x re-priced H72 and H79 to three decimals, submitted nothing new, adjudicated 30 rows (`:306–313`).

**Net mechanism produced by all this measurement in the last 3 days: 0.** The only new number that changed decisions was the *price* of the same two lanes, re-stated four times.

---

## Q4 — Are kill criteria honored?

| test | outcome | revisited? |
|---|---|---|
| **H76** (zero-amplitude words) | KILLED 12-02 16:2x: 0/17,066 vanishing transitions (`RESEARCH_STATE.md:2581–2594`, `:288`) | **No** — honored. |
| **H77** (group product sharing) | Opened 06:4x (`:2596–2614`), killed same wake 16:2x: 0/310 transferable directions (`:2633–2651`) | **No** — honored. But an entire wake was spent opening/closing a +0.022 GM competitor idea while H72 (+0.459) sat open. |
| **H78** (salt swap) | Opened 08:5x as "a BUILD … ~2 h per run" (`:2655–2683`); killed twice 17:0x (`:2687–2706`) | **YES — violated.** `KERNEL_WATCH.md:294`: "Our own H21 probe had already measured that file at 4 extra salts — 1 failed shot at 3 of them … I made exactly the error the doctrine warns about." A known-failed test was re-run at 8 × 102,400 shots; then re-litigated a third time via `adisak`'s 48-salt audit (`:293`). |
| **Salt tests generally** | H17 (`RESEARCH_STATE.md:679`), H21 (`:730–735,770–775`), H23 (`:790–797`), H78 (`:2655`) — same question four times over 12 days; final answer identical: ~−0.05 GM, no byte swap helps | Revisited repeatedly; each restatement consumes a wake and ends in the same number. |
| **H72** | "third route closed — 0 redundant controls" (`:2433–2440`), "local optimum" (`:268`), generator decomposition 271 worse (`:2459–2468`), cheapest test on v161 words closed 0/5 (`:2818–2826`) | Every new word table re-opens and re-prices H72 (`:2756`, `KERNEL_WATCH.md:309`). Each closure is a *different sub-route*, so not a literal re-run, but functionally it is a standing excuse not to build. |

**Verdict:** kill criteria are honored for *individual sub-tests* but not at the *lane* level; a KILLED lane is silently re-incarnated as a "capability-blocked" top-priority row and re-probed with a new word table / higher try budget. H78 is a literal re-run of H21's killed test.

---

## Q5 — Highest leverage first, or whatever the queue surfaces?

**Whatever the queue surfaces.** The prompt's order is submissions → public-release queue → topics → MCP/literature → needs → *then* the top hypothesis (`CONTINUE_PROMPT.md:126–169`). There is no "highest-leverage action first" step anywhere in the prompt or doctrine; rule 4's "tournament re-rank" (`RESEARCH_DOCTRINE.md:34–35`) is a ranking exercise, not an allocation rule.

Evidence:
- 12-03 02:4x: ranked H79+H72 as "the only route" in the headline, then spent the wake on 42 verdicts and a needs registration (`KERNEL_WATCH.md:315–318`).
- 12-03 05:0x: "the two priced lanes still clear it but by only +0.017 GM" → spent on a salt trick that was *declined* (`:320–325`).
- 12-03 05:4x: +0.0003 GM release adopted as knowledge (`:327–330`).
- In every case the queue's small, certain, measurable tasks outranked the large, uncertain build. This is exactly the "coverage over depth" doctrine (`RESEARCH_DOCTRINE.md:41–43`) applied to *release triage* instead of *hypothesis generation*, where it produces activity, not mechanism.

---

## Q6 — What must change for the next wake to spend its whole turn on a BUILD

Concrete edits, in priority order:

1. **Redefine CONFIRMED for SPRINT** (`RESEARCH_DOCTRINE.md:32–33`, `CONTINUE_PROMPT.md:179`). CONFIRMED = *a priced gap measured on our own bytes + a named build target and its input digests* — not "the mechanism already demonstrated". H72 (193.5 CCX measured off the v161 bytes) and H79 (published official receipt with 0/0 errors, target native SHA) both satisfy this today. Delete the circular requirement that the mechanism work before it can be built.
2. **Make BUILD the first work step when any lane ≥ +0.05 GM is CONFIRMED** (`CONTINUE_PROMPT.md:126–169`). Move the public-release queue to step 5 with a hard ≤10-row cap per wake, or delegate it to a detached adjudicator subagent; add the line "a CONFIRMED lane outranks every queue row". `harvest_queue.py done` already lets a subagent drain it without the lead model.
3. **Ban the "capability-blocked" escape hatch** (`RESEARCH_STATE.md:2778`, `KERNEL_WATCH.md:325`). A row may be labelled capability-blocked only with (a) the exact missing artifact and (b) a build of that artifact in the same wake. Otherwise close it with a measurement or build it. No "restate on new words", no "re-run the engine with more tries" on a confirmed lane (`RESEARCH_STATE.md:2818–2826` is the third such re-run).
4. **Persist a single active build across wakes.** New file `work/ACTIVE_BUILD.md`: one lane, its input SHAs, the exact next command, last result, and an abort criterion. A wake must resume that file before touching any queue; it may switch only after the build is COMPLETE or KILLED by a built-circuit measurement (doctrine rule 29, `RESEARCH_DOCTRINE.md:138–153`). This makes rule 20's "one wake = one state change" mean "one wake = one BUILD step" (`RESEARCH_DOCTRINE.md:87–90`).
5. **Pre-registration must not let a failed cheap probe kill a confirmed lane** (`RESEARCH_DOCTRINE.md:21–23`). A failed probe closes *that probe*; the next action is BUILD within one wake, not a variant probe. Limit each lane to ONE PROBE (≤30 min) total.
6. **Fix the NO-SILENT-DAY interpretation** (`CONTINUE_PROMPT.md:170–174`). Reason (c), "research reason no submission possible", has been used 12-01 02:20 (`KERNEL_WATCH.md:259`), 12-02 02:3x (`:268`), 12-02 06:4x (`:280`) as a substitute for building. Require an on-disk artifact delta in an active BUILD for (c) to count.
7. **Stop treating adjudication counts as progress.** In `KERNEL_WATCH.md` summaries, report "new circuits built: N" before "verdicts: N"; remove "QUEUE DRAINED TO 0" as a headline win (`:315,330`). The current reward structure makes a 70-row queue day feel more productive than a failed build day.
8. **Apply the fix to these two lanes specifically.** H79: the missing parent digests (`b1b0c8fd…`/`e3301792…`, `KERNEL_WATCH.md:325`) are either generated from the published Apache-2.0 source — *that is the build* — or H79 is KILLED as unbuildable and removed from rank 1. H72: "needs a new synthesis algorithm" (`RESEARCH_STATE.md:2824`) means write the algorithm, not re-run `chem_loader_synth.py` on the next word table.

**Bottom line:** the doctrine and prompt already contain the right words (SPRINT, concentration, build-before-kill) but no mechanism that executes them; the queue is the only thing with a mandatory first step, a tool, a durable file and a visible success metric. Until BUILD gets that same machinery, confirmation will keep producing more measurement and no circuits.

# GOALS — breakthrough goals + leverage map (agent-maintained)

## Last refresh: 2026-12-17 05:3x UTC — FINAL MAP (all lanes closed; see tail)
## Earlier refresh: 2026-12-06 02:5x UTC — post-v163, strategy pass complete
# Operating point: v163 = 33.62270, rank 870 of 4,274; #4 = 34.16254; gap +0.53984 GM.
# Best public blend 33.62329 / plateau 33.62344 (RezOps, topic 765274).
# New #1 Z3C1oherence 35.36103 = +5.2% over public blend; "nothing public explains the gap yet."

## Verdict: NO priced or measurable lane remains open

Every goal ever ranked in this file is now CLOSED by a measurement of built bytes,
a hard bound, or an exact certificate. The full adjudication — with a file/line
pointer for each — is in `work/recon/strategy_pass_2026-12-06.md` §1. The two
decisive latest closures are:

| former goal | closure | evidence |
|---|---|---|
| **H64b** — conditional routing (last unpriced literature mechanism, +0.69 GM ceiling) | **CLOSED +0.00000 GM** | 288,611 CCX census: 0 branch-dependent conjugates `U_b=R_b^{-1}KR_b`; only 396 conditional CCX (0.14%), all classical HMR feedforward. `work/recon/h64b_conditional_routing_2026-12-06.md` |
| **H81** — rank/ensemble reduction (+0.354 GM ceiling) | **CLOSED** | R8 truncation error_2 15.55 Hartree = 775x the 0.02 rail; jinusun's C45 floor error_2 0.02035. `work/RESEARCH_STATE.md` 2026-12-06 02:1x |
| **H72/H48** — loader rank floor (+0.64758 GM ceiling) | **CLOSED** | verifier hard-enforces QUBIT_CAP=128; checked 185-product plan needs 88 wires vs 82 free and emits 259 CCX > shipped 245. `work/recon/loader_construction_families_2026-12-05.md` addendum |
| **H80** — word codes / joint word-weight fit | **CLOSED** | adjacent-swap codes fail error_1 0.22-3.31; 2-sweep polish through official verifier gives error_1 88.84, lambda_eff 668.35. `work/recon/h80_final_closure_2026-12-05.md` |
| **H78 / DQI byte swaps** — lower failure rate | **CLOSED** | 48-salt audit: best byte gain 0.00004 GM vs 0.051 GM one-failure penalty (1275x-bad bet); `0af13d33` has no moat-lab receipt. `work/recon/dqi_lane_closed_48salts_2026-12-02.md` |
| **G1 / sub-900-qubit DQI** (+0.98 GM ceiling) | **CLOSED** | spec fixes 70x12=840 syndrome qubits; all 60 ancillas used, 0 idle — Q=900 fully utilized. `work/evo/results.tsv` 2026-12-06 |
| **public-release adoption** | **SATURATED** | frontier ceiling 33.62344 is +0.00074 above us but is a DQI salt artifact; 24+ releases adjudicated to 0. `work/recon/topics_cache/765274.md` |
| **H59, H62, H63, H49, H31-H33, H51-H58, H65-H77, G2-G5** | **CLOSED / STALE** | full pointer list in `work/recon/strategy_pass_2026-12-06.md` §1 |

### Why the map is now empty (not a process failure)

- Every closed lane was killed by **measuring built bytes** with the unmodified
  official verifiers, not by re-pricing, re-seeding or re-reading a paper.
- The score is a geometric mean of three leg costs. Our invsqrt (36q, 60,127.79),
  DQI (900q, 316,113 T) and chemistry (405q, C45) are each within ~0.1% of the
  public floor. Closing +0.53984 GM needs ~4.8% on every leg or ~14% on one —
  architecture-scale, not adjudication-scale.
- RezOps independently re-verified the public per-task picks and concluded the
  leader's 35.36103 is +5.2% above them with "nothing public explaining it."

## Appendix — unpriced PRIVATE work (no target on disk; NOT build goals)

These are the only mechanisms that could span the gap. None has a priced
construction, bytes, or an editable generator in this workspace. They are
recorded so no future wake mistakes "no goal" for "no research".

1. **A DQI decoder architecture with fewer than 60 ancillas** — Q=900 is fixed
   by the register contract (840 syndrome + 60 decoder ancillas, all used).
   A different RS decoder would be needed; the published Google optimizers are
   1.4-18x costlier and 2x wider than ours (`LIT_CACHE.md` rows 33, 35).
2. **A qubit-efficient low-Toffoli chemistry loader** — the 185-product static
   plan is checked but exceeds the verifier's 128-qubit cap; the shipped
   measurement-cache construction is the only one that reclaims helper wires.
3. **A rank<9 or bases<127 FeMoCo factorization that still passes the rails** —
   truncation blows error_2 to 15.55 Hartree (775x), and jinusun's PSD refit
   cannot close a 775x gap.

## Discipline (binding)

- PROBE <=30 min, BUILD <=1 day, SPRINT only for CONFIRMED >=+0.05 GM.
- Pre-register kill/success criteria before testing; every prediction vs actual
  goes in `work/CALIBRATION.md`; keep/discard in `work/evo/results.tsv`.
- Never re-run a killed test. A lane reopens only with a NEW construction, not
  a re-seed or a looser predicate.
- NO-SILENT-DAY: reason (c) is recorded in `KERNEL_WATCH.md` — no submission can
  close the gap today because every measurable mechanism is closed; v163 is the
  best gated tree submitted.

## Strategy pass — 2026-12-12 (leverage map refreshed)

**Current state:** best gated tree **v171** (ref 59728874, COMPLETE **33.63202**);
board #4 Md Boktiar Mahbub Murad **34.62051**; gap **+0.98849 GM**. Top Entangled
Team 35.78722. Note: the "v163 is best" line in the previous Discipline section is
historical — v163 has been superseded by v168/v169/v170/v171, all gated and scored.

**Measured score sensitivity (from v165-v171 receipts):**
- 1% off ANY one leg ⇒ +0.33% GM ≈ +0.11 GM; closing the +0.99 gap needs ~3% off
  one leg or ~1% off all three.
- chemistry-only changes are predictable to 0.00000 GM (v169 and v170 both exact):
  cost = λ_eff × T × Q, all three components locally verifiable in ~1 min.
- DQI cost = R(ε+) × Q² × meanT, with R a fixed function of the Clopper-Pearson
  bound (0 errors at default shots ⇒ R = 1.19126). No R lever.

**Measured #4 target:** DQI cost ≤ ~281e9 (mean T ≈ 289k at Q=900, R=1.19126),
or on the width surface Q=940 → T ≤ 289,785; Q=960 → T ≤ 277,836. Our shipped
DQI is 305.0e9 at Q=900 / 316,116 mean T.

**Ranked goals after this pass:**
1. **(only gap-spanning) low-workspace RS decoder** — sub-865 qubits at ≤ ~317k
   mean Toffoli. No public source: published Google BM decoder 1837q/442k T;
   Apache-2.0 generator family 889q/384k T (all 3 buildable variants measured
   17.3-17.7% worse in Q²T); its only helper knob analytically 5.1% worse;
   guarded-uncompute and BM-reconstruct mechanisms killed by official receipts.
   Needs a NEW in-place decoder source — the user-provided-input blocker.
2. **(incremental only) public component refits** — measured saturated: best
   public chemistry/invsqrt/DQI components are within 1e-5–1e-7 of ours
   (926-row `vqcc-apache-public-picks` index). Can add ~1e-4 GM per submission,
   not the ~1 GM needed. Keep adopting; do not promote to a build lane.
3. **Everything else closed** — invsqrt 36q floor, loader 128q verifier cap,
   chemistry λ_eff converged, salt/draw deterministic, gate censuses 0 removable.

**Binding lesson:** do not mistake "another +0.0001 adoption" for progress on
the objective. Only a measured (Q, T) point under the break-even curve counts.

## 2026-12-14 05:0x — leverage re-rank (post salt-model regime change)
1. **[TOP] Distinct-variant ticket diversification** — each byte-distinct DQI variant is a legal
   daily draw of the period lottery. Screen (running) ranks 318,923-triple variants by salt
   pass-count; adopt any ≥5/8 clean at ≤305.009e9 → daily tickets at 33.6350+ composite
   (with invsqrt 4b5b3f86). EV per slot ≈ P(pass) × (+0.0016 over 33.63341) + (1−P) × 0.
2. **[HIGH] Window-rewrite pipeline extensions** — the kalidenaiarys cell reproduces byte-exact
   in 8.2 s; the family floor via THIS pipeline is 318,923 triples (45782483's 318,915 is a
   different lineage). Next: rewrite plans targeting 45782483's own window structure (needs
   its fingerprint set — the screen kernel's sha12-gated attachments carry it).
3. **[MEDIUM] Watch 45782483-lineage authors** (ozertuu/kalidenaiarys iterate daily; their
   next drop may combine 318,915 cost with better salt luck).
4. **[HOLD] in-place RS decoder Q≤865** — unchanged blocker (no source in any corpus).
5. **[ENDGAME] Selection anchor** — v175-class 7bfa-margin tree; private board zeroes failed
   tasks (alexchilton). Do NOT let fragile highs become the only selection.

## 2026-12-16 05:2x — leverage re-rank (post 36.4-jump strategy pass)
# Operating point: banked 33.63532 (v194, ref 59941204), rank 855/4952;
# #4 = Qitsune 35.95799; gap +2.32 GM. Top entries 2026-12-14..16.
# The 36 tier's mechanism is a chemistry loader at nP<=50 (RESEARCH_STATE line 1458);
# NO public source for it (forum/lit/kernels/datasets/BLTC all negative this wake).

1. **[TOP — reliability] Salt-robust anchor tickets every reset.** v200 gated
   (7bfa + e7528f56 + 3d772260, zip 0e4b1fee29400578) = guaranteed 33.63533,
   submit first at 00:00 UTC Dec-17. Fragile Aldemir-family DQIs are draw
   lotteries (5/5 fragile tickets drew errors in the Dec-16 window).
2. **[HIGH — watch] New DQI lineage drops** (Aldemir/kalidenaiarys/ozertuu
   iterate daily; kalidenaiarys 46b9->de246c proved the lever). Any new public
   component -> local official verifier -> two-receipt gate.
3. **[HIGH — watch] The 36+ teams' eventual release.** Forum topics 768065/
   768412 show top teams run *generators with pinned parameters*; prize rules
   (760790) force generating logic to be public eventually. Watch manwithacat
   BLTC descendants + any generator dataset for nP<=80 loaders or a sub-318k DQI.
4. **[MEDIUM] BLTC kit as a base** (work/scratch_bltc/, Apache-2.0): exact cache
   floors + C eliminator + staircase. Cannot beat published loaders today, but is
   the only public machinery for the leg if a new architecture idea appears.
5. **[BLOCKED — measured] In-place RS decoder Q<=865** — no source in any corpus
   (LIT rows 100-137); QArena boards are GF(16)/GF(32) t<=3, not portable.
6. **[BLOCKED — measured] Rank-1 beta search for loader products** — random-beta
   probe killed (0 on k2 control); needs structured search beyond public kits.

**Binding lesson (unchanged):** only a measured (Q,T) point under the break-even
curve counts. The 36.4 tier proves such points exist; none is public yet.

## FINAL LEVERAGE MAP (2026-12-17 05:3x UTC) — supersedes everything above
Banked best **33.63869** (v202/v203; hidden exact 33.63866668), rank ~823/5029;
leader 36.40105; top-4 36.10; gap **+2.32 GM**. Best members: 7bfa DQI (zero
failure), 339c2325 invsqrt (60,094.0218), 4c7191f8 chem (244,110,440.184).

**No priced build lane remains.** Every entry above is CLOSED with a measurement:
1. Multiplier rank <42 (the last build target): FGS plateau — 4 warm epochs stuck
   at rank 45 (~1M flips each), cold runs converge 136/229; community 100k flips
   from 42 = nothing. KILLED 2026-12-17.
2. Chemistry loader: published loaders sit on architecture floors; corrections
   rank-constrained; 653-row community ledger closed. KILLED.
3. DQI decoder: 7bfa is the salt-robust anchor; top tier's private 253-259e9
   decoder has no public source; jackvd parent inputs absent; flip-graph closed.
4. Invsqrt: 339c2325 is the cheapest known; 36q width floor; MBUndo T-gain is a
   different cost model. KILLED.
5. Draw space: 0.85% max spread vs 22% needed for the top tier; R fixed at 1.19126.
6. All LIT_CACHE mechanism rows carry verdicts (139 rows as of 2026-12-17).

**Remaining EV-positive actions (no synthesis):**
- Daily 00:00 UTC reset: harness/reset_submit.sh, best static tree first
  (queue for Dec-18: v203 -> v202 -> v201 -> v200, 4/4 gate-valid).
- Public-release radar: 10 PENDING rows/wake, verify+gate any new component.
- Harvest the top teams' generator if published post-deadline (prize rules force
  generating logic public); that is the only route to the 36 tier known to exist.

Binding lesson: only a measured (Q,T) point under the break-even curve counts.
None is public; do not re-run a killed lane on new words.

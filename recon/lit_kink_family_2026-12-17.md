# The 33.63898/33.63900 "kink / seven-controls" family — one tree, many claimants

(2026-12-17, wake of 10:4x UTC; evidence: pulled outputs + local verifiers + receipt math)

## The family is ONE composite

All above-bank claims since 12-15 ride the same three components:

| claimant | claim | dqi | invsqrt | chem |
|---|---|---|---|---|
| mizeroluckygall 33-63898-l1-kink-refine | 33.63898 | e671ea68 | eea0b104 | 6deee374 |
| kozykappa 33-63898-l1-kink-refinement +6.83e-11 | 33.63898 | e671ea68 | eea0b104 | 6deee374(+refit 8f9d5c7e → 244,110,356.93 local PASS, worse than our 62dfdf86) |
| caseyjpn20261126 qcc-33-63900-reproduction-with-credits | 33.63900 | e671ea68 | eea0b104 | 4c7191f8 (our own v203 chem!) |
| varianceofx vqcc-projected-decoder-control | (no score) | e24f98be | eea0b104 | b7a04382 |

- invsqrt eea0b104: local official PASS **60,094.0316** — WORSE than our 339c2325 (60,094.0218).
- chem 6deee374: baseline of the kozykappa refit (worse than our 62dfdf86 = 244,110,342.671);
  4c7191f8 = 244,110,440.184 (ours, v203) — also worse than 62dfdf86.
- DQI e671ea68: same d856de9b base as our 7bfa; byte size 1,014,622,181 vs 7bfa's
  1,014,608,988 (13 KB BIGGER). The "projected decoder" e24f98be is the same size as e671ea68.

## Breakeven math (exact, from REF ratios)

REF = {invsqrt 2,076,774.233715282, dqi 24,439,463,583,672.93, dfthcsos 3,355,599,588.3155375}.
Our member composite reproduces hidden-exact GM **33.63867116** ✓ (cross-check passed).

- Their tree (their inv + their chem + 7bfa-equal DQI) already LOSES — to merely tie us,
  e671ea68 must beat 7bfa's 305,012,153,052.14 (moat-lab receipt) by **≥171,789 units**.
- To reach their claimed 33.63900, e671ea68 must beat 7bfa by **9,116,605 units
  (2.99e-5 relative)** — WITHIN draw-noise scale (R(ε⁺) swings at 102,400 shots are ~1e-4
  relative, i.e. ~3e7 units; kuzija's ε⁺ floor 8.7e-4 sits on a steep R curve).

## Interpretation

The entire family edge is consistent with **default-salt draw luck** on a decoder that is
statically NOT cheaper than ours (bigger byte stream, same base). The private board re-rolls
salts per period; our banked 7bfa is zero-failure across all observed periods (V203 receipt).

## Measurement in flight

`work/recon/chase_e671ea68_1w.log` — e671ea68 at default salt, 102,400 shots, 1 worker
(7 GB box; the 4-worker default OOMs — that invalidates the earlier "FAIL at private-1"
run in chase_e671ea68_verify.log, which was an environment failure, not a circuit verdict).

Decision rule (pre-registered):
- S_e671(local default) ≥ 305,011,981,263 → family CLOSED (cannot tie us even with the draw).
- S_e671 < that AND clean at private-1..3 → compute best-of-breed composite
  (e671ea68 + 339c2325 + 62dfdf86); if it beats 33.63869, full 8-salt screen, then gate
  into tomorrow's reset queue (today's 5 slots are consumed).
- Any private-salt failure → fragile draw, log, skip (doctrine).

## UPDATE 11:4x — static measurement LANDED (unmodified kickmix parser, local)

| decoder | T (num_toffoli_like) | instructions | source |
|---|---|---|---|
| 7bfa (banked) | 318,933 | 132,045,839 | work/trees/v205/dqi.kmb |
| e671ea68 | **318,905 (−28)** | 132,047,304 | caseyjpn output |
| e24f98be | **318,905 (−28)** | 132,047,304 | varianceofx output |

The edge is REAL, not draw luck: −28 toffoli-like units (−8.8e-5 relative) ⇒ DQI-score
edge ≈ 26.8k units; projected best-of-breed GM = e671ea68 + 339c2325 + 62dfdf86
≈ 33.63867116 × (318933/318905)^(1/3) ≈ **33.63966 (+0.00099)**.
Their own composites still cannot tie ours (their inv+chem deficits > the DQI edge).

Local official DQI verification is IMPOSSIBLE on this box (7 GB; 1-worker 102,400-shot
run swapped to death, empty log — chase_e671ea68_1w.log). Doctrine confirmed: in-kernel
moat-lab only. v206 assembled + snapshotted (dataset qcc-release-v206) + moat kernel
qcc-moat-v206-dqi pushed (8-salt receipt, poller work/recon/moat_v206_poll.log).
frontier_chase.py dqi branch rewritten: static-T discriminator + MOAT-ROUTED, never a
local verifier run.

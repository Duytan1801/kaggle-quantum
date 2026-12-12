# R6 forum recon — competition discussion ONLY (2026-12-12)

Mandate: competition forum only. Corpus: all **188** cached topic bodies in
`work/recon/topics_cache/*.md` read (46 mechanism-dense bodies read in full;
remaining 142 are RezOps leaderboard briefings, rules/licence threads and
narratives, scanned for numeric mechanism claims). `work/recon/mcp_topics.md`
reports **0 NEW / 0 un-adjudicated** topics; queue confirmed empty with
`topics_queue.py list` (206 adjudicated, 0 pending) — **no adjudication needed**
(writing only this file; no ledgers/trees/gate/tools touched).

Cross-reference convention: "LIT n" = row n of `work/LIT_CACHE.md`;
"row 357/358/359" = the adopted-knowledge rows near its end.

## Candidate rows (topic id | claim | concrete number(s) | verdict | LIT_CACHE cross-ref)

### Focus 1 — low-qubit DQI constructions / in-place decoder
| topic | claim | number | verdict | x-ref |
|---|---|---|---|---|
| 759048 | rank-173 F2-bilinear decomposition of J0(H,D)=(H·D, H_hi·D²) over GF(2^24); aligned evaluation pairs have rank 7 vs 6+6=12 (−5 each) | 173 products vs 176; −546 static T across 182 blocks of ~392k family; 3rd aligned pair 0/16,704 | **UNPRICED NUMBER / mechanism CLOSED**: newest family has 1,376 *independent* GF(2^24) mults (no aligned pair), so it does not apply to our 900q/316k decoder. Verified construction + NumPy checker only. | LIT 77 (rank-84 shared-AND cert), LIT 16/18 (bilinear/flip-graph) |
| 756476, 757030 | μ_4(5)=μ_4^sym(5)=11; μ_4^sym(6)=14 (Lean proof, asymmetric included) ⇒ GF(2^12)=GF(4)^6 needs 3×14=42 bilinear mults | rank 11/14; 42 | **CLOSED** — confirms our rank-42 floor; "non-bilinear trick below 42" is an open question with no construction. | LIT 16/18; STATE_DIGEST |
| 766353 | "moved DQI below 900q?" — no answers; known 889–892q versions paid more T/failures | 889–892 q; 1 qubit ≈ 700 T at Q² | **NEGATIVE**, no construction. | LIT 90 (sub-900 survey), STATE_DIGEST |
| 761431 | first failed DQI shot +0.459% of DQI cost ≈ 1,452 of 316,123 T; a priced cut pays only if per-shot error < 6.7e-9; ~0.01% of DQI left; 1 DQI qubit = 0.22% | 0.459%, 1,452 T, 6.7e-9, 0.22%/q | **CLOSED** — confirms saturation; no new lever. | row 358 (−0.050 GM/failed shot), row 359 |
| 761799 | cutoff 17→18: −0.027% cost, +0.029% expected failures (Pr[w=17]≈1.2e-6); cutoff-19 worse; 821bf8d1 fails w≤17, c60beda8 w≤16 | 0.027%/0.029%, 1.2e-6 | **CLOSED** break-even; no construction. | LIT 33/35 (decoder spec) |
| 759820, 752897 | key-equation stage 87.6% of T; Forney sweep now phase-only at its 11 T/point floor (was 80–85); reverse extraction costs ~31 T/node-pair more than forward; GF(2^36) nodes +48k T | 87.6%, 11 T/pt, 80–85→11, +31 T/pair, +48k | **CLOSED** — sweep at floor; reverse premium already measured (223 vs 192 T/pair). This is the gap area but every route priced negative. | row 357 (H139/H158), topic 753185 null |
| 755972 | one failed DQI shot in 102,400 ≈ 1,840 T (892q decoder) | 1,840 T | **CLOSED**, consistent with 1,452 T @900q / −0.050 GM. | row 358 |
| 766980 | "new binary basis / NeuroChip layout": field-point op 98→78 T-equivalents; 15 loaders 7,107→7,086 T/pass; 891q decoder still 2 phase errors / 409,600 trials; full cost > incumbent | 98→78, 7,107→7,086, 2/409,600 | **NO LEVER** — no submitted bytes, decoder still fails, full cost worse. | LIT 82 (889q source generator) |
| 753185 | DQI nulls: 888q 4.759e11 vs 889q 4.486e11; drop jet-zero flag +0.85%; narrower reverse division +1,518 T; 877q peak 0 borrowable wires | numbers above | **CLOSED**. | LIT 90, LIT 80 |
| 751951, 767014 | verifier/salt mechanics: eps_plus ≥ 1/16 ⇒ ERROR; 1,375-shot floor (1,536 rounded to batch 256); at 102,400 shots 5,413 errors still pass (5.286%); score under-reported 26% @4,096, 64% @1,536 | 1/16, 1,375/1,536, 5,413/5.286%, 26%/64% | **CLOSED** — R is pinned at 102,400 for scoring (eps_plus=0.0008660587); these are local-test hygiene, not a score lever. | STATE_DIGEST; LIT 198 |
| 753424 | salt failure rates: 1e-5 (877/889q), 1/300k (883/897q), never (1,893q); "lucky" zero-failure draw worth 0.05–0.16% | rates; 0.05–0.16% | **CLOSED** — salt route closed. | LIT 194/198 |

### Focus 2 — chemistry loader / weight refits with explicit cost drops
| topic | claim | number | verdict | x-ref |
|---|---|---|---|---|
| 760029 | five controlled tests, all negative: exchange seed error_2 791→695 mHa (12% head start gone by iter 1,000); Givens tree −2.7% but 0 held-out; 8→9 bits temp qubits 303→606; J=3/4/5/6 = 342.1/330.9/331/334.3M (J=4/5 optimal); Λ pinned ~287, λ_eff floor 46.786 | numbers above | **CLOSED** — confirms KKT/convergence and J optimum. | row 359 (KKT; C46→45 infeasible), LIT 67 (λ_eff 46.861527858), LIT 76 |
| 767015 | gauge-polished weights (w,H2_I)→(w O_r,H2_I O_r) invariant to 1e-17, lowers λ_h2 by 6.26e-7 = +1e-8 score | 1e-17, 6.26e-7, +1e-8 | **CLOSED** — noise-level; λ_eff lane converged. | LIT 67 |
| 756210 | π gauge exact symmetry (projector change 6.7e-16), 20.6% of angle words off plain convention, 8 flip patterns; C=44 table 15,120 T | 6.7e-16, 20.6%, 8, 15,120 | **CLOSED** — loader saving already in public component; saturated. | row 357/359; LIT 87 |
| 761496 | 3,357-T family = 15 loaders × five 7-bit words × 128q cap; postponed product / commuting-triple regroup gave no reduction | 3,357 T, 128q | **CLOSED**. | LIT 340 (counting floor 187 products/loader) |
| 757030 | loader select-swap bound ~2√(mL) Toffolis; public loaders already close; loader-aware rounding posed as open question | 2√(mL) | **OPEN PROBLEM, no construction** — heuristic bound only. | LIT 340 |
| 759820 | safety margin −0.0013 LB per 10 µHa; 14,712-T refits sit 1.5e-9 Ha inside limits; loader re-plan k10 floor 190 vs current 189 | numbers | **CLOSED** — no margin. | row 359 |
| 764874, 765088 | error_1/error_2 = 0.01999999996 (4e-11 below 0.02 gate); energy_upper = −22140.27335 | 4e-11 | **CLOSED** — verifier gate saturated to 1 part in 1e9. | row 359 |

### Focus 3 — invsqrt below 36q
| topic | claim | number | verdict | x-ref |
|---|---|---|---|---|
| 754152 | 63→62: flag q23 not parkable (612,723 conflicting states); coefficient lookup builds 27/32 AND products in output words (5 temporaries); +4.5 T-equiv per qubit (~26/q at that size); 6dbb locally tight (0 affine replacements in 1,501 Toffoli-class gates) | numbers above | **CLOSED** historical — our 36q is already below every public invsqrt. | row 359 (0 removable T; relabel optimum 36), LIT 64 |
| 757030 | 62q floor posed open: ~3w live bits conjecture; 25 T/qubit; no trade found | 62q, ~3w, 25 T/q | **NO CONSTRUCTION**. | LIT 360 (34q has no literature recipe) |
| 761758 | lookup-table family ≥54q (agent paper bound) refuted next day by a 46q *different algorithm* | 54q vs 46q | **CLOSED** — floor is per-algorithm, not a problem bound. | LIT 360 |
| 753451 | skip-x bitmask: 2,395,723 reachable x (76.5%); 522,239 Legendre 4^a(8b+7); rotation slack 0.08%; 24% of 200M shots unreachable | numbers above | **CLOSED** — verifier compute only; 0 score lever. | LIT 5 (angle tax) |
| 759220 | 46q: in-place √x, measure-and-rebuild; +15.5% charge / −25.8% width; 64-row loader 27+29 ANDs vs 56+70 | numbers | **CLOSED** historical. | LIT 64, row 359 |
| 763915, 764217, 762917 | deferred phase repair: 60,566→60,159 (0.67%)→60,145.77 (0.022%); one record written once, 279 ops / 35 T never run, phase repaid by 9 Toffoli-free Z_POW; half-Toffoli edit 1,402.374→1,401.875 T/shot | numbers above | **CLOSED** — already in our bytes (our 60,127.79 < 60,145.77). | row 358 (same b1408 edit) |
| 754466 | AlphaTensor estimated 2–4% LUT gain (10x→10.4x) — author estimate, unmeasured | 2–4% | **CLOSED** — H48 tensor-decomp measured 0 FGS improvements. | LIT 16 |

## Strongest claims, and why they are already closed
1. **rank-173 GF(2^24) decomposition (759048)** — the only genuinely new, circuit-verified algebraic number: 173 products vs 176, aligned pairs rank 7 vs 12, −546 T over 182 blocks. Closed because it needs two products of the *same* operands, while the newest decoder's 1,376 GF(2^24) multiplications use independent operand pairs; it is a superseded-family result (LIT 77/16/18).
2. **field-point op 98→78 T-equivalents (766980)** and **Forney sweep 80–85→11 T/point (752897)** — both look like DQI gate-count wins, but the former ships no bytes and its 891q decoder still fails 2/409,600 trials with cost above the incumbent; the latter is already at its floor, and the remaining reverse extraction premium (+31 T/node-pair) is the same 223-vs-192 null already priced (LIT 82; row 357; 753185).
3. **λ_eff floor 46.786 / gauge-invariant refit 6.26e-7 (761431, 767015, 760029)** — chemistry is converged to 8 significant figures (46.861527858), weights are a KKT point, C46→45 is infeasible, and every public refit is within 1e-8 GM; the new numbers are noise (LIT 67; row 359; LIT 76).

## Bottom line — NEGATIVE on lever
No forum topic supplies a mechanism that spans the **+0.98849 GM** gap. Every
concrete number is either (a) already closed in LIT_CACHE/adopted-knowledge,
(b) a verified negative with no construction, or (c) a non-competitive byte-less
claim. The only gap-spanning route remains an in-place RS decoder at Q≤865 /
T≤~317k, which the forum explicitly does not have (leaders' +5% is repeatedly
described as unpublished whole-construction work). Best *unpriced number* is the
rank-173 rank certificate (173 products, −546 T) — but it is inapplicable to our
decoder family, so it is recorded as a negative result, not a lead.

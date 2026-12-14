# DQI WIDTHS variants — local sweep + in-kernel 8-salt screen (2026-12-14)

Step 2 of `work/ACTIVE_BUILD.md`. Pipeline: `work/recon/dqi_variants_sweep.py`
(parameterized `work/recon/probe_dqi_rewrite_run.py`; Apache-2.0 kalidenaiarys v10
lineage). Sweep JSONs: `work/recon/dqi_variants_2026-12-14.d856.json` (+ `.v180.json`,
`._rebuild.json`). Screen kernel: **`badboyhalo1801/qcc-variants-screen`** (pushed,
RUNNING) on dataset `badboyhalo1801/qcc-dqi-variants-screen` (4 variant kmb files,
sha-gated in-kernel). **Screening only — nothing adopted, nothing submitted.**

## (a) Bases

| base | sha12 | ops | static Toffoli triples | size | WIDTHS-sweep result |
|---|---|---|---|---|---|
| d856de9b (abhirupdas10 kernel output, refetched 11:01 UTC) | d856de9bbe02 | 132,046,295 | **318,962** | 1,014,611,760 B | 10 NEW variants + de246c reproduced byte-exact (repro gate PASS) |
| 45782483 (`work/trees/v180/dqi.kmb`, opened READ-ONLY) | 45782483c18a | 132,046,826 | **318,915** | 1,014,617,891 B | **INCOMPATIBLE** — all 5 variants FAIL the pinned window fingerprints |

45782483 verdict: it is NOT a WIDTHS-derivative of this pipeline (its windows at the
pinned positions no longer match the original fingerprints; +531 ops / +6,131 B vs
d856de9b while this pipeline only ever SHRINKS the file). Its −47 triples vs
d856de9b prove a different, deeper rewrite lineage. It stays the robustness+cost
incumbent (5/8 salts, 305.005e9 zero-fail).

## (b) What is free vs pinned (semantics)

- Phase positions n1..n3 are **pinned to 20**: the rewrite flips iff `ws[:n]` are all
  one; de246c's public receipt proves the original conjunction is exactly `ws[:20]`.
  n≠20 would silently CHANGE the decoder's function. (24 ws wires; ws[20:] are
  bystanders read early and reused as the 4 scratch ancillas — 6 anc + 4 = exactly
  the `check_oracle` budget 30−n.)
- Prefix n4 ∈ [12,16] (pipeline assert; author-validated range).
- The phase_check group PLAN is free: every feasible plan at W=20 costs exactly
  T = 3W−35 = 25 triples (the kick constraint sum(g) ≥ 2W+G−33 is tight), but
  different plans = different bytes = **independent salt-lottery draws**.
- Every non-[8] plan was gated by the exhaustive 2^20-input `check_oracle`
  (kickmix, all inputs: flip iff all-one, live restored, scratch untouched) before
  building — same validation standard the original author used for [8].

## (c) Ranking — static Toffoli triples (lower better; base 318,962)

| # | WIDTHS | plan | sha12 | ops Δ | triples Δ | **static triples** | size (B) |
|---|---|---|---|---|---|---|---|
| 1 | (20,20,20,12) | [8] | `5fc4beb44b07` | −493 | −39 | **318,923** | 1,014,608,675 |
| 1 | (20,20,20,12) | [5,4] | `7ea83acc1254` | −496 | −39 | **318,923** | 1,014,608,588 |
| 1 | (20,20,20,12) | [6,3] | `57eafc8020e7` | −496 | −39 | **318,923** | 1,014,608,588 |
| 4 | (20,20,20,13) | [5,4] | `007f53ae6009` | −489 | −38 | 318,924 | 1,014,608,643 |
| 4 | (20,20,20,13) | [6,3] | `460e8cffcda8` | −489 | −38 | 318,924 | 1,014,608,643 |
| — | (20,20,20,13) | [8] | `de246c6aac93` | −486 | −38 | 318,924 | SKIP-existing (repro gate PASS) |
| 6 | (20,20,20,14) | [5,4] | `4a335f2bf89a` | −482 | −37 | 318,925 | 1,014,608,698 |
| 6 | (20,20,20,14) | [6,3] | `1be036f94c09` | −482 | −37 | 318,925 | 1,014,608,698 |
| 6 | (20,20,20,14) | [8] | `8e07e1864dde` | −479 | −37 | 318,925 | 1,014,608,785 |
| 9 | (20,20,20,15) | [8] | `eefcbf34123d` | −472 | −36 | 318,926 | 1,014,608,840 |
| 10 | (20,20,20,16) | [8] | `95afde4c2a7a` | −465 | −35 | 318,927 | 1,014,608,895 |

Family static floor: **318,923 (−39 triples, −493 ops)** at prefix 12. 11 variants
built + sha'd in 38 s wall (all under `harness/run_capped.sh 3G`; candidates deleted
after sha; keepers rebuilt deterministically — shas reproduced exactly).

**Screened top-4** (2 proven-plan-[8] + 2 alternative-plan; dedupe by sha; ties
broken for family balance so the screen carries a proven-transform control):
`5fc4beb44b07` (w2012/[8]), `7ea83acc1254` (w2012/[5,4]), `57eafc8020e7`
(w2012/[6,3]), `8e07e1864dde` (w2014/[8]).

## (d) The screen (kernel `badboyhalo1801/qcc-variants-screen`)

- Dataset `badboyhalo1801/qcc-dqi-variants-screen` (private, CC0, 4 kmb files,
  upload verified via `datasets files`), built with the qaenv datasets identity;
  staging in `work/scratch_kal/var_stage`, **deleted after upload** (/tmp/opencode
  peaked ≤1.2 GB — the 2 GB cap is intact; /tmp staging was zero).
- Notebook (3 cells, `work/tools/dqi_variants_screen.py` builder, nb_lint clean,
  pushed with the global kaggle identity): COMP discovery + kickmix-first
  PYTHONPATH (build_moat_v180_dqi CELL pattern), sha12 gates on every attached
  kmb, then `verify_submission_dqi.py --num-shots 102400 [--salt s]` for
  4 variants × 8 salts ('', private-1..7) = 32 runs ≈ 95 min (measured 160-220
  s/run in the qcc-salt-screen-1 precedent). Incremental
  `variants_screen.json` {sha12: {salt: {cost, val, ph, status, toffoli_count,
  sec}}} after EVERY run; final `variants_summary.json` + clean counts vs the
  pre-registered bar (zero-fail < 305,005,106,792.09 AND ≥5/8 clean AND 0/0 at
  default salt).
- Economics reminder (LIT_CACHE 109 + salt_screen_2026-12-14.json): variants are
  same-function new bytes ⇒ each (variant, salt) is an independent deterministic
  draw; de246c-family clean draws sit ≈ 305.006-305.009e9, so beating 45782483's
  305.0051e9 zero-fail bar needs a lucky low clean draw ON TOP of ≥5/8 cleanliness.
  The screen decides; adoption is the caller's call.

## (e) Invariants

No `work/trees/*`, `work/sha_tables/*`, `work/receipts/*`, `harness/*` modified
(v180 kmb only ever opened read-only via memmap). No adoption/submission. LLM API
key and GitHub token untouched. Wake sync: `bash harness/gh_sync.sh "wake sync
dqi-variants: 11 WIDTHS/plan variants (floor 318923 triples), v180 base
incompatible, 4-variant 8-salt screen kernel pushed"`.

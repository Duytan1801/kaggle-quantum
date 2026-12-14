# DQI variant ticket factory — batch 2 (2026-12-14)

Step 2 continuation of `work/ACTIVE_BUILD.md`. Batch 1 gated `57eafc8020e7`
(WIDTHS (20,20,20,12), plan [6,3], 6/8 clean) as v184 for the next submission
reset. This batch pushes ONE kernel that **GENERATES six NEW variants in-kernel
from a single 1 GB base** and screens them at 8 salts — no 6 GB of variant
uploads. Screening only: nothing adopted, nothing submitted, no trees/sha_tables/
receipts/harness touched.

## (a) Deliverables at a glance

| item | value |
|---|---|
| base dataset | `badboyhalo1801/qcc-d856-base` (private, CC0) — **`dqi.kmb`**, 1,014,611,760 B, sha256 `d856de9bbe02…` (verified via `qaenv/bin/kaggle datasets files` before push) |
| kernel | **`badboyhalo1801/qcc-variants-screen-2-in-kernel-generation`** — pushed v1, status RUNNING at 2026-12-14 ~14:56 local |
| kernel URL | https://www.kaggle.com/code/badboyhalo1801/qcc-variants-screen-2-in-kernel-generation |
| notebook builder | `work/tools/dqi_variants_batch2.py` (nb_lint clean: 3 code cells, warnings only) |
| embedded builder | `work/recon/dqi_builder_lib.py` (byte-identical to the version embedded in the notebook — checked) |
| local evidence | `work/recon/dqi_variants_batch2_local.json` (20 candidates built in 56.4 s under `run_capped.sh 3G`) |
| outputs (when complete) | `work/recon/variants_screen2.json`, `work/recon/variants_summary2.json`; poller `work/recon/dqi_variants_batch2_poll.sh` → log `work/recon/dqi_variants_batch2_poll.log` |

## (b) The six screened variants — locally built, sha'd, oracle-gated

Base static triples 318,962; base ops 132,046,295. All non-[8] plans passed the
exhaustive 2^20-input `check_oracle` locally before the build. Each in-kernel
build is sha256-gated against the expected digest before any verifier run.

| # | WIDTHS | plan | **sha12** | static triples | ops Δ | size (B) | family |
|---|---|---|---|---|---|---|---|
| 1 | (20,20,20,13) | [5,4] | `007f53ae6009` | 318,924 | −489 | 1,014,608,643 | alt-plan |
| 2 | (20,20,20,13) | [6,3] | `460e8cffcda8` | 318,924 | −489 | 1,014,608,643 | alt-plan |
| 3 | (20,20,20,14) | [5,4] | `4a335f2bf89a` | 318,925 | −482 | 1,014,608,698 | alt-plan |
| 4 | (20,20,20,14) | [6,3] | `1be036f94c09` | 318,925 | −482 | 1,014,608,698 | alt-plan |
| 5 | (20,20,20,15) | [6,3] | `4af58c02e0ba` | 318,926 | −475 | 1,014,608,753 | alt-plan |
| 6 | (20,20,20,15) | [8] | `eefcbf34123d` | 318,926 | −472 | 1,014,608,840 | plan8 control |

All six sha12 are distinct and none is in the exclusion set
(`57eafc80`, `8e07e186`, `7ea83acc`, `5fc4beb4`, `de246c6a`, `45782483`,
`59c9f83e`, `7bfa5695`, `46b9e67f`, `d856de9b`). Each (variant, salt) is an
independent deterministic draw because the seed is `sha256(circuit_hash+salt)`.

## (c) Why n1–n3 stay at 20 (the "vary WIDTHS beyond n4" question)

The dispatcher suggested (13,20,20,12), (20,13,20,12), (20,20,13,12),
(13,13,13,12), (26,20,20,12), (20,20,20,11). All were **built locally** and
recorded in `dqi_variants_batch2_local.json`:

| suggested | sha12 | static triples | local verdict |
|---|---|---|---|
| (13,20,20,12) | `86855ea43fe7` | 318,916 | builds, **rejected** (semantic) |
| (20,13,20,12) | `1c56d4230e05` | 318,916 | builds, **rejected** (semantic) |
| (20,20,13,12) | `f1afbc0cc4ef` | 318,916 | builds, **rejected** (semantic) |
| (13,13,13,12) | `30163fe13a81` | 318,902 | builds, **rejected** (semantic) |
| (26,20,20,12) | — | — | FAIL local assertion (scratch budget) |
| (20,20,20,11) | — | — | FAIL local assertion (prefix_edit requires 12≤n4≤16) |

Reason: `phase_edit` implements `phase_check(ws[:n1], anc+ws[n1:], …)`; n is the
size of the **live conjunction**. The de246c public receipt (kalidenaiarys v10,
WIDTHS (20,20,20,13)) proves the decoder's conjunction is exactly `ws[:20]`.
n≠20 therefore computes a different predicate → verifier phase errors at every
salt, i.e. not a clean ticket and not a legal daily bank candidate. The lower
static triple counts (318,916 / 318,902) are a cost mirage: they buy fewer gates
by checking fewer wires. Batch-1 recon §(b) records this binding constraint.
A standalone phase-window simulation was inconclusive because the `b*` bits are
pre-populated in the full decoder; the authoritative evidence is the receipt.
The kernel builder is generic — swapping the `VARIANTS` list in
`work/tools/dqi_variants_batch2.py` screens any of these later if desired.

Other locally-failed plans: [4,4], [3,3,3] (scratch assertion); feasible new
plans found: [7,2] → `4b710ac53f76`, [5,3,2] → `57101455d7c1` (both 318,923).
Unscreened NEW n4/plan variants remain in the local JSON as spares.

## (d) Kernel execution contract

- COMP discovery + `sys.path[:0] = [KICK, VER]` (competition kickmix FIRST).
- Base located by size + sha256 among `/kaggle/input/**/*.kmb`; `Builder(base, check_sha=…)`.
- Embedded builder written to `/kaggle/working/dqi_builder_lib.py` (verified
  byte-identical to `work/recon/dqi_builder_lib.py` before push).
- Per variant: `check_oracle` (non-[8]) → `build_candidate` → sha256 gate →
  `verify_submission_dqi.py <kmb> --num-shots 102400 [--salt s]` for `''`,
  `private-1..7`; the generated kmb is deleted after its 8 runs.
- `variants_screen2.json` rewritten after **every** run; final
  `variants_summary2.json` with clean counts, `near_bank_7_8`, zero-fail floor
  and `meets_bar` (bar: zero-fail < 305,005,106,792.09 AND ≥5/8 clean).
- 48 runs × ~300 s ≈ 4 h, under the 12 h kernel limit.

## (e) Invariants

No submissions; no `work/trees/*`, `work/sha_tables/*`, `work/receipts/*`,
`harness/*` modified. The d856 base was refetched from
`abhirupdas10/33-62524-lb-vqcc` (global identity), staged only under
`/tmp/opencode/b2_ds_stage`, and that staging was deleted immediately after the
verified upload; `/tmp/opencode` peaked at 1.2 GB (≤2 GB cap intact). LLM key
and GitHub token untouched. Wake sync is the caller's responsibility.

# R3 recon — invsqrt cost floor (2026-12-13)

**Mandate:** find ANY invsqrt circuit with unmodified official
`verify_submission_invsqrt.py` cost **>0.01% below 60,125.5113** (i.e. a drop of
>6 cost units, threshold **< 60,119.5062**). Verify bytes locally; record
(source, sha12, official score, Q, T, verdict). Trees / sha tables / receipts /
gate / harness untouched; nothing submitted.

## VERDICT: NEGATIVE (with numbers)

No accessible public source contains an invsqrt circuit at or below
**60,119.5062**. The best circuit anywhere in the accessible corpus is the
already-adopted `316ef8cfe66` at **60,125.5113**, which is **6.005 cost units
(0.01%) ABOVE** the threshold — i.e. the required improvement does not exist
publicly. Best 3 exact official costs are tabulated below.

## Threshold arithmetic

```
60,125.5113 × (1 − 0.0001) = 60,119.5061687   (target: cost < 60,119.5062)
required drop = 6.0051 cost units = 0.1668 Toffoli-equivalent at Q=36
```

## Best 3 exact official costs (all locally verified this wake)

| rank | sha12 | official cost | Q | mean T | max T | rot | source | verdict |
|---:|---|---:|---:|---:|---:|---:|---|---|
| 1 | `316ef8cfe66` | **60,125.51125292362** | 36 | 1433.1872911698106 | 1775 | 33 | `kalidenaiarys/vqcc-33-63281-lb-apex-adaptive-invsqrt-dqi` (our v175) | PASS; current best, 6.005 ABOVE threshold |
| 2 | `0dee92911e61` | **60,125.53242809241** | 36 | 1433.1878508510742 | 1775 | 33 | `lightningv08/33-63237-dqi-early-measurement-qubit-reuse` (picks manifest, first_seen 2026-12-13) | PASS; 0.021 WORSE than #1 |
| 3 | `1e3077c34b08` | **60,127.72656482887** | 36 | 1433.2489099681438 | 1762 | 33 | `mos3santos/quantum-ai-vqcc-33-62344` (picks manifest) | PASS; locally re-verified 2026-12-12 recon |

Verification command (every row above re-run this wake with the campaign venv,
default salt, unmodified verifier):
```
PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
  work/toolchain/venv/bin/python \
  work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py <kmb>
```
Note: the adaptive kernel's own `verification.json` quotes 60,125.5083 for
`316ef8cfe66`; the campaign's local default-salt run gives 60,125.5113 (diff
0.003, well below the 6-unit bar). Mandate number confirmed exactly.

## All distinct circuits examined this wake (exact official numbers)

| sha12 | official cost | Q | mean T | max T | source | why it fails the bar |
|---|---:|---:|---:|---:|---|---|
| `316ef8cfe66` | 60,125.5113 | 36 | 1433.187 | 1775 | kalidenaiarys adaptive (v175) | current best; still above threshold |
| `0dee92911e61` | 60,125.5324 | 36 | 1433.188 | 1775 | lightningv08 (new manifest entry) | +0.021 vs current best |
| `1e3077c34b08` | 60,127.7266 | 36 | 1433.249 | 1762 | picks manifest rank 2 | +2.22 vs current best |
| `19ac00a3612d` | 60,127.7864 | 36 | 1433.251 | 1762 | v171 / standard family (chenshiyo, mos3santos, yiyanghhh, lestep, darkgobelin-36q... ) | +2.27 |
| `c04bf1d09ff7` | 60,159.2508 | 36 | 1435.000 | 1764 | `darkgobelin/qc-36q-invsqrt` | +33.7 |
| `fb9f8e5aa5ce` | 60,639.9259 | 37 | 1401.875 | 2023 | `darkgobelin/qc-invsqrt-swap` | +514 (Q=37) |
| `75e43352b4cd` | 60,774.1058 | 37 | 1405.377 | 2035 | `emmanuelmirekumensah/quantum-invsqrt-single-task-public` (`pub/invsqrt.kmb`) | +649 (Q=37) |

Total distinct circuits found across all channels: 7. Six are worse than the
current best; the seventh is the current best itself.

## Channel-by-channel record

### Kaggle kernels (`kaggle kernels list ... --page-size 200`)
Pulled outputs / signed URLs and hashed every invsqrt-relevant kernel:

- `kalidenaiarys/vqcc-33-63281-lb-apex-adaptive-invsqrt-dqi` (2026-12-13 06:56,
  newest kernel in the competition) → `316ef8cfe66`, 60,125.5113 = current best.
- `goodpjw2008/qcc-past-the-one-norm-kink-lb-33-6324` (05:20), `ramprasadatluri/
  vqcc-verifier-audited-sota-portfolio` (05:40), `chenshiyo/...apex-fork`,
  `mos3santos/quantum-ai-vqcc-33-625`, `yiyanghhh/vqcc-33-63202`,
  `lestep/vqcc-hybrid-v36`, `dionysuscamus/*`, `dionysuscamus/qcc-33-63237-dqi-reuse-clean`,
  `primeccsoc/quantum-circuit-compiler-v1`, `manwithacat/vqcc-invsqrt-the-square-root-stage-opened-up`
  → all `19ac00a3612d` or no separate invsqrt file; none better.
- `darkgobelin/qc-36q-invsqrt`, `darkgobelin/qc-invsqrt-swap`,
  `emmanuelmirekumensah/quantum-invsqrt-single-task-public` → distinct circuits,
  all worse (verified, table above).
- `lestep/vqcc-hybrid-v36` ships 12 score JSONs + `verification_table.csv`:
  every invsqrt row is 60,127.758–60,127.805 (salt sweep of `19ac00a3`);
  no row near 60,119.
- No kernel in the 200-row list ran after 06:56 — the current best source is
  the newest public kernel in the competition.

### Public component index (picks dataset, refreshed 2026-12-13 07:01 UTC)
Fetched `manifest.csv` (942 rows, **167 invsqrt**) from
`manwithacat/vqcc-apache-public-picks` by HTTP-range extraction of the bundle
zip (no full download). Sorted by `local_task_score`:

```
min = 60,125.53242809241  (0dee92911e61)
# below 60,119.5062 = 0
# below 60,126      = 1
next after that     = 60,127.72656482887  (1e3077c34b08)
10th                = 60,145.762709952876   (+18 vs ours)
```
Our `316ef8cfe66` is not yet in the manifest (added at 06:56, manifest rebuilt
07:01) but its locally measured 60,125.5113 is 0.021 better than the manifest
minimum. Independent confirmation of the negative.

### Adaptive mechanism (source inspection, not a new result)
The adaptive kernel notebook (`rewrite_inverse`) reveals the trick that
produced the current best: HMR measurements + conditional phase corrections +
a classically tracked `h2` mask, recovering a predicate only on the branch that
requests it. Its own note: *"The analytical saving is 1/16 of a Toffoli on
average."* That is exactly the 1433.249 → 1433.187 mean-Toffoli drop
(0.062 ≈ 1/16) distinguishing the adaptive circuits from the older family.
Beating the current best by >6 cost units needs **0.1668** more
Toffoli-equivalent at Q=36 ≈ **2.7× the entire adaptive saving**, with no
public circuit exhibiting it. `0dee92911e61` is the same mechanism with a
slightly different branch schedule (0.021 worse — HMR sampling variance).

### GitHub / open web (anti-rediscovery observed)
- `langsearch.web_search` ×5 (invsqrt adaptive/phase-reuse/masks/60125, plus
  GitHub-domain queries): only generic compiler/Toffoli papers and the already
  catalogued repos — `alexon-v8/quantum-circuit-compilation-invsqrt` (its kmb
  FAILS the verifier: `x=1: phase error -3.119e-01` per prior recon),
  `rkhanphdai26/Verifiable-Quantum-Circuit-Compilation-Project`,
  `Inzainos/...`, `manas-vamsi/...`, `any-context/...`, `zjukop3/...`, all
  archives/reposts of the seed or the same public pool. No numeric invsqrt
  cost claim below 60,125.5 anywhere.
- `LIT_CACHE.md` rows 1–5, 32–34, 98, 125 close the invsqrt mechanism lanes
  (angle price `0.56·log2(1/eps)+5.3`; ring obstruction; quspect A*; seed
  paper's Q260/7,735-Toffoli reference; wrong-function √x circuit). None
  reopened; no paper was read, so no new LIT_CACHE row is due.

### MCP touch record (satisfies "every wake touches the MCPs")
- `arxiv.check_alerts({})` → `{checked_topics:0, alerts:[]}`.
- Kaggle MCP: `list_notebook_session_output`, `download_notebook_output`
  (16 kernels + non-standard paths `pub/`, `portfolios/`, `hybrid/`),
  `list_dataset_files`, `download_dataset` (picks manifest), plus CLI
  `kaggle kernels list --competition ... --page-size 200` and `kernels pull`.
- `langsearch.web_search` ×5 (see above).

## Bottom line

`316ef8cfe66` (60,125.5113, Q=36) remains the best invsqrt circuit in every
accessible corpus. The closest challenger is `0dee92911e61` at 60,125.5324
(+0.021), then `1e3077c34b08` at 60,127.7266 (+2.22). The mandated >6-unit
improvement has **no public source** in kernels, their submission.zip files,
the refreshed 167-row invsqrt component index, GitHub code, or the web.
This is a **NEGATIVE result with numbers**; no adoption and no submission.

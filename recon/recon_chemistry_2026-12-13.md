# Recon R1 — chemistry leg, newest public kernels + forum (2026-12-13)

**Mandate:** find ANY chemistry component whose **unmodified official `dfthcsos`
verifier** cost is below our current best **244,110,494.5252704**
(v175, npz sha12 `72da60cf`, maoxin123 v5 loaders `afe2d900`) by **>0.01%
= >24,400 units**, i.e. below **244,086,094**. Check the 2026-12-12→13 kernels
(Kaliden Aiarys / avazaku / 奶龙 / goodpjw2008 / Sargis Khachatryan refits),
their `submission.zip` outputs, and the competition forum. Verify locally.

## Result: NEGATIVE (with numbers)

No chemistry component clears the 24,400-unit bar — not remotely. The entire
public frontier is the same (Q=405, T=12,862) plateau within ~30 units of ours
(1e-7 relative). The best public point found is **23.31 units below ours**
(9.5e-8 relative), ~1,000x too small to be a meaningful gain. Every verified
candidate is a **PASS** at default salt with error_1/2 = 0.02.

## Method

- Official verifier, unmodified, empty salt:
  `PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
   work/toolchain/venv/bin/python work/toolchain/verifiers/dfthcsos/verify.py <dir>`
- URLs for each kernel's output `submission.zip` were obtained through the
  **Kaggle MCP** (`download_notebook_output`), the files pulled to
  `/tmp/opencode/chem_r1/`, and only `dfthcsos/` extracted. Raw verify JSON kept
  at `/tmp/opencode/chem_r1/verify_*.txt`; manifest at
  `/tmp/opencode/chem_r1/manifest.csv`.
- Baseline re-measured: `PASS`, **244,110,494.5252704**, T=12862, Q=405,
  lambda_eff 46.8622268536 (`/tmp/opencode/verify_v175_baseline.txt`).

## Table — exact costs, all MEASURED locally (official verifier, default salt)

| source | npz sha12 | official score | T | Q | gap vs ours | verdict |
|---|---|---:|---:|---:|---:|---|
| **ours v175** `work/trees/v175/dfthcsos/` | `72da60cf` | **244,110,494.525** | 12862 | 405 | 0 | reference; PASS |
| `goodpjw2008/qcc-past-the-one-norm-kink-lb-33-6328` (2026-12-13 07:34) | `2d300a67` | **244,110,470.213** | 12862 | 405 | **−24.31** (9.5e-8) | best public found; PASS; weights refit only, same loaders |
| `manwithacat/vqcc-apache-public-picks` comp `033dea740416` (`goodpjw2008/...-lb-33-6324`, 2026-12-13 05:20) | `215441ab9ff4` | **244,110,471.043** | 12862 | 405 | −23.48 (9.6e-8) | manifest best of 596 chemistry rows; PASS; reproduced locally |
| `areebbb/qai-trim-the-loader-tune-the-circuit-33-63281` (2026-12-13 07:12) | `17ab64d3` | 244,110,511.432 | 12862 | 405 | +16.91 | worse; PASS |
| `avazaku/gauge-prox-sign-copy-qrom` (Sargis Khachatryan, 2026-12-12 19:15) | `34fc73d6` | 244,110,535.896 | 12862 | 405 | +41.37 | worse; PASS |
| `dennis6886/qcc-verified-circuit-refit-lab` (奶龙, 2026-12-12 05:57) | `225822ff` | 244,111,025.113 | 12862 | 405 | +530.59 | worse; PASS |
| `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-62285` (2026-12-02) | `91b65cdf` | 244,309,440.864 | 12872 | 405 | +198,946 | old table; dominated |
| `kalidenaiarys/vqcc-33-63281-lb-apex-adaptive-invsqrt-dqi` (2026-12-13 07:42) | `72da60cf` | 244,110,494.525 | 12862 | 405 | 0 | **byte-identical to our baseline** (adopted as v175) |

**Best 3 exact costs:** 244,110,470.21344382 (`2d300a67`), 244,110,471.04317006
(`215441ab9ff4`), 244,110,494.5252704 (ours, `72da60cf`). All three within
24.4 units of each other; none is 24,400 below ours.

`kalidenaiarys/vqcc-33-63239-lb-apex-dqi-chemistry-refit` (2026-12-12) could not
be pulled: its output URL is `/kf/0/` and returns "An unexpected error occurred";
`get_notebook_info` denied and `list_notebook_files` = Not found. The 12-12
RezOps briefing prices its refit at **−372.2 units on an older plateau**
(~244,110,6xx), i.e. worse than ours — not a lost opportunity.

## Coverage

1. **All named 12-12→13 kernels** pulled via Kaggle MCP and verified above.
2. **Manifest census**: `manwithacat/vqcc-apache-public-picks` (updated
   2026-12-13 07:01), `manifest.csv` = **596 chemistry rows**; sorted by
   `local_task_score`, minimum 244,110,471.043, next 244,110,511.432. **All
   at Q=405, T=12,862.** No shape with lower Q or T exists in the public index.
   The manifest's best npz was downloaded and re-verified locally (identical to
   15 digits). This dataset is more recent than the 926-row index checked on
   2026-12-12; it does not change the verdict.
3. **Forum** (`list_competition_topics` / `list_topic_messages`, competition
   `google-verifiable-quantum-circuit-compilation`):
   - 12-12 RezOps briefing (topic 767390): best public chemistry
     `70fc24505963` = **244,110,613.38**; four weight refits that day totalled
     **−423.5 units** — "does not show at five decimals". Confirms the prompt's
     frontier claim and that every refit is weights-only on the same loaders.
   - 11-12/11-11 briefings (767077, 766738): best 244,111,063.569 →
     244,114,635.98 on the maoxin table; each step <0.001%.
   - Chemistry-specific topic 767009 (gauge search on new tables): no numeric
     claim of a cheaper component; open question only. Topic 767478: noise.
   - `langsearch.web_search` (kaggle.com, Dec 2026): 0 results claiming a
     dfthcsos chemistry cost below ~244.1e6.
4. **Literature ledger** (`work/LIT_CACHE.md`): all chemistry-loader routes are
   CLOSED with numbers — BDD/FBDD (2607.01671, ≤128-q cap forces ≥1,218
   ancillas), Boolean factoring (2606.04038, loader is a table write not ESOP),
   sparse-QROM bounds (2607.28260, table is dense), AND pebbling (2612.00850,
   spends qubits we lack), THC basis (2011.03494, already absorbed). No paper
   supplies a sub-0.01% component.
5. `work/LIT_CACHE.md` verdict used; no new paper downloaded; no literature
   search repeated (anti-rediscovery protocol).

## Why the frontier is flat

`cost = lambda_eff x T x Q`. Every public component has converged to
(Q=405, T=12,862) and lambda_eff ~46.86222-46.86233; the author-to-author spread
is 1e-5 in lambda_eff. Beating ours by 0.01% needs lambda_eff <= 46.85747 at
fixed (T,Q) or a genuinely different (Q,T) point. No public source supplies
either. All the 12-12→13 "refits" are weight-only on identical loaders.

**Verdict: NEGATIVE with exact numbers.** No submission tree, sha table, receipt
or harness file was modified; nothing submitted.

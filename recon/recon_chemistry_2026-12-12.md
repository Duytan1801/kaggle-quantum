# Recon — chemistry leg, public sources (2026-12-12)

**Mandate:** find ANY publicly available chemistry table / loader / weight-refit, published
up to 2026-12-12, whose **official `dfthcsos` verifier** cost is below
**244,111,063.569** (our v171 component, npz `acbd480e57ba`, 15 loaders) by a
**meaningful margin > 0.01% = > 24,000 cost units**.

**Result: NEGATIVE. No public chemistry component clears the 24,000-unit bar.**
The entire public chemistry frontier is a plateau within ~250 cost units of ours
(1e-6 relative); the single best public point is **26.683** units below ours
(1.1e-7 relative), i.e. **~900x too small** to be meaningful. Best 3 exact costs
are tabulated below.

## Method

- Official verifier, unmodified, default shots / empty salt:
  `PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
   work/toolchain/venv/bin/python work/toolchain/verifiers/dfthcsos/verify.py <npz> <dir>`
- Numbers marked **MEASURED** were produced by that command here today (raw JSON kept at
  `/tmp/opencode/verify_baseline.txt`, `verify_indexbest.txt`, `verify_prv.txt`).
- Numbers marked **AUTHOR-OFFICIAL** are author-reported runs of that same official
  verifier (kernel log / dataset `sources.csv`), not re-pricings or projections.
- Baseline re-measured: `PASS`, score **244,111,063.5691387**, `toffoli_count 12862`,
  `num_qubits 405`, `lambda_eff 46.86233609371634`, `error_1/2 = 0.0200`.
  (Note: the campaign brief quotes T=12,868; the verifier's own field is **12,862**.)

## Table — best public chemistry components (all Q=405, T=12,862)

| source | npz sha12 | official score | T | Q | gap vs ours | verdict |
|---|---|---:|---:|---:|---:|---|
| **ours v171** — `work/trees/v171/dfthcsos/` | `acbd480e57ba` | **244,111,063.569** (MEASURED) | 12862 | 405 | 0 | reference; PASS |
| **`kalidenaiarys/vqcc-apex-chemistry-offset-refit`** (2026-12-11 13:16); also index row `7afadbb0d624` and `prvsiyan/vqcc-frontier-components` `chem_45604eb2` (source `ozertuu/...-apex`, v122) | `45604eb24820` | **244,111,036.885797** (MEASURED + AUTHOR-OFFICIAL, identical to 15 digits) | 12862 | 405 | **26.683** (1.1e-7) | best public, but 900x below the bar; its 15 loaders are byte-identical to ours, only the npz factorization differs (λ_eff 46.8623309713 vs 46.8623360937) |
| **`dennis6886/qcc-verified-circuit-refit-lab`** (2026-12-11 13:37); index row `af202b228105` | `cd58a8d401a8` | **244,111,062.43746927** (AUTHOR-OFFICIAL, kernel log `Verified candidate costs`) | 12862 | 405 | 1.132 (4.6e-9) | essentially tied; no gain |
| **`c2a49725e488`** (AlekseiProvorov, 2026-12-10 22:59, picks index) | (component sha; npz not extracted) | **244,111,062.61625972** (AUTHOR-OFFICIAL, picks index + dennis kernel log) | 12862 | 405 | 0.953 (3.9e-9) | tied |
| `46468076c781` (Marina Afanaseva), `06ad4c4193f4`, `387952c5f161`, `3e242363c6d9`, `841ff68a1c91` | — | 244,111,062.781 … 244,111,063.755 (AUTHOR-OFFICIAL, picks index) | 12862 | 405 | 0.8–1.8 | tied plateau |

**Best 3 measured / author-official numbers:** 244,111,036.885797 (`45604eb24820`),
244,111,062.43746927 (`cd58a8d401a8`), 244,111,062.61625972 (`c2a49725e488`).
All three are within 27 units of our 244,111,063.569; none is below by 24,000.

## Coverage (what was actually checked)

1. **`manwithacat/vqcc-apache-public-picks`** (dataset updated 2026-12-11 21:24):
   `/tmp/opencode/q17/x/structure/index.csv`, 926 rows = **585 chemistry** + 174 DQI +
   166 invsqrt. Sorted all 585 chemistry rows by `cost`: minimum 244,111,036.886,
   next 244,111,062.437; **all chemistry rows at Q=405, T=12,862**. No shape with
   lower Q or lower T exists in the index. The best component's 15 loaders are
   byte-identical (same file sizes and content) to our v171 loaders.
2. **Newest competition kernels** (`kaggle kernels list --competition ... --page-size 200`,
   read 2026-12-12): pulled and read the outputs of the two most recent chemistry kernels —
   `kalidenaiarys/vqcc-apex-chemistry-offset-refit` (log: `score 244111036.88579705`,
   `lambda_eff 46.862330971278595`) and `dennis6886/qcc-verified-circuit-refit-lab`
   (log: best `244111062.43746927`; its lambda polish bottoms at `46.86233587647361`
   — i.e. the refit is converged at our value). Both are the plateau, not a gain.
3. **`prvsiyan/vqcc-frontier-components`** (dataset updated 2026-12-11 15:17): downloaded;
   `sources.csv` reports `chem_45604eb2` official cost **244,111,036.885797** from
   `ozertuu/google-quantum-ai-vqcc-33-63202-sota-apex` v122. Re-verified locally:
   identical score, npz sha12 `45604eb24820` — **the same npz** as the picks-index best
   (`7afadbb0d624` is the component hash; the npz hash is `45604eb2`). So the two
   "independent" sources are one artifact.
4. **`manwithacat/vqcc-chemistry-negative-results`** (updated 2026-12-11 20:56):
   `ledger.csv` chemistry rows all kill/null at costs far above ours (e.g. `NR-0011`
   fixed-word λ_eff refit "max reachable chemistry cost change ~-0.13%" on an older
   R=1 factor family, plateau ~47.83; `NR-0020` Eckart–Young rank floor). No component
   below 244,111,063 shipped there.
5. **Adjudication archive scan**: regex over `work/harvest/ADOPTED.tsv` for chemistry
   scores in (240e6, 244,111,064) → **0 rows**.
6. **Open web / forum** (`langsearch.web_search`): no claim of a dfthcsos chemistry
   score below ~244.1e6. The QuEra/Harvard/Anthropic result (chemistry Toffoli
   6,355→1,140, qubits 252→142) is the *Coulomb-potential* benchmark with a different
   verifier, not the FeMoCo76o113e `dfthcsos` leg — not a candidate.
7. Other cached chemistry generator families (`work/gens/q2026_v154`, `goodpjw2008_*`,
   `leotang09_t7421_*`, `syed_src/submission.npz`) were previously adjudicated in
   `ADOPTED.tsv` at costs ≥ 249e6 (R=8/9 shapes) — dominated, not re-tested.

## Why the frontier is flat

`cost = λ_eff × T × Q`. Every public component has converged to the same
(Q=405, T=12,862) loader shape and the same λ_eff ≈ 46.86233; the residual spread
between authors is 1e-5 in λ_eff. Beating ours by 0.01% would need λ_eff ≤ 46.85747
at fixed (T,Q) or a genuinely different (Q,T) point — no public source supplies one.
The only route to a >24,000-unit gain is a new loaders/factorization construction, which
is outside this recon mandate (`GOALS.md` §2026-12-12: public refits saturated).

**Verdict: no submission tree, sha table, receipt or harness file was modified; nothing submitted.**

# R8 recon — DQI decoder / generator source (2026-12-13)

**Mandate:** find ANY public source/generator/repo implementing a decoder with
fewer static Toffolis at Q<=900 than the current frontier (`7bfa5695b582`,
900q / 318,933 static Toffoli / official cost 305,012,153,052.13837), or a
mechanism reaching DQI cost <=281e9 (the #4 target). Record exact
(source URL, Q, static Toffoli, official cost, bytes downloadable) + verdict.
Read `work/STATE_DIGEST.md`, `work/LIT_CACHE.md`, `work/recon/recon_dqi_2026-12-12.md`,
`work/recon/recon_generator.md`, `work/recon/dqi_public_census_2026-12-01.md`
and `work/recon/recon_invsqrt_2026-12-13.md` first. No tree / sha table / gate /
receipt / harness file modified. Nothing submitted.

## VERDICT: the Toffoli beat EXISTS on paper, but is not adoptable; the 281e9 target is not reached

1. **Four public Q=900 DQI circuits with FEWER static Toffolis than 318,933 exist.**
   They are versions 17-20 of Vladislav Lavrentev's now-renamed Kaggle kernel
   `lightningv08/33-63237-dqi-early-measurement-qubit-reuse` ("DQI Early
   Measurement & Qubit Reuse"). Best = **318,846 static Toffoli @ Q=900**
   (sha12 `6ca2def695f1`), i.e. **-87 Toffoli** vs the shipped frontier.
2. **None is adoptable:** (a) the three lowest-Toffoli ones had >=1 failed shot
   in the publisher's local official-verifier run (R inflated), so no zero-error
   receipt; (b) their bytes are NOT downloadable from any accessible current
   channel (original kernel URL 404s/renamed; the refreshed public-picks bundle
   carries only `circuits/dqi/7bfa5695b582.kmb`); (c) the renamed successor
   kernel V21 ships the OLD frontier DQI `7bfa5695b582` again — the author
   reverted all four DQI improvements. Verified by downloading the successor's
   176MB `submission.zip`: `dqi.kmb` sha256 =
   `7bfa5695b5829c31d1b16bd0d6a098b5c28139ced9e386c85ef0e2a5852581c0`.
3. **No mechanism reaches 281e9:** best zero-failure cost is
   304,968,979,924.58, still **23,968,979,924.58 (7.86%) above** the target;
   it needs mean T 291,216 vs 316,056 available (-24,840 / -7.86%). There is no
   public source for that cut anywhere in the searched corpora.

## The four variants — exact numbers (authoritative index)

Source: `manwithacat/vqcc-apache-public-picks` (Apache-2.0, dataset updated
2026-12-13 07:00 UTC, 942 rows / 179 DQI), files `manifest.csv` and
`structure/index.csv`. `dqi_zero_failure_cost = R(0 failures) x Q^2 x meanT`
with R(0)=1.1912604648115832; `local_task_score` is the publisher's actual
default-salt official-verifier score, so `local_score / zero_failure_cost > 1`
proves >=1 failed shot (1 failure gives ratio 1.004595, per the census).

| sha12 | kernel version / release | Q | static Toffoli | dstatic | zero-failure cost | local_task_score | R_local | verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `6ca2def695f1` | v20 / 2026-12-13 04:27 | 900 | **318,846** | -87 | **304,968,979,924.5785** | 308,635,963,598.989 | 1.01202 | fewer Toffoli, but >=1 failed shot; bytes unavailable |
| `82c2da0d4dda` | v19 / 2026-12-13 03:45 | 900 | 318,855 | -78 | 304,972,252,919.5693 | 306,372,881,684.64056 | 1.00459 | fewer Toffoli, 1 failed shot; bytes unavailable |
| `8d070ecb6a48` | v18 / 2026-12-13 02:45 | 900 | 318,875 | -58 | 304,989,981,156.36334 | 306,390,691,340.90204 | 1.00459 | fewer Toffoli, 1 failed shot; bytes unavailable |
| `59c9f83e7dca` | v17 / 2026-12-13 01:51 | 900 | 318,905 | -28 | 305,002,089,557.69824 | 305,002,089,557.69824 | 1.00000 | **only zero-failure one**, -10,063,494 (-0.0033%) vs frontier; bytes unavailable |
| `7bfa5695b582` | bezout-schur-5-word-qrom v16 (CURRENT FRONTIER) | 900 | 318,933 | 0 | 305,012,153,052.13837 | 305,012,153,052.13837 | 1.00000 | our v174/v175 DQI; locally re-measured this wake |

Frontier static Toffoli independently re-measured this wake:
```
PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers \
  work/toolchain/venv/bin/python work/tools/dqi_static_scan.py work/trees/v175/dqi.kmb
-> Q=900  static_T=318933  cond_T=49098  mean_est=316095.5  Q2T=2.56e11
```
Frontier bytes: 1,014,608,988 bytes, sha256
`7bfa5695b5829c31d1b16bd0d6a098b5c28139ced9e386c85ef0e2a5852581c0`
(identical in `work/trees/v175/dqi.kmb`, the picks bundle, and the successor
kernel's `submission.zip`).

### Best 3 exact numbers (if the four are discounted for failures/bytes)

| rank | sha12 | Q | static Toffoli | zero-failure cost | bytes downloadable | verdict |
|---:|---|---:|---:|---:|---|---|
| 1 | `6ca2def695f1` | 900 | 318,846 | 304,968,979,924.5785 | NO (kernel 404; not in picks bundle) | beats 318,933, fails gate |
| 2 | `82c2da0d4dda` | 900 | 318,855 | 304,972,252,919.5693 | NO | beats 318,933, fails gate |
| 3 | `8d070ecb6a48` | 900 | 318,875 | 304,989,981,156.36334 | NO | beats 318,933, fails gate |
| (clean) | `59c9f83e7dca` | 900 | 318,905 | 305,002,089,557.69824 | NO | only 0-failure beat; still no bytes/receipt |

## Why this does not change the campaign state

- The two-receipt gate requires an official zero-error receipt; the manifest's
  numbers are the publisher's *local* official-verifier runs, not an in-kernel
  moat-lab receipt. Per AGENTS.md the DQI leg cannot be verified locally
  (3 GB cage), so a fresh moat-lab run would be required for any adoption.
- All four improvements are 28-87 static Toffoli out of 318,933 (0.009-0.027%).
  Even the clean one is -0.0033% of the DQI leg, i.e. ~0.0000003 GM — far below
  the +0.9885 GM needed for #4. The noisy ones are worse under the actual
  default-salt score (R inflated by 0.46%/1.20%).
- The author's final V21 reverted to the frontier DQI, so the four variants
  are dead ends even from their own author's perspective.
- No generator source for them is public: `circuit_sources.json` of the
  successor lists the original builder (Syed Asad Ali) and the invsqrt change,
  but only the frontier DQI bytes; `source_kind` for all four rows is
  `unclassified`, `generator_ref` empty, `rebuild` empty.

## Other sources examined (exact numbers + verdicts)

| source (URL) | Q | static / mean Toffoli | official cost | bytes | verdict |
|---|---:|---:|---:|---|---|
| `corcondor/gvqcc` v2 — https://github.com/corcondor/gvqcc/blob/main/README.md | 889 | 382,115.5671582031 **mean** (0/0 errors, 102,400 shots), 480 CCX cut from `821bf8d157c0` | 359,753,461,767.22644 | GitHub clone | KILL: 889q is 1.0q wider than the 892q family but 382k mean T is 17% over break-even T_max(889)=326,914; its own Kaggle score 27.27654 was WORSE than the 27.30683 baseline and not adopted. Analysis/repair tools, not a competitive decoder. |
| `cotrum/BFWHT-DQI` — https://github.com/cotrum/BFWHT-DQI | n/a | asymptotic ops only: n=64,m=2^21,t=8, 91,598 width-22 blocks => 1.268e13 ops | none | GitHub clone | KILL / OFF-LANE: blocked-FWHT decoder for binary max-XORSAT, not GF(2^12) RS/OPI; no (Q,T) for our instance. |
| `andigu/uncompute` — https://github.com/andigu/uncompute/tree/main/tasks/dqi-reed-solomon | 1837 | 442,397 certified | ~4.6e11 (model) | GitHub clone | CLOSED (LIT_CACHE row 35); already priced, 5.8x worse. |
| `BankNatchapol/DQI-Circuit`, `lfd/dqi-kit`, `lfd/qce2026-dqi-tutorial`, `BCG-X-Official/dqi`, `francescsabater/towards_dqi`, `yezhuoyang/DQI` | <=30 or n/a | Gauss-Jordan 46 gates/depth39 @30q, 6 classical decoders, no Toffoli model | none | GitHub | KILL: different problem / classical-only; LIT_CACHE row 36. |
| `xizhuwang/Reed-Solomon-decoder`, `quiet/libcorrect`, `dchokola/reed-solomon`, `IgorBZ427/Reed-Solomon`, `fnazmul/Decoder_Reed_Solomon`, `qarena-ai/rslocator` | n/a | RS(15,11)/GF16 4-bit RTL or locator-only (488/941/1622 T @60/95/144 workspace q) | none | GitHub | KILL: classical C/C++/Verilog; wrong field/t, no reversible full-decoder number. `rslocator` is 404 (stale). |
| `qiskit-community/qiskit-qubit-reuse` | n/a | none | none | GitHub | KILL: generic measured-qubit reuse pass, no decoder gate count. |
| `notsnaykey/vqcc`, `manwithacat/vqcc-tools`, `nasir26/vqcc-kaggle` | n/a | scoring/rebuild harnesses, no new decoder | none | GitHub | KILL: tooling only. |
| `lightningv08/bezout-schur-5-word-qrom` v16 (the frontier's own source) | 900 | 318,933 static | 305,012,153,052.13837 | 1,014,608,988 B | ALREADY ADOPTED as v174/v175; no better variant survives in its final output. |
| `6f78ecdd6360` (goodpjw2008 ancestor line) | 900 | 305.034 B zero-failure cost | 305.034e9 (census) | public | KILL: ancestor of the frontier, worse than 7bfa5695 by 0.007%. |
| old 889-892q family (`b05204047elias` generator, `sheroleg/qcc-dqi-cutoff17`, `maoxin123/392k`) | 889-892 | 383,530 - 392,346 static | 3.60-3.63e11 | Kaggle | KILL: 17-21% over break-even (recon 2026-12-12). |

## Sensor / MCP touch record (this wake)

- `harness/need_search.py "<need>" --source` x5: Bezout-Schur+QROM (0 fresh),
  5-word-QROM/early-measure/qubit-reuse (7), in-place RS decoder (7),
  Vladislav Lavrentev (7), lightningv08 (5). ~26 GitHub hits; all triaged
  above. GitHub anonymous API hit HTTP 403 rate limit on one call (token
  fallback used by the harness); langsearch domain-filtered hits covered it.
- `langsearch.web_search` x5 (github/kaggle themes): only already-catalogued
  papers (2510.10967 Khattar 5.72M T @1885q; 2504.18334 Gauss-Jordan <=30q),
  a Xanadu generic QROM-Toffoli-halving news item (no (Q,T) for our decoder;
  QROM bounds already closed in LIT_CACHE rows 38/100), and generic compiler
  papers. No new competitive decoder claim with a number.
- Kaggle discovery: `kaggle kernels list --competition ... --search` x5 and
  `--user lightningv08`; `kaggle kernels output lightningv08/33-63281-...`
  (176MB submission.zip, sha-verified frontier DQI); `qaenv/bin/kaggle datasets
  download manwithacat/vqcc-apache-public-picks` (166MB, authoritative 179-DQI
  index). `kaggle kernels pull lightningv08/33-63237-dqi-early-measurement-qubit-reuse`
  -> 404 (renamed), which is why the four variant bytes are unavailable.
- arXiv feed: `work/recon/mcp_alerts.md` (0 watches, 0 alerts) and
  `work/recon/mcp_paper_cache.md` (0 cached papers) read; no paper touched, so
  no LIT_CACHE row is due. All mechanism papers in the ledger remain closed.

## Bottom line

Public record says 318,933 @ Q=900 is beatable by at most 87 static Toffoli
(318,846), and that single best variant carries failed shots and no retrievable
bytes; only a 28-Toffoli variant has a zero-failure local score, also without
bytes. Neither can pass the two-receipt gate. On the actual #4 question, every
accessible source is >=304.97e9, i.e. >=7.86% short of 281e9; no generator or
mechanism in GitHub, Kaggle, arXiv or the web changes that. Decisive closure:
**no publicly available, byte-retrievable decoder beats 318,933 at Q<=900 in a
form that can be submitted, and none reaches 281e9.** Best 3 exact numbers are
tabulated above; the only gap-spanning route in `STATE_DIGEST.md` (in-place RS
decoder at Q<=865 / T<=~317k) still has no source in any accessible corpus.

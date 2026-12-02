# Public harvest 2026-11-23 — v145 rejected, v146 adopted, queue closed

## What happened

The 2026-11-22 23:3x UTC release of `ozertuu/google-quantum-ai-vqcc-33-170350`
("Google Quantum AI VQCC 33.170350") advertised a composite of **33.170350x**
with three quoted legs:

| leg | claimed | source of the claim |
|-----|---------|---------------------|
| inverse-square-root | 60,927.57739905387 (37 q, 200.5 M shots) | inherited from `varianceofx`'s three-T phase compiler `bb676b95f94c` |
| DQI | 305,041,160,753.34 (900 q, "0 value / 0 phase errors across 102,400 shots, 3 salts") | asserted in the notebook markdown; **never verified in the release's own kernel** |
| chemistry | 251,089,557.508397 (405 q, lambda_eff 46.917982145460) | the release's kernel log shows exactly one official run: `[OFFICIAL CHEMISTRY VERIFIER] status=PASS score=251,089,557.508397` |

## What we measured

1. **Byte audit.**  The release's `submission.zip` has exactly 18 members.
   Against v144 the inverse-square-root member is byte-identical
   (`bb676b95f94c`); the DQI member is `141f02ac69638c78`; the chemistry table
   is `05387b5d160fe2df` with 15 three-thousand-three-hundred-fifty-seven-Toffoli
   loaders.  Decompressed to KMX, the DQI difference from v144 is exactly one
   removed operation: `CCZ q63 q507 q204 if b49140` (318,971 vs 318,972 ops).
2. **Independent local chemistry PASS**: 251,089,557.50839654 (T 13,214,
   Q 405, lambda_eff 46.917982145460485) — matches the release's own log.
3. **The official DQI verifier rejects it.**  moat-lab v59 ran the UNCHANGED
   `verify_submission_dqi.py` on the exact snapshot bytes
   (`badboyhalo1801/qcc-release-v145`):
   * status PASS mechanically, but **2 value errors / 102,400 shots**;
   * score **307,632,423,468.0979**, not the claimed 305,041,160,753.34;
   * effective error rate 0.000914, repetition factor 1.25852.
   The receipt verdict was `V145-RECEIPT-FAIL` and **nothing was submitted**.
   Implied composite with the release's own chemistry: **33.0769512773**, which
   is 0.067033 GM *below* our v144 row.

The removed CCZ is therefore **not** a redundant gate: it changes the decoded
syndrome values, so the DQI contract fails on the public draw.  The Toffoli
model was consistent with the claim (a mean Toffoli reduction of 0.5039 per
shot reproduces the published number exactly), which shows that a cost model
cannot certify a DQI edit — only the official shot-error counter can.

## What we adopted instead (v146)

The 2026-11-23 sweep measured **every distinct public chemistry table**
against the shared 3,357-Toffoli loaders with the unchanged official verifier
(`work/tools/chem_table_sweep.py`):

| table | official chemistry score | verdict |
|-------|--------------------------|---------|
| `e7f08627208c…` (asteriospanoras / evgendvorkin / hassanabdulhafid / manwithacat) | **251,089,557.46576697** | best measured — adopted |
| `05387b5d160f…` (ozertuu), `e337917c9b72…` (goodpjw / ghazaros / alexchilton / areebbb / orel) | 251,089,557.50839654 | 0.04262963 worse |
| `70ace3efe6ee…` (ratnachand) | 251,089,563.87312728 | 6.4 worse |
| `508364c75b73…` (maoxin123 / mizeroluckygall / rishabhbafnaiiitd) | 251,090,780.9397702 | 1,223 worse |
| `fd02c7f730b0…` (Leo Tang, v144), `0d4459fbd3d5…` (v143), `b3683e07cf03…` (Leo round 1), `4d8b273c57d8…` (varianceofx), `eb4b5d79603e…`, `6418ec8e10b1…` | 251,688,793 – 251,692,078 (with their own loaders) | ~600,000 worse |
| `14d5cc25eb3b…` | FAIL with these loaders | rejected |

So v146 = inverse-square-root `bb676b95f94c` (unchanged) + DQI
`4b5721411adc239f` (**v144's verifier-clean member**, 0 value / 0 phase errors
in moat-lab v58) + chemistry table `e7f08627208c…` on the shared
3,357-Toffoli loaders.  This tree is byte-identical to the public output of
`manwithacat/the-real-150k-was-the-friends-we-made`, so it is independently
published.

Predicted GM **33.1703303503537523913065411197878713240478112544176321620074**
(+0.0263456279 GM over v144's 33.1439847224675759169083408104802578161029519713326461544372).

## Other public DQI variants found (not adopted)

* `141f02ac69638c78` — ozertuu; **fails** the official verifier (above).
* `1e6787a0…` — asteriospanoras / evgendvorkin / hassanabdulhafid: v144's DQI
  with `CCZ q103 q54 q163` replaced by `CZ q103 q54` (318,971 ops).  By the
  Toffoli model this would be worth about **+0.000017 GM** *if* it verifies
  cleanly; it has never been officially verified, and the ozertuu sibling
  shows how such edits fail.  Kept out of the submission until the official
  verifier accepts it.
* `7cbe8ecf6f…` (mos3santos) — 384,003 ops, 46 q inverse-square-root, 889 q
  DQI: far worse.

## Queue closure

All 31 queued rows were pulled, unzipped and adjudicated with measured
verdicts (`work/harvest/VERDICTS_2026-11-23.tsv`, applied to
`work/harvest/ADOPTED.tsv`); `work/harvest/PENDING.tsv` is empty again.
New tooling: `work/tools/adjudicate_pending.py` (pull + unzip + member-level
comparison against v144/v145), `work/tools/compare_candidates.py` (DQI header
op counts + per-member diff), `work/tools/chem_table_sweep.py` (every distinct
public chemistry table measured against the shared loaders).

## Durable rule adopted

**No DQI member may enter a submission tree without an official verifier
receipt.**  A public scorecard quoting a DQI cost is a claim, not evidence;
the two public "improvements" found this wake both edit the DQI tape, and one
of them is measurably wrong.

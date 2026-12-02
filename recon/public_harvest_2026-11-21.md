# Public-release harvest — complete adjudication (2026-11-21)

## Decision

**No submission.** The mandatory queue was empty after every row was pulled,
scanned, and adjudicated. None of the newly published trees contains a
byte-distinct component that beats v136.

The best submitted tree remains **v136**, submission `58646682`, public score
**33.10018** (predicted 33.100220972901965; the board rounds to five
decimals). Two submissions were used on 2026-11-21, so three daily slots
remain at the time of this harvest.

## Queue evidence

The first sweep found seven pending rows. Four were rejected as unrelated
to QCC; three were candidate kernel outputs and were therefore pulled
manually with `kaggle kernels output` and compared against all 18 v136
components.

| release | verdict | evidence |
|---|---|---|
| `mizeroluckygall/quantum-circuits-37q-split-block-refit` | rejected | all 18 component files byte-identical to v136: invsqrt `d2148a7c`, DQI `4b572141`, chemistry npz `6b9903dd` plus the same 15 loaders |
| `mendaparameet/vqcc-33-1002-frontier-multi-block-dag-splicing` | rejected | all 18 component files byte-identical to v136; only `submission.zip` container bytes differ |
| `thomasgamet/quantum-attempt-reset` | rejected | older and component-wise worse: invsqrt `be4ce1be` 39 q / 63,055.040; DQI `8e0837e5` 901 q / 332,669,000,000; chemistry npz `6abb5ef4` |
| `manwithacat/vqcc-apache-public-circuits` | rejected | catalog contains no measured component cheaper than v136; details below |
| `tonylica/quantum-ai-32-85306-task-generators` | rejected | editable invsqrt generator source is byte-identical to the local 39 q source; no 38 q/37 q allocation or improved circuit |
| `tonylica/quantum-ai-32-85306-ready-input` | rejected | invsqrt `68eb8c13` is 39 q / 61,696.231, worse than v136's 37 q / 60,955.327; DQI is identical but the whole tree is dominated |
| `alexchilton/33-10-lb-which-circuits-survive-private-salt` | rejected | no QCC tree or component parts |
| `ishankarnick/santa-2026-frontier-programs` | rejected | no QCC tree or component parts |

Durable machine-readable verdicts are appended to
`work/harvest/ADOPTED.tsv`; the queue remains empty in
`work/harvest/PENDING.tsv`.

## Apache catalog workaround and full manifest analysis

The catalog's aggregate download endpoint returned HTTP 404 despite a
populated Kaggle file manifest. Per-file API calls succeeded. The catalog
contains:

* 7,930 files, about 85.9 GB;
* 660 scored circuit rows in `manifest.csv`;
* 124 invsqrt, 146 DQI, and 6,318 chemistry circuit files.

Every scored row was compared with v136's measured thresholds:

| leg | v136 cost | catalog rows cheaper |
|---|---:|---:|
| invsqrt | 60,955.32670759028 | **0** |
| DQI | 305,041,647,011.3978 | **0** |
| chemistry | 252,573,399.1621 | **0** |

The best catalog invsqrt is the byte-identical `d2148a7c` 37 q circuit at
60,955.32670759028. The best catalog DQI and chemistry components are also
worse than v136. No hidden width-reduced tree was present.

Artifacts:

* `/tmp/opencode/apache_files.tsv` — all 7,930 manifest entries;
* `/tmp/opencode/apache_meta/manifest.csv` — 660 scored rows and lineage;
* `/tmp/opencode/apache_meta/structure/index.csv` — catalog structure;
* `/tmp/opencode/apache_meta/structure/stage_status.json`.

## Prediction versus actual

The release-radar hypothesis was that the two fresh 37 q kernels might carry
a cheaper DQI or chemistry splice. Their advertised component SHAs predicted
possible improvements, but the actual component bytes were identical to v136
in both cases. ThomasG's tree was older on every leg. The Apache catalog's
size promised a broad source pool, but its own measured catalog contained no
component below v136 on any leg.

Thus the release lane produced **zero GM**, as expected from the explicit
adoption rule: identical bytes are never resubmitted, and dominated trees are
not worth a slot.

## Infrastructure and durability repairs

* `work/tools/ds_scan.py` JSON output repaired.
* `work/tools/queue_sweep.py` tree/artifact/subzip classification repaired;
  transient `error` verdicts now remain retryable rather than falsely
  closing a release.
* Root `dataset-metadata.json` restored from Kaggle metadata for
  `badboyhalo1801/qcc-release-v124`; it had been overwritten by the
  `tonylica` generator-source download.
* No tree bytes were changed, no verifier receipt was bypassed, and no
  submission slot was spent.

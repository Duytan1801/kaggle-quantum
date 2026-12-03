# The DQI lane is CLOSED — 240 measured runs, and the lottery is 8x the spread between files

2026-12-02 17:1x. `adisak/vqcc-dqi-failed-shot-audit-48-salts` (dataset; 3 CSVs) and
`adisak/vqcc-dqi-failed-shot-lottery-two-pick-hedging` (kernel) publish **48 runs x 102,400
shots on each of five public DQI files** — 240 full official-verifier runs. This is 6x the
sample of alexchilton's 8-salt study and it answers the question this campaign has been
open on since H21.

## The measurement

`dqi_salt_audit.csv`, 240 per-run rows (`file_sha256_prefix, salt_index, shots, failed_shots,
value_errors, phase_errors, dqi_ratio, repetition_factor, mean_toffoli_count, qubits`):

| file | runs | P(k=0) | E[k] | E[ratio] | min | max | ratio @ k=0 | mean T |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `1e6787a0` | 48 | 0.500 | 0.79 | 79.848 | 78.913 | 80.119 | 80.1186 | 316,130.59 |
| `b183c793` | 48 | 0.500 | 0.73 | 79.868 | 79.169 | 80.122 | 80.1211 | 316,120.68 |
| **`3fb3bafb`** | 48 | 0.542 | 0.73 | 79.874 | 79.171 | 80.124 | **80.1233** | **316,112.12** |
| `4b572141` | 48 | 0.542 | 0.67 | 79.890 | 78.913 | 80.119 | 80.1184 | 316,131.47 |
| **`6f78ecdd`** | 48 | 0.500 | 0.62 | **79.899** | 79.444 | 80.122 | 80.1207 | 316,122.45 |
| ours `6f292c66` | (3 samples) | — | — | — | — | — | **80.1230** | 316,113.35 |

Two independent findings, both decisive:

### 1. H78 is dead twice over

Last wake I proposed swapping our shipped `6f292c66` for `4b572141` on the strength of
`4b572141`'s **clean default-salt receipt**. Our own H21 probe (`work/recon/dqi_salt_probe_2026-11-21.md`)
had already measured that same file at 4 extra salts: **1 failed shot at 3 of them**. The
clean receipt was a draw, not a property. The 48-salt audit now confirms it at scale:
`4b572141` has P(k=0) = 0.542 and E[k] = 0.67 — no better than the family.

### 2. The lottery is ~8x the entire spread between the files

| quantity | value |
|---|---|
| spread in E[ratio] across all five files | 79.848 → 79.899 = **0.064 %** |
| penalty for ONE failed shot | **0.457 %** of the DQI ratio |
| best clean ratio (`3fb3bafb`) vs ours (`6f292c66`) | 80.1233 vs 80.1230 = **+0.00004 GM** |

So choosing the best possible public file over ours buys **+0.00004 GM** of clean ratio,
while the salt draw costs **0.051 GM** when it goes badly. **No byte-swap in this family is
worth anything**; the file choice is two orders of magnitude below the noise floor of the
lottery.

And our own file is already the best in the family on the clean ratio (80.1230, tied with
`3fb3bafb`'s 80.1233) and second on mean Toffoli count (316,113.35 vs 316,112.12). There is
nothing to take.

## The only other lineage is far worse

`syed3000`'s D70 Lane B generator (`dqi_generator/`, the full 630-file source we already
harvest) emits 890-qubit decoders at 356,677–356,981 T/shot scoring **336.5–336.8B with
zero value and zero phase errors in 102,400 shots across four independent profiles**.
Lower error rate, but:

    ratio@k=0 ours  = 24,439,463,583,672.93 / 305,024,406,163 = 80.123
    ratio@k=0 D70   = 24,439,463,583,672.93 / 336,559,961,203 = 72.616

    => the D70 family is 3.33 % worse in GM = **-1.114 GM**

A 10 % worse DQI leg to remove a 0.051 GM lottery is not a trade. **H22 via the public
generator is blocked by arithmetic**, and the shipped `.kmx.xz` stages of our own decoder
remain non-editable source.

## Verdict: the DQI leg is at its public floor

* **H78 KILLED** (byte-swap `6f292c66` → `4b572141`): `4b572141` fails at 3 of 4 non-default salts (H21, ours) and P(k=0)=0.542 over 48 (adisak). Nothing to gain.
* **H22 KILLED for now** (lower per-shot error rate at equal cost): no public file has one; the only genuinely cleaner family is 1.114 GM worse; our own generator's decoder stages ship compiled.
* The expected private penalty of **~-0.05 GM** applies to every file we can obtain and to every team shipping this family. It is a property of the *task*, not of our bytes.

This also corrects the frontier's own ledger one more time: `pablodiegoo`'s atlas calls
`6f78ecdd` "safe at 6 salts" at 305,033,672,024 — that number is our V147 **4-error** score
projected to the k=0 repetition factor (agreement 1.1e-12), and the 48-salt audit now shows
`6f78ecdd` failing at **24 of 48** salts with E[k] = 0.62.
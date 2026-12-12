# R5 — public-release sweep (2026-12-12, run in-model; subagent hit free-usage limit)

## Result: NEGATIVE — no member strictly better than v171.

| source | what | measured | verdict |
|---|---|---|---|
| maoxin123/qcc-33-632-3-220-ccx-chemistry-loader | newest "3,220-CCX loader" portfolio | npz b324f7ea, 18 members; dqi d856de9b, invsqrt 19ac00a3 | chemistry officially **244,114,635.975** vs v171's **244,111,063.569** → **-0.00016 GM**. Loader family is our v169-era set. |
| franciscoangulo/fran-quantum-lab-femoco-and-dqi | FeMoCo basis/layout lab from topic 766980 | reproduction archive = PROTOCOL.md + SHA256SUMS + reproduce.py; **no circuit bytes** | byte-less claim; 7,107→7,086 T/pass and 98→78 field-point ops are not reproducible |
| davidpiln/acc1-one-shared-denominator-for-a-dqi-decoder | ACC1 shared-denominator DQI | no kernel output files (no tree) | no bytes |
| Verified-circuit-refit-lab / apex-refit / 36q-chemistry-refit (listed 13:37) | refit write-ups | pulled & scanned: no 18-file tree | research-ledger |

Method: `kaggle kernels list --competition ... --page-size 60`, pull output zips, `ds_scan.py`, hash every member, compare to `work/sha_tables/sha_table_v171.txt`; chemistry verified with the unmodified official verifier.
**Conclusion:** the newest loader/synthesis releases are all at or below the already-adopted component level. No adoption candidate.

# H72's cheapest test on the v161 words — the engine is still the blocker

2026-12-03 05:1x. The top hypothesis H72 (the five hard loaders' 193.5-CCX excess = +0.3439 GM)
had only ever been tested against the *old* v160 words. Its cheapest discriminating test is to run
the same engine on the *new* v161 words — if the new table made the hard groups tractable, the
lane would open without any new algorithm. It did not.

## The run

    work/toolchain/venv/bin/python work/tools/chem_loader_synth.py \
      --table work/trees/v161_aaronflouro_3362172/dfthcsos/submission.npz \
      --out /tmp/opencode/synth_v161 --tries 600

ThemBones C-4 engine, `CHEM_BROT=7`, `CHEM_HB=77`, default production plan
`6,6,7:1:0:0,6:1:3:1`, modes `reg,tie3,-,-`, 15 loaders, 600 tries each.

| k | shipped CCX | engine | k | shipped CCX | engine |
|---|---:|---|---|---:|---|
| 0 | 245 | **FAILED** | 8 | 205 | 229 |
| 1 | 240 | **FAILED** | 9 | 199 | 225 |
| 2 | 205 | 229 | 10 | 199 | 225 |
| 3 | 200 | 225 | 11 | 239 | **FAILED** |
| 4 | 205 | 229 | 12 | 205 | 232 |
| 5 | 240 | **FAILED** | 13 | 199 | 225 |
| 6 | 205 | 232 | 14 | 199 | 222 |
| 7 | 240 | **FAILED** | | | |

**Not one of the five hard loaders closes**, and the ten cheap loaders come out at **225–232
against the shipped 199–205** — 20–30 Toffolis *worse*, exactly the same gap seen on the old words
(229 vs 213).

## Verdict

The blocker is **not** the word table and **not** the try budget: it is the construction's plan
search. Re-running the engine on the new words — the single cheapest thing to try — is closed with
numbers. H72 therefore needs a **new synthesis algorithm** that can (a) close the five groups at
all and (b) beat 199–205 on the cheap ones. This is the same conclusion as on the old table, now
confirmed on the bytes we actually ship.

Recorded so the next wake does not re-run this test. The remaining priced route to #4 is still
H72 *with a new algorithm* (+0.3439 GM) plus H79 (the Q899 DQI rebuild, +0.1300 GM), whose sum
+0.4739 GM clears the current gap +0.45669 GM by only +0.017 GM.

# The DQI salt lottery measured on our own bytes — and the swap that removes it

2026-12-02 08:5x. Two new public releases pin the frontier's own multi-salt evidence:
`pablodiegoo/google-quantum-compilation-verified-circuits-atlas` (a 5-file dataset:
manifest, verification receipt, **`quantum_multi_salt_stability_audit.csv`**, Toffoli
stage breakdown) and `alexchilton/33-41-lb-which-circuits-survive-private-salt`
(a 605 KB submitting notebook whose cell 8 is an 8-salt study of the frontier's circuits).

The atlas's audit marks our shipped DQI **`6f292c66` as `safe_for_private_eval = 0`**:
*"konradbhopenottaken merge shows 1 value error at default salt plus 1 and 2 on two extra
salts"*, cost 306,425,274,449.67, ratio 79.75662. It marks `6f78ecdd` safe at 6 salts.

## Our own instrument says the atlas is half right

`work/receipts/V1*_RECEIPT.json`, all from the **official** `verify_submission_dqi.py`
at 102,400 shots:

| DQI file | our measured cost | value errors | phase errors | repetition | receipts |
|---|---|---|---|---|---|
| **`4b572141`** | **305,041,647,011.40** | **0** | **0** | 1.19126 | V140–V144, V146 |
| `6f292c66` (**shipped in v160**) | 306,425,274,449.67 | **1** | 0 | 1.19673 | V155, V157–V160 |
| `6f78ecdd` | 309,694,874,626.04 | **4** | 0 | 1.20946 | V147–V151 (+ `V147_RECEIPT_FAIL_DQI4ERRORS.json`) |
| `b183c793` | 306,435,642,981.16 | 1 | 0 | 1.19673 | V153, V154 |

Two things follow, and they are not the same thing:

1. **The atlas is right about `6f292c66`.** Our own receipt for v160 reads
   `value_errors: 1`, `score: 306425274449.66595` at the default salt — the atlas's number
   to the cent. The public board's 33.40535 was drawn on a **lucky** private salt that
   produced zero failed shots (305,024,406,163.35); that is a draw, not a property.
2. **The atlas is WRONG about `6f78ecdd`.** It claims `safe_for_private_eval = 1` with 0
   errors at 6 salts and cost 305,033,672,024. Our own official-verifier run measured
   **4 value errors and 309,694,874,626** — and we have a receipt named
   `V147_RECEIPT_FAIL_DQI4ERRORS.json` from when we shipped it and found out. The frontier
   ledger has a stale/incorrect row; our instrument does not.

## The circuit we actually want is one we already own

**`4b572141` is the cleanest DQI this campaign has ever measured: 0 value errors and 0
phase errors in 102,400 shots at the default salt**, cost 305,041,647,011.40. It is the
10-zero-test-cut family we shipped as v135–v146, and `work/trees/v140_apache_invsqrt/dqi.kmb`
still holds the bytes.

Arithmetic on the DQI ratio, `REF_DQI = 24,439,463,583,672.93`:

| choice | cost | ratio | GM effect vs 4b572141 |
|---|---|---|---|
| `6f292c66`, **board's lucky draw** (0 errors) | 305,024,406,163.35 | 80.1225 | +0.0004 GM (4b572141 is worse) |
| `6f292c66`, **default salt** (1 error) | 306,425,274,449.67 | 79.7566 | −0.0506 GM (4b572141 is better) |
| **`4b572141`** (0 errors) | 305,041,647,011.40 | 80.1193 | baseline |

So the swap is worth **+0.0506 GM whenever the private salt draws a failed shot for
`6f292c66`**, and costs **−0.0004 GM whenever it does not**. Break-even:

    P = 0.0004 / (0.0506 + 0.0004) = 0.79 %

**Any failure probability above 0.79 % makes `4b572141` the better submission.** The
atlas's own 8-salt study of the analogous frontier circuits found a failed shot at
**1 of 8** salts for `66b4f18b` and **4 of 8** for `f425ea20` (12.5 %–50 %), and our own
default-salt measurement of `6f292c66` already draws one. The probability is therefore
far above break-even.

## Verdict

**H78 (NEW): ship DQI `4b572141` instead of `6f292c66`.** It is a pure byte swap on one
of the three legs (invsqrt `480efcfb` and chemistry `a066c07f` are untouched, so their
receipts carry over unchanged), it removes a documented −0.46 % DQI tail on the private
board, and the bytes are already on disk.

The honest caveat, which is why this is a *test* and not a submission: the **public**
board drew clean for `6f292c66`, so the swap is expected to read ~0.0004 GM *lower*
publicly while being better in expectation privately. The decision hinges on whether the
private score is what we are ranked on — for a competition it is.

**Cheapest discriminating test (pre-registered):** run the **unchanged official DQI
verifier on both files at 6 non-default salts** and count failed shots. Kill criterion: if
`6f292c66` draws 0 failed shots at all 6 salts AND `4b572141` draws any, H78 is killed and
we keep v160. Success criterion: `4b572141` ≤ 0 failed shots at all 6 salts while
`6f292c66` draws ≥ 1, which is the break-even condition measured rather than assumed.

## Reproduce

```bash
cd /home/bandoc/Downloads/opencode
for f in work/trees/v140_apache_invsqrt/dqi.kmb work/trees/v160_yalickj_inv/dqi.kmb; do
  sha256sum "$f"
done
# both receipts, already measured:
python3 -c "import json;d=json.load(open('work/receipts/V140_RECEIPT.json'));print(d['verifies']['dqi'])"
python3 -c "import json;d=json.load(open('work/receipts/V160_RECEIPT.json'));print(d['verifies']['dqi'])"
```

The 6-salt run is `work/tools/build_salt_probe.py`'s work (it already runs the unchanged
official verifier at N extra salts and reports cost + error counts per salt).
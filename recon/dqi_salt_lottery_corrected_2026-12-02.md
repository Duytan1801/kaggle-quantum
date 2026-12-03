# H78 KILLED — and the frontier's "salt-safe" row is a projection, not a measurement

2026-12-02 16:4x. This note corrects `dqi_salt_lottery_swap_2026-12-02.md` from earlier in
this same wake. That note proposed swapping our shipped DQI `6f292c66` for `4b572141`,
on the strength of `4b572141`'s **clean default-salt receipt** (0 value errors,
305,041,647,011.40). It is wrong, and our own archive says why.

## 1. `4b572141` is not salt-safe — H21 already measured it

`work/recon/dqi_salt_probe_2026-11-21.md` (kernel `badboyhalo1801/salt-probe`, version 1,
COMPLETE; artifact `/tmp/opencode/saltout/SALT_PROBE.json`) ran the **unchanged official DQI
verifier on the exact snapshot bytes at five salts**. On the very file I proposed:

| salt | value errors | phase errors | score | R(eps) |
|---|---:|---:|---:|---:|
| (default) | **0** | 0 | 305,041,647,011.3978 | 1.19126046 |
| salt-v135-a | **1** | 0 | 306,442,828,117.3464 | 1.19673150 |
| salt-v135-b | **1** | 0 | 306,442,799,424.8906 | 1.19673150 |
| salt-v135-c | **1** | 0 | 306,442,538,608.4797 | 1.19673150 |
| salt-v135-d | **0** | 0 | 305,043,204,774.5454 | 1.19126046 |

**3 of 4 non-default salts draw one failed shot.** The clean default-salt receipt is a
*lucky draw*, exactly like the board's lucky draw for `6f292c66`. The per-shot failure
probability of this decoder family is ~1e-5, so

    P(at least one failed shot at the private salt) ~= 1 - (1-1e-5)^102400 ~= 64 %

for **any** of these files. Swapping `6f292c66` → `4b572141` therefore buys nothing: both
draw from the same ~1e-5 lottery, both are ~64 % likely to fail, and the expected private
penalty stays **~−0.05 GM** either way.

The error in the earlier note was treating a **single salt sample** (the default salt) as a
property of the file. The lesson is the doctrine's own: a measurement at one seed is a draw,
not a result.

## 2. The atlas's "salt-safe" row is a projection dressed as a measurement

`pablodiegoo/google-quantum-compilation-verified-circuits-atlas`'s
`quantum_multi_salt_stability_audit.csv` row

```
dqi_6f78ecdd_safe,dqi,900,6f78ecdd,305033672024.0,80.12054,0,0,0,0,0,0,1,
```

claims `6f78ecdd` is salt-safe with **0 errors at 6 salts**. Our own V147 receipt for that
exact file measures **4 value errors** and 309,694,874,626.04 (`V147_RECEIPT_FAIL_DQI4ERRORS.json`).

The atlas's number is not a measurement at all. It is our 4-error score **projected back to
the k = 0 repetition factor**:

    R(k=0) = 1.1912604648   R(k=4) = 1.2094640498

    309,694,874,626.0435 x 1.1912604648 / 1.2094640498
      = 305,033,672,024.33      <- the atlas's 305,033,672,024.0
      (agreement 1.1e-12 relative)

So the frontier ledger computed the *clean* cost, labelled it `safe_for_private_eval = 1`, and
added columns of zeros for the six salts that were never run. **A competitor trusting that row
would swap in a DQI that is 1.5 % worse in expectation** — it draws four failed shots at the
default salt.

This is the same failure class the campaign has been fixing all week (a sensor that is not run
reads exactly like an empty world), in the frontier's own ledger: **a projection with zeros in
the measurement columns looks exactly like six clean measurements.**

## 3. What is actually true about the DQI leg

| file | default salt | other salts (measured) | expected private penalty |
|---|---|---|---|
| `6f292c66` (shipped v160) | 1 error, 306.4253B | atlas: 1 and 2 at two more | ~−0.05 GM |
| `4b572141` | 0 errors, 305.0416B | **3 of 4 draw 1 error** (H21, ours) | ~−0.05 GM |
| `6f78ecdd` | **4 errors**, 309.6949B | never measured by anyone credible | ~−0.10 GM |
| `b183c793` | 1 error, 306.4356B | atlas: fails 4/8 | ~−0.05 GM |

No byte-swap among the public files removes the lottery. The repetition-factor table in H21
prices it exactly: k=0 → +0.000 %, k=1 → **+0.459 % of the DQI leg = −0.051 GM of GM**,
k=2 → −0.10 GM.

## Verdict

**H78 KILLED.** The swap it proposed (`6f292c66` → `4b572141`) changes nothing in
expectation; both files are draws from the same ~1e-5-per-shot lottery.

**H22 is the only real DQI lever, and it is not a swap:** *reduce the per-shot failure
probability at equal clean cost.* With k = 0 the bound is pinned at `1 - 2^(-128/102400) =
8.66e-4` regardless of the circuit's true error rate, so a better decoder does **not** lower
the public score — but it does raise the chance of a clean private draw. That is worth up to
**+0.05 GM of expected private score and costs nothing publicly**, which is exactly the
public-invisible lever H22 was opened for. It needs a DQI circuit with a lower per-shot error
rate, which means the public generator (`tonylica/quantum-ai-32-85306-task-generators`:
`dqi/decoder/*.kmx.xz`, `dqi/d16/*`, `dqi/selector.py`, `dqi/stages.json`) or a synthesis we
own — not another public file.

## Reproduce

```bash
cd /home/bandoc/Downloads/opencode
python3 -c "import json;d=json.load(open('work/receipts/V147_RECEIPT.json'));print(d['verifies']['dqi'])"
# -> score 309694874626.0435, value_errors 4, repetition_factor 1.2094640498
python3 -c "print(309694874626.0435*1.1912604648/1.2094640498)"
# -> 305033672024.33, the atlas's 305033672024.0
```
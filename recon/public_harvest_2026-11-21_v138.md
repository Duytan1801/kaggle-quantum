# Public-release harvest — v137/v138 adoption and frontier identity (2026-11-21)

## Decision

Two byte-distinct public trees were adopted and submitted; the queue is empty
again after the complete sweep.

| version | submission | component change | predicted GM | evidence |
|---|---:|---|---:|---|
| v137 | `58658870` (pending at this note) | boristown loader `k6` `64c95e3c` + chemistry table `77407294` | 33.10189299494091 | source Kaggle kernel official chemistry PASS at default and `alt-salt-1`; independent local unchanged official chemistry PASS 252,535,127.60837337; static 18-file SHA table; `V137-RECEIPT-PASS` |
| v138 | `58659698` (pending at this note) | same 15-loader chain, chemistry table `fc4b4c01` | 33.10190185550799 | GoodpJW source kernel official in-kernel PASS for **all three** unchanged verifiers (invsqrt 60,955.32670759028; DQI 305,041,647,011.3978 with 0 value/0 phase errors; chemistry 252,534,924.8160521); independent local unchanged official chemistry PASS agrees exactly; static 18-file SHA table; `V138-RECEIPT-PASS` |

v138 is a genuine one-component improvement over v137: the only changed file
is `dfthcsos/submission.npz` (`77407294…` -> `fc4b4c01…`).  It lowers the
official chemistry cost by **202.79232127** units and the predicted GM by
**+0.00000886056708**.  The gated zip SHA prefix is `e02da00e087af2fe`.
Four submissions have been used today; one daily slot remains.

## Complete queue adjudication

Every row seen during this wake was pulled and classified.  The final queue
sweep processed 13 rows: 12 unrelated global datasets/kernels and one QCC
candidate.  The unrelated rows contained no QCC tree or circuit artifact.
The substantive comparisons were:

| release | verdict | exact evidence |
|---|---|---|
| `boristown/vqcc-33-102-lb-dag-splicing-visual-guide` | **adopted as v137** | 16/18 bytes equal v136; `k6` and npz differ; official chemistry PASS 252,535,127.60837337, T=13,290, Q=405, lambda 46.91824868013142 |
| `goodpjw2008/qcc-dead-word-loader-chain-dp-lb-33-10186` | **adopted as v138** | exact 18-file source output; source in-kernel official PASS all legs; local chemistry PASS 252,534,924.8160521, T=13,290, Q=405, lambda 46.91821100354896 |
| `mizeroluckygall/quantum-circuits-33-10-private-salt-check` | rejected | only npz `fc4b4c01` differs; source chemistry cost 252,572,928.566965 is better than v136 by only 470.595 but worse than v137/v138 |
| `manwithacat/the-real-150k-was-the-friends-we-made` | rejected | same `fc4b4c01` npz and same 252,572,928.566965 source cost; dominated by v138 |
| `mzishran/google-quantum-ai-chemistry-cost-channel-search` | rejected | all 18 bytes equal v136 |
| `adilshamim8/google-quantum-ai-101` | rejected | all 18 bytes equal v136 |
| `areebbb/qai-same-gates-better-chemistry-33-10018` | rejected | all 18 bytes equal v136 |
| `varianceofx/vqcc-verified-circuit-compiler` | rejected | 16/18 bytes equal v138; new `k6` `e476a763` + table `6b9903dd`; independent official chemistry PASS 252,573,399.16210923, T=13,292: exactly v136 and worse than v137/v138 |
| `ishankarnick/santa-2026-frontier-programs` and its kernel | rejected | Santa 2026 data, no QCC tree or parts |
| Santa/specstream/ARSENA/health-workforce global rows | rejected | unrelated datasets/kernels, no QCC tree or parts |

Durable verdicts are in `work/harvest/ADOPTED.tsv`; the pending file was
empty after the final sweep.

## New frontier row identity

The 09:16 UTC full leaderboard identifies board #2 as team
`Schrödinger’s cat lived`, team id `17180640`, sole member
`pjmathematician`, score **33.25779**, submission `58657441`, submitted
08:06:31 UTC.  Public kernel/dataset enumeration for `pjmathematician` finds
no QCC release; the row is therefore a private/mechanism-only frontier entry
for now.

A useful, but not conclusive, inverse calculation is available because only
the geometric mean is public.  Holding v138's DQI and chemistry legs fixed,
the #2 score corresponds to an invsqrt cost of **60,102.1481** at 37 public
components, whereas H24 predicts a 38 q generator cost near 60,114 (GM about
33.253).  This is strikingly close and supports the hypothesis that the new
frontier row already contains a roughly 38 q invsqrt rewrite.  It is not a
proof: an alternative DQI-only or chemistry-only improvement of about 1.4%
would produce the same GM.  The actionable threshold is now sharper: with
the public chemistry/DQI legs fixed, an invsqrt leg at cost <=60,102.15
would match #2, and <=59,613.30 would match board #1 at 33.34845.

## Durable artifacts

- `work/sha_tables/sha_table_v137.txt`, `work/sha_tables/sha_table_v138.txt`
- `work/receipts/V137_RECEIPT.json`, `work/receipts/V138_RECEIPT.json`
- `work/receipts/BORISTOWN_V137_KERNEL_RECEIPT.json`
- `work/receipts/GOODPJW_V138_KERNEL_RECEIPT.json`
- `work/receipts/V138_LOCAL_CHEM_VERIFY.log`
- `work/trees/v137/submission.zip` (gated SHA `47817851c233437b`)
- `work/trees/v138/submission.zip` (gated SHA `e02da00e087af2fe`)
- `work/lb/fresh/google-verifiable-quantum-circuit-compilation-publicleaderboard-2026-11-21T09:16:56.csv`

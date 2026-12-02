# Public-release harvest — v139 adoption and full queue adjudication (2026-11-22)

## Decision

Adopted **Leo Tang's `leotang09/vqcc-t7421-submission`** as v139 and submitted
it as Kaggle submission **58694635**.

The exact 18-file tree is pinned in `work/sha_tables/sha_table_v139.txt`.
`badboyhalo1801/moat-lab` version 53 ran the unchanged official invsqrt, DQI,
and chemistry verifiers in-kernel on the exact
`badboyhalo1801/qcc-release-v139` snapshot bytes and emitted
`V139-RECEIPT-PASS` with:

| leg | official result | shots |
|---|---:|---:|
| invsqrt | PASS, 60,955.32670759028 | 200,540,928 |
| DQI | PASS, 305,041,647,011.3978; 0 value / 0 phase errors | 102,400 |
| dfthcsos | PASS, 251,692,077.714951; T=13,244, Q=405 | 1,219 |

The local unchanged official chemistry verifier independently reproduced
251,692,077.714951 exactly (`work/receipts/V139_LOCAL_CHEM_VERIFY.log`).
The fail-closed combined receipt is
`work/receipts/V139_RECEIPT.json`; the submit gate passed all 18 static
SHA-256/size checks and rebuilt zip SHA prefix `aef0676b82fbbd47`.

Predicted GM: **33.13881038958233**, or **+0.03690853407434** over v138.
The immediate runner-up, Areeb Ali's tree, has chemistry cost
251,693,790.80323407, so Leo is better by **1,713.08828307 chemistry-cost
units** under the same invsqrt and DQI bytes.

## Queue adjudication

All 25 rows in `work/harvest/PENDING.tsv` were semantically adjudicated. Exact
member hashes and output evidence are in
`work/recon/queue_byte_triage_2026-11-22.json`; independent local chemistry
receipts are in `work/receipts/*_LOCAL_CHEM_VERIFY.log` where applicable.

| public release | measured identity / result | verdict |
|---|---|---|
| `leotang09/vqcc-t7421-submission` | npz `b3683e07` + 15 T7421 loaders; official chem PASS 251,692,077.714951; all-leg moat PASS | **adopted as v139**, ref 58694635 |
| `asteriospanoras/qcc-33-1-ablation-floors-human-vs-ai-next` | byte-identical chemistry tree to Areeb: npz `53e5c6d0`, chem 251,693,790.80323407 | rejected; dominated by v139 by 1,713.08828307 cost units |
| `ozertuu/google-quantum-ai-vqcc-33-138` | older 39 q invsqrt / 901 q DQI portfolio; official chem PASS 255,195,733.74, T=13,430, source GM 31.69497 | rejected; title was not the advertised 33.138 tree and the measured portfolio is far worse |
| `mos3santos/circuit-optimization-test` | npz `70ace3ef` plus four Alex loaders; official chem PASS 251,773,628.0701481 | rejected; dominated by v139 |
| `manwithacat/the-real-150k-was-the-friends-we-made` | v138-family tree with only k6 `e476a763` changed; source official chem PASS 252,572,928.56696495 | rejected; dominated by v138 and v139 |
| `manwithacat/working-with-a-chemistry-loader-end-to-end` | npz `508364c7` plus four Alex loaders; official chem PASS 251,774,848.45254695 | rejected; dominated by v139 |
| `areebbb/qai-same-gates-better-chemistry-33-13869` | npz `53e5c6d0`; official chem PASS 251,693,790.80323407 | rejected; runner-up but dominated by v139 |
| `evgendvorkin/google-quantum-ai-deep-eda-with-analogies` | npz `70ace3ef` plus four Alex loaders; official chem PASS 251,773,628.0701481 | rejected; dominated by v139 |
| `lucifer19/black-cat-quantum-heist-three-locks` | npz `d4d39b2e` plus four Alex loaders; official chem PASS 251,774,061.4763462; source DQI salt probe had 1 value error in 3 of 6 salts | rejected; lower chemistry and unresolved private-salt risk |
| `alexchilton/33-13-lb-which-circuits-survive-private-salt` | npz `70ace3ef` plus four Alex loaders; official chem PASS 251,773,628.0701481 | rejected; dominated by v139 |
| `mizeroluckygall/quantum-circuits-33-135-verifier-guided-refit` | same Alex bytes; official chem PASS 251,773,628.0701481; DQI salt probe had 1 value error in 2 of 4 draws | rejected; dominated by v139 |
| `orecord/quantum-circuit-compilation-pipeline` | 39 q invsqrt `68eb8c13`; chem PASS 251,774,061.4763462; source composite GM 33.0020 | rejected; worse invsqrt and chemistry |
| `mzishran/google-quantum-ai-testing-loader-and-table-swaps` | npz `d4d39b2e` plus four Alex loaders; official chem PASS 251,774,061.4763462 | rejected; dominated by v139 |
| `sachchidanandadaki/vqcc-spliced-loader` | invsqrt reroll `52e8d4e6` PASS 60,955.2984, but npz `508364c7`; chem PASS 251,774,848.45254695 | rejected; the small invsqrt gain is outweighed by worse chemistry; no better composite than v139 |
| `prvsiyan/verifier-guided-quantum-circuit-optimization` | npz `70ace3ef` plus four Alex loaders; official chem PASS 251,773,628.0701481; DQI salt probe had 1 value error in 2 of 4 draws | rejected; dominated by v139 |
| `karel22/astra29-quantum-frozen-private` (dataset) | public 18-file parent tree: old invsqrt `ecf908fe` at 44 q, old DQI `e39b1396` at 890 q, chemistry npz `6ef06081` | rejected; obsolete 44 q / 890 q portfolio, not a frontier candidate |
| `haomingyang0629/qcc-3375-tight-table-v8-repro` | npz `d4d39b2e` plus four Alex loaders; official chem PASS 251,774,061.4763462; source GM 33.13521 | rejected; dominated by v139 |
| `pablodiegoo/google-quantum-compilation-starter-notebook` | npz `508364c7` plus four Alex loaders; official chem PASS 251,774,848.45254695; alternate-salt chemistry also PASS | rejected; dominated by v139 |
| `goodpjw2008/qcc-3-375-t-loaders-tight-table-lb-33-13521` | npz `d4d39b2e` plus four Alex loaders; official chem PASS 251,774,061.4763462; source GM 33.13521 | rejected; dominated by v139 |
| `kawh1111/qcomp-harvest-3168` | all 18 members differ; 39 q invsqrt `7604ddb0`, DQI `a2eac721`; local official chem PASS 255,384,580.99470943 | rejected; all measured legs are worse |
| `varianceofx/vqcc-milestone-circuit-builder` | npz `508364c7` plus four Alex loaders; matches the measured 251,774,848.45254695 chemistry family | rejected; dominated by v139 |
| `maoxin123/qcc-33-135-3-375-toffoli-chemistry-loaders` | official chem PASS 251,774,848.45254695; all-leg source GM 33.13518 | rejected; dominated by v139 |
| `dennis6886/qcc-dead-word-circuit-compilation-four-refinements` | v138 loader family with npz `c0b27e50`; official chem PASS 252,534,924.50289264 | rejected; tiny gain over v138 is irrelevant beside v139's 251,692,077.714951 |
| `liuzewen123/vqcc-33-10189-v46-reverified-dag-splice-k6` | exact v137 chemistry family, npz `77407294`; official chem PASS 252,535,127.60837337 | rejected; dominated by v138 and v139 |
| `ghazarosbarseghyan91/vqcc-33-10024-error-clusters` | v137 loader family with k6 `e476a763`; same measured 252,572,928.56696495 chemistry family | rejected; dominated by v138 and v139 |
| `orel1986/qcc-ozertuu-33138` | kernel output exposed no `.kmb`/`.npz` submission member (Kaggle rules/access error) | rejected; no admissible tree to verify or submit |
| `ghazarosbarseghyan91/vqcc-33-135-cluster-specialists` | raw output was not a submission zip; source official run had chem PASS 251,774,848.452547 but DQI 1 value error and source GM 33.084532682 | rejected; no clean all-leg frontier tree and dominated by v139 |

## Research implication

The public sweep establishes a hard current frontier among the inspected
release trees: Leo's T7421 chemistry at **251,692,077.714951** is the best
verified chemistry cost, while the next distinct families cluster at
251,693,790.80323407 or 251,773,628–251,774,848.45. No inspected public
chemistry-only mutation beats Leo. The next material gain must come from the
H24 inverse-sqrt carry/physical-allocation mechanism (37 q target), not from
another table/loader permutation.

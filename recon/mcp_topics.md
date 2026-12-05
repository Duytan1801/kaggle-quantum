# Competition-discussion radar — Kaggle forum topics

Generated 2026-12-05 04:32 UTC by `harness/topics_search.py`. 166 topic(s) exist; **2 NEW**, **3 still un-adjudicated**.

## NEW this wake

| id | posted | author | title | votes |
|---|---|---|---|---|
| 765088 | 2026-12-05T00:40:54 | chenshiyo | Margin dashboard: how close the public frontier sits to each verifier gate | 0 |
| 765113 | 2026-12-05T02:52:11 | knightfork | Two notebooks for local checks: validate a submission zip, and how the evaluation works | 0 |

### Excerpts (decide whether to read)

**765088 — Margin dashboard: how close the public frontier sits to each verifier gate**

```
Put the three verifiers' gates side by side: how far a submission actually sits from each one, and how much of the dqi score is just the salt draw. Short version — the accuracy walls are spent to one part in a billion (error_2 = 0.01999999996 against 0.02), and the dqi failure count is a coin flip worth about 0.05 board points, so that is not where the fight is.

The notebook runs the official verifiers on the sample submission and includes a one-call checker for your own submission.zip:
https://www.kaggle.com/code/chenshiyo/33-62-or-0-four-numbers-that-survive-the-salt
```

**765113 — Two notebooks for local checks: validate a submission zip, and how the evaluation works**

```
Hi all,

While working on my own submissions I kept re-checking the same things by hand, so I turned them into two small notebooks in case they are useful to others. Neither of them predicts scores — they are about catching structural mistakes early and understanding what the official verifier actually checks.

1. Validate a Submission — https://www.kaggle.com/code/knightfork/quantum-circuit-compilation-validate-a-submission

inspect_submission() checks the zip layout and the required arrays in each .npz, and reports per-circuit statistics (qubit counts, gate counts, Toffoli-style gate counts).

validate_submission() runs the official verifier's PASS/FAIL gates only. It deliberately does not print cost values.

Two pitfalls I ran into are documented in the notebook: the DQI verifier can fail while hashing a very large re-serialized circuit (the sample's ~86M-gate circuit included), so the notebook hashes the file bytes instead — that hash is only used as the seed for shot sampling; and the DQI gate cannot pass with only a few shots (a Clopper–Pearson upper-bound effect), so the official default of 102,400 shots is kept.

2. How Evaluation Works — https://www.kaggle.com/code/knightfork/quantum-circuit-compilation-how-evaluation-works

A concept-level walkthrough of the three tasks' gates and cost shapes, based only on the official SCORING_README and the verifier sources. It also
```

## Still un-adjudicated

| id | posted | title | excerpt |
|---|---|---|---|
| 765088 | 2026-12-05T00:40:54 | Margin dashboard: how close the public frontier sits to each verifier  |  |
| 765088 | 2026-12-05T00:40:54 | Margin dashboard: how close the public frontier sits to each verifier  |  |
| 765113 | 2026-12-05T02:52:11 | Two notebooks for local checks: validate a submission zip, and how the | inspect_submission() checks the zip layout and the required arrays in each .npz, and reports per-circuit statistics (qubit counts, gate counts, Toffoli-style gate counts). validate_submission() runs the official verifier |

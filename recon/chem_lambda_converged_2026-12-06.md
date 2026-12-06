# Chemistry lambda_eff is converged to 8 significant figures — 2026-12-06

Source: `mizeroluckygall/quantum-circuits-33-62347-one-norm-kink-refit` (Kaggle kernel,
pulled and read this wake). It is a runnable walkthrough of goodpjw2008's v7
"Past the One-Norm Kink" notebook, containing the actual refit code:
exact `lambda_eff` differentiable in `(W, H2_I)`, eps-smoothing of `|w|` through the
kink, and OWL-QN continuation stages.

## Measurement

The notebook embeds the full descent as 34 eps-continuation chains:

| chain endpoint | lambda_eff |
|---|---|
| Aaron Flouro's own weights | 46.865644404544625 |
| first continuation chain end | 46.862062663 |
| ... 30 more chains ... | ... |
| **final chain end** | **46.861527858** |

Our v163 (EigenOS one-norm refit, table `8f8703e9`): **46.861527861796354**.

That is **4e-9 apart**. The score consequence is
`(4e-9 / 46.8615) / 3 = 2.8e-11 GM` — three orders of magnitude below the smallest
leaderboard increment. The public refit lineage and our adopted table terminate at the
same joint optimum of the one-norm continuation.

## Verdict

CLOSED. Combines with the prior closures on this axis: jinusun's KKT audit
("no feasible descent below 0.1 ppm of lambda_eff at fixed words"), our H80/H81
truncation kills (word-code and rank/ensemble both 775x over the rails), and the
0.000081-GM ceiling arithmetic. The chemistry lambda_eff lane is converged to 8
significant figures; nothing public or private can move it measurably.

## Reproducible recipe (kept for the lab, not a lane)

The notebook's continuation is exactly the shape our own
`work/tools/dfthc_refit/polish_words.py` implements. If the lab wants a
bounded probe: run one more continuation chain on our table starting from
`work/trees/v163_eigenos_chem/dfthcsos/submission.npz` and record the final
exact lambda_eff. Expected result: 46.86152785x, i.e. no measurable change.

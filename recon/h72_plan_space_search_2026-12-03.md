# H72 plan-space search — the closure failure is structural, not the plan

2026-12-03. The active build (work/ACTIVE_BUILD.md) asked for a structured
product-plan search for the five hard loaders. `work/tools/hard_loader_search.py`
implements it as the autoresearch contract requires: ONE mutable file, a 25-minute
fixed budget, ONE metric (checked Toffoli on k=0, target <=239), keep/discard logged
to work/evo/results.tsv.

    work/toolchain/venv/bin/python work/tools/hard_loader_search.py       --table work/trees/v161_aaronflouro_3362172/dfthcsos/submission.npz       --k 0 --minutes 25 --tries 200

## Result (measured, not inferred)

**48 of 48 trials failed to emit.** The plan space searched is the neighbourhood of
the production default 6,6,7:1:0:0,6:1:3:1 (block sizes (6,6,7,6) and 8 variants,
five kill/shear tails, seeds 0-2). The failure is always the same shape:

    no closed solve for group [0, ..., 6] in 200 tries

It is **plan-independent**: varying the group partition, the kill directions, the
shear and the seed never changes which group fails. Combined with the earlier
measurement (0/5 hard loaders close at 600 tries; cheap ones come out 225-232 vs
shipped 199-205, work/recon/h72_engine_new_words_2026-12-03.md), the conclusion is
that the **C-4 closure cannot solve the groups that carry the excess at all**, at
any plan or try budget we own.

## What this means for H72

The plan-space route is closed with a number. The excess is not a plan artefact
that a better partition would fix; it is that these five word blocks have no
closed solve in the C-4 machinery. A genuinely different construction is required
(mix-column product search, a different relation generator, or the frontier own
engine), and that is beyond re-parameterising ThemBones.

Recorded so the next wake does not re-run this search. Per work/ACTIVE_BUILD.md this
is a built-circuit measurement of a BUILT experiment, so the abort criterion for
this specific route is met -- but note it closes the PLAN-SPACE route, not the lane:
the lane needs a new *relation generator*, which is a different construction problem.

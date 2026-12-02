# Chemistry `brot=6` loader lane — status and the bar (2026-11-30)

**The lever.** The chemistry word width `brot` sets the loader word width:
`5·brot` bits per loader = 35 at `brot=7` (our shipped value), 30 at `brot=6`.
The loader anatomy (measured: 263 CCX per loader = 79 selection + 184 output
stage ≈ **5.3 CCX per output bit**) makes the loader cost scale with the number
of bits, so `brot=6` should cut the loaders **~12–13 %** (3,304 → ≈2,900 per
pass) and hence chemistry cost ≈ **226.0e6** vs the shipped **249.0e6**.

**The bar, pre-registered.** Top-4 needs 33.82446 (we are at 33.32780, gap
+0.49666). With `Q_total` ≈ 405 the chemistry cost must come down to
**≤ 238,358,000**, i.e. with `λ_eff` = 46.4438 and `Q` = 400 the loader budget is
**≤ 3,165 Toffolis per pass**. The loader-side requirement is therefore
**"≤ 3,165/pass"**, and the λ-side requirement is **`λ_eff ≤ 46.4438`** for the
R=9 shape (≤ 48.0844 for R=8).

**The runs.** Two Kaggle GPU kernels train exactly this, at a 9 h budget, pushed
2026-11-30 12:30 UTC:

| kernel | shape | λ_eff target | status at 07:40 UTC |
|---|---|---|---|
| `badboyhalo1801/qcc-chem-re-train-r8-b127-c46-brot6-v2-glob-npz` | R=8 B=127 C=46 brot=6 | ≤ 48.0844 | RUNNING |
| `badboyhalo1801/qcc-chem-re-train-r9-b127-c46-brot6-v2-glob-npz` | R=9 B=127 C=46 brot=6 | ≤ 46.4438 | RUNNING |

Both use the fixed `build_chem_train_kernel.py` builder (the runtime-glob
`/kaggle/input/**/dfthcsos__submission.npz` fix with key validation
`{U,W,H2_I,tree_edges}`). Harvest when they finish:
`submission_<tag>.npz` + `final_metrics.json` from `/kaggle/working/out`.

**Then the build.** The 30-bit word table needs its own loader decomposition.
`work/chem/build_loaders.py` (marculera tensor-QROM) gives **4,394/pass** — a
1.85 GM *loss*, unusable. The only compiler that reaches ≤ 3,304/pass is the
syed3000 v18 compiler + basis planner with the exact all-address proof
(`work/chem/replan_loaders.py`), and **its templates/table are tied to the
existing 35-bit word table**. So the lane is:

1. take the trained 30-bit `submission.npz`,
2. re-plan the 15 loaders with `replan_loaders.py` (basis planner + exact
   all-address proof),
3. require **≤ 3,165/pass** and `Q_total` ≤ 405,
4. rebuild the tree, re-verify, re-gate.

**A new, cheaper route appeared this wake** (see
`work/recon/our_chem_loader_ir_2026-11-30.md`): the loader workbench gives us an
exact **IR** of any loader family and can **emit** a family from an edited IR.
That makes `replan_loaders.py`'s hard-wired templates unnecessary for *plan
search* — the search can be run on IRs directly. H51 (the plan search on our
own 82-wire carrier schedule) is the other chemistry lane and is independent of
`brot`.

**Chemistry Q lever: exhausted.** `work/tools/chem_config_targets.py` shows
`Q_total` ≈ 404–407 for every shape (R 8–10, B 96–127, C 40–52, brot 6–7) —
only 1–3 qubits differ, worth ≤ 0.08 GM. `Q_total = persistent(R,B,C,brot) +
5·brot + max(temporary, 128−11−5·brot)`, and the `max` is driven by the
128-qubit per-loader cap, so the cap is what pins `Q_total`.

**λ_eff lever: closed except via a new factorization.** The E_gap sits at its
strict floor 3.914898000253743 and `w_b` is L1-minimal; ~47 is the practical
optimum. A new (R,B,C,brot) factorization is the only way, which is exactly
what the GPU kernels are training.

**Verdict: TESTING, #1 goal.** Kill criterion: if both GPU runs come back with
`λ_eff` above their targets, or if the 30-bit loaders cannot be re-planned at
≤ 3,165/pass, the lane is dead and chemistry reverts to H51 (plan search).

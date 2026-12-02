# Public-release queue: the 61-row adjudication (2026-11-30/12-01)

`work/harvest/PENDING.tsv` went from **61 rows to 0** in this cycle. The
authoritative record is `work/harvest/ADOPTED.tsv` (written only through
`work/tools/harvest_queue.py done <ref> <verdict> <note>`, never by hand). This
note records the *reasoning* behind the verdicts so nothing is re-litigated.

## Out of scope (30 rows)

`santa-2026` kernels/datasets (7), `specstream/*` sample datasets (12),
`danielaijdkx/movie-metadata-*`, `zarazinsfuss/*`, `ishankarnick/casmi26-*`.
These are other competitions. Verdict `out-of-scope`.

## Adopted as components / capability (5 rows)

| ref | verdict | why |
|---|---|---|
| `b05204047elias/when-fewer-qubits-cost-less` | **adopted-component** | Claims 33.32790; the *score* is salt luck, but the **components** are real: its DQI (Loose Goose six-anchor `3fb3bafb`) is 305,020,134,069 zero-failure — 1.4e-5 relative cheaper than our `6f292c66` (305,024,406,163) ⇒ **+0.00016 GM**; its chemistry is goodpjw loaders + Evgeny Dvorkin V91 coefficients at 249,036,178 vs our 249,036,492 ⇒ **+0.000014 GM**. Its invsqrt is maoxin's `c52e0b94` = ours. Both swaps need an in-kernel moat-lab receipt. |
| `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-3279` | **adopted-capability** | The v42 loader **compiler + plans** — already harvested; the 3,304/pass we ship is its output. |
| `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-32786` | **adopted-capability** | v42 final: compiler + plans + the V91 word descent. Its plan audit (0 duplicate / 0 affine products over 1,279) is in `chem_shape_landscape_2026-11-30.md`. |
| `prvsiyan/vqcc-frontier-components` | **component-adopted** | verified components; nothing beats the catalogue minimum. |
| `areebbb/qai-trim-the-loader-tune-the-circuit-33-31094` | **adopted** | prior-line tree, already priced. |

## Dominated (18 rows)

`ozertuu/google-quantum-ai-vqcc-33-32786-sota-apex` (claims 33.32786 = the
goodpjw v42 merge; we are 33.32780 with the same three public minima, so
+0.00006 is salt noise), `mizeroluckygall/quantum-circuits-deep-eda-33-328-merge`,
`mizeroluckygall/quantum-circuits-33-328-best-per-task-merge`,
`ozertuu/google-quantum-ai-vqcc-33-32800-sota-apex` (pull failed twice —
private/deleted; a +0.0002 claim with no readable mechanism can only be a salt
draw, and the catalogue prices every public circuit),
`ghazarosbarseghyan91/vqcc-eda-errors-ablation-*` (EDA, no circuit),
`ghazarosbarseghyan91/vqcc-33-29009-portfolio-and-ablation`,
`ghazarosbarseghyan91/vqcc-28-23441-verified-portfolio`,
`ghazarosbarseghyan91/vqcc-eda-errors-ablation-explainability-etc`,
`areebbb/qai-trim-the-loader-tune-the-circuit-33-31435` (our v157 line, −0.0135),
`mzishran/google-quantum-ai-verified-portfolio-upgrade`,
`rdaccel/qcc-33-31439-reproduction-goodpjw2008` + its bundle,
`alexchilton/33-31-lb-which-circuits-survive-private-salt` (superseded by the
8-salt table we already hold), `asteriospanoras/qcc-33-25229-*`,
`prvsiyan/verifier-guided-quantum-circuit-optimization`, `mos3santos/vqcc-fast-runner`.

## Research ledger (5 rows)

`alexchilton/33-33-lb-which-circuits-survive-private-salt` (the 8-salt
survivability table — **corroborates our own measurement** in
`invsqrt_salt_probe_2026-12-01.md`: `c52e0b94` PASSes at 12 salts, worst
error/tolerance 0.998823 at x=484), `woofery/qcc-hourly-optimize-log-official-33-32720`,
`ozertuu/quantum-sim-linalg-cache`, `konradbhopenottaken/qcc-best-per-task-merge-lb-33-31051`,
`ghazarosbarseghyan91/vqcc-combo-candidates`.

## Re-queued rows (17)

Closed with their prior verdicts (the radar re-surfaced them on a version bump).

## Found by the MCP, not the radar (2)

| ref | verdict | measurement |
|---|---|---|
| `codrin18/vqcc-private-circuits` | **dominated** | Pulled 33.4 MB (22 files, 19 angle loaders). Official verifiers on the downloaded bytes: invsqrt `6c8fc0e6` = **58 q**, cost **129,444.62** (2.14× worse than our 60,566.49); chemistry brot=10, `λ_eff` 48.3924, T 23,221, Q 701 ⇒ **787.9e6** (3.16× worse than our 249.0e6). Errors 0.0132/0.0199 mHa are 1000× below budget — a high-precision/expensive design. Even a perfect DQI leaves GM ≈ 17.6. |
| `anazemcev/vqcc-viberteam-verified-circuits` | **component-adopted (capability)** | R6/B144/C127, official PASS **880,090,620.97** (`λ_eff` 48.6482, T 25,022, Q 723, 25 circuits, 940 addresses, E1 12.2 / E2 19.99 mHa). 3.5× worse than ours because it costs **8.8 Toffolis/address** against our 2.71 — but it ships the **shape-parameterised** DF-THC kit (`dct_initialize.py --shape R B C`, `chemistry.py`, `fit_grid_candidate.py`, `learned_factor_compile.py`, `curriculum.py`) that H56 now runs on. Harvested to `work/gens/anazemcev_viberteam_r6_2026-12-01/`. |

Also harvested this cycle: `victorzhong0110/vqcc-dfthc-cost-precision-atlas`
(→ `work/gens/victorzhong0110_dfthc_atlas_2026-12-01/`). Its FeMoCo brot scan is
the published evidence that the fit "always sits right on the 20 mHa line":
brot 8/9/10/11/12 → 155.4 / 76.7 / 40.0 / 25.0 / 18.6 mHa, `λ_eff` 54.51 /
50.88 / 49.62 / 49.32 / 49.30 — i.e. **one lost word bit costs ≈2× error**, which
is why the brot=6 lane (H52) was hopeless and brot=7 is the operating point.

## Lesson recorded

The radar's dataset channel and the Kaggle MCP disagree: **both** found releases
the other missed (`codrin18`, `anazemcev` came from the MCP; the goodpjw/ozertuu
kernels came from the radar). Run both every wake; never assume an empty queue
means nothing shipped.

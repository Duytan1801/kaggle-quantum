# jinusun's headroom audit — the map of where the frontier cannot be improved cheaply

2026-12-02 17:1x. `jinusun/vqcc-lb-33-40544-frontier-headroom-audit` (22 cells, 45 KB) ships
the best public portfolio byte for byte and then asks one question with five measured
experiments: **where is cheap headroom left in these exact circuits?** Its score equals the
best public score; the contribution is the *negative* map. Every number below is theirs,
measured with the three unmodified official verifiers.

## The five experiments

| # | experiment | result | what it closes |
|---|---|---|---|
| 1 | exact-gradient augmented-Lagrangian refit of the chemistry weights (`W`, `H2_I`) with the 91,425 angle words fixed | the public weights are a **KKT point** — no feasible descent (< 0.1 ppm of λ_eff) | **the weight-refit route is exhausted** |
| 2 | rank budget `C`: the cost model says C 46 → 45 would cut chemistry cost 0.6 % (≈ +0.066 LB) without touching a circuit | **infeasible** — the best rank-45 fit has `error_2 ≈ 0.02035 > 0.020` | **the rank route is closed (new)** |
| 3 | bit-packed simulation of the invsqrt over **all 3,133,452 inputs**: dead, implied, linear-replaceable and rare-input Toffolis | **0** removable Toffolis; all 67 rare-input deletions / CX swaps fail | local-edit route, at 3.1 M inputs |
| 4 | phase-margin audit of the invsqrt (the margin sets the rotation cost) | **28 inputs tie within 1 ppm** at the minimum margin — the 33 angles are already minimax-balanced | **independent confirmation of our H74 closure** |
| 5 | dynamic qubit liveness of the 900-qubit DQI (cost ∝ Q²) | peak stays **900** for 4.3 M of 132 M operations — no free qubit | **the DQI qubit-cut route (+0.245 GM)** |

## Why #1 matters most to us

It bounds the only chemistry mechanism the frontier has found in weeks. `goodpjw2008`'s
"shorter chemistry loaders" release — which I measured this wake at **−248.19 points vs our
leg** — is exactly a word-table change plus a `W`/`H2_I` refit. jinusun's closed-form
augmented-Lagrangian refit with the words fixed finds **no feasible descent below 0.1 ppm of
λ_eff**, so the −248 points is essentially the whole gain the refit route can produce at this
width, and we already hold the machinery to rebuild it (`work/tools/build_gp334_chem.py`,
control-leg included).

## Why #2 is a genuinely new closure

The rank budget `C` (the `W` shape is `(9, 127, 46)`) is a *table-shape* lever that needs **no
circuit change at all** — the one chemistry lever with zero construction risk. The cost model
prices 46 → 45 at **0.6 % of chemistry cost ≈ +0.066 LB**. jinusun measured the best rank-45
fit and got `error_2 ≈ 0.02035` against a 0.020 rail: **infeasible by 1.75 %**. The rank route
is closed at C = 46 for these words, and the words are fixed by the gates we ship.

## What this leaves open

Taken with this wake's other results — the 48-salt DQI audit (lane closed), the 16,000-edit
audit (local edits closed at three scales), H76 and H77 (both killed on our own engine's
dump), H73/H74/H75 (closed earlier) — the honest state of the board is:

* **chemistry:** the only remaining lever is the loader plan search (H48) at +0.4717 GM
  potential, and every shortcut a competitor has published has now been tried and measured:
  local edits (0/9,912), rank budget (infeasible), weight refit (KKT point), zero-amplitude
  words (0/17,066), group product-sharing (0/310 directions transfer).
* **invsqrt:** local edits (0/16,263 over all 3,133,452 inputs), rotation lanes (no drop, no
  relocation), phase margin (minimax-balanced). The remaining lever is qubit count, and
  jinusun's dependency bound for the *37-qubit* design does not transfer to our 36-qubit one.
* **DQI:** at its public floor; the salt lottery is a property of the task.

Everything on the board now points at the same place: **a genuinely new construction in one of
the three legs, not another edit or swap of the public bytes.**
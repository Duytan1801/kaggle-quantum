# H80 final closure + the arithmetic that decides the campaign — 2026-12-05

## 1. H80 is KILLED by a measured BUILT circuit, not by an argument

The untried PM-09 version (exact word-level coordinate descent after quantization,
interleaved with a weight refit) was run through `work/tools/dfthc_refit/polish_words.py`
starting from `encode.encode(v162 factorization, brot=7)`.

Contract corrections needed to make the tool run: `w` must be `inp.w` (R,B,C)=(9,127,45),
not `inp.W` (9,45); `words` must be the 1,143 two-body rows of the encoded table, not the
1,219 full rows.

Measured trajectory (internal `error_2`, mHa):

| sweep | error_2 after moves | after w refit | wall time |
|---|---|---|---|
| start (encoded) | 330.85 | — | — |
| 0 | 214.53 | 160.57 | 359 s |
| 1 | 137.59 | 133.98 | 454 s |

Reassembled full word table, evaluated with the **unmodified official `evaluate_words`**:

| table | λ_eff | error_1 | error_2 | E_gap |
|---|---|---|---|---|
| shipped v162 | 46.86186966 | 0.02000 | 0.02000 | 3.914898 |
| polished 2-sweep | **668.34748610** | **88.83683** | **13.89747** | 445.54 |

The polished table misses both residual rails by 3–4 orders of magnitude and λ_eff is
14× worse. The shipped-words start additionally crashes (`ValueError: not enough values
to unpack (expected 2, got 1)` in `best_move`): the shipped words' signed-gauge
distribution produces an empty candidate list under the tool's `[-32,31]` range for
brot=7, and `encode.decode` reproduces them at 14,038 mHa — the polisher's reconstruction
model does not match the shipped table. **Do not re-run H80 with other starts, seeds or
sweep counts; that is a new lane.** Combined with the closed word-code space (adjacent
swaps all fail; monotone sqrt fails at 66 mHa), the whole PM-09 family is dead.

## 2. The decisive arithmetic: every cheap route is ≤0.0001 GM, the gap is 0.54 GM

The score is a geometric mean of the three normalized leg costs. A λ_eff change does not
alter T (12,872) or Q (405); it alters only the chemistry cost
`chem = λ_eff · T · Q`:

| table | chem cost | score effect vs v162 |
|---|---|---|
| ours λ_eff = 46.861869656187 | 244,298,424.42 | baseline 33.62262 |
| best public λ_eff = 46.861532730627 | 244,296,667.97 | **+0.000081 GM** |

The **entire** λ_eff range from our shipped table to the best public table is worth
**+0.000081 GM — 0.015% of the +0.53992 GM gap to #4.** No amount of weight/kink/word
refinement can close the gap. This is why H80, the kink refit (+0.00024), and the word-code
search are all correctly closed: they were never large enough, even on full success.

## 3. What actually spans the gap: only the loader rank floor

Priced at +0.64758 GM (3,225 → 2,867 CCX/pass at fixed Q=405). Its only blocker is
`QUBIT_CAP=128` in the C-4 emitter: the parity-swap engine finds a checked 185-product
k=0 plan in 18 s, but emitting it fails `ValueError: out of qubits`; the shipped circuit
fits solely because measurement-cache reclaims helper wires with HMR. This is a genuine
construction problem, not a search defect or a missing paper — and it is the only lane
whose priced value exceeds the gap.

## 4. MCP model-driven search on the blocker (run 2026-12-05 09:14 UTC)

`need_search.py "qubit-efficient low-Toffoli chemistry loader construction within 128
qubits measurement-cache HMR reclaim helper wires" --arxiv --web --kaggle` → 16 fresh arXiv
hits, 20 Kaggle datasets, plus langsearch leads. Triage:

* **2611.24885** "Quantum Simulation of First-Quantised Chemistry with a Sum-of-Squares
  Representation" — first-quantised, space-efficient. Off-lane: first-quantised algorithms
  cannot be compiled into the verifier's fixed second-quantised dfthcsos circuit structure
  without a from-scratch recompile. `ID/DEAD` for this submission.
* **2011.03494** "Even more efficient quantum computations of chemistry through tensor
  hypercontraction" — the THC O(N) Toffoli block-encoding paper; the theoretical basis of
  our dfthcsos leg, already absorbed by the shipped factorization. `ABS/DEAD` (no new
  construction within our verifier).
* **2603.09233** oscillator-qubit position encoding; **2308.12524** partial-qubit
  Hamiltonian VQE; hardware Toffoli/HMR/pulse leads — all off-lane (different hardware or
  variational model), no number applicable to our fixed circuit.
* langsearch "Symmetry-allowed circuits reduce data loading" (PsiQuantum, MPS, 14–54×)
  and "First-quantised method cuts Toffoli gates" (Riverlane) — state-preparation /
  first-quantised, not the angle-loader + HMR structure the verifier scores. Leads only.

**No ready-made construction in the literature or public kernels fits the qubit-capped
angle-loader problem.** The blocker must be solved by an original emitter change (apply
measurement-cache/HMR to the 185-product plan so it fits within the cap), a multi-day
BUILD, not by further searching or refining the existing table.

## 5. Honest state

v162 **33.62262, rank 774**; #4 **34.16254**; gap **+0.53992 GM**. Public ceiling 33.62344
is +0.54 GM *below* #4 — adoption is exhausted as a strategy. Every cheap mechanism is
now closed by measurement or arithmetic. The only spanning lane is gated by the qubit cap
and needs original emitter work. The continuous harness stays live; this closure prevents
any future wake from re-deriving H80.

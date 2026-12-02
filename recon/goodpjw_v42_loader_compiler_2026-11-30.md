# goodpjw2008 v42 — the chemistry loader COMPILER and PLANS are public (2026-11-30)

**Release:** `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-32786` (version 42,
2026-11-30 04:34 UTC), Apache-2.0, board **33.32786**.
Harvested to `work/gens/goodpjw2008_chem_v42_2026-11-30/`
(notebook + the four extracted cells: `loader_compiler_cell.py`,
`chem_table_cell.py`, `setup_cell.py`, `verify_cell.py`).

**Why this is the most important release of the wake.** The catalogue proved
that no public circuit beats our three legs
(`work/recon/manwithacat_release_sweep_2026-11-30.md` §1a). goodpjw2008's v42
is the first public release in weeks that ships the **source of the mechanism**
behind the chemistry frontier: the loader **compiler** and the **plans** for all
15 loaders of the 3,304-Toffoli/pass frontier. It is the missing capability of
H48/H51.

## 1. What the notebook contains

| cell | size | content |
|---|---:|---|
| 3 | 132 KB | setup: official verifiers, kickmix, and the **embedded public files** found by sha256 (maoxin's chemistry v4, invsqrt `c52e0b94`, DQI `4b572141` and `6f292c66`) |
| 4 | 412 KB | the chemistry table: maoxin123's words + **refitted weights `W` (9×127×46) and `H2_I` (9×46)** embedded as lzma+base85, sha256 `4e4963305517f7450e534ec74dd368a03e24b8c6478752e4b1a510e4d47f8c44` |
| **5** | **178 KB** | **the loader compiler and the plans** (below) |
| 13 | 5 KB | the unmodified official verifiers on every file + the paired DQI comparison + `submission.zip` + `receipt.json` |

### 1a. The compiler (cell 5)

```python
NV, OUTS = 1219, [o for o in range(35) if o % 7 != 6]
ADDR = np.arange(NV); BANK, LOW = ADDR >> 4, ADDR & 15
```

* `build_loader(P, sel, wq, anc0=46)` — emits a loader from a **static plan**
  `P` with keys `ands` (68 bank rows), `early`, `cols`, `B` (mixed-cache
  columns), `U`, `V`, `M` (product masks), `R` (readout).  Layout: 11 address
  bits + 35 word bits + **82 ancilla wires = 128 qubits**; caches are erased by
  `HMR` + conditioned `CZ`, so a cache costs one Toffoli and no qubit.
* `build_window(b, wq)` — emits a **sliding-window** loader, a *different
  construction*: "The group-start loaders (batches 5, 7, 11) need 143 bank
  features, more than the ancillas can hold.  They slide through them: a
  feature is computed when a product needs it and measured away when nothing
  later needs it (stored as a program of steps)."  A window is a program of
  steps `A` (add a feature) / `W` (add a word product) / `D` (release a
  feature).
* `read_loader(path)` — decodes a `.kmb` loader into header, ops, the selection
  register and the word registers.
* `run_loader(ops, sel, wq, zin)` — numpy simulation of a loader over **all
  1,219 addresses** (bit-parallel).
* `word_bits(W, k)` — the word table as 35 bits × 1,219 addresses.
* `Lin` / `controls` — GF(2) linear-form bookkeeping and the CNOT network that
  puts two linear forms on two wires.

### 1b. The plans

`PACK` is a base85 blob (sha256 `c6915ebf8c941143f572d068aadc3105fb7124dd2c9ee2fae65a22b86ef1c510`)
holding the plans.  Decoded by the notebook:

```python
KS = [[2,131,0,5,13],[3,130,0,7,3],[4,130,0,3,7],[6,131,0,4,11],[8,123,0,11,4],
      [9,130,0,13,7],[10,130,0,7,6],[12,127,0,6,8],[13,124,0,11,3],[14,123,0,6,9]]
BS = [[1,20829],[5,21133],[7,20829],[11,20996]]
```

`KS[k] = [batch, n_products, early, mixed_col_1, mixed_col_2]` — the **static
`build_loader` construction**; `BS[k] = [batch, n_program_bytes]` — the
**sliding-window `build_window` construction**.  k0 is maoxin's public loader,
unchanged.  So: **10 loaders are static-plan, 4 are sliding-window, 1 is
public** — "we re-solve ten of the fifteen chemistry loaders, rebuild four more
for the changed words".

## 2. What we measured locally (new tool `work/tools/chem_loader_plan.py`)

The tool extracts the compiler cell from the published notebook, decodes the
plans, re-emits every loader and checks it exactly.

```
KS = [[2,131,...],[3,130,...],[4,130,...],[6,131,...],[8,123,...],[9,130,...],
      [10,130,...],[12,127,...],[13,124,...],[14,123,...]]
BS = [[1,20829],[5,21133],[7,20829],[11,20996]]

loader  Toffolis  qubits   check
     0         -       -   public (no plan)
     1       240     128   window: fwd=False back=True
     2       213     128   plan:  fwd=False back=True
     3       212     128   plan:  fwd=False back=True
     4       212     128   plan:  fwd=False back=True
     5       240     128   window: fwd=False back=True
     6       213     128   plan:  fwd=True  back=True
     7       240     128   window: fwd=True  back=True
     8       205     128   plan:  fwd=True  back=True
     9       212     128   plan:  fwd=True  back=True
    10       212     128   plan:  fwd=True  back=True
    11       240     128   window: fwd=True  back=True
    12       209     128   plan:  fwd=True  back=True
    13       206     128   plan:  fwd=True  back=True
    14       205     128   plan:  fwd=True  back=True
re-emitted loaders: 3,059 Toffolis (+ public k0's 245) = 3,304 per pass
```

**Four facts, all exact.**

1. **The compiler reproduces the frontier count exactly**: 3,059 + 245 = **3,304
   Toffolis per pass**, which is the public chemistry minimum and the number
   our own cost model uses (T_total = 2·3,304 + 6,500 = 13,108).
2. **Four of our shipped loaders are byte-identical to the re-emitted ones**
   (k6, k8, k12, k14): sha `f6b73d41c2e9`, `d9b184e454b7`, `edf8ba4028da`,
   `a3310559e88e`.  **Our shipped chemistry loaders ARE goodpjw2008's plan
   outputs** (for the loaders whose plan has not moved since).  k1/k2/k3/k4/k5/
   k7 differ in bytes at the *same* Toffoli count (240/213/212/212/240/240):
   their current plans solve for the v42 word descent, ours for the v41 words.
3. **The plan's product counts are exactly the product counts we measured in
   the loader IR** (k2 131, k3 130, k4 130, k6 131, k8 123, k9 130, k10 130,
   k12 127) — so the compiler's `nP` *is* the IR's "products" number, and the
   IR and the plan are two views of the same object.
4. **Every re-emitted loader round-trips exactly** (`back=True`): it loads its
   batch and undoes itself on all 1,219 addresses.  `fwd=False` for k1–k5 only
   because their plans define *different words* (the v42 word descent on
   batches 1–2) than the table we ship — the notebook chains the loaders to
   produce its own `W_NEW` (`W_NEW[:,5k+j] = Σ zout[7j+i]·2^i`).

## 3. The score delta, honestly

| tree | chemistry cost | λ_eff | T | Q | note |
|---|---:|---:|---:|---:|---|
| ours (v158) | 249,036,492.05325943 | 46.91065903646806 | 13,108 | 405 | |
| goodpjw v42 | **249,036,178.57** | **46.910599986** | 13,108 | 405 | word descent on batches 1–2, loaders re-solved at the *same* Toffoli counts |

* Chemistry delta = **−313.48 cost** ⇒ **+0.000142 GM**.  That is **5× below
  the public-salt noise band** (±0.00005 is typical, but the *private* round
  redraws the DQI) ⇒ **not worth a submission slot on its own**.
* Their DQI is `3bfc0146`, not ours.  The catalogue's **zero-failure** basis
  (what the private round uses) prices `6f292c66` at **305,024,406,163.35** and
  `3bfc0146` at **305,027,519,333.88** ⇒ **our DQI is 0.001 % better in
  expectation**.  Their board 33.32786 vs our 33.32780 is salt luck, not a
  mechanism.  **Adopt the chemistry table, keep our DQI.**
* Their invsqrt is `c52e0b94` **with one swapped pair of commuting CX gates**
  (same circuit, same cost 60,566.49, different bytes ⇒ a fresh draw of the
  *invsqrt*'s own public test set, which does not move the cost).

## 4. The mechanism this unlocks (H51, now sharp)

Before this wake the campaign had **no way to write a loader plan**: the
loader workbench gives the *IR of an existing* loader (features, carriers,
readout) but not a constructor; and `work/chem/replan_loaders.py` (syed3000 v18
+ basis planner) has its templates tied to the 35-bit word table.  Now we have
the missing half:

* a **constructor** (`build_loader` / `build_window`) that turns a plan into a
  128-qubit circuit,
* the **plan format** (`ands`, `cols`/`B`, `U`/`V`/`M`, `R`; and the window
  program), which is *table-independent in its structure* — the cached bank
  features are rows over the 7 bank generators, the products are bitmasks over
  the feature space and the readout is a 30×nf GF(2) matrix,
* an **exact numpy evaluator** over all 1,219 addresses, so a candidate plan
  costs one array pass to score, and
* a **second construction** (`build_window`) that is *not* the 82-ancilla plan
  at all.

**And the IR measurement explains why the second construction is the lever.**
Our 11 "high-cache" loaders (68 high + 6 low + 8 mixed caches) pay **123–131
products**; our 4 "mixed-cache" loaders pay only **96 products** — and those 4
are exactly `BS = [k1, k5, k7, k11]`, the **sliding-window** programs.  The
window construction does not need the features to fit in the ancillas at once:
it computes a feature when a product needs it and releases it when nothing
later needs it ("143 bank features, more than the ancillas can hold").  **So
H51 is no longer a vague "find a better plan": it is "port the window
construction to the ten static-plan loaders".**

**Pre-registered criterion (H51, unchanged).** KILL if a bounded port
(≤ 2 h local, ≤ 2 GPU h) yields no loader with **≤ 110 products at ≤ 128
qubits**; SUCCESS if ≥ 2 of the ten static-plan loaders reach ≤ 110 products at
≤ 128 q ⇒ promote to a build lane for the whole family.  Upper bound if all
ten reach the window's 96 products: 10 × ~30 = **≈ 300 products/pass ≈ +0.51 GM**.

**Next build step (concrete).** Decode a window program (`BS` entries are
zlib-compressed byte programs) into a readable form, understand its step
grammar, and re-express the ten static plans in that grammar.  The compiler
already has the emitter; only the plan-side grammar is missing.

**Note on the solver.** The *solver* that produced the plans is **not**
published (the plans are published as data, "about 5 KB per loader").  So the
value of this release is the **constructor + the plan format + the exact
evaluator**, not an off-the-shelf solver.  Writing a solver for a **30-bit
(brot=6)** table is then a bounded search over the plan format, which is what
H52 needs.

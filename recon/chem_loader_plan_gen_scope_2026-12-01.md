# Scoping the loader plan generator (the H57 capability) — 2026-12-01 04:4x

**Question:** can the five most expensive shipped loaders be re-planned with the
*static* construction (which is 205–213 elsewhere) instead of the constructions they
use now (240–245)?  Answer: **not by reuse — a generator is required, and its exact
interface is now known.**

## What the published compiler actually is

`work/tools/chem_loader_plan.py` execs goodpjw2008's published cell, which exposes

```
build_loader(P, sel, wq, anc0=46)   # static plan -> ops
build_window(blob, wq)              # sliding-window -> ops
run_loader(ops, sel, wq, zin)       # exact simulator over all 1,219 addresses
read_loader(path) / word_bits(W,k)  # decode a .kmb / the target batch
```

A **static plan `P`** is entirely target-specific:

| field | shape | meaning |
|---|---|---|
| `ands` | 68 × 6 | the 68 bank-cache ANDs (each = AND of two xor-sums of 7 bank generators) |
| `cols`, `B` | 2, 8×? | the 6 low caches + 8 mixed caches |
| `U`, `V` | nprods | each product = `(xor of feature names in U) · (xor of names in V)` |
| `M` | nprods × **30** | which output bits that product is xored into |
| `R` | 30 × names | the output-side xors |
| `early` | int | how many products precede the shared-ancilla trick |

So `wq` (the words) is only used to *emit and simulate*; the **plan is the whole
design**, and every loader has a different one — the 10 static plans have 10 distinct
`(ands, cols, B, early)` signatures, i.e. the feature pool itself is optimised
per loader.  There is therefore **no plan to reuse**: porting k2's plan to k1's words
would emit a circuit that loads the wrong words.

## Two useful facts discovered while scoping

1. **Only 30 of the 35 word bits are outputs.**  Each loader carries 5 words × 7 bits,
   but `M`/`R` are 30 wide: bit 6 of every word is always 0 in the quantised table
   (`brot = 7` but the values fit in 6 bits).  That is consistent with
   `work/recon/chem_loader_rank.json` (`"outs": 30`) and with the rank bound
   `Σ_o rank_o/4` being computed over 30 outputs.
2. **The cost is `cache + products`, and the two constructions trade one for the
   other**: static = 82 cache + 123–131 products (205–213); sliding-window = 144 cache
   + 96 products (240).  Note the window's 96 products is **below** the static rank
   bound (~109) because the window can use more bank features than the 82 ancillas
   hold.  So neither construction dominates, and both land at ~220/loader.

## What a generator must do (the BUILD, precisely)

Given `wq` (30 target truth tables over 1,219 addresses, each also a 77×16 or 64×32
grid), choose:

1. 68 bank-cache ANDs, 6 low caches, 8 mixed caches — i.e. an 82-element feature pool;
2. a product list `(U, V, M)` — each product is 1 CCX and its value is xored into
   several outputs for free (CNOTs are free in the cost model);
3. minimise `82 + |products|` subject to every target being an exact XOR of products.

That is a **XOR-cover over a pool of AND-of-two-XORs**, with a per-output rank lower
bound of `rank_o/4 ≈ 3.6` products.  Because each product covers ≤ 4 rank units in the
(64×32) grid, the greedy objective is well-defined and exact: repeatedly add the pool
product that reduces `Σ_o residual_rank_o` the most.  The pool is a function of the
feature choice, so this is a joint selection/xor-cover problem — the same shape as
H51, but with the *generator* written rather than the *plan* ported.

Priced prize: the five expensive loaders are k0 = 245 (maoxin123's public design) and
k1/k5/k7/k11 = 240 each.  Re-planning them at 205–213 is −32…−40 each ⇒ **−160…−200
per pass ⇒ +0.27…+0.34 GM**, npz untouched, zero accuracy risk.  The whole top-4 gap
(+0.497) needs −285, i.e. this probe plus the remaining 10 loaders at their bound.

## Reproduce the scoping numbers

```bash
work/toolchain/venv/bin/python - <<'PY'
import pathlib, sys; sys.path.insert(0,'work/tools')
import chem_loader_plan as CLP
ns = CLP.load_compiler(pathlib.Path('work/gens/goodpjw2008_chem_v42_2026-11-30/qcc-shorter-chemistry-loaders-lb-33-32786.ipynb'))
L = ns['LOADER']
for k in sorted(L):
    p = L[k]
    print(k, 'window' if isinstance(p, bytes) else (len(p['U']), p['M'].shape))
PY
```

# Our shipped chemistry loader family, lifted into the loader IR — 2026-11-30

**Why this file exists.** The public chemistry catalogue proves no public family
has shorter loaders than ours (`work/recon/manwithacat_release_sweep_2026-11-30.md`
§1a), and the public negative-results ledger says *search* inside the shipped
loader families is exhausted (NR-0252, NR-0255, NR-0466, NR-0467, NR-0206). But
**the workbench's 403-family corpus is dated 22 Nov 2026 and does not contain
our family** — ours is a newer construction. So the question "is there headroom
in *our* loaders?" had never been asked with an exact tool. This note asks it
and records the answer.

## 1. What we did

* Converted our shipped `dfthcsos/angle_k_0..14.kmb` to `.kmx` text with our
  matching `kickmix.so` (sha `c66b3216…`, the required SDK).
* Ran the workbench's `tools/loader_ir.py` (v0.2) on the family **in chain
  order**. **All 15 loaders pass every check**: forward pass equals an
  independent circuit simulation on all 2,048 addresses, the reverse pass
  returns the previous words, and every feature takes the same value on both
  passes. The IR is therefore a *sound* model of our family.
* Built a mini-corpus for our family (`work/tools/mini_corpus.py`, new tool)
  in the workbench's own corpus format, so the exact scans could be run on it.
* Ran `tools/loader_redundancy.py` and `tools/loader_merge_scan.py` on it.

## 2. The measured anatomy of our family (the number we did not have)

Per-loader, all at the **128-qubit cap** (11 address + 35 word bits + 82 cache
wires):

| loader | Toffolis | cached ANDs | products | cache roles (low / mixed / high) | reads prev. words |
|---|---:|---:|---:|---|---:|
| k0 | 245 | 147 | **98** | 4 / 124 / 19 | 0 |
| k1 | 240 | 144 | **96** | 1 / 138 / 5 | 97 |
| k2 | 213 | 82 | **131** | 6 / 8 / 68 | 144 |
| k3 | 212 | 82 | **130** | 6 / 8 / 68 | 143 |
| k4 | 212 | 82 | **130** | 6 / 8 / 68 | 143 |
| k5 | 240 | 144 | **96** | 1 / 138 / 5 | 97 |
| k6 | 213 | 82 | **131** | 6 / 8 / 68 | 144 |
| k7 | 240 | 144 | **96** | 1 / 137 / 6 | 97 |
| k8 | 205 | 82 | **123** | 6 / 8 / 68 | 136 |
| k9 | 212 | 82 | **130** | 6 / 8 / 68 | 143 |
| k10 | 212 | 82 | **130** | 6 / 8 / 68 | 143 |
| k11 | 240 | 144 | **96** | 1 / 138 / 5 | 97 |
| k12 | 209 | 82 | **127** | 6 / 8 / 68 | 140 |
| k13 | 206 | 82 | **124** | 6 / 8 / 68 | 137 |
| k14 | 205 | 82 | **123** | 6 / 8 / 68 | 136 |
| **total / pass** | **3,304** | **1,543** | **1,761** | | |

Check: Σ Toffolis = 3,304 = exactly the loader cost our chemistry cost model
uses (T_total = 2·3,304 + 6,500 = 13,108). The IR reproduces our cost model to
the Toffoli.

**Two structural facts that are new.**

1. **Our family is NOT the maoxin family and NOT the ThemBones family.** maoxin's
   `angle_k_2` is 128 q / 218 T = 82 cached + 136 products with *high* caches;
   ours for k2 is 213 T = 82 cached + 131 products. More importantly, 4 of our
   loaders (k1, k5, k7, k11) use a **mixed-cache-heavy plan** (137–138 mixed
   caches, only 5–6 high/low) and pay only **96 products**, while the other 11
   use a **high-cache-heavy plan** (68 high + 6 low + 8 mixed) and pay
   **123–131 products**. The 35-product gap between the two plans on the same
   table is the single largest unexploited number we now hold.
2. **The public corpus's exact scans do not apply to us.** `loader_merge_scan`
   reported `pairs_tested: 0` on our family — not "no merges found" but
   **"no testable pair exists"**, because in our construction every product is
   *read downstream* by a later feature, so the scan's precondition (two
   terminal products co-occurring in the same readout rows) never holds. The
   same applies to the ledger's NR-0466/NR-0467 "0 merges in 403 families"
   result and to NR-0206's "0 spare low caches": those are results about
   *different* families.

## 3. Exact scan results on our family

| scan | result | meaning |
|---|---|---|
| `loader_redundancy.py` (exact, forward **and** reverse domains) | `{"families_scanned": 1, "families_with_hits": 0, "redundant_ands_total": 0}` | **No single AND of our loaders is droppable.** Our family is irredundant under the workbench's exact criterion (the scan's own positive controls pass on other families). |
| `loader_merge_scan.py` | `{"families": 1, "pairs_tested": 0, "merges_found": 0}` | **Inapplicable**, not a null: our construction chains products, so no terminal product pair exists to test. **A merge scan on our family needs a new formulation** (the ledger's NR-0467 `reopen_if` explicitly lists "merges across three or more products, or across loaders" as untested). |
| `bilinear-structure --modulus 0x1053` (DQI field) | left/right/output flattening ranks all 12, 0 rank-one cross products, 0 split witness | The DQI's GF(2^12) multiplier tensor is **full**: the bilinear lever on DQI arithmetic is closed with an exact certificate. |

## 4. The opening this creates, stated with numbers

**Hypothesis H51 (NEW, top-ranked chemistry lane).** Our 11 high-cache-heavy
loaders pay 123–131 products each while our 4 mixed-cache-heavy loaders pay 96
on the same table and the same 82 cache wires. If a *plan* exists that gives
those 11 loaders a mixed-cache schedule (more sequential cache uses on the same
82 wires, fewer products), the headroom is bounded by the observed gap:

* upper bound (all 11 high-plan loaders reach the mixed plan's 96 products):
  11 × (130 − 96) ≈ **374 products/pass ≈ 374 loader Toffolis/pass**,
* chemistry T_total 13,108 → 12,360, chemistry cost 249,036,492 → 234,872,000,
* **GM ≈ +0.63** at λ_eff unchanged (`1 loader Toffoli/pass = 0.001693 GM`).
* This is consistent with the ledger's independent ceiling for the whole
  loader lane (NR-0268: "whole-line ceiling about −1.8 % chemistry, +0.6 GM")
  and with NR-0309's counting floor of **187 products per loader** (our mixed
  plan's 96 products is already *below* that floor for the *product* count
  because our caches do much of the work — so the floor is table- and
  plan-specific, as NR-0309 says).

**The tool that can decide it exists:** `loader_emit.py` turns *any* edited IR
back into a circuit, and `loader_ir.py` gives the exact feature set, carrier
schedule and readout of any candidate plan. So a plan search is now a
**pure search over IRs**, with an exact checker, and the emitted circuit can be
verified by `manwithacat/vqcc-angle-k-formal-check` and then by the official
verifier. **Before this wake there was no way to write a loader plan at all.**

**Pre-registered kill criterion (must be honoured).** H51 is KILLED if a
bounded plan search (≤ 2 h local, and ≤ 2 GPU hours if it goes to Kaggle) over
the 82-wire carrier schedule of our k2-type loaders produces no loader with
**≤ 110 products** (i.e. no better than −20 products on one loader, ≈ +0.23 GM
on all 11) **and** the emitted circuit passes the official verifier at ≤ 128
qubits. **Pre-registered success criterion:** ≥ 2 of the 11 high-plan loaders
reach ≤ 110 products at ≤ 128 q ⇒ promote to a build lane for the whole family.

**The cheapest first step of H51 (next wake):** write a *plan enumerator* on top
of our own IR: for loader k2, take the 35 output targets, and search over
(c) the choice of which address functions to cache on the 82 wires, and (p) the
GF(2) readout, minimising |products| subject to |cache wires| ≤ 82 and the
IR checks passing. The IR already gives the exact truth tables of the address
space (2,048 addresses) and the readout matrix, so the objective is exact and
cheap to evaluate; the search is over a small finite space.

## 5. Reproduce

```bash
cd /home/bandoc/Downloads/opencode && export PYTHONPATH="$PWD/work/toolchain/kickmix"
WB=work/gens/manwithacat_vqcc-loader-workbench_2026-11-30/tools
# 1) .kmb -> .kmx, then the IR
work/toolchain/venv/bin/python -c "import kickmix;[kickmix.Circuit.from_file(f'work/trees/v158_invsqrt36/dfthcsos/angle_k_{k}.kmb',format='kmb').to_file(f'/tmp/opencode/ourfam/angle_k_{k}.kmx',format='kmx') for k in range(15)]"
work/toolchain/venv/bin/python $WB/loader_ir.py /tmp/opencode/ourfam /tmp/opencode/ourir
# 2) mini corpus + exact scans
work/toolchain/venv/bin/python work/tools/mini_corpus.py /tmp/opencode/ourfam /tmp/opencode/ourcorpus
work/toolchain/venv/bin/python $WB/loader_redundancy.py /tmp/opencode/ourcorpus /tmp/opencode/ourcorpus/redundancy.json --workers 4
work/toolchain/venv/bin/python $WB/loader_merge_scan.py   /tmp/opencode/ourcorpus /tmp/opencode/ourcorpus/merge.json --workers 4
```

`work/tools/mini_corpus.py` is a new tool (the workbench's `loader_corpus.py`
only builds a corpus over a whole dataset stage).

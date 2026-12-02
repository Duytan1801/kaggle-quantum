# manwithacat's public release surface — harvested 2026-11-30

**Why this file exists.** The public-release queue had one row,
`manwithacat/vqcc-apache-public-circuits`, whose CLI download had returned an
EMPTY directory (404 on `DownloadDataset` via `qaenv/bin/kaggle`). The **global
`kaggle` CLI** downloaded it fine: **10,258,116,966 B (10.26 GB)**. It is not a
submission artefact — it is the **complete public-circuit catalogue for the
competition**, and it points at six sibling datasets that ship *capability*
(source code), not circuits. This note records what was harvested and what each
item is worth, so no wake re-downloads 10 GB.

## 1. `manwithacat/vqcc-apache-public-circuits` — the public circuit catalogue

Harvested to `work/gens/manwithacat_vqcc_apache_public_circuits_2026-11-30/`
(metadata only: `manifest.csv`, `structure/`, `regions/`, `vqcc_picks.py`,
`NOTICE`; 16 MB after dropping the >2 MB region sidecars). The full 10.26 GB
zip is kept at `/tmp/opencode/mwc_ds/g/` (volatile — re-download via the
**global** `kaggle` CLI if needed).

| file | size | content |
|---|---|---|
| `manifest.csv` | 932 KB | **818 rows** = every public circuit of the three tasks, with `local_task_score` (official-verifier cost at the default salt), qubits, shape (R,B,C,J,brot), `lambda_eff`, `T_total`, `Q_total`, author, notebook URL+version, licence, `generator_ref`, `rebuild` status |
| `structure/index.csv` | 136 KB | per-circuit lineage index (parent, `move` rule, changed loader slots, cost ratio) |
| `structure/cards/*.json` | 3.3 MB | 818 **structure cards**: composition (table id, 15 loader hashes, factorization sha, shape), lineage, move |
| `structure/stage_status.json` | 8 KB | per-task **stage map** with statuses `active` / `closed-at-floor` / `closed-scoped` / `little-explored` |
| `structure/vocabulary.json` | 12 KB | controlled stage vocabulary (canonical stage per author's stage names) |
| `structure/controls.json` | — | parent-recovery controls for the lineage inference |
| `regions/*.json` | 414 MB (141 kept) | per-circuit op-level diff alignments (which stage changed vs a reference circuit) |
| `parts/words/*.npy` | 77 files | word tables used by the chemistry families |
| `vqcc_picks.py` | 12 KB | selection helper: `best()`, `best_all()`, `gm()`, `copy_task()`, `write_submission()` with SHA checks and credits |

### 1a. The catalogue says we are exactly on the public frontier

Recomputed from `manifest.csv` (all 818 rows, ranked by the catalogue's own
`rank_cost` rule):

| task | rows | public minimum | ours (v158) | verdict |
|---|---:|---|---|---|
| invsqrt | 148 | **60,566.4906** (`c52e0b946cdd`, maoxin123, 36 q) | 60,566.49055755214 | **tied / exact** |
| dqi | 164 | **305,024,406,163.35** (`6f292c66cf0b`, konradbhopenottaken, zero-failure basis) | file `6f292c66` (our `dqi.kmb` sha matches exactly) | **tied** |
| chemistry | 506 | **249,036,492.0533** (`7e1d1d91fe04`, Atakan Aldemir) | 249,036,492.05325943 | **tied to the last digit** |

**No public circuit of any task beats any of our three legs.** The catalogue's
own `T_angles` column has minimum **6,608** (= 3,304 loader Toffolis per pass)
over all 506 chemistry rows — i.e. *no public chemistry family has shorter
loaders than the ones we ship*. The "small file" chemistry families
(`032f53b71f97`, `021550d932c0`, …) are **older shapes**, not cheaper loaders:
their manifest rows read R=8 B=143 C=44 brot=8 with costs 294.6e6 / 296.0e6,
far above our 249.0e6. (Their `.kmb` files are smaller because the word width
and the table are different, not because the loaders are cheaper.) **This
closes the "did we miss a public chemistry family" question with a number.**

### 1b. `structure/stage_status.json` — where the public frontier is still moving

Verbatim statuses (this is the best available map of *open* design space):

* **dqi** — `extract` **active** (most-edited stage: continued-fraction query
  products/divisions; scoped closures on holding/caching its words),
  `middle` **active** (Forney quotient / convert / odd-even preimage; replacing
  the convert pair was closed on price), `synthesis` **active** (locator/evaluator
  synthesis, "engineering inside stages kept paying"), `scan` **closed-at-floor**
  (11 Toffolis per point is the floor for one degree-13 monomial root test),
  `key_equation_other` **closed-scoped**, `prep` **closed-scoped** (no Toffolis).
* **invsqrt** — `arithmetic` **active**, `table` **active** (64-row table
  resyntheses on the 44-qubit line), `divider_phase` **closed-scoped**
  ("rotation angles are at their LP optimum and no rotation can be dropped;
  **the divider's construction itself is less explored**"),
  `square_root` **little-explored** ("about an eighth of the 44-qubit pick and
  never changed in a public edit"), `normalise` **closed-scoped**.
* **chemistry** — `weights` **closed-scoped** (refits move `lambda_eff` by
  ~1e-9), `loaders` **closed-scoped** ("greedy and flip searches stay above the
  shipped loaders; **counting floor about 187 products per loader**"),
  `table` **closed-scoped**.

**Reading.** For chemistry, every stage is closed-*scoped*, not closed-at-floor:
the scopes are the *current* design and the *current* word table. For DQI,
three stages are still **active** — the frontier is moving there. For invsqrt,
`square_root` is flagged **little-explored** — a named, unexplored stage.

### 1c. `generator_ref` — the harvest obligation

29 of 818 rows carry a `generator_ref` (the release ships a rebuildable
generator). Named refs seen: `syed3000/vqcc-own-circuit-portfolio` (DQI +
invsqrt; `rebuild=byte-exact` for `a31716fa3d89`, `unverified` elsewhere),
`dziyanavalenta/q2026-v156-dqi-generator` (`byte-exact`),
`mliston/vqcc-milestone-generators-32-30740` (`byte-exact`),
`danishlynxthembones/vqcc-thembones-milestone-generators` (`rebuild=blocked` —
the author could not rebuild it either), `shade012/vqcc-circuit-generators-and-femoco-model-inputs`.
**Consequence for us: the DQI and invsqrt generator sources are public and
rebuildable, which is what enabled the local Tony-Li rebuild
(`work/recon/tonylica_dqi_generator_harvest_2026-11-30.md`).**

## 2. `manwithacat/vqcc-loader-workbench` — the missing loader capability (0.9 MB)

Harvested to `work/gens/manwithacat_vqcc-loader-workbench_2026-11-30/`.
Apache-2.0, by James Barlow, AI-assisted (Claude) under the owner's direction.
**This is the single most useful capability in the whole release surface: it
turns a chemistry loader family into a *two-layer IR* and back.**

| tool | what it does |
|---|---|
| `tools/loader_lift.py` | symbolic lift: every wire = an XOR of named terms (address bits, previous-word bits `o<w>_<b>`, ANDs) |
| `tools/loader_ir.py` | **two-layer IR of a loader family, in chain order.** Layer 1: every AND as `(linear form) & (linear form)`, labelled `cache` or `product`, with role (`low cache` / `mixed cache` / `high cache` / `product`), exact degree, and whether it reads the previous words. Layer 2: a GF(2) readout matrix into the new word bits. Writes JSON+Python per loader and **checks on all 2,048 addresses**: forward pass = circuit simulation, reverse pass = previous words, every AND equal on both passes. Exits 1 unless every check passes. |
| `tools/loader_emit.py` | **IR back to a circuit** (`kickmix` builder). Tracks every live wire as an XOR over the IR columns, builds each AND input by GF(2) elimination, applies the old-word matrix T as a CNOT network, erases cached ANDs by measurement plus conditioned CZ. `--check --reference FAMILY_DIR` compares. |
| `tools/loader_redundancy.py` | exact search for an AND a loader does not need (its truth table on the verifier's forward **and** reverse domains is an XOR of the loader's other columns). Greedy removal in reverse order. |
| `tools/loader_merge_scan.py` | exact search for two ANDs that can become one (shared affine factor, or a coset scan with `--max-kernel`). |
| `tools/loader_cache_census.py` | lists what a loader caches, with each cached AND's exact Boolean function of the address bits and what it was built from |
| `tools/loader_corpus.py` | the IR of every chemistry family in a public circuits dataset tree (403/407 families pass on their 22 Nov tree) |
| `tools/loader_lookup.py` | bounded exact lookup over a loader's IR (summary, features, readout rows, `evaluate_words`, `bit_support`) |
| `tools/loader_tasks.py` | a verifiable question set about loaders, answered by an independent raw-circuit simulation |
| `kitenv/` | runs a contestant's Linux generator kit **unchanged** on macOS and logs every adaptation in a receipt |

**Loader anatomy (the workbench's own words, quoted):** "A dfthcsos loader
(`angle_k_*.kmb`) loads five 7-bit angle words for an 11-bit address a, **under a
128-qubit cap per loader**. The verifier runs the 15 loaders as a chain: loader 0
turns zero words into words₀(a), each later loader turns the previous loader's
words into its own, and then the chain runs in reverse. A loader is therefore a
transition, and the previous words are free inputs to it… A Toffoli either
**caches** a product of address functions on a spare wire, erased later at no
Toffoli cost by measurement plus a phase fix-up, or **writes a product** into the
output words. **More cache wires mean cheaper products, until the 128-qubit cap
is reached.**"

Measured on the 7-bit (9,127,46) table: ThemBones' generator route gives
`angle_k_2` = 120 q, 223 Toffolis, 74 cached + 149 other ANDs; maoxin123's route
gives 128 q, 218 Toffolis, 82 cached + 136 other ANDs (the 8 spare qubits under
the cap buy 13 fewer products). "We also measured that 10× more search on the
generator route does not move it below 149 products; **its plan, not its search
effort, sets that floor.**"

**Verdict: ADOPTED as a capability.** With it we lifted *our own* shipped
family (see `work/recon/our_chem_loader_ir_2026-11-30.md`), which the public
corpus (22 Nov) does not contain.

## 3. `manwithacat/vqcc-chemistry-negative-results` — the 520-row ledger (11 MB)

Harvested to `work/gens/manwithacat_vqcc-chemistry-negative-results_2026-11-30/`.
`ledger.csv` = **519 idea rows** across all three tasks, plus `premises.csv`
(the assumptions each closure rests on), `LEDGER_SCHEMA.md`,
`observations/dqi-failure-atlas.csv` (one row per DQI input that fails in
SomeJoint-line decoders) and `results/chemistry-campaign-2026-10-25/`
(local diagnostics). Outcomes: `kill` / `null` / `partial` / `open idea` /
`observation`; evidence tiers `official verifier` / `measured by us` /
`local prescreen` / `static model` / `author-reported` / `paper only`.

**This is the campaign's anti-rediscovery file for the *competition*, and it is
strictly better than ours for chemistry.** The rows that matter to us
(row ids quoted, numbers verbatim):

* **NR-0309** (Asterios Panoras, null, author-reported): greedy searches reach
  **240–250 products per loader vs 212 in the reference loaders; counting floor
  about 187**; no removable loader Toffoli, **cache at its minimum**; a weight
  refit moves `lambda_eff` by ~1e-9. `reopen_if`: "A construction for fully
  mixed loader products that approaches the counting floor."
* **NR-0268** (ours, kill, static model): on the 8-bit pick, "counting floor 190
  paired products + 80 caches = 270 vs 291 shipped"; cold-start flip-graph walks
  280 → 277 products; **whole-line ceiling about −1.8 % chemistry, +0.6 GM**.
  `reopen_if`: "a different loader construction (not a better search) that
  escapes the low x high pairing model."
* **NR-0466 / NR-0467** (ours, null, measured by us): over **all 403 supported
  public chemistry loader families** (1,754 loader IR records, 53,756
  co-occurring product pairs) there is **0 redundant AND** and **0 mergeable
  pair**; positive controls (planted linear AND, planted duplicate AND,
  planted `x0x5 + x0x6`) all found. `reopen_if` (NR-0467): "the 3 uncapped pairs
  are searched fully, or merges across three or more products, or across
  loaders, are tested."
* **NR-0206** (ours, null): census of all **964 distinct public ANGLE_k
  loaders** (843 in 8-bit-word families): "best table's 15 loaders at their own
  bound, 0 spare low caches; slack only on 36 of 392 tables (1–10 products) in
  families 2.5–46 % dearer".
* **NR-0252** (ours, kill): "59,415 windows, all at floor, none term-capped;
  whole-loader floors ~35–38/slot vs 189–215 products (not discriminating)".
* **NR-0486** (Abdullokh Abdukodirov, partial, author-reported): "the loaders sit
  **about 1 AND above a counting floor**".
* **NR-0483** (ours, **partial**, static model): unwired loaders on the 3-bit
  address split with a sliding (just-in-time) cache window under 128 qubits,
  own construction: target cell rank 151, output rank 30, product cover **97
  (D=193, e=17) in 0.2 s**; cache schedule 158 cache Toffolis within 82 wires →
  255 before final cleanup; **projected 247–250** vs the public 240.
  `reopen_if`: "A solver for aimed cache births (or another way to make early
  caches dense), or a gain on k0 (263) alone justifying the build."
* **NR-0475** (Areeb Ali, null, author-reported): "**0 cuts in 3,357 Toffolis
  across all 15 batches**… the savings found later (goodpjw2008, 3,357 → 3,344
  per pass) came from **solving groups of output bits jointly**."
* **NR-0255** (ours, kill): reimplementing maoxin's block-of-three loader search
  stalls at 90–91 relations/slot vs the shipped 97; "exchange from v1's shipped
  97 relations 0 progress in ~7,500 moves". `reopen_if`: "maoxin123's search code
  is published, or a per-block exact/SAT solver that handles cross-block
  same-output pairing reaches 97 relations from scratch on k1".
* **NR-0176** (ours, null, later_status **qualified**): dead words alone remove
  0 monomials in every loader; with unused-address freedom 55–628 removable one
  at a time (825 from unused addresses alone), verified by re-simulation — but
  "the shipped loader compiler's Toffoli count follows **per-plane core rank,
  not ANF support**". The qualification opens the case for a compiler whose cost
  depends on ANF support, and for ThemBones' 7-bit table.
* **NR-0200** (ours, kill): carrying caches between ANGLE_k circuits — "the
  shipped loaders already use 58 of 70 as free sources; **ceiling 12 Toffolis
  per pass**, about +0.05 % GM".
* **NR-0166** (hengck23, **open idea**, author-reported): "AlphaTensor(-Quantum)
  style tensor-decomposition search for the chemistry lookup circuits —
  **Untested**; author expects no large gains".
* **NR-0143** (ours, kill): "history caches on the C43 angle loaders" — 0 repeated
  products, 0 returning targets, 0 products already affine ⇒ 0 placeable caches
  on that family.
* **NR-0158** (ours, kill, static model): dirty-encoded QROM needs `b·λ` dirty
  wires; at the 128 cap "even an optimistic leading term exceeds the measured
  table-specific loader total".

**Verdict: ADOPTED.** The ledger says, with numbers, that *search* inside the
shipped loader families is exhausted and that the only openings are (a) a
different **construction** family, (b) a **joint output-bit** solve, (c) a
**table co-design**, (d) cross-loader merges. It also bounds the whole lane:
NR-0268 puts the loader ceiling at about **+0.6 GM** and NR-0309's 187-product
floor is the target.

## 4. `manwithacat/vqcc-agent-toolkit` — QHDL, dfthc-refit, DQI fast ranker (12 MB)

Harvested to `work/gens/manwithacat_vqcc-agent-toolkit_2026-11-30/`.

* `vqcc-tools-0.1.0/` — **QHDL** (an agent circuit CLI: `qhdl.py open -c
  circuit.kmb`), the **identity registry** (`docs/identities/`,
  `scripts/qhdl_identities.py`: 12 known rewrite identities with checked
  fixtures and detectors), **dfthc-refit** (chemistry weight refit),
  **loader checker**, **invsqrt evaluation service**, **DQI fast ranker**,
  chemistry calculators, and **kmsim** (Asterios Panoras's simulator).
* `kickmix-workbench-a5734ec/tools/circuit-viewer/` — the read-only circuit
  workbench: `summarize` / `query` / `cut` / `compare` / `prefix` (unchanged KMB
  prefix at a depth-zero cut), `sample-dqi` / `trace-diff` / `state-map` /
  `stage-contract` / `wire-transport`, and the **exact bilinear verbs**
  `bilinear-cert`, `bilinear-project`, `bilinear-structure`, `bilinear-isotopy`,
  `bilinear-transport`, `bilinear-synth`, `bilinear-sieve`, plus the greedy
  rewrites `bilinear-corner`, `bilinear-mechanisms`, `bilinear-carrier`.
* `stainless_steel_rat-0.2.0-py3-none-any.whl` — safe agent rewriting with
  receipts (`ssr.rat`).

**Measured this wake — the DQI bilinear lever is CLOSED.** Our DQI's field is
GF(2^12) with modulus `0x1053`. Running the workbench's exact structure
certificate on that field:

```
workbench bilinear-structure --modulus 0x1053
-> {"flattening_ranks": {"left": 12, "right": 12, "output": 12},
    "minimum_left_rank": 12, "minimum_right_rank": 12,
    "zero_pairs": 0, "split_witness": false}
```

Left, right and output flattening ranks are all the full 12, there are **0
rank-one cross products**, **0 non-zero annihilating input pairs**, and **no
split witness**. The GF(2^12) multiplication tensor for `0x1053` is therefore
**full**: no bilinear re-decomposition can lower the multiplier's rank, so the
DQI's GF(2^12) arithmetic cannot be made cheaper by a bilinear rewrite. This
closes, with an exact certificate, the "DQI bilinear/basis" idea that sat in the
hypothesis queue. **Do not re-run `bilinear-structure --modulus 0x1053`.**

## 5. `manwithacat/kickmix-fork-wheels` — the fork wheels (2.2 MB)

Harvested to `work/gens/manwithacat_kickmix-fork-wheels_2026-11-30/`
(`kickmix-0.3.1-cp312/cp313-manylinux` wheels + `SHA256SUMS`). The fork is the
one whose `tools/circuit-viewer` the agent toolkit ships; the wheel is a
**tooling** fork (read-only circuit viewer, exact bilinear certificates), not a
different synthesis engine. Our own `work/toolchain/kickmix/kickmix.so`
(sha `c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e`, the
required SDK) is what the official verifier uses, and it reproduces the Tony-Li
DQI release byte-for-byte. **No synthesis gain is expected from the fork
wheels**; they are a convenience for offline work.

## 6. `manwithacat/vqcc-angle-k-formal-check` (1.9 MB) and `vqcc-modular-circuit-parts` (4.1 MB)

* `vqcc-angle-k-formal-check` — `angle_formal_check.py`, `angle_formal_gates.py`,
  `angle_strict_check.py`, `results.csv`, `versions.txt` and three toy families
  (`toy_assumes_prev`, `toy_mutant_no_fixup`, `toy_strict_xor`). **This is the
  correctness harness for any loader we rewrite**: it can tell whether an
  `angle_k` file satisfies the verifier's formal contract (including the
  "assumes previous words" contract and the X-phase fix-up). Adopted as the
  verification step for any loader edit.
* `vqcc-modular-circuit-parts` — a modular parts catalogue:
  `chemistry_modules.jsonl` (1.29 MB), `chemistry_word_tables.jsonl`,
  `chemistry_factorizations.jsonl`, `chemistry_accuracy.jsonl`,
  `dqi_modules.jsonl`, `dqi_source_edges.jsonl`, plus
  `invsqrt_local_join_receipt.jsonl`. Adopted as a lookup table for the
  modular decomposition of a public circuit (which module comes from where).

## 7. Not harvested this wake (recorded so it is not re-fetched blindly)

| dataset | size | why deferred |
|---|---:|---|
| `manwithacat/vqcc-private-dqi-candidates` | 512 MB | 69 files, `chemistry/ab58f03091f1/angle_k_*.kmx` (**`.kmx`, a different format**) + `COMPLIANCE.json`. `.kmx` loaders may be a newer construction; the chemistry rows in the public catalogue do not contain `ab58f03091f1` in its top 8, so it is probably dominated — **but it is the only place where a *new* loader construction might live**, and the `.kmx` format suggests a re-compilable family. **Next-wake probe.** |
| `manwithacat/vqcc-hedge-wizardry` | 94 MB | 200 files; the sample is `circuits/chemistry/02f8f7d9d75a/*` — a catalogue row worth **294,827,530.30** (R=8 B=143 C=44 brot=8), i.e. 18 % worse than ours. Dominated on the sample; the rest is not yet priced. |

## 8. Verdict and consequences

**ADOPTED (capability + evidence), 0 GM credited.** The public catalogue proves
we are on the frontier in all three legs (exact numbers in §1a) and, more
importantly, it hands us (a) a **loader IR compiler** that can lift and re-emit
a family, (b) a **519-row negative-results ledger** with numbers, (c) a
**DQI fast ranker** and **exact bilinear certificates**, (d) a **loader formal
checker**, and (e) a **stage map** of where the public frontier is still moving.
The one lane this wake actually *closed* with an exact certificate is the DQI
GF(2^12) bilinear lever (§4).

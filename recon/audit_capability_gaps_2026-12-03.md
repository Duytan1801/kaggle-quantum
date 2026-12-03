# Deep audit — TECHNICAL CAPABILITY gaps that block a breakthrough

2026-12-03. Scope: concrete code / tools / algorithms / data we hold or lack. All facts below
were read off disk this wake; nothing is inferred from memory. Other agents cover pipeline
architecture, literature and decision process.

## Verdict at a glance

| gap | what the frontier has that we do not | minimal unblock | buildable in one day? |
|---|---|---|---|
| H79 Q899 parent | two digest-pinned `.kmb` inputs + their `.stages.json` manifests (and the source tree that regenerates them) | obtain `b1b0c8fd…` or `e3301792…` + matching `332d5f97…` / `0f41d71a…` from the public AGY tree (currently 404), then run the already-held rebuild recipe | **NO** — every required input is absent locally and the one external source link 404s |
| H72 hard loaders | a *structured* product-plan search that closes the 5 groups at `82+nP ≤ 239` | one engine combining exact matroid-parity pricing + relation-space/group search + the C-4 emitter, verified on k=0,1,5,7,11 | **NO for a new algorithm**; a one-day *attempt* can be assembled from owned subroutines, but 0/5 closure is measured twice |
| DQI decoder source | a from-source generator for the Q899 dual-moment architecture | same parent inputs as H79; no from-scratch decoder generator for this family is held | **NO** — the only byte-exact generator we own rebuilds the *old* `4b572141` and its inherited stages are opaque |
| verifier harness | one command: arbitrary 18-file tree → honest three-leg official receipt | generic kernel snapshot + push + poll + receipt writer (refactor of the 45 version-specific builders) | **YES, plumbing only (~1 day)** — but it does not create a better tree; it only measures one |

---

## 1. Is the Q899 parent reconstructible from the published source in the archive?

**No — not from the archive, and not from anything else held locally.** The archive is a
*consumer* of the parent, not a producer of it.

### What the recipe actually requires

`work/recon/q899_decoder_finding.md` is correct that source is public, but the precise input
contract is in:

* `/tmp/opencode/pull/jv2/x/dqi_q899_public_logic_20261202/README.md` (lines 11–22)
* `/tmp/opencode/pull/jv2/x/dqi_q899_public_logic_20261202/rebuild_waves.py` (lines 21–44)

`rebuild_waves.py` takes three arguments and pins two of them by SHA-256 (lines 24–31):

```
b1b0c8fdde7ed8b76c75dc57e6c556555e88ed4710c9aa0b440398b944473a99  -> 332d5f97c8c3b0ef5cb6da961d7a0a5446c1944f2fd6a2f9d7c1c3e7789807e6
e3301792e6c5dd1fbb3c6bebfaeed622d3bab0de1f211d29c6b05a0f57a5bedc  -> 0f41d71a9701d71c7e9a95e4f3d5292f4f1311ee02dc5f651ee3f5b7dadfd3d9
```

`parent` = a routed arithmetic `.kmb`; `reference` = a reference-selector `.kmb`. The README
adds: *"Place each KMB beside its matching `.stages.json` manifest"* and *"Rebuild the routed
arithmetic parent and the reference selector with its published source"*, pointing to
`https://github.com/JackTVanDyke/cooperative-quantum-research/tree/4b46518357d21f267af446320e6e9d5a2ab67cd8/research-context/agy/dqi_round4_20261201`.

The receipts make the roles unambiguous:

* `/tmp/opencode/pull/jv2/x/dqi_q899_public_logic_20261202/receipts/waves-cold.json`:
  `circuit_sha256 = 710960df781d936ed4700e894d0a42b0dc438e7714c1ad55d04c4547829ce070`;
  `development.parent_sha256 = e3301792…`, `reference_selector_sha256 = 0f41d71a…`;
  `cold.parent_sha256 = b1b0c8fd…`, `reference_selector_sha256 = 332d5f97…`;
  `candidate_selector_sha256 = a9ffee9c…`; `verifier_sha256 = f14274bc…`.
* `…/receipts/waves-splice.json`: circuit `710960df…` from parent `e3301792…` + reference
  `0f41d71a…`.
* `…/receipts/e330-splice.json` (in `dqi_q899_strata_20261202/`): circuit `e3301792…`,
  1,313,827 common public ops, from parent `b1b0c8fd…` + reference `332d5f97…`.
* `dqi_q899_strata_20261202/README.md` line 3: `e3301792…` is the *released 21-chart Q899*,
  79,803,957 instructions, stock 301,529,473,417.87 default / 301,529,778,338.28 matched,
  with `b1b0c8fd…` as its parent and the 65,511,964-instruction selector `0f41d71a…`.

So there is a two-stage chain: `b1b0c8fd + 332d5f97 -> e3301792` (a complete 301.53B
circuit), then `e3301792 + 0f41d71a -> 710960df` (the two-wave 301.529B candidate). Both
stages need inputs we do not have.

### Exact inventory of the 835-file archive (`/tmp/opencode/pull/jv2/x`, 835 files)

Held and sufficient:

| input | path | note |
|---|---|---|
| selector/consumer logic | `…/dqi_q899_public_logic_20261202/{build_waves.py,compact_prefix.py,boolean.cpp,leaf_scopes.cpp,lower_scopes.py,check_interface.py,rebuild_waves.py}` | byte-pinned in `waves-cold.json` |
| splice tool | `…/dqi_q900_selector33_20261130/{splice_selector.py,fast_exact_distance.{py,cpp}}` | imported by `rebuild_waves.py` line 14/42 |
| frozen A007 planner | `…/dqi_public_selector17_20261129/a007-source.zip` (1,095,920 B), `a007-stages.json`, `build_prefix.py`, `exact_ballot.py` | default `--a007` path, present |
| other generator families | `…/dqi_bm_shears_20261202/{bm_circuit.py,*.zip}`, `…/dqi_quadratic_return_20261202/*`, `…/dqi_rank_three_20261202/*`, `…/dqi_receiver_bridge_20261202/{agy-source.zip,fft-source.zip}`, etc. | build *different*, worse circuits (e.g. Q2267 BM at 4.59e12; `three-cold` Q912 with 2 stock value failures) |
| official runtime | **not in the archive**, but held locally: `work/toolchain/kickmix/kickmix.so` (`c66b3216…`) and `work/toolchain/verifiers/dqi/verify_submission_dqi.py` (`f14274bc…`) — both hash-match the recipe | `PYTHONPATH` setup in `dqi_bm_shears_20261202/README.md` lines 38–63 |
| memory guard | `research/run_limited.sh` not held; local equivalent `harness/run_capped.sh` (systemd user scope, `MemoryMax=CAP`, `MemoryHigh=85%`, swap 1 G) | README asks `VQCC_MEMORY_MAX=5G` for the build and **9G** for the stock verifier (lines 17–22) — exceeds our 3 G cage |

Missing, and there is no substitute:

1. `parent.kmb` with SHA `b1b0c8fd…` **or** `e3301792…`.
2. `reference.kmb` with SHA `332d5f97…` **or** `0f41d71a…`.
3. The matching `.stages.json` manifest beside each.
4. The external source tree that generates them: GitHub commit `4b46518357d21f267af446320e6e9d5a2ab67cd8`, path `research-context/agy/dqi_round4_20261201`.

Measured absence:

* `find … -name '*.kmb' -o -name '*.stages.json'` over the 835-file archive: **0 hits**. No
  `.kmb` is nested in any of the 19 source ZIPs either.
* No file anywhere under `/tmp/opencode` or `work` is named with any of the six digests
  `b1b0c8fd`, `e3301792`, `332d5f97`, `0f41d71a`, `710960df`, `a9ffee9c`. The public-circuit
  cache names files by their own SHA prefix (verified: `141f02ac6963.kmb` hashes to
  `141f02ac69638c78…`), so a missing prefix means a missing file.
* The six digests occur only in jackvd receipts/README/LEDGER/ATTEMPTS text — never as a
  file, never in a manifest, never in `work/sha_tables`, `work/receipts` or `work/harvest`.
* Live check of the recipe's source link (2026-12-03): the repository root
  `https://github.com/JackTVanDyke/cooperative-quantum-research`, the pinned tree at commit
  `4b4651835…`, and a raw file under it all return **HTTP 404**. No local clone of
  `cooperative-quantum-research` exists.
* `agy-source.zip` in `dqi_receiver_bridge_20261202/` (60 files, 451,916 B) is AGY's
  *clean-sheet* lineage (`cs_r10_v1_official_dqi_generator.py`, `cs_arith.py`,
  `cs_inv12_tower.py`, …) — a different construction from the round-4 21-chart generator;
  its tapes (`three-cold` 2dfbf9db…, `journal-cold` 58a9cb22…) fail stock value/phase checks
  and are not digest-pinned parents.

### The syed3000 "1.1 GB DQI generator" and `work/gens/*`, coherently

* The 1.1 GB `syed3000/vqcc-own-circuit-portfolio` (4,088 files) was harvested and measured
  as **reproducible but dominated**: its `dqi_generator` builds a Q889 / D70 tape
  `7cbe8ecf…`, 384,003 static gates, score 336.56e9 — `+18.5 %` worse than ours; its
  chemistry is 4,074 Toffoli/pass vs 3,304. It is a different lineage entirely (not AGY's
  `e330`), so it cannot supply the parent. (`/tmp/opencode/ghstage/recon/harvest_syed3000_portfolio_2026-12-01.md`.)
* **Current state:** the durable copy is gone. `work/harvest/cache/datasets/syed3000__vqcc-own-circuit-portfolio/`
  contains only `.complete`; the three symlinks in `work/gens/syed3000_portfolio_2026-12-01/`
  (`dqi_generator`, `dfthcsos_generator`, `invsqrt_generator`) point to a non-existent `x/`
  subdirectory. `find` for `dqi_generator.zip` / `dfthcsos_generator.zip` across both roots
  returns nothing. The measured rebuild facts survive in the recon note; the source bytes do not.
* Still held: `/tmp/opencode/ghstage/gens/q2026_v154/{dqi_source.tar.gz,chemistry_source.tar.gz,isr_source.tar.gz}`
  and `work/gens/q2026_v154/dqi/repo/src/dqi/*` (v150, tape `4426ca10…`) — another DQI
  lineage, not a Q899 parent generator.

**Conclusion for gap 1.** The Q899 parent is *not* reconstructible from what we hold. The
minimal unblock is the two digest-pinned `.kmb` inputs with their manifests, or the public
AGY round-4 source tree. Neither is present and the only pointer 404s. A one-day build is
impossible until the inputs are recovered; once they are, the rebuild itself is mechanical
(hours under the 5 G guard), but the stock-verifier step needs 9 G and therefore the in-kernel
moat-lab path (see gap 4).

---

## 2. What chemistry synthesis algorithms do we actually own?

### Inventory (measured file counts)

| location | `.py` files | role |
|---|---:|---|
| `work/tools/chem_*.py` (+ `extract_gp334_loaders.py`) | 138 | campaign analysis, plan solvers, drivers |
| `work/gens/q2026_v154/chemistry/repo/.cache/public_thembones_31679_2026-11-20/gen/chem/tools/` | 150 | ThemBones Apache-2.0 303-file toolkit + all campaign experiment copies C2/C3/C4/Rxx/Txx |
| `work/gens/leotang09_t7421_generators_2026-11-25/chem/` | 4 | `tb_loaders.py` (recompile), `qsearch.py`, `fit.py`, `cfit.py` (analyse/search) |

### Classification by capability

**A. Can EMIT a circuit (`.kmx`/`.kmb`/op list), with exact wire checks:**

* `…/gen/chem/tools/chem_c4_build.py` — the **production C-4 engine**: "Close a wired
  loader with chosen generic groups planned from plan files and the rest by the production
  engine (designer R59's TieKill over builder C2's placed-kill engine with the C-4 closure),
  then emit with C2's `emit_c4` (68-AND cache, every wire checked on every address)". Imports
  `chem_loaders_core`, `chem_ld2_e19kill`, `r59_chem_groups_tie`.
* `work/tools/chem_loader_synth.py` — end-to-end driver for *any* β=7 table: C-4 build →
  `.kmx`→`.kmb` → official `recover_words_from_circuits` round-trip. This is the exact tool
  that produced the 05:1x H72 result.
* `…/gen/chem/tools/chem_own_engine.py`, `chem_ld2_engine.py` — **matroid-parity product
  engines**: exact pair count `rank(Y)/2` (Lovász, GF(2^12) one-sided error), relation-space
  search (`level_up`, `trial`, `swap2`), bordered-matrix single-relation pricing, Walsh–
  Hadamard opening histograms. Reaches 216 products on the public words; 95 relations (215
  products) "was not reached".
* `…/gen/chem/tools/chem_ld2_e17gc4.py`, `chem_ld2_c4.py`, `chem_c3_emit68.py`,
  `chem_c3_chainasm.py`, `r58_chem_kept_emit*.py`, `r62_chem_bilin_emit2.py`,
  `chem_loaders_compile.py`, `chem_own_compile.py`, `chem_own_entry.py` — emitters /
  compiled-loader libraries of the earlier designs (C2/C3/Rxx).
* `work/tools/chem_plan.py`, `chem_emit.py`, `chem_loader_plan.py` — decode and re-emit
  **goodpjw2008's static plans** (82 cached ANDs + products + linear rest). `chem_loader_plan.py`
  also carries the 15 published plans and a sliding-window compiler. These emit only from a
  *given* plan.
* `work/gens/leotang09…/chem/tb_loaders.py` — re-compile ANGLE_k loaders with the ThemBones
  engine.
* `work/gens/q2026_v154/chemistry/repo/experiments/chemistry/iterations/766_chem_757_exact/package/build.py`
  — full from-table generator for the 15 loaders + `submission.npz` (ThemBones 757 exact;
  ~28 min on 16 cores, 1.1 GB scratch). Its output is 4,074 Toffoli/pass, dominated.

**B. Can SOLVE / search plans (but do not by themselves emit a verified circuit):**

* `work/tools/chem_solve.py` — bilinear-rank solver for the 99-slot feature scheme.
* `work/tools/chem_cover.py`, `chem_cover2.py`, `chem_h48.py`, `chem_greedy.py`, `chem_mitm.py`,
  `chem_fast.py`, `chem_fixed.py`, `chem_pair.py`, `chem_plant.py`, `chem_trivial.py` —
  product-cover / factor-cover / meet-in-the-middle searches in the quotient `V/F`.
* `…/gen/chem/tools/chem_c4_hyp.py`, `chem_c4_ns.py`, `chem_c4_g0plans.py`, `chem_c4_pair.py`
  — **exact 6-output-group search**: enumerate every hyperplane of the group's `W`-perp,
  price by Lovász matroid parity, keep plans at 38 products non-silent on a chosen kill
  coordinate, pair disjoint output subsets. These are *group planners*, not full loaders.
* `…/gen/chem/tools/chem_c4_cubic.py` — rank-additive cubic block: 2 Toffolis implement a
  rank-6 mixed correction; `C4_CUBIC=<group>` hooks into `chem_c4_build.py`.
* `chem_ld2_e22tie.py`, `r59_chem_groups_tie.py`, `chem_ld2_bsearch.py`, `chem_ld2_prot.py` —
  column ties / basis search / protected relations.

**C. Analyse only (no circuit emission):**

The remaining bulk: `chem_anf.py`, `chem_deg2.py`, `chem_bankrank.py`, `chem_colrank.py`,
`chem_dim.py`, `chem_dim2.py`, `chem_rank*.py`, `chem_qspan.py`, `chem_pstruct.py`,
`chem_prof.py`, `chem_oldload.py`, `chem_c4_dump.py`, `chem_c4_flips.py`, all `chem_dbg*`,
all `chem_own2_*`, `chem_rk7_*`, `chem_t10_*`, `chem_wr7_*`, `chem_lens_*`, `chem_factor_*`
(table fitting/refit), `work/gens/leotang09…/chem/{qsearch,fit,cfit}.py`, etc.

### Could any owned engine beat C-4 on the five hard groups?

**Measured answer: no engine we own closes them; this needs a genuinely new *search policy*,
not a new compiler backend.** Evidence:

* The cheapest discriminating test is closed: `work/recon/h72_engine_new_words_2026-12-03.md`
  — `chem_loader_synth.py` on the v161 table, 600 tries/loader, production C-4
  (`CHEM_BROT=7 CHEM_HB=77`, plan `6,6,7:1:0:0,6:1:3:1`): **0/5** hard loaders close;
  the ten cheap ones come out 225–232 vs shipped 199–205. The same failure on the old table
  was 0/5 at 4,000 tries × 2 seeds.
* Structural shortcuts are closed with numbers: H77 adjacent-group direction transfer
  **0/310** on our own decomposition (`areebbb_group_product_share_h77_2026-12-02.md`);
  H76 zero-amplitude words **0/17,066**; rank C=45 infeasible on the old words; weight refit
  a KKT point there.
* The algebraic lower bounds are far below the shipped counts but are **not constructive**:
  `chem_dim2.py` gives `nP ≥ ceil(S/2)` and `chem_loader_rank_bound.py` gives
  `nP ≥ Σ_o rank(r_o)/4`; the pre-registered floor is `nP ≥ 39` (`ceil(77/2)`), while the
  hard loaders ship at 239–245 CCX = `82 + (157…163)` products and the cheap siblings at
  199–205 = `82 + (117…123)`. `RESEARCH_STATE.md:1360–1365` records why naive search cannot
  cross this: the product variety has dimension ≈198 inside a 1,232-dimensional function
  space, so a random product lands in the 30-dimensional target subspace with probability
  ≈`2^-905`. A *structured* search is required.
* The one thing the frontier has that we demonstrably lack is an emitter+planner that
  produces `nP ≤ 157` for k=0,1,5,7,11. Our owned inventory contains every *ingredient*
  (matroid-parity pricing, exact hyperplane group search, placed kills, C-4 closure, exact
  emitter with per-wire verification), but no driver that combines them into a successful
  whole-loader search. `chem_c4_hyp/ns/g0plans` find 38-product 6-groups; `chem_c4_pair`
  pairs them; `chem_c4_build` closes the remainder — and the composed search still fails
  on exactly the five groups.

**Minimal unblock:** an engine that, for each of k=0,1,5,7,11, returns a verified plan with
`82+nP ≤ 239` (ideally ≤205) and emits through `emit_c4`. **One-day buildability: not for a
new algorithm.** A one-day *attempt* can be assembled by re-driving `chem_c4_g0plans.py` +
`chem_c4_pair.py` on the v161 words (this is the "census product decompositions" cheap test
already queued), but there is no measured reason to expect closure; a genuine improvement in
search policy is a multi-day research item.

---

## 3. What generator/source do we own for the DQI decoder itself?

### The shipped decoder is reassembled, not synthesised

`/tmp/opencode/pull/aaronb/x/tree/dqi.kmb` = `work/trees/v161_aaronflouro_3362172/dqi.kmb`
is 617,641,621 bytes, SHA `4b5721411adc239f61fc11c773a2358b75dfe7cb15586efae4f0459c77d77e52`.

The only complete from-source generator for these exact bytes is:

`work/gens/tonylica_task_generators_2026-11-30/extracted/dqi/`
(`build.py`, `arithmetic.py`, `selector.py`, `selector/{cached_words.json,residual_maps.tsv}`,
`stages.json`, `decoder/*.kmx.xz`, `d16/*.kmx.xz` + wiring JSONs + output TSVs).

Its `README.md` is explicit about what is editable and what is not:

> `selector.py` maps input bits to 4,024 twelve-bit residuals, sorts them … `arithmetic.py`
> synthesises the four D16 substitutions … **The inherited decoder and the instructions around
> the generated products, including measurement and phase handling, are recovered native KMX
> assembly. The upstream optimizer that chose the formulas was not recovered. Use `xz -dc` to
> read a KMX stage or decompress, edit, and recompress it.**

`build.py` pins `kickmix.so` to `c66b3216…`, assembles the `stages.json` order (native stages
+ generated selector/arithmetic), compiles KMX→KMB, and checks the expected digest
`4b572141…`. It claims 1.5 GiB memory and ~2 GB disk. So we can **rebuild the old decoder
byte-for-byte and edit its compiled stages by hand**, but we cannot re-derive or re-optimise
those stages algorithmically.

Other DQI sources held:

* `work/gens/q2026_v154/dqi/repo/src/dqi/*` — v150 lineage, tape `4426ca10…`, extensive
  kernel/phase/cubic rules but a different architecture from both `4b572141` and Q899.
* `/tmp/opencode/pull/jv2/x/dqi_bm_shears_20261202/{bm_circuit.py, *_source.zip}` and
  `…/dqi_quadratic_return_20261202/*` — full cold generators for the dual-moment/BM
  *research* family (Q2267 at 4.59e12, Q912 `2dfbf9db…` with stock failures), all far worse
  than our shipped leg.
* The syed3000 D70 generator source is **gone** (broken symlinks; gap 1 above).

### Concrete path from what we hold to a synthesizable circuit

1. **Old decoder, byte-exact:** `PYTHONPATH=work/toolchain/kickmix work/toolchain/venv/bin/python
   work/gens/tonylica_task_generators_2026-11-30/extracted/dqi/build.py <out>.kmb` →
   `4b572141…`. Stage-level edits are possible by decompressing a `.kmx.xz`, but this is text
   surgery on recovered assembly, not synthesis from a high-level description.
2. **Q899 two-wave decoder:** the only recipe is the jackvd archive's
   `rebuild_waves.py`, and its two inputs are exactly the missing artifacts of gap 1. It is a
   *splice* tool: it does not generate the arithmetic parent; it verifies its digest and
   composes `build_waves.py` output (fresh A007 planner, which we have) with that parent via
   `dqi_q900_selector33_20261130/splice_selector.py` at the 80M-instruction cap. With no
   parent, there is no synthesizable Q899 circuit anywhere in our tree.
3. **No third path:** no owned generator emits the AGY round-4 21-chart arithmetic from
   scratch; the GitHub tree that could is 404 (gap 1).

**Minimal unblock:** the `b1b0c8fd…`/`e3301792…` parent `.kmb` and its
`332d5f97…`/`0f41d71a…` reference selector (gap 1, identical requirement). **One-day
buildability: no.** Once the inputs exist, the rebuild is a few hours; the honest
verification then needs the in-kernel path below.

---

## 4. Do we have a working official-verifier harness for an arbitrary public 18-file tree?

**No.** We have pieces, but no one-command, default-settings, arbitrary-tree three-leg
receipt producer.

| tool | what it does | why it is not the harness |
|---|---|---|
| `work/l1/score_portfolio.py` (exists; **`work/tools/score_portfolio.py` does not exist**) | Runs all three official verifiers on any 18-file tree, prints `PREDICTED LEADERBOARD SCORE` | Non-receipt settings: invsqrt `--shots-per-x 4` (verifier default **64**), DQI `--max-workers 6` (default **4**); DQI shots 102400/batch 256 do match. No `--salt/--seed`, no gate, no receipt file, no `-RECEIPT-PASS` verdict. It is a predictor, not evidence. |
| `work/tools/build_receipt.py` | Generic two-receipt builder | Runs invsqrt + chemistry locally, but for DQI it *"either reuses an already-written verify log, or carries over the official receipt of a BYTE-IDENTICAL file from an earlier tree (the DQI leg exceeds the local memory cage)"*. Cannot produce an honest DQI receipt for new bytes. |
| `work/receipts/V159_RECEIPT.json`, `V160_RECEIPT.json` | Measured evidence of the cage | Note verbatim: a local DQI re-run at batch 16 / 1 worker "exceeds the local 3 GB memory cage and was killed by the cage". Current DQI verifier default is 4 workers; the Q899 README asks for **9 G** for the stock panel. |
| `work/tools/harvest_moat_receipt.py` | Polls `badboyhalo1801/moat-lab`, copies `V<NN>_RECEIPT.json` | Requires a *specific, already-pushed* kernel version; no tree staging or generic builder. |
| `work/tools/build_moat_v*.py` (**45** version-specific files) | Build+push a kernel that runs the three unmodified verifiers on a snapshot dataset | Each hard-codes the SHA table, dataset slug (`qcc-release-vNNN`), the three expected costs and a prose rationale (e.g. `build_moat_v157.py` lines 45–80). Not parameterised by an arbitrary tree. |
| `harness/moat_daemon.sh` | Forever-daemon, ≤8 pushes/day, watches kernels, harvests | Orchestrates the version-specific builders; needs a matching builder per tree. |
| `harness/submit_gate.sh` | Mechanical gate | Checks the exact 18-file SHA table + a `*-RECEIPT-PASS` verdict and rebuilds a fresh zip. **Never runs a verifier.** It is the last step, not the receipt producer. |
| `work/tools/build_gp334_chem.py` | Builds *goodpjw2008's* chemistry leg and runs the official `dfthcsos/verify.py` on it | Single leg, single release; hard-coded `ROOT`, `OUR_TREE=v160_yalickj_inv`, control leg. |

**Minimal unblock:** one parameterised builder that (a) takes any tree + 18-file SHA table,
(b) stages the exact bytes into a Kaggle dataset, (c) pushes a generic moat-lab notebook that
runs the three *unmodified* verifiers at official defaults, (d) polls/harvests, (e) writes a
receipt with `shas_ok` + `RECEIPT-PASS`, and (f) hands it to `submit_gate.sh`.

**One-day buildability: yes — plumbing only.** It is a refactor of
`build_moat_v157.py`'s CELL template (replace hard-coded `SHA_TABLE`/dataset slug/expected
scores with arguments) plus a thin wrapper over `harvest_moat_receipt.py`. Note this does
**not** create a better tree; it only measures one you already hold. It also cannot replace
the institutional rule that a DQI member enters a tree only with an in-kernel receipt; the
kernel run (minutes–tens of minutes) and Kaggle credentials remain in the loop. Raising the
local cage to ≥9 G would allow direct local verification of a Q899-class tape but would not
satisfy that rule.

---

## What the frontier has that we do not — compressed

1. **The parent artifacts and their source tree** (H79): we hold the entire reconstructing
   *consumer* (compactor, splicer, planner, receipts, official runtime) and none of the two
   digest-pinned inputs. This is a data-availability gap, not an algorithmic one, and the
   only pointer to the data 404s.
2. **A structured chemistry product search** (H72): we own a large, verified emitter stack
   and exact pricing primitives but no search policy that finds a legal ≤239-CCX plan for
   k=0,1,5,7,11. Two independent runs (v160 at 4,000×2 seeds, v161 at 600) both give 0/5.
3. **An algorithmically editable Q899 decoder** (H79/H decoder): our byte-exact DQI generator
   is a re-assembler over recovered native KMX stages; the jackvd Q899 source is a splicer
   over a missing parent. No from-scratch decoder synthesis in the Q899 family is held.
4. **A generic three-leg receipt producer**: our verifier harness is a predictor plus 45
   hand-written per-version kernel builders plus a hash gate. The missing capability is
   parameterisation, not verification correctness.

# RECON: invsqrt 37q phase-correction provenance & local rebuildability

Date: 2026-11-28  ·  Scope: bounded recon (maoxin123 + evgendvorkin kernels, work/gens inventory, local rebuild proof)
Scratch used: `/tmp/opencode/recon_invsqrt2/` (pulled notebooks, proba-2 source, byte-exact rebuild)

## FINAL ANSWER (read this first)

**YES — we can rebuild a 37-qubit invsqrt locally and try a different/cheaper phase correction.**
It was *actually executed* during this recon and reproduced the public frontier file **byte-for-byte**:

```
built  /tmp/opencode/recon_invsqrt2/ps/inv_three.kmb
sha256 b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b   (= public frontier, 37 q, 36,785 ops)
```

Exact path (all commands verified working on this machine):

```bash
# 0) tools already present locally
#    kickmix engine : /home/bandoc/Downloads/opencode/work/toolchain/kickmix/kickmix.so   (sha c66b3216..., needs CPython 3.13)
#    python 3.13+numpy: /home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python   (numpy 2.5.4)
#    official verifier: /home/bandoc/Downloads/opencode/work/toolchain/verifiers/invsqrt/verify_submission_invsqrt.py (sha ddef520d...)
# 1) get maoxin's 37q SOURCE bytes (only embedded in the notebook, see Q1)
cd /tmp/opencode/recon_invsqrt2
python3 - <<'EOF'
import json,base64,lzma,re
nb=json.load(open('maoxin/qcc-33-287-37-qubit-invsqrt-at-60-774.ipynb'))
src=''.join(nb['cells'][5]['source'])
blob=re.search(r'"blob":\s*"([^"]+)"',src).group(1)
open('inv.75e43352.kmb','wb').write(lzma.decompress(base64.b64decode(blob)))
EOF
sha256sum inv.75e43352.kmb     # 75e43352b4cd54be129ed9da9ca8fe68feb7f54da0c2cead086e9b237148f228  (322,321 bytes, 37 q)

# 2) fetch the phase-synthesis SOURCE (linked dataset of evgendvorkin's kernel)
kaggle datasets download evgendvorkin/proba-2 \
  -f "SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_emit.py" -p ps --unzip
kaggle datasets download evgendvorkin/proba-2 \
  -f "SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_three_candidate.json" -p ps --unzip
kaggle datasets download evgendvorkin/proba-2 \
  -f "SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/tools/vqcc-tools-main/scripts/qhdl_bitsim.py" -p ps --unzip
#    (also t_three.py = the SEARCH, t_three_check.py / t_full_check.py / t_native.py / t_official.py = validators)

# 3) kmb -> kmx text
cd ps && cp ../inv.75e43352.kmb inv.kmb
PYTHONPATH=/home/bandoc/Downloads/opencode/work/toolchain/kickmix \
 /home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python -c \
 "import kickmix;from pathlib import Path;Path('inv.kmx').write_text(str(kickmix.Circuit.from_file('inv.kmb')))"

# 4) re-emit the phase-corrected circuit from the published certificate
PYTHONPATH=/home/bandoc/Downloads/opencode/work/toolchain/kickmix \
 /home/bandoc/Downloads/opencode/work/toolchain/venv/bin/python t_emit.py
sha256sum inv_three.kmb        # b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b  ✅ REPRODUCED

# 5) try a DIFFERENT / cheaper correction: edit the certificate (t_three_candidate.json) or the
#    search (t_three.py), then re-emit and validate
PYTHONPATH=... python t_three.py 29000     # search; public certificate used end=29000 (start=28294, anchor=28357)
python t_three_check.py                    # full legal domain (3,133,452 rows) equivalence, zero + 3 random outcome models
python t_full_check.py ; python t_native.py
PYTHONPATH=/home/bandoc/Downloads/opencode/work/toolchain/verifiers/invsqrt:. python t_official.py  # official verifier, 1 shot/input
```

**Caveat (important for prize sizing).** The phase correction itself is already *published and consumed*
by the current frontier (that is what `b08370f2` is). Its value is 60,773.961706171795 → 60,769.332836079
(cost saving **4.62887**, ≈ +0.0009 leaderboard points). The leader's implied gap
(34.77295 ⇒ invsqrt ≈ 53,297) is **not** a phase-correction gap: it is **one fewer qubit**
(36 q instead of 37 q, ≈ +0.305 points). No local source and no public file we found is 36 q
(see §Q4). So the phase-rewrite path is *reproducible* but low value; the 36-qubit prize needs a
different architecture (recompute-and-release an intermediate value), and the ingredient for
re-deriving maoxin's 37 q circuit **from first principles** (its generator + the 33 fitted rotations)
is **not on Kaggle** — it lives only in maoxin123's Google-Drive notebook
`https://drive.google.com/file/d/13CIbubH-9Vnk_8teLbSj9K84-RQdEv8B/view` (referenced by evgen's V86 cell 46
as `invsqrt_notebook`).

---

## Q1 — maoxin123/qcc-33-287-37-qubit-invsqrt-at-60-774 : where is the 37q circuit BUILT?

Pulled with:
`/home/bandoc/Downloads/opencode/qaenv/bin/kaggle kernels pull maoxin123/qcc-33-287-37-qubit-invsqrt-at-60-774 -p /tmp/opencode/recon_invsqrt2/maoxin`
→ `/tmp/opencode/recon_invsqrt2/maoxin/qcc-33-287-37-qubit-invsqrt-at-60-774.ipynb` (44,309 bytes, 10 cells).

**Answer: NO cell builds it. The 37-qubit circuit is only shipped as embedded (lzma+base64) bytes.**
Cell inventory: 0 md, 1 code, 2 md, 3 code (PINNED sha table), 4 md, **5 code (the invsqrt bytes)**, 6 md,
7 code (official verifier run), 8 md, 9 code (score + zip).

Cell 5 — **first ~40 lines** (the whole cell is only 7 lines; line 3 is a single ~33 KB base64 string):

```python
1  # invsqrt 75e43352 (ours, 37 qubits), embedded as lzma + base64.
2  import lzma
3  INV = {"sha": "75e43352b4cd54be129ed9da9ca8fe68feb7f54da0c2cead086e9b237148f228", "blob": "/Td6WFoAAATm1rRGAgAhARwAAAAQz1jM5OsQYD1dAGuUFO1rh1tkn3DoZkrrbJggQtsO6l9paWauclDKTCTDxA8gcoJ/NvFZtJSiMaFq03YqT3da1zAifuum2ltMY8QfXQsypdDyZIARhTPnHP0nXPfbFdZqAE/AILg9bM6sseDMWp+SRRovByovcV3vISqy7qsKvYNNJAeh06coAM7evxFQMUAWTAc0VC2D+zOE5RmghbtDSU3pwSWJEeIHMpnDP+zOPw34RGOIaNh4IMvWs8gknqxlpRFKRlz9G/w0h9JBwHXAIbMwIObF2d3qaUGj7FZPOtxNMnAtcwS8PJ42E6DzZwzZK8EmoJvED3yKMI6SAkXS9fG0q7nPg9NVIP+MCy3Zs/40QlDQq8osirSDo4klI9Rfe9S1il+CqZ5+D6KkXohi..."}
4  data = lzma.decompress(base64.b64decode(INV['blob']))
5  assert hashlib.sha256(data).hexdigest() == INV['sha']
6  (SUB / 'invsqrt.kmb').write_bytes(data)
7  print('invsqrt.kmb', INV['sha'][:12], len(data), 'bytes')
```

Content checklist for that cell (and the whole notebook):

| Item asked for | Present? | Evidence |
|---|---|---|
| generator script (python/C) | **NO** | no `.py`/`.c` source, no `kickmix` import, no gate-emission code anywhere in the 10 cells |
| "phase correction" / "b2190" construction | **NO** | `b2190`, `b2190`, `phase correction` do not occur in any cell source; the 4 conditional T's on `b2190` live *inside* the opaque `.kmb` |
| set of rotation angles | **NO** (not as source) | the 33 fitted rotations are only inside the binary `.kmb`; no numeric angle table in the notebook |
| search over T-gate counts | **NO** | no T-count search, no GF(2)/mod-4 code, no certificate JSON |
| only base64 bytes | **YES** | cell 5 = lzma+base64 blob of `75e43352` (322,321 bytes) |

Kernel metadata (`kaggle kernels pull -m` → `/tmp/opencode/recon_invsqrt2/maoxin_meta/kernel-metadata.json`):

```json
"dataset_sources": [],
"kernel_sources": ["cosmorin/qcc-33-10020-tie-portfolio-reproduction",
                    "goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-29012"],
"competition_sources": ["google-verifiable-quantum-circuit-compilation"]
```

So: **no linked dataset, no generator source**; the upstream "source" is the Google-Drive notebook
`13CIbubH-9Vnk_8teLbSj9K84-RQdEv8B` (cited by evgen V86 as `invsqrt_notebook`).
The bytes *are* recoverable locally (verified: extracting cell 5's blob yields sha `75e43352…`, 37 qubits,
36,684 ops after parsing).

## Q2 — evgendvorkin/google-quantum-ai-deep-eda-with-analogies : where is `b08370f2` produced?

Pulled versions 68, 81, 85, 86 (+ latest = 86):
`/tmp/opencode/recon_invsqrt2/evgen_v{68,81,85,86}/google-quantum-ai-deep-eda-with-analogies.ipynb`

| script version | notebook `version_label` | invsqrt.kmb pinned in `metadata.qcc_source` | note |
|---|---|---|---|
| 68 | – | (cell 49) `bb676b95f94c923cc5482f6cd8d457ab5ff3e8180c8f7cfd2c9678335d0ba56b` | varianceofx's three-T-phase compiler lineage (cost 60,927.55) |
| 81 | V81 | `6b59214530108d8c49c648f96c53b963d9b8477f8813db1edcf478bf45f6cf03` | "unchanged V80 (prvsiyan/alexchilton lineage)" |
| 85 | V85 | `75e43352b4cd54be129ed9da9ca8fe68feb7f54da0c2cead086e9b237148f228` | maoxin's file, unrewritten |
| **86 (latest)** | V85 | **`b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b`** | ← the public frontier file |

**Mechanism of production (not in the notebook!):** the notebook's **cell 46** only *assembles and pins*
the file; it does not compute it.

```python
# /tmp/opencode/recon_invsqrt2/evgen_v86/...ipynb, cell 46 (lines 6-57)
DATASET_CANDIDATES = [Path('/kaggle/input/proba-2'), Path('/kaggle/input/datasets/evgendvorkin/proba-2')]
SOURCE = DATASET / 'SOL_Quantum_Circuit_Atlas_submission (5)'
EXPECTED_SHA = {..., 'invsqrt.kmb': 'b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b'}
assert len(EXPECTED_SHA) == 18
... assert sha256(SOURCE/key) == expected ...  # 18/18 PASS
```

and the *evidence* for the rewrite is a literal dict in the same cell (lines 187-338):

```python
'invsqrt_phase_synthesis': {'own_method': 'Temporal mod-4 phase synthesis: replace four '
                                           'conditional T gates with three and Clifford '
                                           'corrections; exact paired resource reduction.',
  'invsqrt_before': {'status':'PASS','score':60773.961706171795,'toffoli_equivalent':1642.5395055722106,
                     'toffoli_count':1405.3724773827714,'t_count':3.0016735536398835,'rotation_count':33.0,
                     'num_qubits':37,'reaction_depth':2030,'num_ops':36684,'verified_shots':3133452,
                     'worst_error_over_tolerance':0.9989875177643798,'worst_x':426,
                     'circuit_sha256':'75e43352b4cd54be129ed9da9ca8fe68feb7f54da0c2cead086e9b237148f228'},
  'invsqrt_after':  {'status':'PASS','score':60769.332836079,'toffoli_equivalent':1642.414400975108,
                     'toffoli_count':1405.3724773827714,'t_count':2.5012551652299124,'rotation_count':33.0,
                     'num_qubits':37,'reaction_depth':2030,'num_ops':36785,'verified_shots':3133452,
                     'circuit_sha256':'b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b'},
  'invsqrt_saving': 4.628870092798024,
  'native_paired_samples': [{'seed':42,'shots':4096,'phase_equal':True,
                             'T_like_before':12060,'T_like_after':10069,
                             'Toffoli_before':5756079,'Toffoli_after':5756079,
                             'arbitrary_rotations_before':135168,'arbitrary_rotations_after':135168}, ...],
  'changed_members_vs_v85': ['invsqrt.kmb']}
```

**The actual "four T → three T + Cliffords" code** lives in the *linked dataset*
`evgendvorkin/proba-2` → `SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/`:

* `t_three.py` — the **search**. Lifts GF(2) parity dependencies to arithmetic mod 4, builds the column
  space `V` from snapshotted wire values (bitset simulator `qhdl_bitsim.py`), computes the **target**
  phase `T = (x&y)^(x&z)^(y&z)` over `q18,q24,q22` under condition `b2190`, reduces it modulo the existing
  Clifford module (`odd`/`even` pivot ranks, `residue()`), and searches for **one controlled-S column**
  whose residue equals the target. Hard-coded window: `start=28294; anchor=28357; end=int(sys.argv[1])`
  (public certificate used `end=29000`); seeds `[7,101,12345]`; writes `t_three.json` and
  `t_three_candidate.json`.
* `t_three_candidate.json` — the **certificate** (published in the dataset):
  `product = [28353, 18, 24]` (op index 28353, control q18, target q24) and **246 corrections**
  `[op_index, a, c, u]` (95 single-qubit, 151 CZ pairs; op indices 28294…28977).
* `t_emit.py` — the **surgery** (exact code):

```python
ops,head,xq,nq=b.load('inv.kmx'); j=json.load(open('t_three_candidate.json')); ins={}; cond=' if b2190'
def add(i,line): ins.setdefault(i,[]).append(line+cond)
i,a,c=j['product']
add(i,f'Z_POW q{a} 0.25'); add(i,f'Z_POW q{c} 0.25'); add(i,f'CX q{a} q{c}')
add(i,f'Z_POW q{c} 1.75'); add(i,f'CX q{a} q{c}')
for i,a,c,u in j['corrections']:
  if c!=-1:
    if u&1: add(i,f'CZ q{a} q{c}')
  elif a!=-1:
    if u==2: add(i,f'Z q{a}')
    elif u in (1,3): add(i,f'Z_POW q{a} {u/2}')
  elif u==2: add(i,'NEG')
  elif u in (1,3):
    add(i,f'Z_POW q0 {u/2}'); add(i,'X q0'); add(i,f'Z_POW q0 {u/2}'); add(i,'X q0')
remove={28357,28358,28359,28362}; assert all(ops[i].code==b.C_ZPOW for i in remove)
... write inv_three.kmx -> kickmix -> inv_three.kmb ...
```

* `t_three_check.py` (full legal domain equivalence), `t_full_check.py`, `t_native.py`,
  `t_official.py` (official verifier, `ProblemSpecInvSqrt.for_n_p(10,shots_per_x=1)`, seed 42).

**The affected ops / angles (verified by me in the rebuilt files):**

Original 4 conditional T's in maoxin's `75e43352` (37 q, 36,684 ops) — removed:

```
op 28357   Z_POW q18 0.25  if b2190      (T)
op 28358   Z_POW q24 0.25  if b2190      (T)
op 28359   Z_POW q22 0.25  if b2190      (T)
op 28362   Z_POW q24 1.75  if b2190      (T^-1)
```

Replacement inserted at op 28353 (3 T's + 2 CX = controlled-S on (q18,q24)) — all `if b2190`:

```
Z_POW q18 0.25 ; Z_POW q24 0.25 ; CX q18 q24 ; Z_POW q24 1.75 ; CX q18 q24
```

plus **246 conditional Clifford corrections** (95 single-qubit `Z`/`Z_POW` on 29 distinct qubits
0,1,2,4,5,6,7,8,9,10,11,12,13,14,15,17,18,22,23,24,25,26,27,29,30,31,34,35,36 and 151 distinct `CZ`
pairs) inserted at op indices 28294…28977, each `if b2190`.

Op census before → after (kickmix, local): `Z_POW 45 → 54`, `CZ 1960 → 1962`, `CCX 1947`, `CCZ 34`,
`CSWAP 54`, `HMR 1989`, ops `36,684 → 36,785`, qubits **37 → 37** (unchanged), Toffoli-equivalent
`1642.5395 → 1642.4144`, `t_count 3.0017 → 2.5013`, same 33 rotations, same worst relative error
0.9989875177643798 at x = 426.

## Q3 — linked datasets that contain generator SOURCE?

| notebook | linked dataset | generator source? | files |
|---|---|---|---|
| maoxin123/qcc-33-287-37-qubit-invsqrt-at-60-774 | **none** (`dataset_sources: []`) | **NO** | – |
| evgendvorkin/google-quantum-ai-deep-eda-with-analogies (v86) | **`evgendvorkin/proba-2`** ("SOL \| Quantum Circuit Atlas") | **YES** | see below |

`kaggle datasets files evgendvorkin/proba-2` (40 files; 17 are `.kmb`, 617 MB `dqi.kmb` was **not**
downloaded). Source files present (all fetched locally into `/tmp/opencode/recon_invsqrt2/proba2/`):

```
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/README.md                                     3344
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/chemistry_refit.py                            5209
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/special_check.py                              1869
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/special_group_combine.cpp                     3647
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/special_group_search.cpp                      4260
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/special_group_repair_v2.cpp                   5669
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/angle_benchmarks/group_repair2_6.txt           881
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/angle_benchmarks/group_repair2_9.txt           884
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/angle_benchmarks/special_14_123_6.txt        22536
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/angle_benchmarks/special_14_123_9.txt        22556
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/README.md                     2215
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_three.py                    3849
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_three_candidate.json        4816
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_three_check.py              1418
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_emit.py                     1344
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_full_check.py                842
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_native.py                  1682
SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/t_official.py                 324
SOL_Quantum_Optimizer (1)/.../phase_synthesis/tools/vqcc-tools-main/scripts/qhdl_bitsim.py  13714
SOL_Quantum_Optimizer (1)/.../phase_synthesis/tools/vqcc-tools-main/LICENSE                  11343
SOL_Quantum_Optimizer (1)/.../phase_synthesis/tools/vqcc-tools-main/NOTICE                   1898
SOL_Quantum_Circuit_Atlas_verification (5).json                                            23648
```

There is **no `.sh`** in proba-2 and **no C++ phase-synthesis** (the `.cpp` files are the unrelated
GF(2) chemistry "special group" search). `phase_synthesis/README.md` explicitly states: *"the source
circuit is not bundled"* — you must supply maoxin's `inv.kmb` (75e43352) yourself (we do: from the
notebook bytes).

## Q4 — `work/gens/` inventory (already-harvested invsqrt generator sources)

All paths absolute under `/home/bandoc/Downloads/opencode/work/gens/`.

| directory | lineage | contains | can it rebuild a 37q invsqrt locally? |
|---|---|---|---|
| `v155_isr/isr_source_targz.bin` (2.1 MB gzip tar, 320 entries) | Quantum-2026 **ISR** = ThemBones (Danish Ali) ISR generator forking **Syed Asad Ali v12/v13** invsqrt builder; manwithacat/boristown/jeffemerson/asteriospanoras/hayatohikawa credited | `isr_source/{build.py,BUILD.json,MANIFEST.json,SHA256SUMS,repo/...}`; `repo/experiments/isr/iterations/{758_isr_leader_public,772_isr_769_dial_w8}/public_generator/invsqrt/{cfg,data,prog,src_s18_srcM}` with `invsqrt_fc*.py` generators, `angles.json`, `cfg.json`, `router.json`, `coset23b_full.json`, plus `repo/host_provided/` (kickmix.so, verifiers) | **NO for 37q** — it builds the ISR member `invsqrt.kmb` = `b4ba2126a1ac…` at **40 qubits** ("Toffolis 1,373.625, T 3, 40 qubits", cost ≈ 64,442 per its own SOURCE.txt). Rebuildable in principle (`python -B build.py OUTDIR`, needs py3.13+numpy) but it is a *different, wider* family-C architecture. |
| `tony_invscale/` | **Tony Li** (tonylica) v90 KMX base + Geremie Yeo v50 divider rewrite + Jack (jackvd) v220 carry transplant; local phase repair = 5 conditional CZ | `base_v90.kmx` (277 KB), `build.py`, `divider.py`, `carry.py`, `lend29.py`, `angles.json` (33 z_pow_exponents), README | **NO for 37q** — rebuilds Tony's 32.85306 release: 39 qubits, 24,387 instructions, sha `68eb8c13ebc75c5e443ed5a8c6357c2c77e6676c499ed1324108bf025faf1489`. Command: `PYTHONPATH=<kickmix> python -B build.py OUT`. Locally rebuildable (kickmix present). |
| `vqcc_generator_line_2026-11-23/invsqrt_source/` | **Syed Asad Ali** invsqrt (Apache-2.0), generator tree with 13 patch modules | `src/{patches,tools,agents,work/c10,...}`, `build.sh`, `SHA256SUMS` (831 files) | **NO for 37q** — builds **Q = 46** invsqrt, sha `321aff83636214196daa9cbc9dcc9c5e12a155bcff8d9989e98b8cee40935177`, 1511.5703125 Toffoli-like, 1 T, 33 rotations. Command: `bash build.sh ENGINE_DIR VERIFIERS_DIR OUT_DIR` — **both host dirs already exist locally**: `/home/bandoc/Downloads/opencode/work/toolchain/kickmix` and `/home/bandoc/Downloads/opencode/work/toolchain/verifiers` (hashes match the pinned c66b3216 / ddef520d). |
| `vqcc_generator_line_2026-11-23/{dfthcsos_source,dqi_source}/` | Syed / DF-THC + DQI | compilers, plans, rebuild.py | not invsqrt |
| `q2026_v154/` (1283 files) + `isr_source.tar.gz`/`chemistry_source.tar.gz`/`dqi_source.tar.gz` | same Quantum-2026 family (v154 ISR = same `isr/772_isr_769_dial_w8` candidate, 40 q) | extracted `isr/`, `dqi/`, `chemistry/` trees + host_provided kickmix/verifiers | **NO for 37q** (40 q ISR, same as v155) |
| `schur_2026-11-23/` (152 `.kmb`/`.kmx` + qzips) | curated public circuit candidates (manwithacat/oz882/kirill) | binaries only, **no source** | NO |
| `leotang_t7421_2026-11-23/`, `leotang09_t7421_generators_2026-11-25/` | Leo Tang chemistry | chem/msrc generators | NO (chemistry) |
| `manwithacat_census_2026-11-23/`, `manwithacat_negative_results_2026-11-27/` | manwithacat / vqcc-tools census | ledgers, checks | NO |
| `goodpjw2008_chem_*`, `mizeroluckygall_*`, `bandlapalli_target34_*`, `ghazarosbarseghyan91_*`, `splice_notebook_*`, `arsen123_measurefirst_*`, `orel1986_v23_refit_*` | chemistry / loader / refit lineages | chemistry generators, notebooks | NO (chemistry) |

Also inspected: `/home/bandoc/Downloads/opencode/work/invsqrt/syed_src/` — **the same Syed Asad Ali
Q = 46 generator** (`build.sh`, `src/{patches,tools,agents,work/c10,...}`, 13 patches in
`src/patches/PATCH_ORDER.txt`, exact full-domain prover `tools/prove_any.py`, post pass
`agents/composer/post_inplace.sh` → `relocate_cs2.py`). Same single command:
`bash build.sh ENGINE_DIR VERIFIERS_DIR OUT_DIR` (engine + verifiers present locally). **Q = 46**, not 37.

### Public invsqrt files already on disk (qubit census, computed locally with kickmix)

| file (absolute) | sha256[:16] | qubits | ops |
|---|---|---|---|
| `/home/bandoc/Downloads/opencode/work/trees/v153/invsqrt.kmb` | `b08370f271ba8f17` | **37** | 36,785 |
| `/home/bandoc/Downloads/opencode/work/trees/v151|v152/invsqrt.kmb` | `6b59214530108d8c` | 37 | 60,766 |
| `/home/bandoc/Downloads/opencode/work/trees/v143_three_t_phase|v144…v150/invsqrt.kmb` | `bb676b95f94c923c` | 37 | 60,766 |
| `/home/bandoc/Downloads/opencode/work/trees/v135…v139/invsqrt.kmb` | `d2148a7cd7a4d0a0` | 37 | 60,767 |
| `/home/bandoc/Downloads/opencode/work/trees/v140|v141|v142/invsqrt.kmb` | `52e8d4e6649b30ff` | 37 | 60,768 |
| `/home/bandoc/Downloads/opencode/work/trees/v132_frontier/invsqrt.kmb` | `d0227f3c548ae7f1` | 44 | 20,526 |
| `/home/bandoc/Downloads/opencode/work/invsqrt/files/invsqrt_0af21cb8.kmb` | `0af21cb823328f6d` | 44 | 20,833 |
| `/home/bandoc/Downloads/opencode/work/datasets/ds_live/invsqrt.kmb` | `1c5b1ee282904faf` | 62 | 53,818 |

**There is no 36-qubit invsqrt on disk or in any public file we found.** maoxin's `75e43352` (37 q) is
not on disk but is recoverable from the notebook bytes (see Q1).

### What is missing if you want a *from-first-principles* 37 q regeneration
* maoxin's generator + the 33 fitted rotation angles live only in the Google-Drive notebook
  `13CIbubH-9Vnk_8teLbSj9K84-RQdEv8B` (not on Kaggle; no Kaggle dataset ships it).
* With what we have we can (a) reproduce the exact 37 q file byte-for-byte, (b) re-synthesise *phase*
  corrections on it (exactly as evgendvorkin did), (c) validate against the official verifier locally.
* A **36 q** variant (the leader's) needs a qubit-lifetime/architecture change, not a phase change.
  The nearest local rebuildable family-C generator is the ISR tree (`v155_isr`, `q2026_v154/isr`,
  40 q, own "phase form + affine last DIV2 carry + phase-dial rewrite + angle refit"), and Syyed's
  Q=46 tree — both wider than 37 q; the 37→36 reduction is not implemented anywhere we found.

## Concrete next levers (if the parent session wants to act)

1. **Cheap & safe:** re-run the certified rewrite (done, byte-exact) and re-point the submission at
   `invsqrt.kmb = b08370f2…` if not already done. Marginal value ≈ +0.0009 LB points.
2. **Search for a *better* phase correction (2 T instead of 3, or fewer Cliffords):** edit
   `t_three.py`'s target/column space (`start`, `anchor`, `end`, the `residue()` test, the `odd`/`even`
   module) or hand-write a new `t_three_candidate.json`; validate with
   `t_three_check.py` (all 3,133,452 legal x, zero + 3 seeded outcome models), `t_full_check.py`,
   `t_native.py`, then `t_official.py` (official verifier, local copy at
   `/home/bandoc/Downloads/opencode/work/toolchain/verifiers/invsqrt/`). Remember the instance-specific
   op indices/qubits must be re-derived for any different circuit.
3. **The real prize (36 q):** needs a new architecture; the ISR family-C generator (40 q, fully
   rebuildable from `work/gens/v155_isr/isr_source_targz.bin`) is the only *local* generator with a
   "phase form + carry + dial rewrite" research trail that could plausibly be re-targeted at 37/36 q.

### Repro/verification artifacts created during this recon (scratch only)
* `/tmp/opencode/recon_invsqrt2/maoxin/…ipynb`, `…/maoxin_meta/kernel-metadata.json`
* `/tmp/opencode/recon_invsqrt2/evgen_v{68,81,85,86}/…ipynb`, `…/evgen_meta/kernel-metadata.json`
* `/tmp/opencode/recon_invsqrt2/proba2/SOL_Quantum_Optimizer (1)/SOL_Quantum_Optimizer/phase_synthesis/*`
* `/tmp/opencode/recon_invsqrt2/inv_75e43352.kmb` (extracted maoxin source, 322,321 B)
* `/tmp/opencode/recon_invsqrt2/ps/{inv.kmb,inv.kmx,inv_three.kmx,inv_three.kmb}` →
  `inv_three.kmb` sha256 `b08370f271ba8f17457f4704cd46d8f9a71310a094af8bb0ee16a62b01f0e48b` ✅

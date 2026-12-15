# PROBE: local run of the kalidenaiarys v10 DQI window-rewrite pipeline
2026-12-14 · probe step 1 of `work/ACTIVE_BUILD.md` · research-only (no trees/sha_tables/receipts/harness touched)

## Verdict: **BUILD-VIABLE**

The complete pipeline runs locally inside the 3 GB cage and **byte-exactly reproduces the
frontier DQI `de246c` from the pinned input `d856de9b` in 8–9 s wall time** (twice, deterministic).
Every pipeline stage except the full `DV.verify` is local-cheap; variant generation is ~5 s per WIDTHS point.

## (a) Input bytes — location and sha

| what | value |
|---|---|
| required input | `stage/dqi.kmb`, sha256 `d856de9bbe021afad4a9f86698dc5966fcc1d2de575bd5933ee51a8bf1222f01`, 1,014,611,760 B, 132,046,295 ops |
| found at | **`abhirupdas10/33-62524-lb-vqcc` kernel output** (`kaggle kernels output`, global identity) → `submission.zip` (151,345,315 B, sha256 `faeb4c5d8741ef06f75a94edc9ca6d664209f4b059f6925b272b6a4f2be4ac06`, output mtime 2026-12-08 07:54 UTC); member `dqi.kmb` hashes to the exact pin |
| local caches checked first | `work/trees/v163,v164` + aaronflouro bundle = `4b572141` (wrong); `work/datasets/ds_live/dqi.kmb.xz` = `f277b054` (stale v95 portfolio); `work/harvest/cache/datasets/` has no prvsiyan/ozertuu copy; v171 tree pruned |
| dataset traps (recorded so nobody re-steps on them) | `ozertuu/quantum-sim-linalg-cache` **refreshed 2026-12-14 02:25 UTC — now ships `de246c` itself** (its `dqi.kmb` hashes `de246c6a…`); `prvsiyan/vqcc-frontier-components` (2026-12-13 20:18) carries only `dqi_de246c6a` + `invsqrt_316ef8cf` + `chem_b7a04382`. LIT_CACHE row 94's "ozertuu ships d856de9b" is STALE. `manwithacat/vqcc-apache-public-circuits` is sha-addressed (`circuits/<task>/<12hex>/…`) but `circuits/dqi/d856de9bbe02/dqi.kmb` direct fetch failed — only chemistry dirs seen on page 1; not needed |
| refetch (≈20 s) | `kaggle kernels output abhirupdas10/33-62524-lb-vqcc -p /tmp/opencode/kal_in && unzip /tmp/opencode/kal_in/submission.zip dqi.kmb -d /tmp/opencode/kal_in` |

## (b) Does the pipeline run locally? YES — with one exception that was always moat-lab-only

Runnable script: **`work/recon/probe_dqi_rewrite_run.py`** (the extracted cell + fixes; Apache-2.0
credits of the original kept in the header). Fixes vs `kal_cell7_dqi_rewrite.py`: added the
missing `import hashlib, numpy, os` + `stage` binding (they lived in earlier notebook cells).

- modules resolve with `PYTHONPATH=$PWD/work/toolchain/kickmix:$PWD/work/toolchain/verifiers`
  (`import kickmix as km` ← `kickmix.so`; `from dqi import verify_submission_dqi as DV` ←
  `work/toolchain/verifiers/dqi/verify_submission_dqi.py`), python = `work/toolchain/venv/bin/python`.
- **Not attempted locally (unchanged invariant):** `DV.verify(cc, …, 102400 shots)` on the 132M-op
  decoder — exceeds the 3 GB cage; official receipts stay moat-lab/in-kernel. The byte-sha
  equality check is the local reproduction gate and it is decisive.

## (c) Measured numbers (both runs inside `harness/run_capped.sh 3G`, exit 0, no OOM)

| stage | run 1 (cold) | run 2 (warm, +KAL_ORACLE=1) |
|---|---|---|
| input sha pass | 2.2 s | 2.1 s |
| packet_index | ~0.0 s | ~0.0 s |
| checkpoint scan (132,046,295 ops) | 0.7 s = **199 Mops/s** | 0.4 s = **329 Mops/s** |
| 4 window edits + 1 GB splice write + sha | 3.1 s | 4.5 s |
| **end-to-end wall** | **8.2 s** | **9.2 s** |
| output | `de246c6aac93e971d46258b0a556933ad56beb9ef889d8310aa628b28a2ac470` — **REPRODUCED: True** (−486 ops, −38 triples, exactly the published deltas) | same, True |
| `check_oracle(20)` (2^20-input kickmix sim of the synthesized oracle) | — | 1,048,576 inputs in **0.1 s = 8.67M shots/s** |

Projection: a 3–5-variant WIDTHS sweep (build + oracle gate each) is **< 1 min local compute**.
No run needed >25 min; throughput is ~10^4× above need.

## (d) BUILD-VIABLE — with the economics caveat the build must carry

1. Pipeline: fully local, deterministic, byte-exact. BUILD-VIABLE on capability.
2. New widths: `PLANS = {20: [8]}` must be extended for any width ≠ 20 in the phase-test
   positions (e.g. `(20,20,13,13)` needs a `PLANS[13]`); `check_oracle` validates each new plan
   in ~0.1 s locally — synthesize plan → oracle-check → splice → sha. Prefix position accepts n ∈ [12,16] as-is.
3. **Economics (pre-registered bar, ACTIVE_BUILD step 3):** variants inherit `d856de9b`'s base
   (307.62e9, 2 value errors at default salt). Adoption needs zero-fail cost < 305,005,106,792.09
   (45782483's) AND ≥5/8 salts clean AND 0/0 errors at default salt. Pipeline viability ≠ that bar;
   the 8-salt screen (one kernel, `qcc-salt-screen-1` pattern) decides. `de246c` itself is 2/8 salts.
4. Frontier intel gathered en route: our banked v182 portfolio (de246c + 316ef8cf + b7a04382)
   is now fully public as single files on `prvsiyan/vqcc-frontier-components` (2026-12-13) and
   `ozertuu/quantum-sim-linalg-cache` updated its dqi to de246c on 2026-12-14 02:25 UTC.

Scratch: input zip kept at `/tmp/opencode/kal_in/submission.zip` (volatile; refetch above if gone).

## H-SYN-2612.200-5714 probe addendum (2026-12-15 04:0x) — window-resynthesis sub-lane KILLED
Probe (work/recon/window_probe.py): e24f98be has 175 H-runs >=20 (candidate windows);
window 0 (ops[83913091:83917091]) = 3,995 CX + 5 CCX over **608 touched wires**. The window's
linear reversible map, resynthesized by Gaussian elimination, needs **17,738 CNOTs = 4.44x
WORSE** than the raw 3,995 — the Aldemir-lineage CNOT blocks are already sparse and
Steiner-optimized (6.57 CNOTs/wire; a naive GE destroys the sparsity). The Toffoli-dense
windows (66 CCX) are the parity structures already exploited by the lineage's own rewrites.
KILL: CNOT resynthesis cannot beat the frontier windows; the phase-check plan space is
exhausted (22 compositions, 3 feasible, all built). The DQI ticket lane now depends on NEW
lineage drops (Aldemir/kalidenaiarys), not on our resynthesis.

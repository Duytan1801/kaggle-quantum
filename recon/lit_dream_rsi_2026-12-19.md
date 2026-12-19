# 2609.14858v2 — Dream-RSI: implementation in our harness (user request 2026-12-19)

## Paper numbers (verbatim from HTML)
- Harness optimization §4.4: seed harness (Terminus-Kira) 0.7247 -> **0.8090** TB2.1
  (89 tasks x 2 runs); Claude Code 0.75, Meta-Harness 0.79, TK 0.72 in the same setting.
- Kernel engineering §4.1: VGG16 2.43x and LayerNorm 1.79x fewer generations at
  comparable performance; ConvDiv 2.09x and ConvMax 1.44x higher performance at
  comparable budget; surpasses PACEvolve.
- Algorithm engineering §4.3: 317 vs 550 discovery-agent calls (Gemini-3.1-Pro),
  avg runtime 3587.1 -> 2931.0 ms; ~162x fewer calls than SimpleTES's 51,200.
- Replay objective Eq. (1): V_i = (1/B_i) sum_j (a_j - a_{j-1})(B_i - n_j)
  - lambda * mean_rho(k_i,rho^{m,star} / n_i,rho^m), with rho in
  {0, .25, .5, .75, 1}; nondominated quality-cost frontier (n_j, a_j).
- All-history replay 1.90 vs current-history-only 1.59 (ConvDiv Table 2).
- Explicit prompt-level semantic guidance lowers final performance for both
  methods; replay beats mere guidance.

## Our port (differences are deliberate)
1. `work/evo/evo.sqlite3`: 6,392 candidates, 9,073 evaluations, but parent_id is
   NULL for ALL rows — the realized history is a flat attempt pool, not an
   explicit tree. Replay world = per-leg attempt chain in recorded id order
   (the paper's recorded parent-child traversal).
2. Our leg scores are COSTS (GM uses REF/cost; lower = better). Quality is
   normalized as (worst - cost)/(worst - best), clipped [0,1] per world, so
   higher quality = cheaper circuit — sign-adapted to the paper's convention.
3. Cost n = revealed candidates (agent-call proxy), B = nodes in world.
   rho scales the replay round budget; lambda = 0.1 default (configurable).
4. Policy candidates are deterministic mutations of the deployed policy
   (6 orderings x bias/batch/stop variants), current always included => V never
   decreases by construction. No LLM call needed for policy improvement.

## Harness changes
- NEW `harness/dream_rsi.py`: builds replay worlds from the evo DB (read-only,
  sqlite URI mode=ro), scores policies by Eq. (1), writes
  `work/recon/dream_rsi.md`, `work/evo/replay_worlds.json`; with `--apply`
  deploys `work/evo/replay_policy.json` + appends `replay_history.jsonl`.
- `work/tools/evo_worker.py::claim()`: reads the deployed policy's `order` key
  and maps it to SQL; any missing/malformed file falls back to the historical
  source-intake-first FIFO (fail-safe). `batch`/`stagnation` are replay-only.
- `harness/campaign_wake.sh`: Stage 0.74d runs `dream_rsi.py --apply` each wake
  (timeout 300 s, non-fatal).
- First run: 3 worlds, 12 policies, deployed V=+0.907514, best V=+0.933309
  (order=source_first, stagnation=3); deployed order unchanged => no worker
  behaviour change, only the replay-level stop rule improved.

## Verification performed
- py_compile of dream_rsi.py / evo_worker.py; bash -n campaign_wake.sh.
- Dry run produced digest; --apply wrote policy v1 + history line.
- Corrupt policy JSON -> replay_order() returns source_first (fail-safe OK).
- best_first policy -> SQL `score IS NULL, score ASC, id` (lowest cost first in
  our cost-as-score convention); claim() unit test on temp DB picked cost 50000
  over 60000.

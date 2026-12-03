# How other projects structure looped research — and the three mechanisms we lacked

2026-12-03. Sources fetched directly, not summarised:
**`karpathy/autoresearch`** (README + `program.md`, ~101k stars / 13.8k forks) and
**The AI Scientist-v2** (**arXiv:2504.08066**, Yamada et al. — the system that produced
the first entirely AI-generated peer-review-accepted workshop paper), read via the
arxiv MCP; α-evolve-shaped loops and Solon cross-checked via langsearch.
`harness/research_daemon.py` was extended in response.

## The two reference structures

### autoresearch — "one file, one metric, one budget"

Three files only: a **read-only** `prepare.py` (constants + immutable eval), a
**single mutable** `train.py`, and `program.md` (the agent's instructions — *the human
evolves this, not the Python*). The loop is verbatim: baseline first → hack one idea
into `train.py` → `git commit` → run with `> run.log` (never flood the agent's
context) → `grep` the single metric → append `commit / metric / memory / status /
description` to `results.tsv` → **if the metric improved keep the commit, else
`git reset`** → `LOOP FOREVER`.

Three design choices carry it: **one mutable file** (diffs reviewable), a **fixed
5-minute wall-clock budget** (all experiments comparable; ~12/hour, ~100 overnight),
and **ONE metric** (`val_bpb`, lower better, computed by the read-only harness) so
keep/discard is a single comparison. Crashes are logged and skipped. A **simplicity
criterion** decides ties. And: "NEVER STOP … the loop runs until the human
interrupts you, period."

### The AI Scientist-v2 — "novelty check in the loop, stages, tree search"

Its five relevant mechanisms (read from §3.1, §3.2.1, §3.2.2):

1. **Literature inside idea generation.** v2's idea phase "engages in more open-ended
   thinking about potential research directions … akin to formulating a research
   abstract" and **queries the literature (Semantic Scholar) *during* idea formulation
   to assess novelty and identify prior work** — "so ideas are grounded in the existing
   scientific landscape **from the outset**, rather than relying solely on post-hoc
   checks." This is the anti-rediscovery mechanism, expressed at the right place.
2. **A 4-stage experiment progress manager** (preliminary investigation → hyperparameter
   tuning → research agenda execution → ablations) with **explicit stopping criteria**
   per stage, the best node selected and **carried forward** to seed the next stage,
   checkpoints at each stage, and **replications** of the best experiments for statistics.
3. **Agentic tree search** replacing v1's linear chain: each node = {script, plan,
   error trace, runtime, metrics, LLM feedback, figures, VLM feedback, status
   (buggy/non-buggy)}. Nodes expand **in parallel**; with a predefined probability a
   **buggy node is chosen so errors get debugged** rather than abandoned; best-first
   selection over non-buggy nodes; plus **hyperparameter nodes, replication nodes and
   aggregation nodes**.
4. **Structured outputs** — every experiment saves metrics to numpy files, so plotting
   and review read a stable schema instead of parsing logs.
5. **An LLM/VLM evaluator** after each stage, selecting the best node on articulated
   criteria (not the last node, not the reddest).

## What we had, and what this wake installed

| mechanism (source) | we lacked | installed now |
|---|---|---|
| novelty check **inside** idea generation (v2 §3.1) | needs were derived from the queue but searched blind against what we already know | `novelty()` in `research_daemon.py` — containment-scored check of (a) prior answers, (b) `LIT_CACHE.md` verdict rows, (c) release/topic/need verdict queues. A concept ≥0.6 covered by an answered row is written as **ALREADY CLOSED IN THE LEDGER** and **no search runs**. Verified: "a DQI circuit that passes 8 salts" → cites the alexchilton 8-salt verdict; "find any published decoder circuit under 900 qubits with fewer than 316k Toffoli" → **reused** (no re-search). |
| paraphrase-safe dedupe (both) | exact-hash dedupe only: a re-phrased need re-ran the same search | `concepts()` normalises numbers (`316k`→`316000`) and collapses synonyms (below/under/fewer→`lt`, decoder→`circuit`, synthesise/rebuild/reconstruct→`build`); threshold 0.28 on Jaccard. Unit test **4/4** correct. |
| mutable single file + fixed budget + one metric (autoresearch) | ~45 hand-authored `build_moat_vNNN.py`; no per-experiment metric | `work/ACTIVE_BUILD.md` now carries the H72 contract: **one mutable file** `work/tools/hard_loader_search.py`, **30-min fixed budget**, **one metric** (checked Toffoli on k=0, target ≤239), keep/discard in `work/evo/results.tsv`. |
| keep/discard loop (autoresearch) | manual: measure → write a note → next wake decides again | `qcc-evo@.service` (240 min, `--reclaim 240`, restart-safe) + `work/tools/evo_intake.py` turning verdicts into `PROPOSED` candidates; **330 inserted, idempotent**. A wiring bug was fixed: `--reclaim` returns early inside `evo_worker.main()`, so it must be `ExecStartPre`. |
| **call the module** (autoresearch's "execute the code immediately") | a finding was a path in a recon note | `call_module()` in the daemon actually invokes each pulled module's `--help`, records rc + **missing imports**, and captures `arithmetic, full_decoder, verifiers` as exact build targets. |
| 4-stage progress manager + replications (v2 §3.2.1) | no stage gates; a build outliving a turn was lost | `work/ACTIVE_BUILD.md` as the single durable lane resumed before any queue; `work/evo/runs/supervisor.json` heartbeat; `work/tools/receipt_from_tree.py` for the honest three-leg receipt (chemistry 24.3 s, invsqrt 353.3 s PASS measured this wake). |
| tree search over experiments (v2 §3.2.2) | strictly linear: one build at a time | `evo_engine`'s islands + status ladder; parallel expansion is the remaining gap (evo worker is single-threaded per leg). |

## The two things still open, honestly

1. **The expensive metric.** autoresearch's metric is a 5-minute training run; our
   H72 metric is a 1,219-address both-directions check (cheap) but a *submission*
   metric is a 102,400-shot DQI run (~2 h). The 30-minute budget and the ≤239 threshold
   are therefore per-stage, and the GM stays reserved for candidates that win.
2. **Novelty from literature, not just our own queues.** The gate now consults
   `LIT_CACHE.md`, so a concept we already closed is never re-searched. It does **not**
   yet query arXiv/Semantic Scholar *during idea generation* the way v2 does — that
   requires the arXiv channel (`arxiv.search_papers` + `get_abstract`) inside
   `research_daemon.py`, which is the next increment, not a claim made here.

## Verification this wake

* novelty unit tests: paraphrase → `reused`; answered concept → `closed` with the
  ledger row cited; genuinely new → `novel`.
* `research_daemon.py` cycle #2 ran: 12 needs, 0 fresh (all deduped), no redundant
  searches — the digest says so explicitly.
* evo worker live: claimed candidate #6, status RUNNING.
* receipt harness on the v161 tree: chemistry PASS 24.3 s, invsqrt PASS 353.3 s.
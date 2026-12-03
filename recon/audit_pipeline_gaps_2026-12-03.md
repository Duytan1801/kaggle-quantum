# Deep audit — pipeline architecture gaps (2026-12-03)

**Mandate:** what is *structurally* missing from the wake pipeline that prevents a
mechanism breakthrough? Architecture / sensors / automation only. Capability,
literature and decision-process gaps are out of scope (other agents cover them).

**Method:** bounded reads of every file named in the mandate, plus targeted
verification of what is actually wired (grep for `evo_*` in `harness/` → zero
hits; `systemctl --user list-timers` → only `campaign-wake.timer` and
`watchpub.timer`; live process list at 12:47 UTC; file mtimes and tails of the
digest files). All state was read from disk; no other file was edited.

---

## 0. Executive verdict

The wake pipeline is **excellent at producing files and poor at closing loops**.
It has five public sensors, four durable queues, a restart-safe evolutionary
population store and a real two-receipt gate — but **no stage connects them**.
A mechanism can be *found* (`PULLABLE.tsv`, `mcp_topics.md`, `NEEDS_DONE.tsv`)
and can be *built* (`work/evo/evo_worker.py`), but nothing carries a finding
into a build lane, nothing keeps a multi-hour build alive across wakes, and
nothing drives arbitrary public bytes through the verifier→receipt→submit
chain. Three of the sensors are wired with **inverted or freshness-blind
contracts**, so a live search failure is either mislabelled or presented as
yesterday's digest.

The two highest-leverage blockers are **G1 (no discovery→lane adapter)** and
**G2 (no persistent build lifecycle)**. Fix those two and a discovered generator
can become a measured variant within the campaign; without them, every
"adopted-knowledge" verdict is a terminal state.

---

## 1. The five known failure classes — are they actually closed?

| failure class (from `RESEARCH_DOCTRINE.md:161-168`) | sensor exists | invoked by wake | failure legible to the agent | status |
|---|---|---|---|---|
| dead arXiv transport | `mcp_search.py:151-167` + `lit_sources` fallback (`62-70`, `255-259`) | yes, via `mcp_pulse.py:121-129` | yes — `src` column in per-query census (`347-352`) | **closed** |
| silent `need_search` fallback | `need_search.py:148-171` + re-exec shim `86-97` | yes, Stage 0.7 `campaign_wake.sh:125-133` | **NO** — rc contract inverted (G3) | **still broken** |
| blind ledger dedupe | `mcp_search.py:76-109` (§2/§3 excluded) | yes | yes | **closed** |
| unpolled forum | `topics_search.py`, Stage 0.6 `campaign_wake.sh:240-247` | yes | yes — `ERROR` written to `OUT` (`129-135`) | **closed** |
| unmirrored whitelist | `gh_sync.sh:44-63` (glob, not whitelist) | agent-invoked only (`CONTINUE_PROMPT.md:176`) | **NO** — new queues/evo store omitted (G6) | **partially reopened** |

Two further classes are **new** and not yet in the doctrine: sensor freshness
measured from a log's mtime rather than from a successful poll (G4), and a
non-fast-forward race in the GitHub mirror (G6).

---

## 2. Ranked gaps (highest leverage first)

### G1 — No discovery→build-lane adapter. A found mechanism dies as "adopted-knowledge". **BLOCKS BREAKTHROUGH**

**Evidence**

* `work/evo/README.md:18-25` describes the intended loop and the persistent
  population store (`evo.sqlite3`, WAL); `evo_worker.py:47-66` claims
  `PROPOSED` candidates, `:69-77` reclaims stale ones, `:102-169` runs them.
* `grep -R 'evo_worker|evo_engine|evo_mutate|work/evo' harness/` → **zero hits**.
  `CONTINUE_PROMPT.md` → **zero hits**. `work/evo/population.json`,
  `configs/v001..v015`, `generations/gen001.json`, `patches/*` exist — they are
  agent-authored artifacts, never pipeline-triggered.
* The verdict queues have no consumer: `ADOPTED.tsv` (2191 rows),
  `TOPICS_ADOPTED.tsv` (175), `NEEDS_DONE.tsv` (3), `LIT_CACHE.md` verdict
  rows. `auto_adjudicate.py` (`work/tools/auto_adjudicate.py:1-20`) writes a
  verdict and *stops*; it never emits a candidate. The only wrapper that calls
  it is `harness/adj_slices.sh:18`, which the wake never calls.
* `RESEARCH_DOCTRINE.md:22-26` explicitly promises "build lane becomes an
  evolutionary search over generator variants" and "programs database" — it
  is doctrine, not code.

**Why it blocks:** a released generator, a forum mechanism with numbers, or a
blocked-need search hit can only ever be recorded as prose. The step "turn the
finding into `PROPOSED` rows with provenance and let the evaluator measure it"
does not exist, so no new mechanism can ever reach the scoreboard without a
human-in-the-loop decision to author a one-off `build_moat_vNNN.py`
(`work/tools/build_moat_v154.py:1-35` is such a hand-authored file; there are
~40 of them).

**Fix design** (consistent with `evo_worker.py`'s claim model)

* New `work/tools/evo_intake.py`:
  * function `intake(since: str) -> list[int]` — reads
    `work/harvest/ADOPTED.tsv`, `TOPICS_ADOPTED.tsv`, `NEEDS_DONE.tsv` and
    `work/LIT_CACHE.md` verdict rows; selects verdicts in
    (`adopted`, `research-ledger`, `answered`) whose note contains a git/ref or
    generator path; dedupes on the queue row's ref via a `provenance` table in
    `evo.sqlite3`; calls `evo_engine` `insert(candidate, status='PROPOSED',
    leg=..., source_ref=...)`; returns new candidate ids.
  * contract: idempotent (same ref never re-inserted); a row that fails to map
    to a knob diff in `work/evo/knobs/isr.json` is recorded as
    `status='NEEDS_SPEC'`, never silently dropped.
* New wake stage 0.8 in `harness/campaign_wake.sh` (after Stage 0.7, before
  Stage 1): `timeout 120 "$PY" work/tools/evo_intake.py --since 24h >>"$LOG"`,
  best-effort, logs `intake=<n> new candidates`.
* Extend `harness/CONTINUE_PROMPT.md` step 4: "CONFIRMED → promote to a build
  lane" becomes a mechanical call (`evo_intake.py --ref <ref>`), not prose.

---

### G2 — A multi-hour BUILD cannot survive a wake; there is no resume / notification hook. **BLOCKS BREAKTHROUGH**

**Evidence**

* `CONTINUE_PROMPT.md:179` / `RESEARCH_DOCTRINE.md:30-33` say `BUILD ≤ 1 day`,
  but `campaign_wake.sh:42` caps one attempt at `WAKE_TIMEOUT=5400` (1.5 h) and
  the doctrine itself says "checkpoint + resume" (`RESEARCH_DOCTRINE.md:12`)
  without an implementation.
* The only durable, restart-safe build machinery is `evo_worker.py` — and it
  is invoked by nothing (G1). Its reclaim path (`evo_worker.py:47-77`) requires
  a *new process* to be launched; no supervisor launches one.
* Long jobs in the log are all agent-authored ad-hoc: `setsid nohup ... &
  (campaign_wake.log:6640, 8050, 10398)` and
  `systemd-run --user --unit=replanstd3/replanc8/dqiscan3 ...`
  (`campaign_wake.log:12080, 12177, 13155, 13474, 13768`). There is no systemd
  unit file for any of them in `~/.config/systemd/user/` (only
  `campaign-wake.service/.timer`, `watchpub.service/.timer`, and
  `soft-earlyoom.service`).
* `harness/wake_agent.sh:1-10` states its contract: "exiting = the harness
  resumes the agent to act, then the agent re-arms this watcher". But
  `campaign_wake.sh` has no consumer for that exit — its only re-entry is the
  2 h timer (`campaign_wake.sh:28`). The watcher writes its PID to
  `/tmp/opencode/harness/wake_agent.pid` (`wake_agent.sh:18-20`) — volatile.
* `/tmp/opencode` is declared volatile (`AGENTS.md`, `CONTINUE_PROMPT.md:122`),
  yet it is where all background job logs and snapshots live
  (`moat_daemon.sh:19-22, 109, 169`).
* `STOP_WAKE` is checked only at wake start (`campaign_wake.sh:59`); a build
  already launched is unaffected.

**Why it blocks:** a CONFIRMED mechanism is worth a SPRINT of days
(`RESEARCH_DOCTRINE.md:32`), but every agent turn is bounded and every session
is fresh (`campaign_wake.sh:24-26`, `RESEARCH_DOCTRINE.md:75-77`). A build that
outlives one turn has to be rediscovered by the next agent from a log in a
volatile directory. No mechanism means no multi-hour search lane, so the
campaign can only ever do work that fits inside one turn.

**Fix design**

* New transient unit template `~/.config/systemd/user/qcc-evo@.service`:
  `ExecStart=work/toolchain/venv/bin/python work/tools/evo_worker.py --leg %i
  --minutes 240 --reclaim 240`; `WorkingDirectory=/home/bandoc/Downloads/opencode`;
  logs to `work/evo/runs/` (durable). `--reclaim` is already implemented in
  `evo_worker.py:118-120`.
* New stage 0.8a in `campaign_wake.sh` (guarded by
  `flock -n /tmp/opencode/harness/evo_supervise.lock`):
  `systemctl --user is-active qcc-evo@invsqrt || systemctl --user start qcc-evo@invsqrt`;
  write a durable heart-beat `work/evo/runs/supervisor.json`
  (`unit, started_utc, last_seen_utc, exit_code`) that the wake reads in step 0.
* Completion notification: `evo_worker.py:166-169` already inserts into `runs`;
  add a `work/evo/runs/<unit>.done` marker with the new candidate ids. Wake
  prompt step 1 becomes: "read `work/evo/runs/supervisor.json`; if `.done`
  exists, triage its candidates first" — this replaces the missing
  `wake_agent.sh` resume contract with a file the scheduled wake *does* read.

---

### G3 — The need-sweep exit-code contract is inverted; real sensor output is mislabelled as an outage, and Kaggle hits are never pulled. **HIGH**

**Evidence**

* `need_search.py:517` returns `0 if fresh_total else 1` — rc 1 means "search
  completed, every hit already known", not "search failed"; rc 2 is reserved
  for a sensor failure (docstring `47-48`).
* `need_sweep.py:197-199` passes that rc through; `need_sweep.py:267-282`
  treats **any** nonzero rc as `FAILED`.
* Observed in `work/recon/need_sweep.md` (05:43 UTC): **"0 needs answered · 0
  nothing new · 6 failed"**, while each row's own note says
  `wrote .../need_search_*.md (0 fresh arxiv hits, 15–22 kg datasets)`. Those
  Kaggle datasets were found by a *successful* search and reported as a sensor
  outage.
* `need_sweep.py:182-184` invokes `need_search.py <need> --arxiv --kaggle -n 5`:
  no `--web` (so the open-web channel where generator implementations live is
  never swept) and no `--pull`. With no `--pull`, `need_search.py:493-507`
  never calls `kaggle_pull`/`scan_tree`, so hits carry no `tree=`/`source=`
  tags — the digest cannot distinguish an adoptable 18-file tree from noise.

**Why it blocks:** Stage 0.7 is the only sensor that searches for *what the
model actually needs* (`CONTINUE_PROMPT.md:53-99`). Its digest systematically
cries "sensor outage", training the agent to ignore it, and it cannot tell the
agent that a found release carries source. That directly suppresses G1's input.

**Fix design**

* In `need_search.py`, replace `return 0 if fresh_total else 1` (`517`) with a
  per-channel status contract: write `need_search_<slug>.json`
  `{"arxiv":{"status":"ok|failed","n":…},"web":{…},"kaggle":{…},
  "fresh":…,"pulled":…}`; return 0 iff **no channel failed**, 2 if any did.
  Keep the `.md` for human reading.
* In `need_sweep.py:179-199`, read that JSON instead of rc for `note`/`hits`,
  and branch `answered` / `nothing` / `failed` on channel statuses
  (`needs_queue.py:43` already defines those exact verdict names).
* Change the subprocess call at `need_sweep.py:182-184` to
  `[…, need, '--arxiv', '--web', '--kaggle', '--pull', '-n', '5']`.
* Close the loop: at `need_sweep.py:293`, after writing the digest, call
  `work/tools/needs_queue.py done <need> <verdict> <note>` for each row so the
  queue is actually adjudicated (today `NEEDS.tsv` stays at 6 rows and is
  re-swept forever).

---

### G4 — Sensor health is inferred from a log's mtime, so a failed poll reads as "nothing published". **HIGH**

**Evidence**

* `campaign_wake.sh:148-161`: `radar_age = now - stat -c %Y work/harvest/watch.log`;
  if age ≤ 900 s the wake **skips** its own radar refresh and logs "public
  radar fresh … reusing work/harvest/PENDING.tsv".
* `watch_public.py:152-159` appends to that log on **every** cycle, including
  `EXCEPTION` lines (`:420-422`), and `run_json` returns `[]` after logging
  `POLL-FAILED` (`:162-199`). So the log is always fresh even when every poll
  fails.
* Observed `work/harvest/watch.log`: `2026-12-03 03:56:34`, `04:09:57`,
  `04:23:19`, `04:36:49` — `EXCEPTION: OSError(28, 'No space left on device')`
  four consecutive cycles. Any wake in that window would have called the radar
  "fresh" and shown the agent a stale `PENDING.tsv` (currently **1 row**,
  against 2191 in `ADOPTED.tsv`) with no indication of a dead sensor.
* `PULLABLE.tsv` (109 bytes) and `MANIFEST.tsv` are written only at the end of
  `auto_harvest.run_cycle` (`auto_harvest.py:653`); a 429-blocked or budget-
  exhausted cycle (`609-615`) leaves yesterday's list with no freshness marker.
* `CONTINUE_PROMPT.md:104` says "call `arxiv.check_alerts` yourself if the
  alerts file is stale" — an advisory, not a gate.

**Why it blocks:** this is exactly the failure class the doctrine says costs
days (`RESEARCH_DOCTRINE.md:161-168`). A mechanism published during a sensor
outage is invisible and indistinguishable from a quiet world, so the campaign
cannot even *ask* for the breakthrough.

**Fix design**

* `watch_public.py`: add `HEALTH = H/'watch_health.json'` written by `flush()`
  (`:245-291`): `{"last_success_utc":…, "last_poll_utc":…,
  "failures_in_last_cycle":n, "per_channel_counts":{…}}`. Bump
  `last_success_utc` only when at least one `run_json` returned a non-empty
  JSON list.
* `campaign_wake.sh:148-161`: replace `stat -c %Y watch.log` with
  `python3 -c '...json...'` reading `last_success_utc`; if stale, force
  `--once --fast` **and** append a `FAILED` row to the digest the agent reads
  (`work/recon/mcp_topics.md`-style error header is fine).
* Apply the same pattern to `auto_harvest.py` (`CACHE/health.json`) and
  `mcp_pulse.py` (`mcp_alerts.md` already writes an error object at `:100-104`,
  so only the wake's freshness check needs to consume it).

---

### G5 — Digests are written atomically-at-end with no machine-readable freshness; a killed stage leaves yesterday's file looking current. **MEDIUM-HIGH**

**Evidence**

* `need_sweep.py` writes `need_sweep.md` only at `:256` and `:293` — **after**
  the loop. `campaign_wake.sh:127` caps it at `NEED_SWEEP_TIMEOUT=1800`, while
  the script's own per-need timeout is 300 s (`need_sweep.py:210`) × up to
  `--max-needs 10` (`:209`, wake passes `NEED_MAX` at `campaign_wake.sh:128`) =
  3000 s. If one need stalls, `timeout` kills the process at 1800 s and **no
  digest is written**; the wake log says FAILED but the agent's read set
  (`CONTINUE_PROMPT.md:13`) shows the previous day's digest with an old header.
* Same shape: `mcp_search.py:376-380` writes at end under `timeout 900`
  (`campaign_wake.sh:220`); `auto_harvest.py:653` writes `PULLABLE.tsv` at end
  under `timeout 2400` (`campaign_wake.sh:181`); `topics_search.py:213` writes
  at end.
* Total worst-case pre-turn sensor time:
  1800 + 900 + 2400 + 120 + 900 + 900 = **7020 s (117 min)** — longer than the
  2 h cadence itself (`campaign_wake.sh:28`). The model never gets its turn and
  the next timer tick is silently skipped by the `flock` at `campaign_wake.sh:49`.

**Fix design**

* `harness/digest_gate.py` (new): for each of
  `mcp_search.md / mcp_topics.md / need_sweep.md / mcp_alerts.md /
  cache/PULLABLE.tsv`, read a sidecar `<name>.meta.json`
  `{"generated_utc":…, "rc":…, "channel_failures":[...]}` written by the
  producer via tempfile + `os.replace`; rewrite the human file's header with a
  `FRESH` / `STALE (<age>s)` / `FAILED (rc=…)` banner.
* `campaign_wake.sh`: run `digest_gate.py --max-age 1800` after all sensor
  stages; `CONTINUE_PROMPT.md:11-16` points the agent at the gated files only.
* Lower sensor budgets so the sum is < 60 min: `NEED_SWEEP_TIMEOUT=600`,
  `--max-needs 6`, auto-harvest budget 15 calls, per-need timeout 90 s.

---

### G6 — No lock on `gh_sync.sh` + non-fast-forward push → the 422/502 failures; the mirror also omits the new queues. **MEDIUM-HIGH**

**Evidence**

* `gh_sync.sh:15` uses a **fixed** staging dir `S=/tmp/opencode/ghstage`;
  `:24` does `rm -rf "$S"; mkdir -p …`. Two concurrent runs delete each
  other's staged files. **No `flock` anywhere in the file** (contrast
  `campaign_wake.sh:48-49`, `harvest_queue.py:39-56`, `topics_queue.py:28-38`,
  `auto_harvest.py:570-575`).
* `gh_push.py:126-143` reads the branch ref **once at the start**; `:165-176`
  builds a tree with `base_tree=parents[0]` and PATCHes the ref with
  `force: False`. Two pushes starting from the same parent ⇒ the second gets
  **422 "Update is not a fast-forward"** — the exact observed failure.
* `gh_push.py:45-57` prints the error body and re-raises; **no retry** on 5xx,
  so a transient **502** kills the sync permanently for that wake.
* `gh_sync.sh` is invoked only from `CONTINUE_PROMPT.md:176` (the agent), not
  mechanically at wake end — if the agent turns times out, no sync happens.
* Mirror omissions at `gh_sync.sh:69-74`: only `PENDING.tsv SEEN.tsv
  AUTHORS.txt ADOPTED.tsv watch.log`. Not mirrored: `NEEDS.tsv`,
  `NEEDS_DONE.tsv`, `TOPICS.tsv`, `TOPICS_ADOPTED.tsv`,
  `work/harvest/cache/MANIFEST.tsv`, `PULLABLE.tsv`, `work/evo/evo.sqlite3`,
  `work/evo/configs|generations|patches`, `work/receipts/`. A restart restores
  the *old* whitelist state and loses exactly the queues/evo population that
  G1/G3 depend on — the "unmirrored whitelist" failure reopened.

**Fix design**

* `gh_sync.sh`: `exec 9>/tmp/opencode/harness/gh_sync.lock; flock -n 9 || { log
  "sync already running"; exit 0; }`; `S=$(mktemp -d /tmp/opencode/ghstage.XXXXXX)`
  with a cleanup trap; add the omitted queue paths to the `:69-74` list (plus
  a `work/evo/` copy of `*.sqlite3`, `configs/`, `generations/`, `patches/`,
  and `work/receipts/`).
* `gh_push.py`: in `GH.req`, retry on HTTP 502/503/429 with capped backoff
  (`3` tries); in `main`, re-read `git/ref/heads/{branch}` immediately before
  the PATCH and, on 422 non-fast-forward, rebuild `tree`/`commit` against the
  new parent once. This reuses the existing `sleep_backoff` pattern from
  `campaign_wake.sh:108-113`.
* Add an end-of-wake sync in `campaign_wake.sh` (after `attempt` succeeds at
  `:271`) so a sync is not dependent on the agent remembering step 7.

---

### G7 — No orchestrator turns arbitrary public bytes into an honest receipt / gated tree. **MEDIUM-HIGH**

**Evidence**

* The individual tools exist:
  `auto_harvest.py:347-370` detects an 18-file tree in pulled bytes;
  `work/tools/ds_scan.py` scans a directory;
  `work/tools/build_receipt.py:1-18` is a *generic* receipt builder but only
  runs invsqrt + chemistry locally and **carries DQI from a byte-identical old
  receipt** — it cannot honestly receipt arbitrary new DQI bytes;
  `work/tools/snapshot_dataset.py:1-30` publishes the tree as a Kaggle dataset
  for the in-kernel gate; `work/tools/harvest_moat_receipt.py:37-91` polls and
  harvests the in-kernel receipt; `harness/submit_gate.sh:30-100` enforces the
  sha table + `-RECEIPT-PASS` and rebuilds the zip.
* But `grep` for `build_receipt|submit_gate|harvest_moat|moat-lab|snapshot` in
  `harness/campaign_wake.sh` → **zero hits**. No wake stage and no single
  command chains them.
* Adoption is done by hand-authored per-release files:
  `work/tools/build_moat_v132.py … v158.py` and `build_snapshot_v132..149.py`.
  `work/tools/auto_adjudicate.py:1-20` writes a verdict to `ADOPTED.tsv` and
  never emits a sha table, receipt, snapshot or submission.
* `CONTINUE_PROMPT.md:139-143,160-161` describes the gate as a manual,
  multi-line procedure the agent performs ad hoc.

**Why it blocks:** even when a better public tree is *found and pulled*, there
is no resumable state machine that carries it through three official verifiers.
Every such tree requires a human/agent to author a new script, so adoption is
limited by attention, not by the score.

**Fix design**

* New `harness/adopt_tree.sh <ref> [--label V<n>]` with a durable state machine
  in `work/harvest/ADOPT_QUEUE.tsv` (`ref, stage, label, sha_table, receipt,
  updated`):
  1. `scan` — `ds_scan.py` / `auto_harvest.inspect_tree` → extract the 18 files
     to `work/trees/<label>/`;
  2. `sha` — write `work/sha_tables/sha_table_<label>.txt` (18 entries);
  3. `receipt-local` — `build_receipt.py --tree … --out …
     --dqi-carry-from <matching old receipt>`; if DQI bytes are new, set stage
     `needs-moat` instead of faking a receipt;
  4. `receipt-moat` — `snapshot_dataset.py` → push `moat-lab` →
     `harvest_moat_receipt.py --label …` (reuse its existing polling);
  5. `gate` — `submit_gate.sh <tree> <table> <receipt> <label>` (gate-only);
     submit only on explicit `--submit`.
* Contract: each stage writes its output and advances the row *atomically*
  through `work/tools/harvest_queue.py`-style fcntl lock; a killed stage is
  resumable from the last row; **no stage ever writes a RECEIPT-PASS that it
  did not obtain from a verifier** (preserve `build_receipt.py`'s honesty rule).

---

### G8 — Queue adjudication and locking are inconsistent. **MEDIUM**

**Evidence**

* Locked: `harvest_queue.py:39-56`, `topics_queue.py:28-38`,
  `auto_harvest.py:570-575`.
* Unlocked: `work/tools/needs_queue.py` (no `fcntl` import; `rows()`/`save()`
  at `:46-61`, `done` at `:107-121` do read-modify-write); `watch_public.py`
  (no `fcntl`; `Ledger.flush()` at `:245-291` reads disk then writes merged
  rows). The systemd `watchpub.service` and the wake's `--once --fast` at
  `campaign_wake.sh:156` can overlap ⇒ rows discovered by one are lost by the
  other.
* `auto_adjudicate.py` is never invoked by the wake (`adj_slices.sh:18` only),
  so `PENDING.tsv` adjudication is manual (`CONTINUE_PROMPT.md:141-143`) even
  though a measurement-based adjudicator exists.

**Fix design**

* New `work/tools/queue_lock.py` exposing `locked(path)` context manager;
  replace the three private `_QueueLock` classes and add it to
  `needs_queue.py` and `watch_public.flush()`.
* New wake stage 0.85: `auto_adjudicate.py --budget <n> --slice <i>/<N>` under
  `flock`, writing results only through `harvest_queue.py done` — never by
  hand-editing `PENDING.tsv`.

---

### G9 — Kaggle MCP discovery is requested but never mechanically polled; `_kg_call` is a stub. **LOW-MEDIUM**

**Evidence**

* `need_search.py:280-292`: `_kg_call()` returns `''` for both branches — the
  `KG` tool map at `:110-115` is dead code; Kaggle search is CLI-only
  (`:325-371`).
* `CONTINUE_PROMPT.md:106-108` asks the *agent* to call a Kaggle MCP discovery
  tool, but no stage does. `mcp_auth_refresh.py` is invoked at
  `campaign_wake.sh:197-204` to keep the token alive — the refresh exists but
  the consumer does not.
* `AGENTS.md` calls a Kaggle MCP discovery call a hard requirement of every
  wake; mechanically it is not satisfied.

**Fix design**

* New `harness/kg_mcp_pulse.py` using the same in-process MCP client pattern as
  `need_search.web_search` (`:214-276`) but for `search_notebooks`,
  `search_content`, `get_competition_leaderboard`; write
  `work/recon/kg_mcp.md` with per-tool status and an `ERROR` header on failure
  (same contract as `topics_search.py:129-135`); wire as wake stage 0.55 and
  add the digest to `CONTINUE_PROMPT.md:11-16`.

---

## 3. What exists but is not wired (inventory)

| artifact | role | wired? |
|---|---|---|
| `work/evo/evo.sqlite3` + `evo_worker.py` | persistent build population, restart-safe | **no** (G1/G2) |
| `work/tools/auto_adjudicate.py` | measurement-based public-release verdicts | no (G8) |
| `work/tools/build_receipt.py` | generic local two-leg receipt | no (G7) |
| `work/tools/snapshot_dataset.py` | publish tree for in-kernel gate | no (G7) |
| `work/tools/harvest_moat_receipt.py` | harvest second receipt | no (G7) |
| `harness/wake_agent.sh` | "exiting resumes the agent" poller | no consumer (G2) |
| `harness/moat_daemon.sh` | forever moat-loop daemon (volatile `/tmp`) | not launched by wake (G2) |
| `harness/adj_slices.sh` | parallel adjudication | no (G8) |
| `harness/mcp_auth_refresh.py` | Kaggle MCP token refresh | yes (`:197-204`), but no MCP consumer (G9) |
| `work/harvest/cache/MANIFEST.tsv`, `PULLABLE.tsv` | pulled public bytes inventory | read by agent only; stale on kill (G4/G5) |
| `work/harvest/NEEDS_DONE.tsv`, `TOPICS_ADOPTED.tsv` | verdict ledgers | not mirrored (G6), no lane adapter (G1) |

## 4. Minimal sequence to unblock a breakthrough

1. **G3 + G4** — make the sensors tell the truth (rc contract, health JSON,
   gated freshness). Without this the rest optimises against stale inputs.
2. **G1 + G2** — intake verdicts into `evo.sqlite3` and launch a transient,
   reclaimable worker each wake. This is the actual "mechanism → build" link.
3. **G7** — one resumable `adopt_tree.sh` so public bytes can be measured and
   receipted without hand-authoring a version-specific script.
4. **G6 + G8** — lock and retry the mirror, lock the remaining queues, mirror
   the new ledgers and evo store.
5. **G5 + G9** — freshness banners and the missing Kaggle MCP pulse.

**Verdict:** the pipeline's sensors are mostly present; what is missing is the
*automation between them*. The campaign can discover a mechanism, but cannot
mechanically carry it into a durable, verified build.

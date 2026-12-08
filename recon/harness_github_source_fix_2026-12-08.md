# Root-cause fix: the breakthrough source was in the ledger for a week and never found

Date: 2026-12-08. Trigger: user asked "why didn't we have this research before, fix the harness".

## The measured failure, not a guess

`work/LIT_CACHE.md` row 35 has carried arXiv **2610.22367** (Gu et al., *Discovering
state-of-the-art quantum circuits with large language models*) since **2026-12-01**,
with a detailed verdict listing the residual unpriced mechanisms (conditional
routing factor-2, BM locator solve ~140k Toff, branch-decoded divsteps). Its
verdict was **WATCH** — a status with no intake path. The published circuit and
its **generator, op stream and exact evaluator** have been available the whole
time in `https://github.com/andigu/uncompute` (`tasks/dqi-reed-solomon`), but no
harness sensor searched GitHub source code, and no lab builder could read a
generator repo. The mechanism was therefore a note forever, not a candidate.

Concrete numbers that were one search away the entire time (read from the repo's
own `meta.json` / `circuit.ops.xz` on 2026-12-08):

| quantity | published discovered circuit | Khattar baseline | competition DQI budget |
|---|---:|---:|---:|
| Toffoli | 442,397 | ~5.1e6 | 345,100 |
| qubits | 1,837 | 1,938 | 865 (peak live 900) |
| ops | 460,761 | — | — |

Mechanism: Berlekamp–Massey locator solve + reconstruct-temporaries instead of
storing them + memory sized to actual rather than worst case + a **Pareto family**
of designs trading qubits for gates. This is exactly the Q/T trade in
`work/recon/h_dqi_lowq_design.md`. The bytes are not submit-able on the
competition contract (Q/T over budget), so the gain must be ported, not adopted —
but that is a build decision, and previously the harness could not even make it.

## Fixes landed (all verified this wake)

1. **`harness/need_search.py` — new `--source`/`--github` channel.** Domain-restricted
   langsearch (`includeDomains: ["github.com"]`) + public GitHub repository search
   (token fallback from `~/.config/qcc/gh_token`, never written to the repo). Repos
   are flagged `BUILDER-CANDIDATE`, deduped per owner/repo, file pages collapsed.
   Hardened the langsearch result parser (a parse-error object used to leak string
   keys into callers and abort the channel). Verified:
   * generic need → real repos (ricemath-finite-fields, reed-solomon-c, fec-rs-codec);
   * targeted need → **`andigu/uncompute`** surfaced as BUILDER-CANDIDATE.
2. **`harness/need_sweep.py`** now invokes `need_search.py --source` on every
   registered need and adds a code-shaped phrasing (`<core> generator evaluator
   source code`). Discovery is now a per-wake Stage-0.7 sweep, not a lucky manual query.
3. **`harness/mcp_queries.json`** — two new web queries (`web-source-code-repos`,
   `web-berlekamp-massey-source`) so even wakes with no registered need sweep code.
4. **`work/harvest/NEEDS.tsv`** — two durable needs registered for source repos and
   the Pareto qubit/gate family.
5. **`work/tools/source_adapter.py`** + **`build_source` in `evo_eval.py`** — the
   missing intake path. A discovered repo (local path or GitHub URL, fetched with
   250 MB zip / 600 MB extract caps into `work/harvest/source_cache`) is read for
   its own published metrics and priced into the lab's Q / ops / Toffoli schema.
   Source candidates are `source_only=True`: they stop after the model stage and
   can NEVER reach the official gate or submission — no bytes we did not produce.
   Output lives in `work/evo/source_intake/` so a live worker's `ensure_disk()`
   cannot wipe it mid-download (this race was found and fixed during verification).
6. **`evo_seed.py::source_configs()`** enqueues the curated repo plus up to 4
   strongly-filtered dynamic leads per run; `E.add` dedups on config_hash.
7. **`LIT_CACHE.md` row 35** verdict updated: bytes adoption stays DEAD, mechanism
   is now **ACTIVE** with the repo URL and the lab-priced numbers.

## End-to-end verification (2026-12-08)

```
evo_seed --leg dqi  -> 3 PROPOSED (c2216 andigu/uncompute, c2217, c2218)
evo_eval --id 2216  -> build PASS, static {Q=1837, T=442397, ops=460761},
                       model 1.49e12, semantics PASS, competition_fit=FALSE,
                       mechanism_tags [Berlekamp--Massey, Euclid, ...],
                       source_only=true, no official stage
```

All edited modules pass `py_compile`; `mcp_queries.json` parses (26 arxiv + 4 web).

## What this does NOT claim

This is not a score improvement and not a new submission. The published circuit
is 1.837 q / 442k Toff on a different contract; porting the BM +
reconstruct-temporaries mechanism to our verifier (Q<=865 / T<=345,100) is the
next build decision, now visible and priced instead of invisible. The loop stays
honest: no submission bytes are ever produced from a source candidate.

## Addendum — stale web-index hits (same wake, user-spotted)

The first `--source` run reported `qarena-ai/rslocator` as a BUILDER-CANDIDATE;
a direct GitHub API check returns **404** — langsearch's index caches dead and
renamed repo URLs, so a cached hit is a *lead*, not a repo. Fixed:

* `need_search.py::validate_gh_ref()` checks every source hit against the live
  GitHub API (7-day cache in `work/recon/github_repo_validity.json`), drops 404s,
  and follows renames to the canonical `owner/repo`. Transport errors are kept
  as leads rather than silently deleted.
* `main()` now writes a `*dropped N stale/dead repo hit(s)*` line into the digest.
* `evo_seed.py::source_configs()` reads the same validity ledger and refuses to
  enqueue any ref with `ok=false`.

Verified by re-running the exact need: `qarena-ai/rslocator: HTTP 404` →
"dropped 1 stale/dead repo hit(s) — do NOT enqueue these"; the seeder mentions
it **0** times; two other hits were canonicalised (`igorbz427/reed-solomon` →
`IgorBZ427/Reed-Solomon`). A source candidate now has to be live before it can
be priced.

## Addendum 2 — the "you are idle" defects (2026-12-08 07:0x UTC)

Diagnosed rather than guessed. Three real mechanical causes, all fixed:

1. **False-idle heartbeat.** `lab_heartbeat.py` used `systemctl --user is-active
   qcc-evo@<leg>`. Those are oneshots: inactive the instant a worker finishes,
   so all three legs were reported `active:false` while workers were running.
   Rewritten to measure REAL work (newest `evaluations` row joined by leg, worker
   log mtimes, PROPOSED depth) with a 15-min active window; systemd state kept
   as a diagnostic only. Also fixed a timezone bug found during verification:
   `evo_engine.now()` writes LOCAL naive timestamps, and parsing them as UTC
   made every leg permanently fresh.
2. **Foreground sync wait.** A full `gh_sync.sh` push takes 7-15 min, and wakes
   ended in `sleep 420`/`sleep 480` waiting for it — literal idle time. Added
   `gh_sync.sh --async` (detached push, returns in 0 s) and changed step 7 of
   `CONTINUE_PROMPT.md` to always use it.
3. **Busy-idle queue starvation.** `evo_worker.claim()` was pure FIFO
   (`ORDER BY id`), so newly discovered mechanism candidates sat behind 743
   exhausted invsqrt knob variants. Now `ORDER BY CASE WHEN mechanism=
   'source-intake' THEN 0 ELSE 1 END, id`. Additionally, `source_configs()`
   assigned `leg='all'` to dynamic leads, but workers claim only concrete legs —
   five source candidates could never be claimed. They now get a concrete leg
   (default dqi) and the five already-stranded rows were repaired in the DB.

Verified: heartbeat reports all three legs `active:true / working` from real
artifacts; `gh_sync.sh --async` returns in 0 s; a one-shot dqi worker claimed
c2230 (a source candidate) ahead of all older rows and priced it cleanly.

## Addendum 3 — the last two busy-idle bugs

4. **Backlog cap.** The invsqrt knob lane was closed by 626 probes but the seeder
   emitted 6 more configs every 2 min, building a 743-row FIFO backlog. Added
   `MAX_BACKLOG = 30` per leg in `evo_seed.main()` (NEW-mechanism/source-intake
   candidates exempt), so the lab drains closed knobs and spends its cycles on
   fresh mechanisms instead of grinding known non-gains.
5. **Seeder abort on duplicate name.** `evo_engine.add()` deduped on config_hash
   but not on the UNIQUE(name) column; a re-scan with the same name raised
   `sqlite3.IntegrityError` and aborted the ENTIRE seeder cycle, starving the
   lab. Now a colliding name is disambiguated with the config hash before INSERT.

Verified: `evo_seed --leg all` returns cleanly (`4 PROPOSED, 36 already known`),
invsqrt PROPOSED stayed at 729 (no new knobs), and new source candidates were
enqueued with concrete dqi legs. A one-shot dqi worker claimed a source
candidate ahead of all older rows. With the honest heartbeat, async sync and
mechanism-priority queue, there is no mechanical idle state left: timers fire,
the heartbeat reports real work, new discoveries are priced within one cycle,
and wake turns never block on a push.

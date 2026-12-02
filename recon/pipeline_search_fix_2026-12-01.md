# The pipeline could not search, could not pull, and could not see trees — root causes and fixes (2026-12-01)

**This note is the record of a three-layer failure in the campaign's sensing and
acquisition layer.  Each layer was found by asking "why can't the model find
X?", not by reading the code.**

## Layer 1 — the Kaggle MCP was believed dead, but only HALF of it was

The campaign state recorded: *"Kaggle MCP `get_competition_leaderboard` /
`search_notebooks` → 'Unauthenticated' (use CLI)"*.  That line was read as
"the Kaggle MCP does not work" and it suppressed Kaggle search for every
subsequent wake.

**Measured truth (2026-12-01 11:0x–11:2x, `tools.kaggle.*` in the Code Mode
runtime):**

| tool | before | after |
|---|---|---|
| `search_datasets` | **worked** (public, anonymous) | works |
| `search_content` (Dataset/Kernel/Topic) | **worked** (public, anonymous) | works |
| `list_competition_topics`, `get_forum_topic` | worked | works |
| `search_notebooks` | **Unauthenticated** | **works** |
| `get_competition_leaderboard` | **Unauthenticated** | **works** |

**Root cause (already suspected by `harness/mcp_auth_refresh.py`, now measured):**
the credential is an OAuth access token with a **3 h TTL**
(`expires_in = 10800`) living in opencode's SQLite credential store.  opencode's
own MCP client refreshes it by sending a `scope` parameter; **Kaggle's token
endpoint rejects that field** (`{"error":"invalid_grant","error_description":
"Invalid field 'scope'"}`).  So opencode's refresh always fails, the stored
token silently expires, and every **user-scoped** endpoint answers
`Unauthenticated` — while the **public** endpoints keep answering, because
Kaggle serves them anonymously.  That is why the failure looked like "the MCP
is broken" rather than "the credential expired".

Measured at the time of the fix: the stored token had **−30,592 s (8.5 h) left**.
And `harness/mcp_auth_refresh.py` had **no daemon** — it was only invoked from
`campaign_wake.sh` (once per wake), so between wakes, and during any long
model turn, the token was dead.

**Fixes:**
1. `harness/mcp_auth_refresh.py --daemon --interval 1500` is now RUNNING as a
   background daemon (pid logged in `/tmp/opencode/mcp_auth_daemon.log`).  The
   token is rotated every 25 min, comfortably inside the 3 h TTL.
2. The refresh was run immediately: *"refreshed: new access token valid for
   10800s (old token had -30622s left)"*.  `search_notebooks` and
   `get_competition_leaderboard` immediately began answering.
3. `harness/CONTINUE_PROMPT.md` now carries the **working-tool playbook**, so a
   future wake does not rediscover this by hitting a broken tool first.

**Lesson recorded as a rule:** *a tool answering `Unauthenticated` is a
credential problem, not a capability problem.  Before declaring a sensor dead,
run the PUBLIC endpoint of the same family — `search_datasets` and
`search_content` are public and work with an expired token.*

## Layer 2 — the radar LISTED releases; nothing in the pipeline ever PULLED them

`harness/watch_public.py` polled `kaggle kernels list` / `kaggle datasets list`
and wrote every new ref to `work/harvest/PENDING.tsv`.  **There was no pull
stage.**  Pulling was a manual, ad-hoc, foreground step the wake agent did with
`kaggle kernels pull <ref> -p /tmp/opencode/...` — into volatile scratch, with
no stub resolution and no cache.

**New:** `harness/auto_harvest.py` — the pull stage, wired into
`campaign_wake.sh` as **Stage 0.4**, running before the agent wakes.

* durable cache at `work/harvest/cache/{kernels,datasets}/<owner>__<slug>/`;
* **stub resolution**: a pulled notebook is parsed for `/kaggle/input/<ref>`
  and for `owner/slug` release refs in its credit lines, and each is pulled
  too (bounded BFS, depth 2);
* **ref classification**: a ref found in prose can be a dataset OR a notebook.
  Downloading a notebook ref as a dataset is a guaranteed 403, so each owner is
  classified once (`datasets list --user` + `kernels list --user`, cached) and
  each ref routed to the right puller.  Measured:

  | ref | classified |
  |---|---|
  | `syed3000/vqcc-own-circuit-portfolio` | dataset |
  | `manwithacat/vqcc-apache-public-circuits` | dataset |
  | `b05204047elias/vqcc-33-40-sota-deferred-phase-repair` | **kernel** |
  | `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-40293` | **kernel** |

* **API-call budget** (default 40/cycle) with a durable 429 back-off, because
  the lister was burning ~470 calls per cycle over 235 authors and the log
  shows **22 × "429 Too Many Requests" per 400 log lines** — the listing burn
  was starving the downloads it existed to enable;
* outputs `work/harvest/cache/MANIFEST.tsv` (per-ref facts) and
  `work/harvest/cache/PULLABLE.tsv` (**only** refs that carry a tree or
  generator source) — the actionable list, instead of the raw noisy queue.

## Layer 3 — the scanner was blind to trees shipped as NESTED archives

`work/tools/ds_scan.py` and every scanner written since looked only at the top
level of an extracted dataset.  But Kaggle's 10 MB file limit pushes competitors
to ship the tree inside an archive:

```
sigmaborov/qqcc-frozen-alex-v83-public-baseline/
    baseline-v14.zip.bin      <- 32 MB, actually a zip
        invsqrt.kmb  dqi.kmb  dfthcsos/angle_k_*.kmb  dfthcsos/submission.npz
```

That release was classified **"carries nothing"** and would have been closed
as out of scope.  It carries a **complete, verified 18-file tree**.

**New:** `work/tools/nested_unpack.py` — unpacks every *our-looking* archive
(`.zip`, `.zip.bin`, `.bin`) under a release, recursively (depth 3), and
`scan_tree()` reports the tree after unpacking.  Verified on the release above:
`kmb_count 17`, `carries_tree: true`.

## Layer 4 — the relevance gate matched the whole of Kaggle

`QCC_RE` contained the bare fragment `pec`, which is a substring of **"specs"**,
"specification", "specialists".  Every `*hardware-specs` dataset on Kaggle
therefore passed the gate, entered `PENDING.tsv`, and consumed a wake's
adjudication time.  The queue's top rows on 2026-12-01 were
`NodeBudget LLM VRAM & KV-Cache Hardware Specs`, `Synthetic Phone Inspection
Dataset`, `Santa 2026 Frontier Programs`.

**Fix:** `qcc_relevant()` (tiered: unambiguous CORE tokens; weak generic tokens
require a core token; a NEGATIVE gate overrides) plus `kernel_relevant()`
(kernels keep the permissive rule but have an explicit out-of-scope list).
**Unit-tested: 9/9 correct**, including all three original false positives
(now rejected) and all four true positives (still accepted).  The SAME gate is
now imported by `auto_harvest.py`, so the lister and the puller cannot diverge.

## What the model can now do, on demand, for its OWN needs

**New:** `harness/need_search.py "<a natural-language need>"` — the
model-driven interface.  Given a need in words it:

* searches **arXiv** through the same code path the arXiv MCP exposes
  (re-execing into the `arxiv-mcp-server` interpreter, because
  `arxiv_mcp_server` is importable ONLY there — a silent "0 hits" was
  previously indistinguishable from a completed search);
* searches the **open web** through langsearch;
* searches **Kaggle** on both channels, with the need reduced from a sentence
  to keyword phrases (a raw sentence matches NOTHING in Kaggle's search — this
  alone was why the first Kaggle need-search returned 0 datasets);
* with `--pull`, **downloads each hit and reports whether it carries a tree or
  generator source**;
* de-duplicates against `work/LIT_CACHE.md` and a durable seen-state;
* writes `work/recon/need_search_<slug>.md`.

Measured, live, this wake:

| need | result |
|---|---|
| "berlekamp-massey reversible circuit toffoli gate count" | **5 fresh arXiv hits** with abstracts |
| "who shipped a dqi generator or decoder circuit" | **11 datasets + 6 kernels** |
| "native chemistry 888q source bank" | 3 datasets **pulled and scanned** |

**This is the answer to "why can't the model find things based on its needs":
it COULD, but (a) half the Kaggle MCP looked dead because its token expired and
nothing rotated it, (b) the only arXiv path was a fixed 19-query bank that the
model could not extend in time, and (c) even a successful search ended in a
manually-pulled 2.9 KB notebook whose payload was never followed to the
dataset that actually held it.**

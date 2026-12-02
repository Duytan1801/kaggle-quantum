# The model could not search for what it needed — root cause, fix, proof

2026-12-02 06:0x. This answers the user's question directly: **"fix the pipeline so
the model itself actively searches for papers/research/other people's
kernels/code/solutions — not fixed by some keywords."**

## 1. The root cause was measured, not guessed

`harness/need_search.py` — the tool built for exactly this ("MODEL-DRIVEN search:
'I need X' → searched, pulled, scored", three channels: arXiv, open web, Kaggle) —
was referenced by **nothing**:

```
$ grep -rn "need_search" harness/ . --include=*.sh --include=*.md
harness/need_search.py           <- the tool itself
work/tools/topics_search.py      <- a comment mentioning it
harness/gh_sync.sh               <- a comment mentioning it
work/RESEARCH_STATE.md           <- prose about it
work/LIT_CACHE.md                <- prose about it
work/RESEARCH_DOCTRINE.md        <- prose about it
```

It was **never wired into `harness/campaign_wake.sh`** (only `mcp_pulse.py`,
`mcp_search.py`, `topics_search.py`, `auto_harvest.py`, `watch_public.py`,
`mcp_auth_refresh.py` are) and it had **zero occurrences in
`harness/CONTINUE_PROMPT.md`** — the only instructions the model ever receives.

So the model was never told the interface existed, and no stage ever ran it. Its
only search path was `harness/mcp_queries.json`, a list of hand-written queries,
and the wake prompt's own step 5 told the model to *edit that file and wait for
the next wake* to research a decision it was making right now. **A tool nobody is
told about is not a capability.**

This is the fifth instance of the campaign's characteristic failure class (after
the dead arXiv transport, the silent `need_search` fallback, the blind ledger
dedupe, and the unpolled competition forum): **a sensor that is not run reads
exactly like a world with nothing in it.**

## 2. Two live defects in the tool itself

Both were found by running it, and both are now fixed:

| defect | symptom | fix |
|---|---|---|
| the langsearch channel sent **no `Authorization: Bearer` header** | every open-web call answered `401 Unauthorized`, and `_parse_sse` turned that into `[]` — a silent dead search | `_rpc()` now sends `Authorization: Bearer <key from ~/.config/qcc/langsearch_key>`, exactly as `opencode.json` configures the MCP |
| `clientInfo.version` was the **int `1`** | even with auth, the MCP initialize was rejected: `"expected": "string"` | `clientInfo.version = '1.0.0'` |
| (while in there) the final log line re-ran a **full second Kaggle search** just to count results | a `--web`-only run performed a second, unbounded Kaggle sweep | the count is now taken from the search already performed (`kg_datasets`) |

Verified: with the header and the string version, the initialize returns
`serverInfo langsearch 1.0.0` and `tools/call web_search` returns results.

## 3. What was built

| file | what it is |
|---|---|
| `harness/need_sweep.py` | **NEW — Stage 0.7.** Harvests needs from `work/harvest/NEEDS.tsv` (what the model registers itself) **plus the live `H<nn>` entries of `work/RESEARCH_STATE.md`** (whose "needs X / capability-blocked by X" sentences *are* the search needs), expands each into phrasings, runs `need_search.py` on them, and writes `work/recon/need_sweep.md` — need → what the search found. |
| `work/tools/needs_queue.py` | **NEW.** `add` / `list` / `done` on `work/harvest/NEEDS.tsv`, the same contract as `harvest_queue.py` and `topics_queue.py`, so needs are adjudicated through a tool and never hand-edited. Verdicts: `answered` / `nothing` / `failed` / `withdrawn`. |
| `harness/need_search.py` | the three-channel interface, now actually alive |
| `harness/campaign_wake.sh` | **Stage 0.7** wired in (best-effort: a failure is logged as a FAILED row, never swallowed) |
| `harness/CONTINUE_PROMPT.md` | a new **★ MODEL-DRIVEN SEARCH** section — the missing link. Tells the model to run `need_search.py` **whenever it needs something, in the same turn**, and to register needs in `NEEDS.tsv`. |

## 4. It already paid for itself

The first model-driven run of this session, with no new keyword list anywhere:

```
python3 harness/need_search.py "who published a shorter chemistry loader
      construction for the google verifiable quantum circuit compilation fe moc o"
```

surfaced **`areebbb/qai-trim-the-loader-tune-the-circuit-33-40543`** — a
loader-tuning kernel published 2026-12-01T20:46, aimed at precisely the H72 lane
(chemistry loader CCX reduction, the +0.459 GM lever). It was **not** in the
5-row `work/harvest/PENDING.tsv` and had never been returned by any of the 25
queries in `mcp_queries.json`. A model asking for what it needs found something
the fixed-query pipeline could not.

The first full Stage-0.7 sweep over the three registered needs answered 3/3.

## 5. Reproduction

```bash
# the interface, run by hand, for any need
cd /home/bandoc/Downloads/opencode
python3 harness/need_search.py "<what you are looking for, in plain words>" --arxiv --web --kaggle
python3 harness/need_search.py "<your need>" --pull      # also pull+scan Kaggle hits
python3 harness/need_search.py --mine                    # papers citing our circuit

# register a need so the pipeline sweeps it before every turn
python3 work/tools/needs_queue.py add "<need>" "<which hypothesis needs it>"

# run the stage itself
python3 harness/need_sweep.py --max-needs 10          # full sweep
python3 harness/need_sweep.py --dry-run               # the phrasings it would search
```

Output for a need lands in `work/recon/need_search_<slug>.md`; the ranked digest for
a whole wake lands in `work/recon/need_sweep.md`.

## 6. Known limitation (honest)

The arXiv channel's arXiv-API path is still 403 from this IP, so it falls through
to Crossref/OpenAlex, whose relevance is weak — e.g. the H70 need
("inverse square root generator at ≤34 qubits") returned mostly off-lane classical
fixed-point hardware papers. The **open-web and Kaggle channels are the ones that
return on-lane material**, and the Kaggle channel is where other people's solutions
actually live. The fallback is honest (`NO TRANSPORT returned hits`), not silent,
which is the property that matters: a dead search can no longer masquerade as an
empty world.
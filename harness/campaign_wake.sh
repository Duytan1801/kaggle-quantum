#!/usr/bin/env bash
# campaign_wake.sh — the campaign's wake supervisor.
#
# MODEL CHAIN (handpicked by the user — exactly two models, quality order):
#   A = opencode/hy4-flash-free#high              (primary)
#   B = nvidia/z-ai/glm-5.3-flash#thinking        (on A's quota)
#   B is retried FOREVER on 429/quota until it answers — the campaign must never
#   die because a provider throttled us.
#
#   2026-12-13 B-CHANGE (user request): B was nvidia/stepfun-ai/step-5-preview#max;
#   switched to nvidia/z-ai/glm-5.3-flash#thinking.  The model id itself is
#   "nvidia/z-ai/glm-5.3-flash" (the GLM-5.3-Flash model served by the nvidia
#   provider); "#thinking" is the OpenCode reasoning-effort dial suffix.
#   2026-12-02 B-CHANGE: B was nvidia/minimaxai/minimax-m3.1-flash#thinking until
#   04:58 UTC, then it refused every request (the log's "retry in 120s (forever)"
#   line is that) — minimax-m3.1 is at end-of-life, so the chain had NO live
#   fallback and every wake after 04:58 could only be served by A. Switched to
#   step-5-preview (active, free; effort dial none|minimal|low|medium|high|xhigh|max,
#   pinned to #max per the user) instead of a #thinking suffix.
#
# Design rules (learned from the 2026-11-18 all-day outage):
#   * A quota  → switch to B (once).
#   * B error  → sleep with capped exponential backoff, retry B. NEVER give up,
#                 NEVER busy-loop, NEVER "switch to B" from inside B.
#   * A 429    → retry A with backoff a few times, then fall through to B.
#   * A dead/invalid session → regenerate the session id and retry.
#   * SIGTERM  → exit cleanly (143). A bare cleanup trap would ignore it.
#   * One wake = one agent turn. All state lives on disk; each wake runs in a
#     FRESH session so context never accumulates (Anthropic's scheduled-run
#     guidance).
#
# Cadence: systemd timer campaign-wake.timer fires this every 2 h.
set -u
PROJ=${PROJ:-/home/bandoc/Downloads/opencode}
PROMPT_FILE=${PROMPT_FILE:-$PROJ/harness/CONTINUE_PROMPT.md}
LOG=${LOG:-$PROJ/harness/campaign_wake.log}
LOCK=${LOCK:-/tmp/opencode/harness/campaign_wake.lock}
STOPFILE=${STOPFILE:-$PROJ/harness/STOP_WAKE}
OC=${OC:-/home/bandoc/.opencode/bin/opencode}

MODEL_A=${MODEL_A:-opencode/hy4-flash-free#high}
MODEL_B=${MODEL_B:-nvidia/z-ai/glm-5.3-flash#thinking}
# quota = the provider/account is spent (switch model); 429 = throttled (retry)
QUOTA_RE='usage limit|daily limit|insufficient_quota|quota exceeded|monthly limit|subscription required|end of life|reached its end'
SOFT_RE='HTTP 429|Too Many Requests|429:|rate limit|rate_limit'
WAKE_TIMEOUT=${WAKE_TIMEOUT:-5400}        # wall-clock cap for ONE opencode attempt
RETRY_BASE=${RETRY_BASE:-60}               # first backoff (s)
RETRY_CAP=${RETRY_CAP:-900}                # max backoff (s)
A_429_TRIES=${A_429_TRIES:-3}              # 429s on A before falling through to B

mkdir -p /tmp/opencode/harness
exec 9>"$LOCK"
flock -n 9 || { echo "$(date -u '+%F %T') skip: previous wake still running" >>"$LOG"; exit 0; }

TMP=""
cleanup() { [ -n "$TMP" ] && rm -f "$TMP"; }
trap cleanup EXIT
trap 'cleanup; echo "$(date -u "+%F %T") received SIGTERM — exiting" >>"$LOG"; exit 143' TERM INT

cd "$PROJ"
log() { echo "$(date -u '+%F %T') $*" >>"$LOG"; }

[ -f "$STOPFILE" ] && { log "stop file present — wake skipped"; exit 0; }
[ -f "$PROMPT_FILE" ] || { log "ABORT: prompt missing"; exit 1; }
[ -x "$OC" ] || { log "ABORT: opencode binary missing"; exit 1; }

# Session handling: the wake injects into the ONE canonical campaign session so
# the whole campaign stays in a single, followable thread. Context growth is
# handled by (a) the lean map-style prompt with bounded reads, (b) all state on
# disk, and (c) OpenCode's own automatic compaction — NOT by session rotation.
# If the canonical session is gone, opencode run -s recreates it; we log that
# loudly so the change is never silent.
SESSION=${SESSION:-ses_e40ca51eeffeZH1jOA0zacun2v}

# Health probe BEFORE injecting into the canonical session. A failed attempt
# would otherwise write its error into the canonical session — error spam in the
# thread the user watches, and context pollution. The canary runs on a
# throwaway archived session, so only productive wakes reach the campaign
# session.
canary() {
  local model="$1"
  local f=/tmp/opencode/harness/canary.$$.txt
  timeout "${CANARY_TIMEOUT:-60}" "$OC" run --auto --archived -m "$model" "Reply with exactly: OK" >"$f" 2>&1
  local rc=$?
  if [ "$rc" -eq 0 ] && ! grep -qiE "$SOFT_RE|$QUOTA_RE" "$f"; then
    rm -f "$f"; return 0
  fi
  if grep -qiE "$QUOTA_RE" "$f"; then rm -f "$f"; return 2; fi
  if grep -qiE "$SOFT_RE" "$f"; then rm -f "$f"; return 1; fi
  rm -f "$f"; return 3
}

# attempt <model> → 0 ok, 1 throttle(429), 2 quota, 3 other error
attempt() {
  local model="$1"
  TMP=$(mktemp /tmp/opencode/harness/wake_out.XXXXXX)
  timeout "$WAKE_TIMEOUT" "$OC" run --auto -m "$model" -s "$SESSION" "$(cat "$PROMPT_FILE")" >"$TMP" 2>&1
  local rc=$?
  cat "$TMP" >>"$LOG"
  if [ "$rc" -eq 0 ] && ! grep -qiE "$SOFT_RE|$QUOTA_RE" "$TMP"; then
    rm -f "$TMP"; TMP=""; return 0
  fi
  if grep -qiE "session.*not found|no such session|invalid session" "$TMP"; then
    log "canonical session $SESSION unusable — recreating it (same id)"
    "$OC" session list >/dev/null 2>&1 || true
  fi
  if grep -qiE "$QUOTA_RE" "$TMP"; then rm -f "$TMP"; TMP=""; return 2; fi
  if grep -qiE "$SOFT_RE" "$TMP"; then rm -f "$TMP"; TMP=""; return 1; fi
  rm -f "$TMP"; TMP=""; return 3
}

sleep_backoff() {  # $1 = current backoff → echoes next
  local b=$1
  [ "$b" -lt "$RETRY_BASE" ] && b=$RETRY_BASE
  [ "$b" -gt "$RETRY_CAP" ] && b=$RETRY_CAP
  echo "$b"
}

# ---- Stage 0.7: NEED-DRIVEN SEARCH (the model's own needs, swept for it) -----
# Every other stage searches what the PIPELINE author thought of.  This one
# searches what the MODEL needs: it reads work/harvest/NEEDS.tsv (the needs the
# model registers itself) plus the live H<nn> entries of work/RESEARCH_STATE.md
# (whose "needs X / capability-blocked by X" sentences ARE the search needs),
# expands each into phrasings, runs harness/need_search.py on them, and writes
#   work/recon/need_sweep.md   need -> what the search found
# which the wake prompt tells the model to read FIRST.  A blocked hypothesis can
# therefore be researched in the SAME wake it is found, not the next one.
# Best-effort by contract: a failure is written into the digest as a FAILED row.
if [ -f "$PROJ/harness/need_sweep.py" ]; then
  NEED_START=$(date +%s)
  timeout "${NEED_SWEEP_TIMEOUT:-1800}" python3 "$PROJ/harness/need_sweep.py" \
    --max-needs "${NEED_MAX:-10}" >>"$LOG" 2>&1 \
    || log "need sweep FAILED (rc=$?) — agent can still run need_search.py by hand"
  log "need sweep done in $(( $(date +%s) - NEED_START ))s -> work/recon/need_sweep.md"
else
  log "need sweep skipped (harness/need_sweep.py missing)"
fi

# ---- Stage 0.78: CROSS-PAPER TECHNIQUE SYNTHESIS --------------------------
#   work/recon/technique_cards/*.md  one card per paper: Mechanism / Key numbers /
#                                    Results / Limits / Transfer proposal
#   work/recon/synthesis_queue.md    research questions + pairwise bridges +
#                                    card x lane landings (pre-registered on --apply)
# WHY: the ledger had 129 rows with 67 abstract-only verdicts and ZERO cross-paper
# synthesis; reading the math and bridging mechanisms is now a pipeline stage, not
# a hope. New cards: harness/paper_card.py <arxiv_id> [leg], then fill TODO(agent).
if [ -f "$PROJ/harness/synthesize.py" ]; then
  SYN_START=$(date +%s)
  python3 "$PROJ/harness/synthesize.py" --apply >>"$LOG" 2>&1 \
    && log "synthesis done in $(( $(date +%s) - SYN_START ))s -> work/recon/synthesis_queue.md" \
    || log "synthesis FAILED (see $LOG)"
  python3 "$PROJ/harness/synthesize.py" --coverage >>"$LOG" 2>&1 \
    && log "deep-read coverage -> work/recon/deep_read_backlog.md"
else
  log "synthesis skipped (harness/synthesize.py missing)"
fi

# ---- Stage 0.74b: CROSS-RESOURCE LINK GRAPH + RANKED DEEP-READ QUEUE ----------
# User request 2026-12-17: reading papers is useless unless a claim is linked to
# the component/tree/score/hypothesis it can change. Elicit-style quote-per-claim
# + AI-Co-Scientist-style verification gate, both mechanical and wake-local.
if [ -f "$PROJ/harness/link_graph.py" ]; then
  timeout 300 python3 "$PROJ/harness/link_graph.py" >>"$LOG" 2>&1 \
    && log "link graph -> work/recon/link_graph.{json,md}" \
    || log "link graph FAILED (see $LOG)"
fi
if [ -f "$PROJ/harness/deep_read_queue.py" ]; then
  timeout 300 python3 "$PROJ/harness/deep_read_queue.py" --top 12 >>"$LOG" 2>&1 \
    && log "deep-read queue -> work/recon/deep_read_queue.md" \
    || log "deep-read queue FAILED (see $LOG)"
fi

# ---- Stage 0.74c: FRONTIER CHASE — adopt the highest public score instantly ---
# User request 2026-12-17: never fall behind. When a public kernel claims a
# score above our banked best, pull its output, verify all 3 legs locally, and
# gate+submit the same wake. Fragile draws that fail local verification are
# logged and skipped — only genuinely better static trees get submitted.
if [ -f "$PROJ/harness/frontier_chase.py" ]; then
  FC_START=$(date +%s)
  timeout "${FC_TIMEOUT:-3600}" "$PROJ/work/toolchain/venv/bin/python" \
    "$PROJ/harness/frontier_chase.py" --dry >>"$LOG" 2>&1 \
    && log "frontier chase (dry) done in $(( $(date +%s) - FC_START ))s -> work/recon/frontier_chase.log" \
    || log "frontier chase FAILED (see $LOG)"
fi

# ---- Stage 0.74d: DREAM-RSI REPLAY-BASED EXPLORATION POLICY -------------------
# User request 2026-12-19, ported from Zheng et al. 2609.14858v2: the recorded
# evo discovery history is a replay simulator. Replay candidate policies on it
# (quality-cost hypervolume - parallelism penalty, Eq. 1), and deploy the best
# for the next online rollout. Fail-safe: evo_worker falls back to the original
# source-first FIFO if the policy file is missing/malformed.
if [ -f "$PROJ/harness/dream_rsi.py" ]; then
  DRSI_START=$(date +%s)
  timeout "${DRSI_TIMEOUT:-300}" "$PROJ/work/toolchain/venv/bin/python" \
    "$PROJ/harness/dream_rsi.py" --apply >>"$LOG" 2>&1 \
    && log "dream-rsi replay done in $(( $(date +%s) - DRSI_START ))s -> work/recon/dream_rsi.md; policy -> work/evo/replay_policy.json" \
    || log "dream-rsi replay FAILED (see $LOG) — worker retains prior policy"
fi

# ---- Stage 0.75: DENSE STATE DIGEST + FRESHNESS-AWARE RECON FAN-OUT -----------
# Pattern ported from Mirendil's Lor (https://mirendil.com/lor/): dozens of narrow
# agents in parallel, while a dense operational context tells each one what the
# lab already knows.  Two cheap steps, run EVERY wake before the model is chosen:
#   work/tools/state_digest.py -> work/STATE_DIGEST.md  (best tree, gap, measured
#       closures, open work — the "days of operational history" context)
#   harness/recon_rotate.py    -> work/recon/recon_assignments.json  (the next 3-4
#       STALE recon mandates of the 8-leg pool; fresh ones are skipped so a wake
#       never re-runs logged work — an empty list means "resume the build lane")
if [ -f "$PROJ/work/tools/state_digest.py" ]; then
  timeout 120 python3 "$PROJ/work/tools/state_digest.py" >>"$LOG" 2>&1 \
    || log "state digest FAILED (rc=$?)"
fi
if [ -f "$PROJ/harness/recon_rotate.py" ]; then
  timeout 120 python3 "$PROJ/harness/recon_rotate.py" --n "${RECON_FANOUT:-4}" \
    --stale-hours "${RECON_STALE_HOURS:-12}" >>"$LOG" 2>&1 \
    || log "recon rotation FAILED (rc=$?)"
  log "recon fan-out selected -> work/recon/recon_assignments.json"
fi

# ---- Stage 0.8: discovery -> build-lane adapter + persistent build worker ---
# Architecture audit G1/G2 (work/recon/audit_pipeline_gaps_2026-12-03.md):
# the verdict queues were terminal states and the restart-safe evo worker was
# invoked by NOTHING (grep in harness/: zero hits).  2,113 verdicts produced 0
# new circuits.  This stage makes a finding a PROPOSED candidate and keeps a
# build worker alive across wakes, with a durable heartbeat the wake reads.
if [ -f "$PROJ/work/tools/evo_intake.py" ]; then
  timeout 180 "$PROJ/work/toolchain/venv/bin/python" \
    "$PROJ/work/tools/evo_intake.py" --since 24h >>"$LOG" 2>&1 \
    || log "evo intake FAILED (rc=$?) — findings stay in the verdict queues"
  log "evo intake done -> work/evo/evo.sqlite3"
fi
# THE PRODUCER THE LAB WAS MISSING (fixed 2026-12-06).  evo_intake.py only
# enqueues when a *public release* carries circuit bytes, and the frontier is
# saturated, so the queue drained to zero PROPOSED rows and every worker
# logged "queue empty" -- the lab looked dead while the wake pipeline was
# healthy.  evo_seed.py generates REAL buildable configs from the sources we
# already own and enqueues them as PROPOSED (deduped on config_hash).  Run it
# BEFORE the workers so the queue can never starve again.
if [ -f "$PROJ/work/tools/evo_seed.py" ]; then
  timeout 300 "$PROJ/work/toolchain/venv/bin/python" \
    "$PROJ/work/tools/evo_seed.py" --leg all >>"$LOG" 2>&1 \
    || log "evo seed FAILED (rc=$?) — queue may starve"
  log "evo seed done -> work/evo/evo.sqlite3"
fi
if [ -f /home/bandoc/.config/systemd/user/qcc-evo@.service ]; then
  for leg in invsqrt chemistry dqi; do
    if ! systemctl --user is-active "qcc-evo@$leg" >/dev/null 2>&1; then
      systemctl --user start "qcc-evo@$leg" >/dev/null 2>&1 || true
    fi
  done
  python3 - "$PROJ/work/evo/runs/supervisor.json" <<'EOF' >>"$LOG" 2>&1 || true
import json,sys,datetime as dt,subprocess,pathlib
out={'updated_utc':dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'),'legs':{}}
for leg in ('invsqrt','chemistry','dqi'):
    try:
        r=subprocess.run(['systemctl','--user','is-active',f'qcc-evo@{leg}'],
                         capture_output=True,text=True,timeout=10)
        out['legs'][leg]={'active':r.stdout.strip()=='active','state':r.stdout.strip()}
    except Exception as e:
        out['legs'][leg]={'active':False,'state':repr(e)[:80]}
for mark in pathlib.Path(sys.argv[1]).parent.glob('*.done'):
    out[mark.stem]='done'
pathlib.Path(sys.argv[1]).write_text(json.dumps(out,indent=1))
EOF
fi

log "wake START session=$SESSION A=$MODEL_A B=$MODEL_B"

# ---- Stage 0: refresh the public-release radar ----------------------------
# The wake prompt asks "Public tree changed?".  Until 2026-11-19 that question
# had NO sensor: the radar's dataset channel was dead (invalid --sort-by keys)
# and nothing ever read its output.  Now the radar writes a durable queue at
# work/harvest/PENDING.tsv and the wake refreshes it before the agent runs, so
# the question is answered by a file the agent reads, not by luck.
# A failure here must never abort the wake — it is best-effort.
#
# The watchpub.service already refreshes every 10 min; a full sweep costs several
# minutes of Kaggle API latency, so only re-sweep when the service has not run
# recently (e.g. the service was down).
RADAR_LOG=$PROJ/work/harvest/watch.log
RADAR_MAX_AGE=${RADAR_MAX_AGE:-900}
radar_age=999999
if [ -f "$RADAR_LOG" ]; then
  radar_age=$(( $(date +%s) - $(stat -c %Y "$RADAR_LOG" 2>/dev/null || echo 0) ))
fi
if [ "$radar_age" -gt "$RADAR_MAX_AGE" ] && [ -f "$PROJ/harness/watch_public.py" ]; then
  radar_start=$(date +%s)
  timeout 900 python3 "$PROJ/harness/watch_public.py" --once --fast >>"$LOG" 2>&1 \
    || log "public radar refresh FAILED (rc=$?) — continuing with the stale queue"
  log "public radar refreshed in $(( $(date +%s) - radar_start ))s (pending=$(grep -c . "$PROJ/work/harvest/PENDING.tsv" 2>/dev/null || echo 0))"
else
  log "public radar fresh (age ${radar_age}s) — reusing work/harvest/PENDING.tsv"
fi

# ---- Stage 0.4: PUBLIC-RELEASE PULL (the radar's missing second half) --------
# The radar LISTED releases and wrote them to work/harvest/PENDING.tsv; nothing
# in the pipeline ever pulled them.  That was the whole reason a public tree
# could not be adopted on the wake it was found: `kaggle kernels pull` is a
# MANUAL, foreground, /tmp-scratch step the agent performs ad hoc, and a Kaggle
# notebook here is a front-end that reads /kaggle/input/<dataset> -- its payload
# (the 18-file tree, and the three from-source generators) lives in the DATASET.
# The agent who only pulled the notebook got a 2,921-byte stub and closed the
# release as out of scope.
#
# harness/auto_harvest.py closes that hole: it pulls the queued kernels AND
# datasets into a durable work/harvest/cache/, follows each kernel's
# /kaggle/input/<ref> to its carrier dataset (bounded BFS), and writes
#   work/harvest/cache/MANIFEST.tsv   per-ref facts (bytes, files, tree, gens)
#   work/harvest/cache/PULLABLE.tsv   ONLY the refs that carry something real
# under an explicit API-call budget so listing can never again starve pulling.
if [ -f "$PROJ/harness/auto_harvest.py" ]; then
  PULL_START=$(date +%s)
  timeout 2400 python3 "$PROJ/harness/auto_harvest.py" --once --budget 30 >>"$LOG" 2>&1 \
    || log "public-release pull FAILED (rc=$?) — agent can still pull by hand"
  log "public-release pull done in $(( $(date +%s) - PULL_START ))s (pullable=$(grep -c . "$PROJ/work/harvest/cache/PULLABLE.tsv" 2>/dev/null || echo 0))"
else
  log "public-release pull skipped (harness/auto_harvest.py missing)"
fi

# ---- Stage 0.45: Kaggle MCP OAuth refresh ----------------------------------
# The Kaggle MCP's access token lives in opencode's credential store and has a
# 3 h TTL.  opencode's own refresh attempt sends a `scope` parameter, which
# Kaggle's token endpoint rejects ("Invalid field 'scope'"), so the stored token
# is never rotated and the mandatory user-scoped MCP sensors (search_notebooks,
# search_datasets, download_dataset, ...) silently start answering
# "Unauthenticated" between wakes.  harness/mcp_auth_refresh.py performs the
# refresh WITHOUT `scope` and writes the new token back.  Best-effort: a failure
# here must never abort the wake.
if [ -f "$PROJ/harness/mcp_auth_refresh.py" ]; then
  AUTH_START=$(date +%s)
  timeout 120 python3 "$PROJ/harness/mcp_auth_refresh.py" --min-remaining 900 >>"$LOG" 2>&1 \
    || log "Kaggle MCP auth refresh FAILED (rc=$?) — continuing (agent can use the kaggle CLI)"
  log "Kaggle MCP auth refresh done in $(( $(date +%s) - AUTH_START ))s"
else
  log "Kaggle MCP auth refresh skipped (harness/mcp_auth_refresh.py missing)"
fi

# ---- Stage 0.5: MCP pulse (arxiv watches + local paper cache) --------------
# The MCP servers are the campaign's sensors and library.  Asking the model to
# "use the MCPs" is a request, not a guarantee, so the PIPELINE does the pull:
# harness/mcp_pulse.py calls the same code path the arxiv MCP exposes to the
# model (arxiv_mcp_server.tools.alerts.handle_check_alerts) and writes
#   work/recon/mcp_alerts.md        new papers on the registered topic watches
#   work/recon/mcp_paper_cache.md   every paper already downloaded (do not re-read)
# It then runs harness/mcp_search.py, the ACTIVE query sweep (arXiv + langsearch)
# that writes work/recon/mcp_search.md -- the fresh paper candidate pool the
# agent triages first.  The wake prompt tells the agent to read all three.
# Best-effort: a failure here must never abort the wake.
MCP_PY=${MCP_PY:-$HOME/.local/share/uv/tools/arxiv-mcp-server/bin/python}
if [ -x "$MCP_PY" ] && [ -f "$PROJ/harness/mcp_pulse.py" ]; then
  MCP_START=$(date +%s)
  timeout 900 "$MCP_PY" "$PROJ/harness/mcp_pulse.py" >>"$LOG" 2>&1 \
    || log "MCP pulse FAILED (rc=$?) — continuing (agent can call arxiv.check_alerts itself)"
  log "MCP pulse done in $(( $(date +%s) - MCP_START ))s"
else
  log "MCP pulse skipped (interpreter or script missing)"
fi

# ---- Stage 0.6: competition-DISCUSSION radar --------------------------------
# The third public surface.  The arXiv sweep finds papers and the Kaggle MCP sweep
# finds kernels/datasets, but the competition FORUM carries the frontier's own score
# decomposition and mechanism write-ups (the 2026-12-02 wake's highest-value intel —
# ACC1's shared denominator, the deferred-phase-repair brief, the "how do you direct
# AI agents toward algorithm-level changes" thread — all lived there and NO harness
# script polled them: a missing sensor reads exactly like "nothing published".
# harness/topics_search.py lists every competition topic through the Kaggle CLI
# (kaggle competitions topics list / topic-messages), dedupes against
# work/harvest/TOPICS.tsv + TOPICS_ADOPTED.tsv, caches the bodies and writes
#   work/recon/mcp_topics.md
# which the agent reads and adjudicates through work/tools/topics_queue.py.
# Best-effort: never abort the wake.
if [ -x "$MCP_PY" ] && [ -f "$PROJ/harness/topics_search.py" ]; then
  TOP_START=$(date +%s)
  timeout 900 "$MCP_PY" "$PROJ/harness/topics_search.py" >>"$LOG" 2>&1 \
    || log "Topics radar FAILED (rc=$?) — continuing (agent can call kaggle topics list itself)"
  log "Topics radar done in $(( $(date +%s) - TOP_START ))s"
else
  log "Topics radar skipped (interpreter or script missing)"
fi

# ---- Stage 1: primary model A ----------------------------------------------
backoff=$RETRY_BASE
a429=0
while true; do
  canary "$MODEL_A"; rc=$?
  if [ "$rc" -ne 0 ]; then
    # provider unhealthy: do NOT touch the canonical session
    case "$rc" in
      2) log "A ($MODEL_A) is out of quota (canary) → switching to B ($MODEL_B)"; break ;;
      1) a429=$((a429 + 1))
         if [ "$a429" -ge "$A_429_TRIES" ]; then
           log "A throttled $a429× (canary) → falling through to B ($MODEL_B)"; break
         fi
         backoff=$(sleep_backoff "$backoff"); log "A throttled (canary, 429, try $a429) — retry in ${backoff}s"; sleep "$backoff"
         backoff=$(( backoff * 2 )); [ "$backoff" -gt "$RETRY_CAP" ] && backoff=$RETRY_CAP ;;
      3) backoff=$(sleep_backoff "$backoff"); log "A error (canary) — retry in ${backoff}s"; sleep "$backoff"
         backoff=$(( backoff * 2 )); [ "$backoff" -gt "$RETRY_CAP" ] && backoff=$RETRY_CAP ;;
    esac
    continue
  fi
  attempt "$MODEL_A"; rc=$?
  case "$rc" in
    0) log "wake served by A ($MODEL_A)"; log "wake END session=$SESSION rc=0"; exit 0 ;;
    2) log "A ($MODEL_A) quota after canary passed → switching to B ($MODEL_B)"; break ;;
    1) a429=$((a429 + 1))
       if [ "$a429" -ge "$A_429_TRIES" ]; then
         log "A throttled $a429× → falling through to B ($MODEL_B)"; break
       fi
       backoff=$(sleep_backoff "$backoff"); log "A throttled (429, try $a429) — retry in ${backoff}s"; sleep "$backoff"
       backoff=$(( backoff * 2 )); [ "$backoff" -gt "$RETRY_CAP" ] && backoff=$RETRY_CAP ;;
    3) backoff=$(sleep_backoff "$backoff"); log "A error (not quota/429) — retry in ${backoff}s"; sleep "$backoff"
       backoff=$(( backoff * 2 )); [ "$backoff" -gt "$RETRY_CAP" ] && backoff=$RETRY_CAP ;;
  esac
done

# ---- Stage 2: fallback model B — retried FOREVER until it answers ----------
backoff=$RETRY_BASE
tries=0
while true; do
  tries=$((tries + 1))
  canary "$MODEL_B"; rc=$?
  if [ "$rc" -eq 0 ]; then
    attempt "$MODEL_B"; rc=$?
    if [ "$rc" -eq 0 ]; then
      log "wake served by B ($MODEL_B) after $tries attempt(s)"; log "wake END session=$SESSION rc=0"; exit 0
    fi
  fi
  backoff=$(sleep_backoff "$backoff")
  log "B ($MODEL_B) unavailable (canary/attempt rc=$rc, try $tries) — retry in ${backoff}s (forever)"
  sleep "$backoff"
  backoff=$(( backoff * 2 )); [ "$backoff" -gt "$RETRY_CAP" ] && backoff=$RETRY_CAP
done

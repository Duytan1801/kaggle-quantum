#!/usr/bin/env bash
# moat_daemon.sh — FOREVER-daemon for the QCC moat campaign.
# Launched: setsid nohup bash /tmp/opencode/harness/moat_daemon.sh &  (survives the session)
# Watches badboyhalo1801/qqqqqq (main kernel) and badboyhalo1801/moat-lab,
# harvests finished runs, keeps the moat loop iterating (moat-lab ONLY), and
# refreshes the LB + freshness docs so tracking never goes stale.
#
# KILL-SWITCHES (touch to trigger, checked every loop / 15 min):
#   /tmp/opencode/harness/DAEMON_STOP     → daemon exits cleanly
#   /tmp/opencode/harness/MOAT_PUSH_OFF   → pause moat-lab re-pushes (harvests continue)
# BUDGETS: ≤ 8 moat-lab pushes / UTC-day, ≤ 40 iterations lifetime.
# HARD RULE: the main kernel qqqqqq is NEVER pushed/edited by this daemon — watch-only.
set -u
KG=/home/bandoc/Downloads/opencode/qaenv/bin/kaggle
PY=/home/bandoc/Downloads/opencode/qaenv/bin/python
CAPSH=/home/bandoc/Downloads/opencode/harness/run_capped.sh    # 4G-by-default cgroup cage
capped(){ local cap="$1"; shift
  if [ -x "$CAPSH" ]; then "$CAPSH" "$cap" "$@"; else "$@"; fi; }
ROOT=/tmp/opencode
H=$ROOT/harness
EXP=$ROOT/exp_cur
REPO=/home/bandoc/Downloads/opencode
COMP=google-verifiable-quantum-circuit-compilation
MAIN=badboyhalo1801/qqqqqq
MOAT=badboyhalo1801/moat-lab
MOAT_MAX_PER_DAY=8
MOAT_ITER_MAX=40
POLL=900          # 15 min
LB_TTL=7200       # 2 h

mkdir -p "$EXP" "$H"
exec >> "$EXP/daemon.log" 2>&1

now(){ date -u '+%F %T UTC'; }
log(){ echo "[DAE $(now)] $*"; }
kstat(){ timeout 120 "$KG" kernels status "$1" 2>/dev/null | sed -n 's/.*KernelWorkerStatus\.\([A-Z]*\).*/\1/p'; }
budget_file(){ echo "$H/moat_pushes_$(date -u +%F)"; }
budget(){ cat "$(budget_file)" 2>/dev/null || echo 0; }
budget_inc(){ echo $(( $(budget) + 1 )) > "$(budget_file)"; }

# ---- single-instance guard ------------------------------------------------
PF=$H/moat_daemon.pid
if [ -f "$PF" ] && [ -d "/proc/$(cat "$PF" 2>/dev/null)" ] && kill -0 "$(cat "$PF")" 2>/dev/null; then
  log "another daemon instance $(cat "$PF") alive → exit"; exit 0
fi
echo $$ > "$PF"

# lb_tick: refresh the public leaderboard snapshot (TTL $LB_TTL), update FRESHNESS.md
lb_tick(){
  local stamp="$H/lb_last" last
  last=0; [ -f "$stamp" ] && last=$(cat "$stamp")
  local t; t=$(date -u +%s)
  [ $(( t - last )) -lt "$LB_TTL" ] && return
  echo "$t" > "$stamp"
  local dir="$EXP/lb_snap_cli"
  mkdir -p "$dir"; rm -f "$dir"/*.zip "$dir"/*.csv "$dir"/*.txt
  capped 2G timeout 180 "$KG" competitions leaderboard -c "$COMP" --download -p "$dir" >/dev/null 2>&1
  # 2026-11-09 fix: CLI saves the LB as .zip — unpack when no raw csv is present
  if ! ls "$dir"/*.csv >/dev/null 2>&1 && ls "$dir"/*.zip >/dev/null 2>&1; then
    capped 512M "$PY" -c "import zipfile,glob; [zipfile.ZipFile(z).extractall('$dir') for z in glob.glob('$dir/*.zip')]" >/dev/null 2>&1 || true
  fi
  local csv
  csv=$(ls "$dir"/publicLeaderboard*.csv "$dir"/*.csv 2>/dev/null | head -1)
  local top n us
  if [ -n "$csv" ] && [ -s "$csv" ]; then
    n=$(( $(wc -l < "$csv") - 1 ))
    top=$(sed -n '2p' "$csv")
    us=$(grep -i "badboyhalo" "$csv" | head -2)
    echo "LB full CSV refreshed $(now): teams=$n; top row: $top; our rows: ${us:-ABSENT}" >> "$EXP/daemon.log"
  else
    timeout 120 "$KG" competitions leaderboard -c "$COMP" --show > "$dir"/lb_show.txt 2>&1 || true
    top=$(sed -n '3p' "$dir"/lb_show.txt 2>/dev/null)
    echo "LB --show fallback refreshed $(now): ${top:-no rows}" >> "$EXP/daemon.log"
  fi
  refresh_freshness
}

# freshness_tick: rewrite FRESHNESS.md (repo + exp_cur) with live statuses
refresh_freshness(){
  local ms mm
  ms=$(kstat "$MAIN"); mm=$(kstat "$MOAT")
  {
    echo "# FRESHNESS — live state (rewritten by moat_daemon every loop)"
    echo
    echo "- $(now) — main kernel \`$MAIN\`: **${ms:-UNKNOWN}** (v22 rev6-flat091 CLOSED at 303,866,710.990209; **Q18 substrate rebase 2026-11-09** — rev7 must lift DFTH_FLOOR to 299,654,755.4367362; team row 25.15083 = rank 207/2681)"
    echo "- $(now) — moat-lab \`$MOAT\`: **${mm:-UNKNOWN}** (it14=v15 harvested; builder snapshot \`/tmp/opencode/kernel_moat/moat14.py\` + \`it15/\`; next builder = agent-authored it15 chain-collapse, DIRECTIVES.json)"
    echo "- $(now) — LB snapshot dir: \`$EXP/lb_snap_cli\` (refresh every 2 h); full-CSV facts in MOATS.md M3"
    echo "- $(now) — ledger: \`$REPO/MOAT_LOOP.md\` (durable; \`$EXP/moat_loop/MOAT_LOOP.md\` = daemon copy); watch: \`$REPO/KERNEL_WATCH.md\`; catalog: \`$REPO/MOATS.md\`"
    echo "- daemon PID $(cat "$PF" 2>/dev/null) | stop: \`touch $H/DAEMON_STOP\` | pause pushes: \`touch $H/MOAT_PUSH_OFF\`"
  } > "$REPO/FRESHNESS.md"
}

main_tick(){
  local cur prev
  cur=$(kstat "$MAIN")
  if [ -z "$cur" ]; then log "WARN: main status call failed"; return; fi
  prev=$(cat "$H/main_prev" 2>/dev/null || echo "")
  if [ "$cur" != "RUNNING" ] && [ "$cur" != "$prev" ]; then
    harvest_main "$cur"
  fi
  echo "$cur" > "$H/main_prev"
}

harvest_main(){
  local st="$1" d LOGF lg n_score n_pub drift live pass
  d=$(max_main_dir)
  mkdir -p "$d"
  log "main terminal ($st) → harvesting $d"
  capped 3G timeout 900 "$KG" kernels output "$MAIN" -p "$d" >/dev/null 2>&1
  LOGF=""
  for lg in "$d"/moat*.log; do [ -s "$lg" ] && LOGF=$lg && break; done
  [ -z "$LOGF" ] && for lg in "$d"/*.log; do [ -s "$lg" ] && LOGF=$lg && break; done
  if [ -n "$LOGF" ]; then
    n_score=$(grep -c ">>> SCORE" "$LOGF" 2>/dev/null); n_score=${n_score:-0}
    n_pub=$(grep -c "★ PUBLISHED" "$LOGF" 2>/dev/null); n_pub=${n_pub:-0}
    drift=$(grep -c "UNIVERSE DRIFT" "$LOGF" 2>/dev/null); drift=${drift:-0}
    live=$(grep "LIVE BEST" "$LOGF" 2>/dev/null | tail -1 | cut -c1-160)
    pass=$(grep "OFFICIAL PASS\|never-regress" "$LOGF" 2>/dev/null | tail -1 | cut -c1-160)
    {
      echo "- $(now) — $MAIN terminal **$st**; harvest \`$d\`: SCORE drops=$n_score, ★ PUBLISHED=$n_pub, DRIFT-banner=$drift; \`${live}\`; \`${pass}\`"
    } >> "$REPO/KERNEL_WATCH.md"
    log "main harvest ok: SCORE=$n_score PUB=$n_pub DRIFT=$drift LIVE=[$live] PASS=[$pass]"
  else
    echo "- $(now) — $MAIN terminal **$st**; harvest \`$d\` EMPTY (no log)" >> "$REPO/KERNEL_WATCH.md"
    log "WARN: main harvest empty in $d"
  fi
}

moat_tick(){
  local cur prev
  cur=$(kstat "$MOAT")
  if [ -z "$cur" ]; then log "WARN: moat status call failed"; return; fi
  prev=$(cat "$H/moat_prev" 2>/dev/null || echo "")
  if [ "$cur" != "RUNNING" ] && [ "$cur" != "$prev" ]; then
    harvest_moat "$cur"
  fi
  echo "$cur" > "$H/moat_prev"
}

next_moat_num(){
  # max existing vN across the DURABLE repo runs + 1 (no gap-numbering traps;
  # fixed 2026-11-08: harvest slugs were missing -> every harvest was EMPTY)
  local max=0 n d
  for d in "$REPO"/work/run_moat/v*; do
    [ -d "$d" ] || continue
    n=${d##*v}
    case "$n" in ''|*[!0-9]*) continue;; esac
    [ "$n" -gt "$max" ] && max=$n
  done
  echo $(( max + 1 ))
}

max_main_dir(){
  # next work/run_qqqqqq_v<N> for the main kernel harvest (durable side)
  local max=17 n d
  for d in "$REPO"/work/run_qqqqqq_v*; do
    [ -d "$d" ] || continue
    n=${d##*_v}
    case "$n" in ''|*[!0-9]*) continue;; esac
    [ "$n" -gt "$max" ] && max=$n
  done
  echo "$REPO/work/run_qqqqqq_v$(( max + 1 ))"
}

harvest_moat(){
  local st="$1" num d bench n_census nid
  num=$(next_moat_num); d="$REPO/work/run_moat/v$num"; mkdir -p "$d"
  log "moat terminal ($st) → harvesting $d"
  capped 3G timeout 600 "$KG" kernels output "$MOAT" -p "$d" >/dev/null 2>&1
  bench=""
  for bench in "$d/moat-lab.log" "$d"/*.log; do [ -s "$bench" ] && break; done
  if [ -s "$bench" ]; then
    n_census=$(grep -c "T_static" "$bench" 2>/dev/null); n_census=${n_census:-0}
    echo "| $(date -u '+%F %H:%M UTC') (v$num) | — | harvest \`$d\` ok (census rows $n_census) | daemon: bump → build → push v$(( num + 1 )) |" >> "$EXP/moat_loop/MOAT_LOOP.md"
    log "moat harvest ok ($d)"
    maybe_push_next "$num" "$st" "$n_census"
  else
    echo "| $(date -u '+%F %H:%M UTC') | — | HARVEST EMPTY ($st) in \`$d\` | needs human look |" >> "$EXP/moat_loop/MOAT_LOOP.md"
    log "WARN: moat harvest empty ($d) → no auto re-push"
  fi
}

maybe_push_next(){
  # $1 = just-harvested version N, $2 = terminal status, $3 = census rows in log
  local n="$1" st="$2" census="$3" nxt=$(( n + 1 )) b
  [ -f "$H/DAEMON_STOP" ] && { log "STOP → no moat re-push"; return; }
  [ -f "$H/MOAT_PUSH_OFF" ] && { log "MOAT_PUSH_OFF set → no moat re-push"; return; }
  if [ "$st" = "ERROR" ]; then log "moat ended ERROR → no auto-retry (needs human look)"; return; fi
  [ "$nxt" -gt "$MOAT_ITER_MAX" ] && { log "iteration cap reached → no push"; return; }
  b=$(budget); [ "$b" -ge "$MOAT_MAX_PER_DAY" ] && { log "budget $b/$MOAT_MAX_PER_DAY → hold"; return; }
  # an empty/degraded census means the run taught us little — surface it but still
  # continue the loop (cells carry per-iteration degradation prints); only an
  # EMPTY harvest (handled above) blocks.
  [ "$census" -eq 0 ] && log "NOTE: v$n had 0 census rows (degraded cell) — continuing anyway"
  cd /tmp/opencode/kernel_moat || return
  grep -q "^ITERATION = $n$" build_moat.py || { log "builder not at iteration $n → abort (needs human cell renewal)"; return; }
  sed -i "s/^ITERATION = $n\$/ITERATION = $nxt/" build_moat.py
  capped 4G "$PY" build_moat.py || { log "build failed → no push, revert"; sed -i "s/^ITERATION = $nxt\$/ITERATION = $n/" build_moat.py; return; }
  capped 2G "$PY" - <<'PYOK' || { log "notebook syntax FAIL → no push"; return; }
import json, ast, sys
nb = json.load(open("moat_lab.ipynb"))
bad = []
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    try: ast.parse("".join(c["source"]))
    except SyntaxError as e: bad.append((i, e.msg, str(e)))
sys.exit(2 if bad else 0)
PYOK
  local out
  out=$(capped 2G timeout 300 "$KG" kernels push -p /tmp/opencode/kernel_moat 2>&1 | tail -1)
  case "$out" in
    *"successfully pushed"*)
      budget_inc
      echo "| $(date -u '+%F %H:%M UTC') (v$nxt) | daemon auto-bump (cells unchanged) | RUNNING | harvest v$nxt when COMPLETE |" >> "$EXP/moat_loop/MOAT_LOOP.md"
      log "moat v$nxt pushed OK (budget $(budget))";;
    *) log "moat push FAILED: $out";;
  esac
}

log "===== moat_daemon started pid $$ ====="
refresh_freshness
# first init: if a kernel is ALREADY terminal at daemon start, mark it seen so we
# don't re-harvest stale states forever (v21 runs right now; moat v2 pushed just now)
for slug in "$MAIN" "$MOAT"; do
  cur=$(kstat "$slug"); [ -n "$cur" ] || cur=UNKNOWN
  case "$slug" in
    "$MAIN") [ "$cur" != "RUNNING" ] && [ ! -f "$H/main_prev" ] && harvest_main "$cur"
             echo "$cur" > "$H/main_prev";;
    "$MOAT") [ "$cur" != "RUNNING" ] && [ ! -f "$H/moat_prev" ] && log "moat terminal ($cur) at start → skipping auto-harvest (state fresh in daemon.log)"
             echo "$cur" > "$H/moat_prev";;
  esac
done
log "init done (queues: DATASET files below)"
while true; do
  if [ -f "$H/DAEMON_STOP" ]; then log "kill-switch DAEMON_STOP seen → exiting"; rm -f "$PF"; exit 0; fi
  main_tick
  moat_tick
  lb_tick
  refresh_freshness
  sleep "$POLL"
done

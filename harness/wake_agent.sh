#!/usr/bin/env bash
# wake_agent.sh — wake the AGENT (not just the daemon) on meaningful events.
# Run in background; exiting = the harness resumes the agent to act, then the
# agent re-arms this watcher. Trigger set (any of):
#   A) a new moat harvest dir with a log (~ run_moat/vN populated)
#   B) kernel status flip for moat-lab or qqqqqq vs snapshot at start
#   C) new daemon.log line count change containing harvest/ERROR/score/M3/MOAT markers
#   D) submission list file (mtime/size) change
#   E) heartbeat: MAX_SLEEP elapsed (force periodic review even if nothing happened)
# Guard: single instance; expired heartbeat exit code 3 = "quiet review".
set -u
ROOT=/tmp/opencode
H=$ROOT/harness
EXP=$ROOT/exp_cur
KG=/home/bandoc/Downloads/opencode/qaenv/bin/kaggle
MAX_SLEEP=${1:-1500}          # default 25 min heartbeat
POLL=60
PF=$H/wake_agent.pid
[ -d "/proc/$(cat "$PF" 2>/dev/null || echo -1)" ] && { echo "wake watcher already running (pid $(cat "$PF"))"; exit 0; }
echo $$ > "$PF"
kstat(){ timeout 90 "$KG" kernels status "$1" 2>/dev/null | sed -n 's/.*KernelWorkerStatus\.\([A-Z]*\).*/\1/p'; }
digest(){
  local ds dm st_m st_q subs_cnt harv
  st_m=$(kstat badboyhalo1801/moat-lab); st_q=$(kstat badboyhalo1801/qqqqqq)
  harv=$(ls -dt "$ROOT"/run_moat/v*/ 2>/dev/null | head -1 | xargs -r ls 2>/dev/null | tail -1)
  subs_stat=$(stat -c '%Y %s' "$EXP/lb_snap_cli/submissions.txt" 2>/dev/null || echo 0)
  dae_lines=$(grep -c 'harvest ok\|give up\|status change\|pushed\|ERROR' "$EXP/daemon.log" 2>/dev/null || echo 0)
  echo "$st_m|$st_q|$harv|$subs_stat|$dae_lines"
}
S0=$(digest); T0=$(date -u +%s)
echo "wake watcher armed $(date -u '+%F %T UTC') | snapshot: $S0"
while :; do
  sleep "$POLL"
  S1=$(digest)
  if [ "$S1" != "$S0" ]; then
    echo "WAKE: state changed: $S0 → $S1"
    echo $$ > "$PF"  # keep pid for cleanup; remove below
    rm -f "$PF"
    exit 0
  fi
  if [ $(( $(date -u +%s) - T0 )) -ge "$MAX_SLEEP" ]; then
    echo "WAKE: heartbeat ($MAX_SLEEP s, nothing changed); digest: $S1"
    rm -f "$PF"
    exit 3
  fi
done

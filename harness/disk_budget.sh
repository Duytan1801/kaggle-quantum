#!/usr/bin/env bash
# disk_budget.sh — keep ~/Downloads/opencode under a hard size budget.
#
# WHY: on 2026-12-07 the tree was 32 GB (23 GB of superseded submission trees,
# 2.7 GB of stale run dirs, 1.4 GB of an obsolete generator, 1 GB of old
# datasets). Disk pressure had already killed the build lab once by filling /
# to 832 KB. This enforces the user's 10 GB cap automatically.
#
# Policy — ONLY delete what is provably recoverable:
#   1. superseded work/trees/<name> dirs, except the KEEP set (current best
#      and previous best, both the zip and the raw 18-file dir);
#   2. a fixed list of stale cache/run dirs;
#   3. compiled .kmx.xz stages of the Tony Li generator (Python sources kept;
#      the stages are in the public Kaggle dataset).
# Ledgers, receipts, sha tables, verifiers, tools, generators and the evo DB
# are NEVER touched. If the directory is under budget this is a pure no-op.
#
# Numbers are INTEGER BYTES throughout: a locale with a comma decimal
# separator (vi_VN) makes awk compare "3,0" as 3 and silently mis-evaluate a
# GB float comparison, which defeated the first version of this guard.
set -u
PROJ=/home/bandoc/Downloads/opencode
LOG="$PROJ/work/harvest/disk_budget.log"
CAP_GB=${DISK_CAP_GB:-10}
KEEP_TREES=${KEEP_TREES:-"v163 v163_eigenos_chem v164 v164_maox_k11"}
STALE_DIRS=${STALE_DIRS:-"work/run_qqqqqq_v21 work/run_qqqqqq_v22 work/gens/schur_2026-11-23 work/datasets/ds_v091 work/datasets/ds_q18 work/atlas/kmx work/recon/need_pull work/audit_q18/q18_tree"}

size_bytes() { du -sB1 "$PROJ" 2>/dev/null | awk '{print $1}'; }
log() { printf '%s %s\n' "$(date -u +'%F %T')" "$*" >> "$LOG"; }

before=$(size_bytes)
cap_bytes=$(( CAP_GB * 1000000000 ))
if [ "$before" -le "$cap_bytes" ]; then
  exit 0                                   # under budget: pure no-op
fi
log "over budget: $before bytes > $cap_bytes — trimming"

for d in $STALE_DIRS; do
  [ -e "$PROJ/$d" ] || continue
  rm -rf "$PROJ/$d" 2>/dev/null && log "removed stale $d"
done

for d in "$PROJ"/work/trees/*; do
  [ -e "$d" ] || continue
  b=$(basename "$d")
  case " $KEEP_TREES " in *" $b "*) continue ;; esac
  rm -rf "$d" 2>/dev/null && log "removed superseded tree $b"
done

D="$PROJ/work/gens/tonylica_task_generators_2026-11-30/extracted/dqi"
if [ -d "$D" ]; then
  find "$D" -name '*.kmx.xz' -delete 2>/dev/null
  find "$D" -name '*.kmx' -delete 2>/dev/null
  log "removed compiled DQI stages (Python sources kept)"
fi

after=$(size_bytes)
log "done: $before -> $after bytes"

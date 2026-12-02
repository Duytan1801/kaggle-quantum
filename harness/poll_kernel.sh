#!/usr/bin/env bash
# poll_kernel.sh — poll a Kaggle kernel until COMPLETE/ERROR, then harvest output.
# Usage: poll_kernel.sh <slug> <max_minutes> [logfile]
set -u
SLUG=${1:?slug}
MAX=${2:-120}
LOG=${3:-/tmp/opencode/kernel_poll_${SLUG//\//_}.log}
KG=/home/bandoc/Downloads/opencode/qaenv/bin/kaggle
OUT=${4:-/tmp/opencode/kernel_out_${SLUG//\//_}}
for i in $(seq 1 $((MAX*2))); do
  st=$("$KG" kernels status "$SLUG" 2>/dev/null | tail -1)
  echo "$(date -u) $st" >> "$LOG"
  case "$st" in
    *COMPLETE*|*ERROR*|*CANCEL*)
      rm -rf "$OUT"; mkdir -p "$OUT"
      "$KG" kernels output "$SLUG" -p "$OUT" >> "$LOG" 2>&1
      echo "$(date -u) HARVESTED to $OUT" >> "$LOG"; exit 0;;
  esac
  sleep 30
done
echo "$(date -u) TIMEOUT" >> "$LOG"
exit 2

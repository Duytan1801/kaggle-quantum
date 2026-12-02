#!/usr/bin/env bash
# poll_moat46.sh — wait for moat-lab v46 (v131 gate) to finish, harvest receipt.
set -u
export PATH=$HOME/.local/bin:$PATH
for i in $(seq 1 40); do
  sleep 30
  ST=$(kaggle kernels status badboyhalo1801/moat-lab 2>/dev/null | tail -1)
  if echo "$ST" | grep -qE "COMPLETE|ERROR|CANCEL"; then
    echo "[$(date -u)] moat-lab v46 status: $ST" >> /tmp/opencode/moat46_watch.log
    mkdir -p /tmp/opencode/moat46
    kaggle kernels output badboyhalo1801/moat-lab -p /tmp/opencode/moat46 > /dev/null 2>&1
    echo "harvested" >> /tmp/opencode/moat46_watch.log
    exit 0
  fi
done
echo "[$(date -u)] moat46 poll TIMEOUT" >> /tmp/opencode/moat46_watch.log

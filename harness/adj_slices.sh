#!/bin/bash
# adj_slices.sh -- run N parallel adjudicators on DISJOINT slices of the
# public-release queue.
#
# The queue is far too big for one worker (234 rows at ~10 min each = 39 h),
# and the work is network-bound (kaggle pull / output), so N workers on
# disjoint slices finish it ~N times faster.
#
# harvest_queue.py now takes an exclusive flock over the queue's
# read-modify-write cycle, so concurrent `done` calls cannot resurrect a row.
#
# Usage: adj_slices.sh [N]
set -u
cd /home/bandoc/Downloads/opencode
N=${1:-4}
mkdir -p /tmp/opencode work/harvest/logs
for i in $(seq 0 $((N-1))); do
  setsid nohup work/toolchain/venv/bin/python -u work/tools/auto_adjudicate.py --slice "$i/$N" \
      > "work/harvest/logs/adj_s${i}.log" 2>&1 < /dev/null &
  echo "started slice $i/$N pid $!"
done
sleep 2
ps aux | grep "[a]uto_adjudicate" | wc -l

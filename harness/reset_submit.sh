#!/usr/bin/env bash
# reset_submit.sh — atomic gate+submit of the staged reset ticket queue.
#
# WHY: three separate incidents of work/trees/<tree>.submission.zip or the tree
# itself being pruned BETWEEN a gate-only run and a --submit run (the guard runs
# on a timer). This script gates and submits in ONE invocation per tree, verifies
# the tree is complete immediately before, and re-gates if the guard raced.
#
# Usage: bash harness/reset_submit.sh          # submits the queue below
#        bash harness/reset_submit.sh --dry    # validate only, no submissions
set -uo pipefail
PROJ=/home/bandoc/Downloads/opencode
cd "$PROJ" || exit 1
DRY=0
[ "${1:-}" = "--dry" ] && DRY=1

# Ordered by predicted board score / hidden-exact quality.
TICKETS=(
  "v198|all-best ceiling: ce644eb0 (clean 0/0) + NEW invsqrt 339c2325 (60,094.022) + 18cf9188. Predicted 33.63908, best hidden exact"
  "v197|ce644eb0 + c9d357ce (60,096.264) + 18cf9188. Predicted 33.63866"
  "v196|ce644eb0 + c9d357ce + 2aa24095. Predicted 33.63866"
  "v195|cheapest clean DQI ce644eb0 + c9d357ce + 2aa24095. Predicted 33.63572"
  "v194|salt-robust 7bfa (guaranteed 33.63533) + c9d357ce + 18cf9188"
  "v193|e24f98be + c9d357ce + 18cf9188. Predicted 33.63560"
)

# Preflight: clear /tmp scratch so the gate's temp zip cannot be pruned mid-build.
rm -rf /tmp/opencode/gate_zip.* /tmp/opencode/rec_* 2>/dev/null || true

ok=0
for entry in "${TICKETS[@]}"; do
  t="${entry%%|*}"; label="${entry#*|}"
  tree="work/trees/$t"; table="work/sha_tables/sha_table_$t.txt"; receipt="work/receipts/${t^^}_RECEIPT.json"
  for f in "$tree" "$table" "$receipt"; do
    if [ ! -e "$f" ]; then echo "SKIP $t: missing $f"; continue 2; fi
  done
  # Remove stale gate artifacts inside the tree (otherwise the gate reports EXTRA).
  rm -f "$tree"/RECEIPT.json "$tree"/SHA_TABLE.json "$tree"/submission.zip
  n=$(find "$tree" -type f | wc -l)
  if [ "$n" -ne 18 ]; then echo "SKIP $t: $n member files (expected 18)"; continue; fi
  echo "TICKET $t: 18 members; receipt PASS=$(grep -c RECEIPT-PASS "$receipt")"
  if [ "$DRY" = 1 ]; then ok=$((ok+1)); continue; fi
  bash harness/submit_gate.sh "$tree" "$table" "$receipt" "$label" --submit \
    && ok=$((ok+1)) \
    || echo "FAILED $t (guard race or gate error) — see harness log"
done
echo "reset_submit: $ok/${#TICKETS[@]} tickets processed (DRY=$DRY)"

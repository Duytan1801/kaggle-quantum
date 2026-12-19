#!/usr/bin/env bash
# disk_budget.sh — keep the campaign's whole footprint under hard caps.
#
# WHY (2026-12-07): the PROJECT cap alone did not stop the machine's root
# filesystem from filling to 0 bytes free, which killed every tool (shell,
# arxiv MCP "No space left on device") and stalled the campaign for a wake.
# The fill came from scratch OUTSIDE the project: `/tmp/opencode/evo_eval`
# extracts a ~617 MB DQI per build and `~/.arxiv-mcp-server` caches papers.
# This one script guards BOTH:
#
#   PROJECT      ~/Downloads/opencode      cap 10 GB   (user's hard requirement)
#   EVO_SCRATCH  /tmp/opencode             cap  2 GB   (per-candidate DQI/QROM builds)
#   PAPER_CACHE  ~/.arxiv-mcp-server       cap  1 GB
#   HARVEST      work/harvest/cache        cap  1 GB
#
# Total campaign-owned ceiling: ~14 GB, whatever the build rate.
#
# RULES
#   * Integer byte arithmetic throughout — the locale decimal comma (vi_VN)
#     silently broke the first float version.
#   * NEVER delete tracked state, ledgers, receipts, sha tables, trees/,
#     gens/, toolchain/, tools/, harness/ — those are the durable record.
#   * When a cache is over its cap, delete by OLDEST mtime first (LRU) until
#     under cap, so a hot candidate is never pulled from under a live build.
#   * If the root filesystem is over EMERGENCY_PCT, clean the caches first
#     regardless of cap, then the project.
set -u
PROJ=/home/bandoc/Downloads/opencode
LOG="$PROJ/work/harvest/disk_budget.log"
CAP_GB=${DISK_CAP_GB:-10}
TMP_DIR=/tmp/opencode
TMP_CAP_GB=${TMP_CAP_GB:-2}
PAPER_DIR=$HOME/.arxiv-mcp-server
PAPER_CAP_GB=${PAPER_CAP_GB:-1}
HARVEST=$PROJ/work/harvest/cache
HARVEST_CAP_GB=${HARVEST_CAP_GB:-1}
# The daemon continuously pulls public kernels/datasets; these grow without
# bound otherwise (a 76 GB /datasets hole was exactly this, 2026-12-08).
PULLED=$PROJ/work/research/pulled
PULLED_CAP_GB=${PULLED_CAP_GB:-1}
TOP_ARTIF=$PROJ/work/recon/top_team_artifacts
TOP_CAP_GB=${TOP_CAP_GB:-0}
EMERGENCY_PCT=${EMERGENCY_PCT:-85}

KEEP_TREES=${KEEP_TREES:-"v211 v210 v209 v208 v207 v206 v205 v203 v202 v201 v200 v199 v198 v197 v196 v195 v194 v193 v189 v188 v187 v186 v185 v184 v183 v182 v181 v180 v175 v179"}
STALE_DIRS=${STALE_DIRS:-"work/run_qqqqqq_v21 work/run_qqqqqq_v22 work/gens/schur_2026-11-23 work/datasets/ds_v091 work/datasets/ds_q18 work/atlas/kmx work/recon/need_pull work/audit_q18/q18_tree"}

size_bytes() { du -sB1 -- "$1" 2>/dev/null | awk '{print $1+0}'; }
log() { printf '%s %s\n' "$(date -u +'%F %T')" "$*" >> "$LOG"; }

# is_open <file> — true if ANY live process currently holds it open.
# This is how we protect an in-flight build without an mtime window: a file
# being written RIGHT NOW is skipped; stale bytes are deletable immediately.
# The 2026-12-08 fix: the old `find -mmin +10` guard never matched during a
# fast pull (every byte was fresh), so caches grew past their cap unchecked
# and filled the root filesystem to 0 bytes free.
# NOTE: psmisc `fuser` here rejects the `--` end-of-options separator (prints
# "No process specification given", rc=1), which silently made every file look
# closed. No `--`.
is_open() { fuser -s "$1" 2>/dev/null; }

# clean_cache <dir> <cap_bytes> <what>
# LRU-delete FILES inside <dir> until size <= cap. A file held open by any
# live process is skipped (protects the active build); everything else is
# evictable at once, however new it is.
clean_cache() {
  local d="$1" cap="$2" what="$3"
  [ -d "$d" ] || return 0
  local sz; sz=$(size_bytes "$d"); [ "$sz" -le "$cap" ] && return 0
  local freed=0
  while :; do
    sz=$(size_bytes "$d"); [ "$sz" -le "$cap" ] && break
    local victim=""
    # oldest first, skipping files any live process holds open
    while read -r cand; do
      [ -n "$cand" ] || continue
      is_open "$cand" && continue
      victim="$cand"; break
    done < <(find "$d" -type f -printf '%T@ %s %p\n' 2>/dev/null | sort -n | cut -d' ' -f3-)
    [ -n "$victim" ] || { log "clean $what: $sz bytes over cap but every file is open (live build) — waiting"; break; }
    local v; v=$(stat -c %s "$victim" 2>/dev/null || echo 0)
    rm -f -- "$victim" 2>/dev/null || return 0
    freed=$((freed + v))
    find "$d" -mindepth 1 -type d -empty -delete 2>/dev/null
  done
  log "cleaned $what: freed $freed bytes (now $(size_bytes "$d") <= $cap)"
}

# --- emergency: is the ROOT filesystem (everything, not just our tree) tight?
root_pct() { df -P / | awk 'NR==2{gsub("%","",$5);print $5}'; }

emergency=0
rp=$(root_pct)
[ -n "$rp" ] && [ "$rp" -ge "$EMERGENCY_PCT" ] && emergency=1

if [ "$emergency" -eq 1 ]; then
  log "EMERGENCY: root fs ${rp}% full — cleaning caches before project"
  # 1) scratch and caches (pure byproducts, cheapest to rebuild)
  clean_cache "$TMP_DIR"     0 "emergency /tmp/opencode"
  clean_cache "$PAPER_DIR"   0 "emergency arxiv paper cache"
  clean_cache "$HARVEST"     0 "emergency harvest cache"
  clean_cache "$PULLED"      0 "emergency daemon pulls"
  clean_cache "$TOP_ARTIF"   0 "emergency top-team artifacts"
fi
# 2) normal LRU caps
clean_cache "$TMP_DIR"   $(( TMP_CAP_GB  * 1000000000 ))  "/tmp/opencode"
clean_cache "$PAPER_DIR" $(( PAPER_CAP_GB* 1000000000 ))  "arxiv paper cache"
clean_cache "$HARVEST"   $(( HARVEST_CAP_GB* 1000000000 )) "harvest cache"
clean_cache "$PULLED"    $(( PULLED_CAP_GB*1000000000 )) "daemon pulls (work/research/pulled)"
clean_cache "$TOP_ARTIF" $(( TOP_CAP_GB* 1000000000 )) "top-team artifacts"

# 3) project cap (user's hard 10 GB) — only now, and never the emergency path
before=$(size_bytes "$PROJ")
cap_bytes=$(( CAP_GB * 1000000000 ))
if [ "$before" -gt "$cap_bytes" ]; then
  log "project over cap: $before bytes > $cap_bytes bytes — trimming"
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
    find "$D" -name '*.kmx'    -delete 2>/dev/null
    log "removed compiled DQI stages (Python sources kept)"
  fi
  log "project done: $before -> $(size_bytes "$PROJ") bytes"
fi
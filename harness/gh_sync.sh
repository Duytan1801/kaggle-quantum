#!/usr/bin/env bash
# gh_sync.sh — mirror the campaign's durable state to GitHub (Duytan1801/kaggle-quantum).
# WHY: /tmp/opencode is volatile and this campaign runs across compactions and
# machine restarts. The repo is the durable, independently-checkable copy of:
#   state/  ledgers + hypothesis queue + goals + doctrine + calibration
#   harness/ wake prompt + mechanical gates (submit_gate.sh) + scripts
#   tools/  work/tools scripts (the campaign's actual capability)
#   trees/vN/ the GATED submission zip (exact submitted bytes) + sha table + receipt
#
# Usage: harness/gh_sync.sh [--async] [label]
# Token: $GH_TOKEN, else ~/.config/qcc/gh_token (mode 600). Never committed.
#
# 2026-12-08: --async added because a full push takes 7-15 min.  Wakes were
# ending with a FOREGROUND `sleep 420` waiting for it -- literal idle time.
# With --async the heavy push is detached and the wake returns immediately;
# status is appended to work/gh_sync.log by the child.  No behaviour changes
# without the flag, so existing callers are unaffected.
set -u
PROJ=/home/bandoc/Downloads/opencode
if [ "${1:-}" = "--async" ]; then
  shift
  mkdir -p /tmp/opencode
  setsid nohup bash "$0" "$@" >>"$PROJ/work/gh_sync.log" 2>&1 </dev/null &
  echo "gh_sync: async push launched (status in work/gh_sync.log)"
  exit 0
fi
LABEL="${1:-sync}"
S=/tmp/opencode/ghstage
LOG=$PROJ/work/gh_sync.log

# WHY a lock: the wake re-arms every minute and each wake ends with gh_sync.
# Two overlapping syncs raced here: run B's `rm -rf "$S"` deleted run A's staged
# files while A was still pushing (observed 2026-12-06: FileNotFoundError on
# tools/build_receipt_v135.py mid-push).  A non-blocking lock makes B a no-op
# and guarantees the staging dir is never truncated under a live push.  The
# fd stays open for the script's lifetime, so the lock is released on exit.
exec 9>"$PROJ/work/.gh_sync.lock"
if ! flock -n 9; then
  echo "gh_sync: another sync holds the lock; skipping this wake" >> "$LOG"
  exit 0
fi

export GH_TOKEN="${GH_TOKEN:-$(cat "$HOME/.config/qcc/gh_token" 2>/dev/null)}"
if [ -z "${GH_TOKEN:-}" ]; then
  echo "gh_sync: no token (set GH_TOKEN or create ~/.config/qcc/gh_token)" | tee -a "$LOG"
  exit 1
fi

rm -rf "$S"; mkdir -p "$S/state" "$S/harness" "$S/tools" "$S/trees"

# ---- state -----------------------------------------------------------------
cp -f "$PROJ"/work/RESEARCH_STATE.md "$PROJ"/work/GOALS.md "$PROJ"/work/RESEARCH_DOCTRINE.md \
      "$PROJ"/work/CALIBRATION.md "$PROJ"/RESEARCH.md "$PROJ"/KERNEL_WATCH.md "$PROJ"/MOAT_LOOP.md \
      "$S/state/" 2>/dev/null
[ -f "$PROJ/work/GITHUB_BACKUP.md" ] && cp -f "$PROJ/work/GITHUB_BACKUP.md" "$S/state/"

# WHY LIT_CACHE + recon notes: the literature ledger is the campaign's
# anti-rediscovery memory and the recon notes are the deep verdicts behind it.
# They were NOT mirrored (only RESEARCH_STATE/KERNEL_WATCH/CALIBRATION were), so
# the "durable, independently-checkable copy" was missing the one file the
# protocol says to check before every search.  Mirror the ledger and the small
# recon *.md notes only — work/recon/need_pull/ holds GBs of pulled trees.
cp -f "$PROJ"/work/LIT_CACHE.md "$S/state/" 2>/dev/null
mkdir -p "$S/recon"
for f in "$PROJ"/work/recon/*.md; do
  [ -f "$f" ] && cp -f "$f" "$S/recon/"
done

# ---- harness ---------------------------------------------------------------
# WHY a glob and not a whitelist: the whitelist silently omitted the SENSOR
# (mcp_search.py, lit_sources.py, mcp_queries.json, need_search.py).  On
# 2026-12-01 the arXiv transport started returning 403 and the pipeline wrote
# "0 new candidates" every wake; the fix lived only in this working copy and a
# restart would have restored the blind pipeline.  Anything that is code or
# config must be mirrored automatically.
#   NOT mirrored: *.log (campaign_wake.log is 22 MB of narration), *.bak-*
#   (superseded), and anything matching *token*/*key*/*secret* (credentials
#   live in ~/.config/qcc and must never enter the repo).
for f in "$PROJ"/harness/*.py "$PROJ"/harness/*.sh "$PROJ"/harness/*.json \
         "$PROJ"/harness/*.md; do
  [ -f "$f" ] || continue
  b=$(basename "$f")
  case "$b" in
    *.bak-*|*.log) continue ;;
    *token*|*key*|*secret*) echo "gh_sync: refusing to mirror $b"; continue ;;
  esac
  cp -f "$f" "$S/harness/"
done

# ---- harvest (the durable public-release radar state) ----------------------
# work/harvest/ holds the radar's ledger, the PENDING queue (the sensor the
# wake prompt reads) and the author watch-list.  It must be in the mirror: it
# is the state that stops us from re-discovering the same release forever.
if [ -d "$PROJ/work/harvest" ]; then
  mkdir -p "$S/harvest"
  for f in PENDING.tsv SEEN.tsv AUTHORS.txt ADOPTED.tsv watch.log; do
    [ -f "$PROJ/work/harvest/$f" ] && cp -f "$PROJ/work/harvest/$f" "$S/harvest/"
  done
fi

# ---- tools -----------------------------------------------------------------
for f in "$PROJ"/work/tools/*.py "$PROJ"/work/tools/*.sh; do
  [ -f "$f" ] && cp -f "$f" "$S/tools/"
done
# the atlas toolkit is a DIRECTORY (qccscope, kmsim, splice_dp, refit) — the
# glob above misses it, and it is the capability that made compiled-circuit
# surgery possible.
if [ -d "$PROJ/work/tools/atlas_tools" ]; then
  mkdir -p "$S/tools/atlas_tools"
  cp -rf "$PROJ/work/tools/atlas_tools/." "$S/tools/atlas_tools/" 2>/dev/null
fi

# ---- latest gated tree ----------------------------------------------------
LATEST=$(ls -1 "$PROJ"/work/sha_tables/sha_table_v*.txt 2>/dev/null | sed 's|.*/sha_table_v||; s|\.txt$||' | sort -V | tail -1)
if [ -n "${LATEST:-}" ]; then
  V="v$LATEST"; mkdir -p "$S/trees/$V"
  TREE=$(python3 - "$PROJ/work/sha_tables/sha_table_v${LATEST}.txt" <<'EOF'
import json,sys
print(json.load(open(sys.argv[1])).get("tree","")[:80])
EOF
)
  # The gated zip is persisted by submit_gate.sh at work/trees/$V/submission.zip
  # (the EXACT bytes that were submitted).  Fall back to the volatile gate_zip
  # dirs only if that durable copy is missing.
  ZIP="$PROJ/work/trees/$V/submission.zip"
  [ -f "$ZIP" ] || ZIP=$(ls -1t /tmp/opencode/gate_zip.*/submission.zip 2>/dev/null | head -1)
  if [ -n "$ZIP" ] && [ -f "$ZIP" ] && [ -f "$PROJ/work/sha_tables/sha_table_v${LATEST}.txt" ]; then
    cp -f "$ZIP" "$S/trees/$V/submission.zip"
    cp -f "$PROJ/work/sha_tables/sha_table_v${LATEST}.txt" "$S/trees/$V/SHA_TABLE.json"
    R="$PROJ/work/trees/$V/RECEIPT.json"
    [ -f "$R" ] || R=$(ls -1t /tmp/opencode/moat*/V*_RECEIPT.json /tmp/opencode/kernel_out*/V*_RECEIPT.json 2>/dev/null | head -1)
    [ -f "$R" ] && cp -f "$R" "$S/trees/$V/RECEIPT.json"
    echo "$TREE" > "$S/trees/$V/README.txt"
  fi
fi
# ---- generator-source archives (durable copy of the public generator lanes) --
# The q2026-v154 generator bundles are large (many small files); the original
# .tar.gz archives are pushed as release assets instead of as tree blobs, so
# the mirror keeps a re-extractable copy of every generator we own.
GEN="$PROJ/work/gens/q2026_v154"
if [ -d "$GEN" ]; then
  mkdir -p "$S/gens/q2026_v154"
  for t in "$GEN"/*.tar.gz; do
    [ -f "$t" ] || continue
    cp -f "$t" "$S/gens/q2026_v154/"
  done
  for d in "$GEN"/*/; do
    [ -d "$d" ] || continue
    n=$(basename "$d")
    if [ -f "$GEN/$n/README.md" ] || [ -f "$GEN/$n/BUILD.json" ]; then
      mkdir -p "$S/gens/q2026_v154/$n"
      for f in README.md BUILD.json MANIFEST.json SHA256SUMS build.py; do
        [ -f "$GEN/$n/$f" ] && cp -f "$GEN/$n/$f" "$S/gens/q2026_v154/$n/"
      done
    fi
  done
  if [ -f "$PROJ/work/recon/q2026_v154_generator_sources_2026-11-23.md" ]; then
    cp -f "$PROJ/work/recon/q2026_v154_generator_sources_2026-11-23.md" "$S/gens/q2026_v154/"
  fi
fi

# ---- manifest (sha of everything pushed) -----------------------------------
python3 - "$S" > "$S/MANIFEST.json" <<'EOF'
import hashlib, json, os, sys
root = sys.argv[1]; out = {}
for r, _, ns in os.walk(root):
    if "__pycache__" in r or r == root: continue
    for n in ns:
        p = os.path.join(r, n); rel = os.path.relpath(p, root)
        if rel == "MANIFEST.json": continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for c in iter(lambda: f.read(1 << 20), b""): h.update(c)
        out[rel] = {"sha256": h.hexdigest(), "size": os.path.getsize(p)}
json.dump({"files": out}, open(os.path.join(root, "MANIFEST.json"), "w"), indent=1)
EOF

python3 "$PROJ/work/tools/gh_push.py" "$S" Duytan1801/kaggle-quantum main "$LABEL" >> "$LOG" 2>&1
RC=$?
tail -2 "$LOG" | tee -a /dev/null
exit $RC

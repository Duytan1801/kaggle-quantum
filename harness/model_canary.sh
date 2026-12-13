#!/usr/bin/env bash
# model_canary.sh — probe which models actually serve a request RIGHT NOW.
# Each candidate gets a tiny prompt with a short timeout; parallel so the whole
# sweep costs one canary window, not N sequential timeouts.
set -u
T=${1:-75}
OUT=/tmp/opencode/canary
rm -rf $OUT; mkdir -p $OUT
# 2026-12-05: the campaign chain is EXCLUSIVELY the hy4 / step-5 pair.
# EOL minimax-m3.1 and the unused deepseek fallback were removed.
MODELS=(
  "opencode/hy4-flash-free"
  "opencode/flint-40b-free"
  "opencode/beam-free"
  "opencode/mimo-v2.6-flash-free"
  "opencode/longcat-2.5-free"
  "opencode/iceman-free"
  "opencode/inkling-2-small-free"
  "opencode/nemotron-3.5-super-vl-free"
  "opencode/big-pickle"
  "nvidia/z-ai/glm-5.3-flash"
  "nvidia/z-ai/glm-5.3-flash#thinking"
)
probe() {
  local m="$1"; local f="/tmp/opencode/canary/$(echo "$m" | tr '/#' '__')"
  timeout "$T" /home/bandoc/.opencode/bin/opencode run --auto -m "$m" "Reply with exactly: OK" >"$f" 2>&1
  echo "$?" > "$f.rc"
}
for m in "${MODELS[@]}"; do probe "$m" & done
wait
echo "=== canary results (timeout ${T}s) ==="
for m in "${MODELS[@]}"; do
  f="/tmp/opencode/canary/$(echo "$m" | tr '/#' '__')"
  rc=$(cat "$f.rc" 2>/dev/null || echo "?")
  if [ "$rc" = "0" ]; then
    status="OK"
    detail=$(grep -a -o -E "OK|Error[^\\n]{0,70}" "$f" | head -1)
  else
    status="FAIL($rc)"
    detail=$(grep -a -o -E "Error.{0,80}|usage limit.{0,40}|429.{0,40}" "$f" | head -1)
  fi
  printf "%-46s %-10s %s\n" "$m" "$status" "$(echo "$detail" | cut -c1-90)"
done
